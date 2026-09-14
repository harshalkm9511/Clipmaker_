import os
import shutil
from typing import Optional

from sqlalchemy.orm import Session

from app.models import Project, Video
from app.services.media_intelligence_client import MediaIntelligenceClient


class ProjectNotFoundError(Exception):
    pass


class VideoNotFoundError(Exception):
    pass


class WorkspaceAssetService:
    """Owns Project and Video operations for the Workspace/Asset service."""

    def __init__(self, db: Session, storage_path: Optional[str] = None, media_intelligence_client=None):
        self.db = db
        self.storage_path = storage_path or "./storage_data"
        self.media_intelligence_client = media_intelligence_client or MediaIntelligenceClient()

    def create_project(self, name: str, user_id: str) -> Project:
        project = Project(name=name, user_id=user_id)
        self.db.add(project)
        self.db.commit()
        self.db.refresh(project)
        return project

    def list_projects(self, user_id: str) -> list[Project]:
        return self.db.query(Project).filter(Project.user_id == user_id).all()

    def get_project(self, project_id: str, user_id: str) -> Optional[Project]:
        return (
            self.db.query(Project)
            .filter(Project.id == project_id, Project.user_id == user_id)
            .first()
        )

    def delete_project(self, project_id: str, user_id: str) -> None:
        project = self.get_project(project_id, user_id)
        if not project:
            raise ProjectNotFoundError("Project not found")

        try:
            for video in list(project.videos):
                self.media_intelligence_client.delete_transcript_for_video(video.id)
                if video.file_path and os.path.exists(video.file_path):
                    os.remove(video.file_path)
                self.db.delete(video)

            self.db.delete(project)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    def get_video_processing_context(
        self, video_id: str, user_id: Optional[str] = None
    ) -> dict:
        query = self.db.query(Video).join(Project).filter(Video.id == video_id)
        if user_id is not None:
            query = query.filter(Project.user_id == user_id)

        video = query.first()
        if not video:
            raise VideoNotFoundError("Video not found")
        return {"video_id": video.id, "file_path": video.file_path}

    def create_video_upload(
        self, project_id: str, user_id: str, filename: str, file_object
    ) -> Video:
        if not self.get_project(project_id, user_id):
            raise ProjectNotFoundError("Project not found")

        os.makedirs(self.storage_path, exist_ok=True)

        video = Video(project_id=project_id, filename=filename)
        self.db.add(video)
        self.db.commit()
        self.db.refresh(video)

        extension = os.path.splitext(filename)[1]
        file_path = os.path.join(self.storage_path, f"{video.id}{extension}")
        video.file_path = file_path
        self.db.commit()

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file_object, buffer)

        return video

    def delete_video(self, video_id: str, user_id: str) -> None:
        video = (
            self.db.query(Video)
            .join(Project)
            .filter(Video.id == video_id, Project.user_id == user_id)
            .first()
        )
        if not video:
            raise VideoNotFoundError("Video not found")

        self.media_intelligence_client.delete_transcript_for_video(video_id)

        if video.file_path and os.path.exists(video.file_path):
            os.remove(video.file_path)

        self.db.delete(video)
        self.db.commit()
