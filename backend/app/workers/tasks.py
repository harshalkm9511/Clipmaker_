import os
import logging
from celery import Celery

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

celery_app = Celery("video_tasks")
celery_app.conf.broker_url = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
celery_app.conf.result_backend = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

from app.media import extract_audio, get_video_duration
from scenedetect import detect, ContentDetector
from faster_whisper import WhisperModel
from app.services.rendering_delivery_client import RenderingDeliveryClient
from app.services.workspace_asset_client import WorkspaceAssetClient
from app.services.processing_orchestrator_client import ProcessingOrchestratorClient


STORAGE_PATH = os.environ.get("STORAGE_PATH", "./storage_data")

def update_job_status(job_id: str, status: str, error: str = None):
    return ProcessingOrchestratorClient().update_job_status_for_worker(
        job_id, status, error
    )

from app.utils.pipeline_logger import PipelineLogger
from app.services.media_intelligence_client import MediaIntelligenceClient

@celery_app.task
def process_video_task(job_id: str):
    processing = ProcessingOrchestratorClient()
    intelligence = MediaIntelligenceClient()
    rendering = RenderingDeliveryClient()
    workspace = WorkspaceAssetClient()
    plog = PipelineLogger(job_id, STORAGE_PATH)
    try:
        job = processing.get_job_for_worker(job_id)
        if not job:
            return "Job not found"
            
        video_context = workspace.get_video_processing_context(job["video_id"])
        video_id = video_context["video_id"]
        video_path = video_context["file_path"]
        audio_path = os.path.join(STORAGE_PATH, f"{job_id}_audio.wav")
        
        # 1. Extract Audio
        plog.start_stage("audio_extraction")
        update_job_status(job_id, "extracting_audio")
        extract_audio(video_path, audio_path)
        video_duration = get_video_duration(video_path)
        plog.end_stage("audio_extraction")
        
        # 2. Scene Detection
        plog.start_stage("scene_detection")
        update_job_status(job_id, "detecting_scenes")
        scene_list = detect(video_path, ContentDetector(threshold=27.0))
        scenes = [(s[0].get_seconds(), s[1].get_seconds()) for s in scene_list]
        if not scenes:
            scenes = [(0.0, video_duration)] # fallback
        plog.log_intermediate("scenes", scenes)
        plog.end_stage("scene_detection")
            
        # 3. Transcribe
        plog.start_stage("transcription")
        update_job_status(job_id, "transcribing")
        if os.path.exists(audio_path):
            model = WhisperModel("base", device="cpu", compute_type="int8")
            segments_gen, info = model.transcribe(audio_path, beam_size=5, word_timestamps=True)
            segments = list(segments_gen)
            
            # Persist transcript to DB
            transcript_db = intelligence.store_transcript(video_id, segments, info)
            db_segments = intelligence.get_transcript_segments(transcript_db["id"])
            
            transcripts = [{"start": s.start, "end": s.end, "text": s.text} for s in segments]
        else:
            transcripts = []
            db_segments = []
        plog.log_intermediate("transcripts", transcripts)
        plog.end_stage("transcription")
            
        # --- PASS 1: GENERATE CANDIDATE SEGMENTS ---
        plog.start_stage("candidate_generation")
        update_job_status(job_id, "pass_1_candidates")
        
        if db_segments:
            semantic_chunks = intelligence.create_semantic_segments(db_segments)
            candidates = intelligence.generate_candidate_segments(
                semantic_chunks, visual_scenes=scenes
            )
        else:
            candidates = []
            
        plog.end_stage("candidate_generation")
        
        # --- PASS 1.5: HOOK OPTIMIZATION ---
        plog.start_stage("hook_optimization")
        update_job_status(job_id, "optimizing_hooks")
        candidates = intelligence.optimize_hooks(video_id, candidates)
        plog.end_stage("hook_optimization")
        
        # --- PASS 2: MULTI-SIGNAL SCORING & RANKING ---
        plog.start_stage("multi_signal_scoring")
        update_job_status(job_id, "pass_2_scoring")
        ranked_candidates = intelligence.rank_candidates(candidates, visual_scenes=scenes, top_n=10)
        plog.end_stage("multi_signal_scoring")
        
        # --- PASS 3: LLM REFINEMENT ---
        plog.start_stage("llm_refinement")
        update_job_status(job_id, "pass_3_refinement")
        final_selections = []
        for cand in ranked_candidates:
            # Only call LLM on the top candidates
            analysis = intelligence.analyze_with_llm(cand["text"], job.get("custom_instruction"))
            cand["category"] = analysis["category"]
            cand["score"] = analysis["score"]
            cand["reason"] = analysis["reason"]
            
            # Map deterministic scores to evaluation structure for DB
            scores = cand["scores"]
            cand["evaluation"] = {
                "clip_length_score": scores.get("pause_score", 0.0),
                "hook_quality_score": scores.get("hook_score", 0.0),
                "dialogue_strength_score": scores.get("dialogue_density_score", 0.0),
                "emotional_intensity_score": scores.get("emotion_score", 0.0),
                "redundancy_score": scores.get("redundancy_penalty", 0.0),
                "overall_quality_score": scores.get("final_score", 0.0),
                "selection_reason": analysis["reason"],
                "failure_reason": None
            }
            
            # Save individual signal scores to plog for observability
            plog.log_decision(cand, True, f"Score: {scores.get('final_score'):.2f} - {analysis['reason']}")
            
            final_selections.append(cand)
            
        plog.end_stage("llm_refinement")

        # --- FINAL: EXTRACT AND SAVE ---
        plog.start_stage("video_clipping")
        update_job_status(job_id, "clipping")
        for i, sc in enumerate(final_selections):
            rendering.render_selected_clip(
                job_id=job["id"],
                video_id=video_id,
                video_path=video_path,
                candidate=sc,
                clip_index=i,
            )
            
        plog.end_stage("video_clipping")
        
        # Save final report
        plog.save_report()
        update_job_status(job_id, "completed")
        
    except Exception as e:
        logger.error(f"Job {job_id} failed: {e}")
        update_job_status(job_id, "failed", str(e))
