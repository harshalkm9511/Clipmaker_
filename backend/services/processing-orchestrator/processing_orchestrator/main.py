import os
from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas import Job as JobSchema
from app.services.rendering_delivery_client import RenderingDeliveryClient

from .orchestration import ProcessingOrchestrator, VideoNotFoundError


app = FastAPI(title="Processing Orchestrator API")


class ProcessingJobCreate(BaseModel):
    video_id: str
    custom_instruction: Optional[str] = None


class ProcessingWorkerJob(BaseModel):
    id: str
    video_id: str
    custom_instruction: Optional[str] = None
    status: str
    error_message: Optional[str] = None

    class Config:
        orm_mode = True
        from_attributes = True


def get_gateway_user_id(
    x_internal_user_id: Optional[str] = Header(default=None),
) -> str:
    if not x_internal_user_id:
        raise HTTPException(status_code=401, detail="Missing gateway user identity")
    return x_internal_user_id


def get_processing_worker_identity(
    x_internal_caller: Optional[str] = Header(default=None),
) -> str:
    expected_caller = os.environ.get(
        "PROCESSING_ORCHESTRATOR_INTERNAL_CALLER", "processing-worker"
    )
    if x_internal_caller != expected_caller:
        raise HTTPException(status_code=401, detail="Missing processing worker identity")
    return x_internal_caller


def _job_response(job, clips=None):
    return {
        "id": job.id,
        "video_id": job.video_id,
        "custom_instruction": job.custom_instruction,
        "status": job.status,
        "error_message": job.error_message,
        "created_at": job.created_at,
        "updated_at": job.updated_at,
        "clips": clips if clips is not None else [],
    }


def _job_with_clips(job):
    clips = RenderingDeliveryClient().get_clips_for_job(job.id)
    return _job_response(job, clips)


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/internal/jobs", response_model=JobSchema)
def create_processing_job(
    job_in: ProcessingJobCreate,
    user_id: str = Depends(get_gateway_user_id),
    db: Session = Depends(get_db),
):
    try:
        job = ProcessingOrchestrator(db).create_and_dispatch(
            video_id=job_in.video_id,
            user_id=user_id,
            custom_instruction=job_in.custom_instruction,
        )
        return _job_response(job)
    except VideoNotFoundError as error:
        raise HTTPException(status_code=404, detail="Video not found") from error


@app.get("/internal/jobs/{job_id}", response_model=JobSchema)
def get_processing_job(
    job_id: str,
    user_id: str = Depends(get_gateway_user_id),
    db: Session = Depends(get_db),
):
    job = ProcessingOrchestrator(db).get_job_for_user(job_id, user_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return _job_with_clips(job)


@app.get("/internal/videos/{video_id}/jobs", response_model=list[JobSchema])
def get_video_processing_jobs(
    video_id: str,
    user_id: str = Depends(get_gateway_user_id),
    db: Session = Depends(get_db),
):
    jobs = ProcessingOrchestrator(db).get_jobs_for_video_for_user(video_id, user_id)
    if jobs is None:
        raise HTTPException(status_code=404, detail="Video not found")
    return [_job_with_clips(job) for job in jobs]


@app.get("/internal/worker/jobs/{job_id}", response_model=ProcessingWorkerJob)
def get_worker_processing_job(
    job_id: str,
    _worker: str = Depends(get_processing_worker_identity),
    db: Session = Depends(get_db),
):
    job = ProcessingOrchestrator(db).get_job_for_worker(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


class ProcessingWorkerStatusUpdate(BaseModel):
    status: str
    error: Optional[str] = None


@app.patch(
    "/internal/worker/jobs/{job_id}/status", response_model=ProcessingWorkerJob
)
def update_worker_processing_job_status(
    job_id: str,
    update: ProcessingWorkerStatusUpdate,
    _worker: str = Depends(get_processing_worker_identity),
    db: Session = Depends(get_db),
):
    job = ProcessingOrchestrator(db).update_job_status_for_worker(
        job_id, update.status, update.error
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
