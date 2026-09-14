from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api import deps
from app.models import User
from app.schemas import Project as ProjectSchema, ProjectCreate
from app.services.processing_orchestrator_client import (
    ProcessingOrchestratorClient,
    ProcessingOrchestratorError,
)
from app.services.rendering_delivery_client import (
    RenderingDeliveryClient,
    RenderingDeliveryError,
)
from app.services.workspace_asset_client import WorkspaceAssetClient, WorkspaceAssetError

router = APIRouter()

TERMINAL_JOB_STATUSES = {"completed", "failed"}

@router.post("/", response_model=ProjectSchema)
def create_project(
    *,
    db: Session = Depends(deps.get_db),
    project_in: ProjectCreate,
    current_user: User = Depends(deps.get_current_user),
):
    try:
        return WorkspaceAssetClient().create_project(project_in.name, current_user.id)
    except WorkspaceAssetError as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error

@router.get("/", response_model=List[ProjectSchema])
def list_projects(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    try:
        return WorkspaceAssetClient().list_projects(current_user.id)
    except WorkspaceAssetError as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error


@router.get("/{project_id}", response_model=ProjectSchema)
def get_project(
    project_id: str,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    try:
        project = WorkspaceAssetClient().get_project(project_id, current_user.id)
    except WorkspaceAssetError as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return project


@router.delete("/{project_id}")
def delete_project(
    project_id: str,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    workspace = WorkspaceAssetClient()
    processing = ProcessingOrchestratorClient()
    rendering = RenderingDeliveryClient()

    try:
        project = workspace.get_project(project_id, current_user.id)
        jobs = []
        for video in project.get("videos", []):
            jobs.extend(
                processing.get_jobs_for_video_for_user(video["id"], current_user.id)
            )
    except (WorkspaceAssetError, ProcessingOrchestratorError) as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error

    if any(job.get("status") not in TERMINAL_JOB_STATUSES for job in jobs):
        raise HTTPException(status_code=409, detail="Project has an active processing job")

    try:
        for job in jobs:
            for clip in job.get("clips", []):
                rendering.delete_clip(clip["id"])
        return workspace.delete_project(project_id, current_user.id)
    except (
        WorkspaceAssetError,
        ProcessingOrchestratorError,
        RenderingDeliveryError,
    ) as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error
