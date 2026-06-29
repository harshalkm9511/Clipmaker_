import os
import logging
from celery import Celery
from app.core.database import SessionLocal
from app.models import ProcessingJob, Video, Clip

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

celery_app = Celery("video_tasks")
celery_app.conf.broker_url = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
celery_app.conf.result_backend = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

from app.media import extract_audio, render_clip, get_video_duration
from scenedetect import detect, ContentDetector
from faster_whisper import WhisperModel
from app.services.subtitles import generate_subtitles_for_clip
from app.services.reframing import generate_vertical_crop_filter


STORAGE_PATH = os.environ.get("STORAGE_PATH", "./storage_data")

def update_job_status(job_id: str, status: str, error: str = None):
    db = SessionLocal()
    job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
    if job:
        job.status = status
        if error:
            job.error_message = error
        db.commit()
    db.close()

import json
from openai import OpenAI
from app.core.config import settings
from app.utils.pipeline_logger import PipelineLogger

import urllib.request

def analyze_with_llm(transcript: str, custom_instruction: str = None):
    if not settings.GEMINI_API_KEY or "your-gemini-api-key-here" in settings.GEMINI_API_KEY:
        # Fallback to simple rule-based if no API key
        return {"category": "general", "score": 8, "reason": "No API key, fallback used"}
    
    prompt = f"""
    Analyze the following video transcript segment. 
    Categorize it into exactly one of: funny, emotional, dramatic, action, informative, or other.
    Prioritize identifying if a segment is funny, emotional, dramatic, or action-packed.
    Score how strong this category is represented from 0 to 10.
    Provide a 1-line reason for this score.
    {f"The user also provided a custom instruction to prioritize: '{custom_instruction}'" if custom_instruction else ""}
    
    Transcript:
    "{transcript}"
    
    Return the response strictly as a JSON object with keys: category, score, reason.
    """
    
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={settings.GEMINI_API_KEY}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"}
        }
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req) as response:
            resp_data = json.loads(response.read().decode('utf-8'))
        
        content = resp_data['candidates'][0]['content']['parts'][0]['text']
        result = json.loads(content)
        return {
            "category": result.get("category", "general"),
            "score": int(result.get("score", 0)),
            "reason": result.get("reason", "Analyzed")
        }
    except Exception as e:
        print(f"OpenAI Error: {e}")
        return {"category": "error", "score": 0, "reason": str(e)}

@celery_app.task
def process_video_task(job_id: str):
    db = SessionLocal()
    plog = PipelineLogger(job_id, STORAGE_PATH)
    try:
        job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
        if not job:
            return "Job not found"
            
        video = job.video
        video_path = video.file_path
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
        from app.services.transcripts import store_transcript, get_transcript_segments, create_semantic_segments, generate_candidate_segments
        if os.path.exists(audio_path):
            model = WhisperModel("base", device="cpu", compute_type="int8")
            segments_gen, info = model.transcribe(audio_path, beam_size=5, word_timestamps=True)
            segments = list(segments_gen)
            
            # Persist transcript to DB
            transcript_db = store_transcript(db, video.id, segments, info)
            db_segments = get_transcript_segments(db, transcript_db.id)
            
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
            semantic_chunks = create_semantic_segments(db_segments)
            candidates = generate_candidate_segments(semantic_chunks, visual_scenes=scenes)
        else:
            candidates = []
            
        plog.end_stage("candidate_generation")
        
        # --- PASS 1.5: HOOK OPTIMIZATION ---
        from app.services.hook_optimization import optimize_hooks
        plog.start_stage("hook_optimization")
        update_job_status(job_id, "optimizing_hooks")
        candidates = optimize_hooks(db, video.id, candidates)
        plog.end_stage("hook_optimization")
        
        # --- PASS 2: MULTI-SIGNAL SCORING & RANKING ---
        plog.start_stage("multi_signal_scoring")
        update_job_status(job_id, "pass_2_scoring")
        from app.services.scoring import rank_candidates
        ranked_candidates = rank_candidates(candidates, visual_scenes=scenes, top_n=10)
        plog.end_stage("multi_signal_scoring")
        
        # --- PASS 3: LLM REFINEMENT ---
        plog.start_stage("llm_refinement")
        update_job_status(job_id, "pass_3_refinement")
        final_selections = []
        for cand in ranked_candidates:
            # Only call LLM on the top candidates
            analysis = analyze_with_llm(cand["text"], job.custom_instruction)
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
            clip_filename = f"{job_id}_clip_{i}.mp4"
            clip_path = os.path.join(STORAGE_PATH, clip_filename)
            
            # Subtitle Integration
            ass_filename = f"{job_id}_clip_{i}.ass"
            ass_path = os.path.join(STORAGE_PATH, ass_filename)
            
            has_subs = generate_subtitles_for_clip(
                db=db, 
                video_id=video.id, 
                clip_start=sc["start_time"], 
                clip_end=sc["end_time"], 
                output_path=ass_path, 
                preset="shorts"
            )
            
            crop_filter = generate_vertical_crop_filter(
                video_path=video_path, 
                start_time=sc["start_time"], 
                end_time=sc["end_time"]
            )
            
            render_clip(
                input_video=video_path,
                output_video=clip_path,
                start_time=sc["start_time"],
                end_time=sc["end_time"],
                fast_seek=True,
                subtitle_path=ass_path if has_subs else None,
                vertical_crop_filter=crop_filter
            )
            
            # Cleanup temporary ASS file
            if has_subs and os.path.exists(ass_path):
                try:
                    os.remove(ass_path)
                except Exception as e:
                    logger.warning(f"Could not remove temporary ASS file {ass_path}: {e}")

            
            ev = sc["evaluation"]
            clip_db = Clip(
                job_id=job.id,
                category=sc["category"],
                score=sc["score"],
                start_time=sc["start_time"],
                end_time=sc["end_time"],
                reason=sc["reason"],
                file_path=clip_path,
                clip_length_score=ev["clip_length_score"],
                hook_quality_score=ev["hook_quality_score"],
                dialogue_strength_score=ev["dialogue_strength_score"],
                emotional_intensity_score=ev["emotional_intensity_score"],
                redundancy_score=ev["redundancy_score"],
                overall_quality_score=ev["overall_quality_score"],
                selection_reason=ev["selection_reason"],
                failure_reason=ev["failure_reason"]
            )
            db.add(clip_db)
            
        db.commit()
        plog.end_stage("video_clipping")
        
        # Save final report
        plog.save_report()
        update_job_status(job_id, "completed")
        
    except Exception as e:
        db.rollback()
        logger.error(f"Job {job_id} failed: {e}")
        update_job_status(job_id, "failed", str(e))
    finally:
        db.close()
