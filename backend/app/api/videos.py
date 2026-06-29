import os
import shutil
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List

from app.api import deps
from app.models import Video, ProcessingJob, Project, User, Clip
from app.schemas import Job as JobSchema, Clip as ClipSchema
from app.workers.tasks import process_video_task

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
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    os.makedirs(STORAGE_PATH, exist_ok=True)
    
    video = Video(project_id=project_id, filename=file.filename)
    db.add(video)
    db.commit()
    db.refresh(video)
    
    file_path = os.path.join(STORAGE_PATH, f"{video.id}_{file.filename}")
    video.file_path = file_path
    db.commit()
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Create Job
    job = ProcessingJob(video_id=video.id, custom_instruction=custom_instruction, status="uploaded")
    db.add(job)
    db.commit()
    db.refresh(job)
    
    # Send to Celery
    process_video_task.delay(job.id)
    
    return {"message": "Video uploaded and processing started", "job_id": job.id, "video_id": video.id}

@router.get("/jobs/{job_id}", response_model=JobSchema)
def get_job_status(
    job_id: str, 
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    job = db.query(ProcessingJob).join(Video).join(Project).filter(
        ProcessingJob.id == job_id, 
        Project.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@router.get("/{video_id}/jobs", response_model=List[JobSchema])
def get_video_jobs(
    video_id: str, 
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    video = db.query(Video).join(Project).filter(
        Video.id == video_id,
        Project.user_id == current_user.id
    ).first()
    
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
        
    jobs = db.query(ProcessingJob).filter(ProcessingJob.video_id == video_id).all()
    return jobs

@router.delete("/{video_id}")
def delete_video(
    video_id: str,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    video = db.query(Video).join(Project).filter(
        Video.id == video_id,
        Project.user_id == current_user.id
    ).first()
    
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
        
    # Delete the physical file if needed
    if video.file_path and os.path.exists(video.file_path):
        os.remove(video.file_path)
        
    db.delete(video)
    db.commit()
    return {"message": "Video deleted"}

@router.get("/download/{clip_id}")
def download_clip(
    clip_id: str,
    db: Session = Depends(deps.get_db),
    # Skipping auth here to allow simple <video src=""> tags, in production use signed URLs
):
    clip = db.query(Clip).filter(Clip.id == clip_id).first()
    if not clip or not clip.file_path or not os.path.exists(clip.file_path):
        raise HTTPException(status_code=404, detail="Clip file not found")
        
    return FileResponse(clip.file_path, media_type="video/mp4", filename=os.path.basename(clip.file_path))

@router.get("/clips", response_model=List[ClipSchema])
def list_clips(
    project_id: str = None,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    """
    Get all clips for the current user, optionally filtered by project.
    """
    query = db.query(Clip).join(ProcessingJob).join(Video).join(Project)
    query = query.filter(Project.user_id == current_user.id)
    
    if project_id:
        query = query.filter(Project.id == project_id)
        
    return query.all()
