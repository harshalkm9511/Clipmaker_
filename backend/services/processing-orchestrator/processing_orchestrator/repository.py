from typing import Optional

from sqlalchemy.orm import Session

from app.models import ProcessingJob
from app.services.workspace_asset_client import WorkspaceAssetClient, WorkspaceAssetError


class ProcessingJobRepository:
    """Persistence boundary for processing jobs and their video ownership."""

    def __init__(self, db: Session, workspace_asset_client=None):
        self.db = db
        self.workspace_asset_client = workspace_asset_client or WorkspaceAssetClient()

    def create_job(
        self,
        video_id: str,
        user_id: str,
        custom_instruction: Optional[str] = None,
    ) -> ProcessingJob:
        if not self.get_video_for_user(video_id, user_id):
            raise ValueError("Video not found")

        job = ProcessingJob(
            video_id=video_id,
            custom_instruction=custom_instruction,
            status="uploaded",
        )
        try:
            self.db.add(job)
            self.db.commit()
            self.db.refresh(job)
            return job
        except Exception:
            self.db.rollback()
            raise

    def get_job_for_user(
        self, job_id: str, user_id: str
    ) -> Optional[ProcessingJob]:
        job = self.db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
        if not job:
            return None
        try:
            self.workspace_asset_client.get_video_processing_context(
                job.video_id, user_id
            )
        except WorkspaceAssetError as error:
            if error.status_code == 404:
                return None
            raise
        return job

    def get_job_for_worker(self, job_id: str) -> Optional[ProcessingJob]:
        return self.db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()

    def update_job_status_for_worker(
        self, job_id: str, status: str, error: Optional[str] = None
    ) -> Optional[ProcessingJob]:
        job = self.get_job_for_worker(job_id)
        if not job:
            return None

        job.status = status
        if error:
            job.error_message = error
        try:
            self.db.commit()
            self.db.refresh(job)
            return job
        except Exception:
            self.db.rollback()
            raise

    def get_jobs_for_video_for_user(
        self, video_id: str, user_id: str
    ) -> Optional[list[ProcessingJob]]:
        if not self.get_video_for_user(video_id, user_id):
            return None

        return self.db.query(ProcessingJob).filter(ProcessingJob.video_id == video_id).all()

    def get_video_for_user(self, video_id: str, user_id: str) -> Optional[dict]:
        try:
            return self.workspace_asset_client.get_video_processing_context(
                video_id, user_id
            )
        except WorkspaceAssetError as error:
            if error.status_code == 404:
                return None
            raise

    def mark_dispatch_failed(self, job: ProcessingJob, error: Exception) -> None:
        job.status = "failed"
        job.error_message = f"Failed to dispatch processing job: {error}"
        try:
            self.db.commit()
            self.db.refresh(job)
        except Exception:
            self.db.rollback()
            raise
