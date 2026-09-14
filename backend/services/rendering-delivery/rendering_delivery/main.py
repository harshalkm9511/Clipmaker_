import os
from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db

from .service import RenderingDeliveryApplication


app = FastAPI(title="Rendering Delivery API")


class RenderSelectedClipInput(BaseModel):
    job_id: str
    video_id: str
    video_path: str
    candidate: dict
    clip_index: int


def require_rendering_reader(
    x_internal_caller: Optional[str] = Header(default=None),
) -> str:
    if x_internal_caller not in {"gateway", "processing-orchestrator"}:
        raise HTTPException(status_code=401, detail="Missing internal caller identity")
    return x_internal_caller


def require_internal_caller(
    x_internal_caller: Optional[str] = Header(default=None),
) -> str:
    expected = os.environ.get("RENDERING_DELIVERY_INTERNAL_CALLER", "processing-worker")
    if x_internal_caller != expected:
        raise HTTPException(status_code=401, detail="Missing internal caller identity")
    return x_internal_caller


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post(
    "/internal/rendering/clips",
    dependencies=[Depends(require_internal_caller)],
)
def render_selected_clip(
    payload: RenderSelectedClipInput, db: Session = Depends(get_db)
):
    return RenderingDeliveryApplication(db).render_selected_clip(
        job_id=payload.job_id,
        video_id=payload.video_id,
        video_path=payload.video_path,
        candidate=payload.candidate,
        clip_index=payload.clip_index,
    )


@app.get(
    "/internal/rendering/jobs/{job_id}/clips",
    dependencies=[Depends(require_rendering_reader)],
)
def get_clips_for_job(job_id: str, db: Session = Depends(get_db)):
    return RenderingDeliveryApplication(db).get_clips_for_job(job_id)


@app.get(
    "/internal/rendering/clips/{clip_id}",
    dependencies=[Depends(require_rendering_reader)],
)
def get_clip(clip_id: str, db: Session = Depends(get_db)):
    clip = RenderingDeliveryApplication(db).get_clip(clip_id)
    if not clip:
        raise HTTPException(status_code=404, detail="Clip file not found")
    return clip


@app.delete(
    "/internal/rendering/clips/{clip_id}",
    dependencies=[Depends(require_rendering_reader)],
)
def delete_clip(clip_id: str, db: Session = Depends(get_db)):
    if not RenderingDeliveryApplication(db).delete_clip(clip_id):
        raise HTTPException(status_code=404, detail="Clip file not found")
    return {"message": "Clip deleted"}
