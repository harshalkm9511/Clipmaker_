import json
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi import HTTPException


SERVICE_ROOT = Path(__file__).resolve().parents[2] / "services" / "processing-orchestrator"
sys.path.insert(0, str(SERVICE_ROOT))

from processing_orchestrator import main as orchestrator_main
from processing_orchestrator.orchestration import ProcessingOrchestrator, VideoNotFoundError
from app.services.processing_orchestrator_client import ProcessingOrchestratorClient


class FakeResponse:
    def __init__(self, body):
        self.body = body

    def read(self):
        return json.dumps(self.body).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False


class ProcessingOrchestratorTests(unittest.TestCase):
    def test_service_imports_and_exposes_health_route(self):
        routes = {route.path for route in orchestrator_main.app.routes}

        self.assertEqual(orchestrator_main.app.title, "Processing Orchestrator API")
        self.assertIn("/health", routes)
        self.assertIn("/internal/jobs", routes)
        self.assertIn("/internal/worker/jobs/{job_id}", routes)
        self.assertIn("/internal/worker/jobs/{job_id}/status", routes)

    def test_worker_identity_requires_processing_worker_caller(self):
        with self.assertRaises(HTTPException) as context:
            orchestrator_main.get_processing_worker_identity("not-worker")

        self.assertEqual(context.exception.status_code, 401)

        self.assertEqual(
            orchestrator_main.get_processing_worker_identity("processing-worker"),
            "processing-worker",
        )

    def test_worker_lookup_endpoint_delegates_without_user_scope(self):
        job = object()
        service = MagicMock()
        service.get_job_for_worker.return_value = job

        with patch.object(orchestrator_main, "ProcessingOrchestrator", return_value=service):
            result = orchestrator_main.get_worker_processing_job(
                "job-1", _worker="processing-worker", db=MagicMock()
            )

        self.assertIs(result, job)
        service.get_job_for_worker.assert_called_once_with("job-1")

    def test_worker_status_endpoint_delegates_status_and_error(self):
        job = object()
        service = MagicMock()
        service.update_job_status_for_worker.return_value = job

        with patch.object(orchestrator_main, "ProcessingOrchestrator", return_value=service):
            result = orchestrator_main.update_worker_processing_job_status(
                "job-1",
                orchestrator_main.ProcessingWorkerStatusUpdate(
                    status="failed", error="pipeline failed"
                ),
                _worker="processing-worker",
                db=MagicMock(),
            )

        self.assertIs(result, job)
        service.update_job_status_for_worker.assert_called_once_with(
            "job-1", "failed", "pipeline failed"
        )

    def test_user_job_endpoint_composes_clip_data_from_rendering_service(self):
        job = MagicMock(
            id="job-1",
            video_id="video-1",
            custom_instruction=None,
            status="completed",
            error_message=None,
            created_at="created",
            updated_at="updated",
        )
        service = MagicMock()
        service.get_job_for_user.return_value = job

        with patch.object(
            orchestrator_main, "ProcessingOrchestrator", return_value=service
        ), patch(
            "processing_orchestrator.main.RenderingDeliveryClient",
            return_value=MagicMock(
                get_clips_for_job=MagicMock(return_value=[{"id": "clip-1"}])
            ),
        ):
            result = orchestrator_main.get_processing_job(
                "job-1", user_id="user-1", db=MagicMock()
            )

        self.assertEqual(result["clips"], [{"id": "clip-1"}])

    def test_job_creation_endpoint_delegates_to_local_orchestrator(self):
        created_job = MagicMock(
            id="job-1",
            video_id="video-1",
            custom_instruction="Find hooks",
            status="uploaded",
            error_message=None,
            created_at="created",
            updated_at="updated",
        )
        service = unittest.mock.MagicMock()
        service.create_and_dispatch.return_value = created_job

        with patch.object(orchestrator_main, "ProcessingOrchestrator", return_value=service):
            result = orchestrator_main.create_processing_job(
                orchestrator_main.ProcessingJobCreate(
                    video_id="video-1", custom_instruction="Find hooks"
                ),
                user_id="user-1",
                db=unittest.mock.MagicMock(),
            )

        self.assertEqual(result["id"], "job-1")
        self.assertEqual(result["clips"], [])
        service.create_and_dispatch.assert_called_once_with(
            video_id="video-1", user_id="user-1", custom_instruction="Find hooks"
        )

    def test_job_creation_endpoint_returns_not_found_for_unowned_video(self):
        service = unittest.mock.MagicMock()
        service.create_and_dispatch.side_effect = VideoNotFoundError("Video not found")

        with patch.object(orchestrator_main, "ProcessingOrchestrator", return_value=service):
            with self.assertRaises(HTTPException) as context:
                orchestrator_main.create_processing_job(
                    orchestrator_main.ProcessingJobCreate(video_id="video-1"),
                    user_id="user-1",
                    db=unittest.mock.MagicMock(),
                )

        self.assertEqual(context.exception.status_code, 404)
        self.assertEqual(context.exception.detail, "Video not found")

    def test_dispatch_failure_marks_job_failed(self):
        class FailingTask:
            def delay(self, _job_id):
                raise RuntimeError("broker unavailable")

        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        from app.models import Base, ProcessingJob, Project, User, Video

        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(engine)
        db = sessionmaker(bind=engine)()
        try:
            user = User(email="dispatch@example.com", hashed_password="test")
            db.add(user)
            db.commit()
            project = Project(name="Dispatch test", user_id=user.id)
            db.add(project)
            db.commit()
            video = Video(project_id=project.id, filename="source.mp4", file_path="source.mp4")
            db.add(video)
            db.commit()

            workspace_client = MagicMock()
            workspace_client.get_video_processing_context.return_value = {
                "video_id": video.id,
                "file_path": video.file_path,
            }
            with self.assertRaisesRegex(RuntimeError, "broker unavailable"):
                ProcessingOrchestrator(
                    db,
                    task=FailingTask(),
                    workspace_asset_client=workspace_client,
                ).create_and_dispatch(
                    video.id, user.id
                )

            job = db.query(ProcessingJob).one()
            self.assertEqual(job.status, "failed")
            self.assertIn("broker unavailable", job.error_message)
        finally:
            db.close()
            engine.dispose()

    def test_gateway_client_forwards_identity_over_http(self):
        client = ProcessingOrchestratorClient("http://processing-orchestrator:8001")

        with patch(
            "app.services.processing_orchestrator_client.urlopen",
            return_value=FakeResponse({"id": "job-1"}),
        ) as urlopen:
            result = client.create_and_dispatch("video-1", "Find hooks", "user-1")

        request = urlopen.call_args.args[0]
        self.assertEqual(result, {"id": "job-1"})
        self.assertEqual(request.full_url, "http://processing-orchestrator:8001/internal/jobs")
        self.assertEqual(request.get_header("X-internal-user-id"), "user-1")
        self.assertEqual(
            json.loads(request.data.decode("utf-8")),
            {"video_id": "video-1", "custom_instruction": "Find hooks"},
        )

    def test_worker_client_forwards_internal_caller_for_lookup_and_status(self):
        client = ProcessingOrchestratorClient("http://processing-orchestrator:8001")

        with patch(
            "app.services.processing_orchestrator_client.urlopen",
            side_effect=[
                FakeResponse({"id": "job-1", "video_id": "video-1"}),
                FakeResponse({"id": "job-1", "status": "completed"}),
            ],
        ) as urlopen:
            self.assertEqual(
                client.get_job_for_worker("job-1"),
                {"id": "job-1", "video_id": "video-1"},
            )
            self.assertEqual(
                client.update_job_status_for_worker("job-1", "completed"),
                {"id": "job-1", "status": "completed"},
            )

        lookup_request, status_request = [call.args[0] for call in urlopen.call_args_list]
        self.assertEqual(
            lookup_request.full_url,
            "http://processing-orchestrator:8001/internal/worker/jobs/job-1",
        )
        self.assertEqual(
            status_request.full_url,
            "http://processing-orchestrator:8001/internal/worker/jobs/job-1/status",
        )
        self.assertEqual(
            lookup_request.get_header("X-internal-caller"), "processing-worker"
        )
        self.assertEqual(
            status_request.get_header("X-internal-caller"), "processing-worker"
        )
        self.assertEqual(
            json.loads(status_request.data.decode("utf-8")),
            {"status": "completed", "error": None},
        )


if __name__ == "__main__":
    unittest.main()
