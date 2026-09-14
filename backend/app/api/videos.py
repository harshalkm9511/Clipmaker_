import os
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.api import deps
from app.models import User
from app.schemas import Job as JobSchema, Clip as ClipSchema
from app.services.processing_orchestrator_client import (
    ProcessingOrchestratorClient,
    ProcessingOrchestratorError,
)
from app.services.workspace_asset_client import (
    WorkspaceAssetClient,
    WorkspaceAssetError,
)
from app.services.rendering_delivery_client import (
    RenderingDeliveryClient,
    RenderingDeliveryError,
)

router = APIRouter()

STORAGE_PATH = os.environ.get("STORAGE_PATH", "./storage_data")

@router.post("/upload")
def upload_video(
    project_id: str = Form(...),
    custom_instruction: str = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    try:
        video = WorkspaceAssetClient().upload_video(
            project_id=project_id,
            filename=file.filename,
            file_object=file.file,
            user_id=current_user.id,
        )
    except WorkspaceAssetError as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error
        
        
    try:
        job = ProcessingOrchestratorClient().create_and_dispatch(
            video_id=video["id"],
            custom_instruction=custom_instruction,
            user_id=current_user.id,
        )
    except ProcessingOrchestratorError as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error
    
    return {
        "message": "Video uploaded and processing started",
        "job_id": job["id"],
        "video_id": video["id"],
    }

@router.get("/jobs/{job_id}", response_model=JobSchema)
def get_job_status(
    job_id: str, 
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    try:
        job = ProcessingOrchestratorClient().get_job_for_user(job_id, current_user.id)
    except ProcessingOrchestratorError as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@router.get("/{video_id}/jobs", response_model=List[JobSchema])
def get_video_jobs(
    video_id: str, 
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    try:
        jobs = ProcessingOrchestratorClient().get_jobs_for_video_for_user(
            video_id, current_user.id
        )
    except ProcessingOrchestratorError as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error

    return jobs

@router.delete("/clips/{clip_id}")
def delete_clip(
    clip_id: str,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    rendering = RenderingDeliveryClient()
    processing = ProcessingOrchestratorClient()
    workspace = WorkspaceAssetClient()

    try:
        clip = rendering.get_clip(clip_id)
        job = processing.get_job_for_user(clip["job_id"], current_user.id)
        if clip_id not in {item.get("id") for item in job.get("clips", [])}:
            raise HTTPException(status_code=404, detail="Clip not found")
        workspace.get_video_processing_context(job["video_id"], current_user.id)
    except HTTPException:
        raise
    except (
        RenderingDeliveryError,
        ProcessingOrchestratorError,
        WorkspaceAssetError,
    ) as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error

    if job.get("status") not in {"completed", "failed"}:
        raise HTTPException(status_code=409, detail="Clip has an active processing job")

    try:
        return rendering.delete_clip(clip_id)
    except RenderingDeliveryError as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error


@router.delete("/{video_id}")
def delete_video(
    video_id: str,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    try:
        return WorkspaceAssetClient().delete_video(video_id, current_user.id)
    except WorkspaceAssetError as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error

@router.get("/download/{clip_id}")
def download_clip(
    clip_id: str,
    db: Session = Depends(deps.get_db),
    # Skipping auth here to allow simple <video src=""> tags, in production use signed URLs
):
    try:
        clip = RenderingDeliveryClient().get_clip(clip_id)
    except RenderingDeliveryError as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error
    if not clip or not clip.get("file_path") or not os.path.exists(clip["file_path"]):
        raise HTTPException(status_code=404, detail="Clip file not found")

    from fastapi.responses import FileResponse

    return FileResponse(
        clip["file_path"],
        media_type="video/mp4",
        filename=os.path.basename(clip["file_path"]),
    )

@router.get("/clips", response_model=List[ClipSchema])
def list_clips(
    project_id: str = None,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    """
    Get all clips for the current user, optionally filtered by project.
    """
    workspace = WorkspaceAssetClient()
    processing = ProcessingOrchestratorClient()
    try:
        projects = (
            [workspace.get_project(project_id, current_user.id)]
            if project_id
            else workspace.list_projects(current_user.id)
        )
        video_ids = [
            video["id"]
            for project in projects
            if project
            for video in project.get("videos", [])
        ]
        clips = []
        for video_id in video_ids:
            for job in processing.get_jobs_for_video_for_user(video_id, current_user.id):
                clips.extend(job.get("clips", []))
        return clips
    except (WorkspaceAssetError, ProcessingOrchestratorError, RenderingDeliveryError) as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error
