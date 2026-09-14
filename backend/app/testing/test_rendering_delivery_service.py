import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


SERVICE_ROOT = Path(__file__).resolve().parents[2] / "services" / "rendering-delivery"
sys.path.insert(0, str(SERVICE_ROOT))

from rendering_delivery.main import app, require_internal_caller
from rendering_delivery.service import RenderingDeliveryApplication


class FakeMediaIntelligenceClient:
    def get_transcript_words(self, video_id, clip_start, clip_end):
        return []


class RenderingDeliveryServiceTests(unittest.TestCase):
    def test_internal_endpoint_and_identity(self):
        self.assertIn("/internal/rendering/clips", {route.path for route in app.routes})
        self.assertIn("/internal/rendering/jobs/{job_id}/clips", {route.path for route in app.routes})
        self.assertIn("/internal/rendering/clips/{clip_id}", {route.path for route in app.routes})
        with self.assertRaisesRegex(Exception, "Missing internal caller identity"):
            require_internal_caller(None)
        self.assertEqual(require_internal_caller("processing-worker"), "processing-worker")

        from rendering_delivery.main import require_rendering_reader

        with self.assertRaisesRegex(Exception, "Missing internal caller identity"):
            require_rendering_reader("unknown")
        self.assertEqual(require_rendering_reader("gateway"), "gateway")
        self.assertEqual(require_rendering_reader("processing-orchestrator"), "processing-orchestrator")

    @patch("rendering_delivery.service.RenderingDeliveryService")
    def test_application_commits_existing_boundary_result(self, boundary):
        db = MagicMock()
        boundary.return_value.render_selected_clip.return_value = MagicMock(
            id="clip-1", job_id="job-1", file_path="storage/job-1_clip_0.mp4"
        )

        result = RenderingDeliveryApplication(
            db, "storage", FakeMediaIntelligenceClient()
        ).render_selected_clip(
            "job-1", "video-1", "source.mp4", {"start_time": 0}, 0
        )

        self.assertEqual(
            result,
            {"id": "clip-1", "job_id": "job-1", "file_path": "storage/job-1_clip_0.mp4"},
        )
        db.commit.assert_called_once_with()
        db.rollback.assert_not_called()
        boundary.return_value.render_selected_clip.assert_called_once_with(
            job_id="job-1",
            video_id="video-1",
            video_path="source.mp4",
            candidate={"start_time": 0},
            clip_index=0,
        )


if __name__ == "__main__":
    unittest.main()
