import json
import urllib.request
from types import SimpleNamespace
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.models import Transcript, TranscriptSegment, TranscriptWord
from app.services.evaluator import evaluate_clip
from app.services.hook_optimization import optimize_hooks
from app.services.scoring import rank_candidates
from app.services.transcripts import (
    create_semantic_segments,
    generate_candidate_segments,
    get_transcript,
    get_transcript_segments,
    store_transcript,
)


def _segment_input(segment: dict):
    words = [
        SimpleNamespace(
            word=word.get("word", ""),
            start=word.get("start", 0.0),
            end=word.get("end", 0.0),
            probability=word.get("probability"),
        )
        for word in segment.get("words", [])
    ]
    return SimpleNamespace(
        start=segment.get("start", 0.0),
        end=segment.get("end", 0.0),
        text=segment.get("text", ""),
        avg_logprob=segment.get("avg_logprob"),
        words=words,
    )


def _info_input(info: dict):
    return SimpleNamespace(language=info.get("language"), duration=info.get("duration"))


class MediaIntelligenceApplication:
    """Application boundary for the standalone Media Intelligence service."""

    def __init__(self, db):
        self.db = db

    def store_transcript(self, video_id: str, segments: list[dict], info: dict) -> dict:
        transcript = store_transcript(
            self.db,
            video_id,
            [_segment_input(segment) for segment in segments],
            _info_input(info),
        )
        return {"id": transcript.id, "video_id": transcript.video_id}

    def get_transcript(self, video_id: str) -> dict | None:
        transcript = get_transcript(self.db, video_id)
        if not transcript:
            return None
        return {
            "id": transcript.id,
            "video_id": transcript.video_id,
            "language": transcript.language,
            "full_text": transcript.full_text,
            "duration": transcript.duration,
        }

    def get_transcript_segments(self, transcript_id: str) -> list[dict]:
        return [
            {
                "start_time": segment.start_time,
                "end_time": segment.end_time,
                "text": segment.text,
                "avg_confidence": segment.avg_confidence,
                "segment_index": segment.segment_index,
            }
            for segment in get_transcript_segments(self.db, transcript_id)
        ]

    def get_transcript_words(
        self, video_id: str, clip_start: float, clip_end: float
    ) -> list[dict]:
        transcript_words = (
            self.db.query(TranscriptWord)
            .join(TranscriptSegment)
            .join(Transcript)
            .filter(Transcript.video_id == video_id)
            .filter(TranscriptWord.start_time < clip_end)
            .filter(TranscriptWord.end_time > clip_start)
            .order_by(TranscriptWord.start_time)
            .all()
        )
        return [
            {
                "word": word.word,
                "start_time": word.start_time,
                "end_time": word.end_time,
                "confidence": word.confidence,
                "word_index": word.word_index,
            }
            for word in transcript_words
        ]

    def delete_transcript_for_video(self, video_id: str) -> None:
        transcript = self.db.query(Transcript).filter(Transcript.video_id == video_id).first()
        if transcript:
            self.db.delete(transcript)
            self.db.commit()

    def create_semantic_segments(self, db_segments: list[dict]) -> list[dict]:
        return create_semantic_segments(
            [
                SimpleNamespace(
                    start_time=segment["start_time"],
                    end_time=segment["end_time"],
                    text=segment["text"],
                )
                for segment in db_segments
            ]
        )

    def generate_candidate_segments(
        self, semantic_chunks: list[dict], visual_scenes: list | None = None
    ) -> list[dict]:
        return generate_candidate_segments(semantic_chunks, visual_scenes=visual_scenes)

    def optimize_hooks(self, video_id: str, candidates: list[dict]) -> list[dict]:
        return optimize_hooks(self.db, video_id, candidates)

    def rank_candidates(
        self, candidates: list[dict], visual_scenes: list, top_n: int = 15
    ) -> list[dict]:
        return rank_candidates(candidates, visual_scenes=visual_scenes, top_n=top_n)

    def evaluate_clip(
        self,
        transcript: str,
        start_time: float,
        end_time: float,
        full_transcripts: List[Dict],
        existing_clips: List[Any],
    ):
        return evaluate_clip(
            transcript,
            start_time,
            end_time,
            full_transcripts,
            existing_clips,
        )

    def analyze_with_llm(self, transcript: str, custom_instruction: Optional[str] = None):
        if not settings.GEMINI_API_KEY or "your-gemini-api-key-here" in settings.GEMINI_API_KEY:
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
                "generationConfig": {"responseMimeType": "application/json"},
            }
            request = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(request) as response:
                response_data = json.loads(response.read().decode("utf-8"))

            content = response_data["candidates"][0]["content"]["parts"][0]["text"]
            result = json.loads(content)
            return {
                "category": result.get("category", "general"),
                "score": int(result.get("score", 0)),
                "reason": result.get("reason", "Analyzed"),
            }
        except Exception as error:
            print(f"Gemini Error: {error}")
            return {"category": "error", "score": 0, "reason": str(error)}
