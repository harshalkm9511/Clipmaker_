import os
from typing import Optional

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas import Project as ProjectSchema
from .service import ProjectNotFoundError, VideoNotFoundError, WorkspaceAssetService


app = FastAPI(title="Workspace Asset API")
STORAGE_PATH = os.environ.get("STORAGE_PATH", "/app/storage_data")


class ProjectCreate(BaseModel):
    name: str


class VideoResponse(BaseModel):
    id: str
    project_id: str
    filename: str

    class Config:
        from_attributes = True
        orm_mode = True


def get_gateway_user_id(
    x_internal_user_id: Optional[str] = Header(default=None),
) -> str:
    if not x_internal_user_id:
        raise HTTPException(status_code=401, detail="Missing gateway user identity")
    return x_internal_user_id


def get_processing_context_identity(
    x_internal_user_id: Optional[str] = Header(default=None),
    x_internal_caller: Optional[str] = Header(default=None),
) -> tuple[str, Optional[str]]:
    if x_internal_user_id:
        return "user", x_internal_user_id

    expected = os.environ.get("WORKSPACE_ASSET_INTERNAL_CALLER", "processing-worker")
    if x_internal_caller == expected:
        return "service", None
    raise HTTPException(status_code=401, detail="Missing internal caller identity")


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/internal/projects", response_model=ProjectSchema)
def create_project(
    project_in: ProjectCreate,
    user_id: str = Depends(get_gateway_user_id),
    db: Session = Depends(get_db),
):
    return WorkspaceAssetService(db, STORAGE_PATH).create_project(project_in.name, user_id)


@app.get("/internal/projects", response_model=list[ProjectSchema])
def list_projects(
    user_id: str = Depends(get_gateway_user_id),
    db: Session = Depends(get_db),
):
    return WorkspaceAssetService(db, STORAGE_PATH).list_projects(user_id)


@app.get("/internal/projects/{project_id}", response_model=ProjectSchema)
def get_project(
    project_id: str,
    user_id: str = Depends(get_gateway_user_id),
    db: Session = Depends(get_db),
):
    project = WorkspaceAssetService(db, STORAGE_PATH).get_project(project_id, user_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@app.delete("/internal/projects/{project_id}")
def delete_project(
    project_id: str,
    user_id: str = Depends(get_gateway_user_id),
    db: Session = Depends(get_db),
):
    try:
        WorkspaceAssetService(db, STORAGE_PATH).delete_project(project_id, user_id)
    except ProjectNotFoundError as error:
        raise HTTPException(status_code=404, detail="Project not found") from error
    return {"message": "Project deleted"}


@app.post("/internal/videos/upload", response_model=VideoResponse)
def create_video_upload(
    project_id: str = Form(...),
    file: UploadFile = File(...),
    user_id: str = Depends(get_gateway_user_id),
    db: Session = Depends(get_db),
):
    try:
        return WorkspaceAssetService(db, STORAGE_PATH).create_video_upload(
            project_id=project_id,
            user_id=user_id,
            filename=file.filename,
            file_object=file.file,
        )
    except ProjectNotFoundError as error:
        raise HTTPException(status_code=404, detail="Project not found") from error


@app.get("/internal/videos/{video_id}/processing-context")
def get_video_processing_context(
    video_id: str,
    identity: tuple[str, Optional[str]] = Depends(get_processing_context_identity),
    db: Session = Depends(get_db),
):
    try:
        _, user_id = identity
        return WorkspaceAssetService(db, STORAGE_PATH).get_video_processing_context(
            video_id, user_id
        )
    except VideoNotFoundError as error:
        raise HTTPException(status_code=404, detail="Video not found") from error


@app.delete("/internal/videos/{video_id}")
def delete_video(
    video_id: str,
    user_id: str = Depends(get_gateway_user_id),
    db: Session = Depends(get_db),
):
    try:
        WorkspaceAssetService(db, STORAGE_PATH).delete_video(video_id, user_id)
    except VideoNotFoundError as error:
        raise HTTPException(status_code=404, detail="Video not found") from error
    return {"message": "Video deleted"}
