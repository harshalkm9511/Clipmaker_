import os
from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db

from .service import MediaIntelligenceApplication


app = FastAPI(title="Media Intelligence API")


class TranscriptInput(BaseModel):
    video_id: str
    segments: list[dict]
    info: dict = {}


class TranscriptSegmentsInput(BaseModel):
    transcript_id: str


class TranscriptWordsInput(BaseModel):
    video_id: str
    clip_start: float
    clip_end: float


def require_workspace_asset_caller(
    x_internal_caller: Optional[str] = Header(default=None),
) -> str:
    if x_internal_caller != "workspace-asset":
        raise HTTPException(status_code=401, detail="Missing workspace service identity")
    return x_internal_caller


class SemanticSegmentsInput(BaseModel):
    segments: list[dict]


class CandidateGenerationInput(BaseModel):
    semantic_chunks: list[dict]
    visual_scenes: list = []


class HookOptimizationInput(BaseModel):
    video_id: str
    candidates: list[dict]


class RankingInput(BaseModel):
    candidates: list[dict]
    visual_scenes: list = []
    top_n: int = 15


class LLMAnalysisInput(BaseModel):
    transcript: str
    custom_instruction: Optional[str] = None


def require_internal_caller(
    x_internal_caller: Optional[str] = Header(default=None),
) -> str:
    expected = os.environ.get("MEDIA_INTELLIGENCE_INTERNAL_CALLER", "processing-worker")
    if x_internal_caller != expected:
        raise HTTPException(status_code=401, detail="Missing internal caller identity")
    return x_internal_caller


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/internal/transcripts", dependencies=[Depends(require_internal_caller)])
def store_transcript(payload: TranscriptInput, db: Session = Depends(get_db)):
    return MediaIntelligenceApplication(db).store_transcript(
        payload.video_id, payload.segments, payload.info
    )


@app.get(
    "/internal/videos/{video_id}/transcript",
    dependencies=[Depends(require_internal_caller)],
)
def get_transcript(video_id: str, db: Session = Depends(get_db)):
    transcript = MediaIntelligenceApplication(db).get_transcript(video_id)
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found")
    return transcript


@app.post(
    "/internal/transcripts/segments",
    dependencies=[Depends(require_internal_caller)],
)
def get_transcript_segments(payload: TranscriptSegmentsInput, db: Session = Depends(get_db)):
    return MediaIntelligenceApplication(db).get_transcript_segments(payload.transcript_id)


@app.post(
    "/internal/transcripts/words",
    dependencies=[Depends(require_internal_caller)],
)
def get_transcript_words(payload: TranscriptWordsInput, db: Session = Depends(get_db)):
    return MediaIntelligenceApplication(db).get_transcript_words(
        payload.video_id, payload.clip_start, payload.clip_end
    )


@app.delete(
    "/internal/videos/{video_id}/transcript",
    dependencies=[Depends(require_workspace_asset_caller)],
)
def delete_transcript(video_id: str, db: Session = Depends(get_db)):
    MediaIntelligenceApplication(db).delete_transcript_for_video(video_id)
    return {"message": "Transcript deleted"}


@app.post(
    "/internal/intelligence/semantic-segments",
    dependencies=[Depends(require_internal_caller)],
)
def create_semantic_segments(payload: SemanticSegmentsInput):
    return MediaIntelligenceApplication(None).create_semantic_segments(payload.segments)


@app.post(
    "/internal/intelligence/candidates",
    dependencies=[Depends(require_internal_caller)],
)
def generate_candidate_segments(payload: CandidateGenerationInput):
    return MediaIntelligenceApplication(None).generate_candidate_segments(
        payload.semantic_chunks, payload.visual_scenes
    )


@app.post(
    "/internal/intelligence/hooks",
    dependencies=[Depends(require_internal_caller)],
)
def optimize_hooks(payload: HookOptimizationInput, db: Session = Depends(get_db)):
    return MediaIntelligenceApplication(db).optimize_hooks(
        payload.video_id, payload.candidates
    )


@app.post(
    "/internal/intelligence/rank",
    dependencies=[Depends(require_internal_caller)],
)
def rank_candidates(payload: RankingInput):
    return MediaIntelligenceApplication(None).rank_candidates(
        payload.candidates, payload.visual_scenes, payload.top_n
    )


@app.post(
    "/internal/intelligence/analyze",
    dependencies=[Depends(require_internal_caller)],
)
def analyze_with_llm(payload: LLMAnalysisInput):
    return MediaIntelligenceApplication(None).analyze_with_llm(
        payload.transcript, payload.custom_instruction
    )
