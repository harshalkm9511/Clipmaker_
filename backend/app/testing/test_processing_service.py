import io
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, mock_open, patch

from fastapi import UploadFile
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.api import videos
from app.models import Base, ProcessingJob, Project, User, Video


SERVICE_ROOT = Path(__file__).resolve().parents[2] / "services" / "processing-orchestrator"
sys.path.insert(0, str(SERVICE_ROOT))

from processing_orchestrator.orchestration import ProcessingOrchestrator, VideoNotFoundError


class RecordingTask:
    def __init__(self):
        self.job_ids = []

    def delay(self, job_id):
        self.job_ids.append(job_id)


class FailingTask:
    def delay(self, _job_id):
        raise RuntimeError("broker unavailable")


class FakeWorkspaceAssetClient:
    def __init__(self, db):
        self.db = db
        self.calls = []

    def get_video_processing_context(self, video_id, user_id=None):
        self.calls.append((video_id, user_id))
        video = (
            self.db.query(Video)
            .join(Project)
            .filter(Video.id == video_id, Project.user_id == user_id)
            .first()
        )
        if not video:
            from app.services.workspace_asset_client import WorkspaceAssetError

            raise WorkspaceAssetError(404, "Video not found")
        return {"video_id": video.id, "file_path": video.file_path}


class ProcessingOrchestratorTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
        self.db = self.Session()
        self.user = User(email="processing@example.com", hashed_password="test")
        self.db.add(self.user)
        self.db.commit()
        self.project = Project(name="Processing test", user_id=self.user.id)
        self.db.add(self.project)
        self.db.commit()
        self.video = Video(
            project_id=self.project.id,
            filename="source.mp4",
            file_path="/tmp/source.mp4",
        )
        self.db.add(self.video)
        self.db.commit()
        self.workspace_asset_client = FakeWorkspaceAssetClient(self.db)

    def orchestrator(self, task=None):
        return ProcessingOrchestrator(
            self.db,
            task=task,
            workspace_asset_client=self.workspace_asset_client,
        )

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def test_creates_processing_job_with_existing_initial_state(self):
        job = self.orchestrator().create_job(
            self.video.id, self.user.id, "Find the strongest moments"
        )

        stored_job = self.db.query(ProcessingJob).filter_by(id=job.id).one()
        self.assertEqual(stored_job.video_id, self.video.id)
        self.assertEqual(stored_job.custom_instruction, "Find the strongest moments")
        self.assertEqual(stored_job.status, "uploaded")

    def test_dispatches_existing_celery_task(self):
        task = RecordingTask()
        service = self.orchestrator(task=task)
        job = service.create_and_dispatch(self.video.id, self.user.id)

        self.assertEqual(task.job_ids, [job.id])

    def test_dispatch_failure_marks_existing_job_failed_and_reraises(self):
        service = self.orchestrator(task=FailingTask())

        with self.assertRaisesRegex(RuntimeError, "broker unavailable"):
            service.create_and_dispatch(self.video.id, self.user.id)

        job = self.db.query(ProcessingJob).one()
        self.assertEqual(job.status, "failed")
        self.assertIn("broker unavailable", job.error_message)

    def test_job_retrieval_preserves_existing_ownership_rules(self):
        job = self.orchestrator().create_job(self.video.id, self.user.id)
        service = self.orchestrator()

        self.assertEqual(service.get_job_for_user(job.id, self.user.id).id, job.id)
        self.assertEqual(
            [item.id for item in service.get_jobs_for_video_for_user(self.video.id, self.user.id)],
            [job.id],
        )
        self.assertIsNone(service.get_job_for_user(job.id, "other-user"))
        self.assertIsNone(service.get_jobs_for_video_for_user(self.video.id, "other-user"))

    def test_worker_job_contract_reads_and_updates_processing_job(self):
        service = self.orchestrator()
        job = service.create_job(self.video.id, self.user.id, "Find hooks")

        worker_job = service.get_job_for_worker(job.id)
        self.assertEqual(worker_job.id, job.id)
        self.assertEqual(worker_job.video_id, self.video.id)
        self.assertEqual(worker_job.custom_instruction, "Find hooks")

        updated_job = service.update_job_status_for_worker(
            job.id, "pass_1_candidates"
        )
        self.assertEqual(updated_job.status, "pass_1_candidates")
        self.assertEqual(self.db.query(ProcessingJob).one().status, "pass_1_candidates")

    def test_cannot_create_job_for_another_users_video(self):
        other_user = User(email="other@example.com", hashed_password="test")
        self.db.add(other_user)
        self.db.commit()
        other_project = Project(name="Other project", user_id=other_user.id)
        self.db.add(other_project)
        self.db.commit()
        other_video = Video(
            project_id=other_project.id,
            filename="other.mp4",
            file_path="/tmp/other.mp4",
        )
        self.db.add(other_video)
        self.db.commit()

        with self.assertRaisesRegex(VideoNotFoundError, "Video not found"):
            self.orchestrator().create_job(other_video.id, self.user.id)

        self.assertEqual(self.db.query(ProcessingJob).count(), 0)

    def test_ownership_validation_uses_workspace_asset_context(self):
        self.orchestrator().create_job(self.video.id, self.user.id)

        self.assertEqual(
            self.workspace_asset_client.calls,
            [(self.video.id, self.user.id)],
        )

    def test_upload_route_uses_processing_orchestrator_client(self):
        dispatched_job = {"id": "dispatched-job"}

        class FakeWorkspaceAssetClient:
            instances = []

            def __init__(self):
                self.calls = []
                self.__class__.instances.append(self)

            def upload_video(self, project_id, filename, file_object, user_id):
                self.calls.append((project_id, filename, file_object, user_id))
                return {"id": "video-1"}

        class FakeProcessingOrchestratorClient:
            instances = []

            def __init__(self):
                self.calls = []
                self.__class__.instances.append(self)

            def create_and_dispatch(self, video_id, custom_instruction, user_id):
                self.calls.append((video_id, custom_instruction, user_id))
                return dispatched_job

        upload = UploadFile(filename="upload.mp4", file=io.BytesIO(b"video"))
        with patch.object(videos, "STORAGE_PATH", "test-storage"), patch.object(
            videos, "ProcessingOrchestratorClient", FakeProcessingOrchestratorClient
        ), patch.object(videos, "WorkspaceAssetClient", FakeWorkspaceAssetClient):
            response = videos.upload_video(
                project_id=self.project.id,
                custom_instruction="Prioritize hooks",
                file=upload,
                db=self.db,
                current_user=self.user,
            )

        self.assertEqual(response["job_id"], "dispatched-job")
        self.assertEqual(
            FakeWorkspaceAssetClient.instances[0].calls[0][0], self.project.id
        )
        self.assertEqual(
            FakeWorkspaceAssetClient.instances[0].calls[0][1], "upload.mp4"
        )
        self.assertEqual(
            FakeWorkspaceAssetClient.instances[0].calls[0][3], self.user.id
        )
        self.assertEqual(
            response["video_id"], FakeProcessingOrchestratorClient.instances[0].calls[0][0]
        )
        self.assertEqual(
            FakeProcessingOrchestratorClient.instances[0].calls[0][1], "Prioritize hooks"
        )
        self.assertEqual(FakeProcessingOrchestratorClient.instances[0].calls[0][2], self.user.id)

    def test_job_status_routes_return_the_same_jobs(self):
        job = self.orchestrator().create_job(self.video.id, self.user.id)

        client = MagicMock()
        client.get_job_for_user.return_value = job
        client.get_jobs_for_video_for_user.return_value = [job]

        with patch.object(videos, "ProcessingOrchestratorClient", return_value=client):
            status_job = videos.get_job_status(
                job.id, db=self.db, current_user=self.user
            )
            video_jobs = videos.get_video_jobs(
                self.video.id, db=self.db, current_user=self.user
            )

        self.assertEqual(status_job.id, job.id)
        self.assertEqual([item.id for item in video_jobs], [job.id])


if __name__ == "__main__":
    unittest.main()
