from typing import Optional

from sqlalchemy.orm import Session

from .repository import ProcessingJobRepository


class VideoNotFoundError(Exception):
    pass


class ProcessingOrchestrator:
    """Owns processing-job lifecycle orchestration for this service."""

    def __init__(
        self, db: Session, task=None, repository=None, workspace_asset_client=None
    ):
        self.repository = repository or ProcessingJobRepository(
            db, workspace_asset_client=workspace_asset_client
        )
        self.task = task

    def create_and_dispatch(
        self,
        video_id: str,
        user_id: str,
        custom_instruction: Optional[str] = None,
    ):
        job = self.create_job(video_id, user_id, custom_instruction)
        self.dispatch(job)
        return job

    def create_job(
        self,
        video_id: str,
        user_id: str,
        custom_instruction: Optional[str] = None,
    ):
        try:
            return self.repository.create_job(video_id, user_id, custom_instruction)
        except ValueError as error:
            raise VideoNotFoundError("Video not found") from error

    def dispatch(self, job) -> None:
        try:
            self._get_task().delay(job.id)
        except Exception as error:
            self._mark_dispatch_failed(job, error)
            raise

    def get_job_for_user(self, job_id: str, user_id: str):
        return self.repository.get_job_for_user(job_id, user_id)

    def get_job_for_worker(self, job_id: str):
        return self.repository.get_job_for_worker(job_id)

    def update_job_status_for_worker(
        self, job_id: str, status: str, error: Optional[str] = None
    ):
        return self.repository.update_job_status_for_worker(job_id, status, error)

    def get_jobs_for_video_for_user(
        self, video_id: str, user_id: str
    ):
        return self.repository.get_jobs_for_video_for_user(video_id, user_id)

    def _get_task(self):
        if self.task is not None:
            return self.task

        # The processing pipeline remains in the existing Celery worker for now.
        from app.workers.tasks import process_video_task

        return process_video_task

    def _mark_dispatch_failed(self, job, error: Exception) -> None:
        self.repository.mark_dispatch_failed(job, error)
