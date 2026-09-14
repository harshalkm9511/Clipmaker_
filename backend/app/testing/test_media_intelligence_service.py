import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


SERVICE_ROOT = Path(__file__).resolve().parents[2] / "services" / "media-intelligence"
sys.path.insert(0, str(SERVICE_ROOT))

from media_intelligence.main import app, require_internal_caller
from media_intelligence.service import MediaIntelligenceApplication


class MediaIntelligenceServiceTests(unittest.TestCase):
    def test_internal_routes_cover_current_worker_operations(self):
        paths = {route.path for route in app.routes}

        self.assertIn("/health", paths)
        self.assertIn("/internal/transcripts", paths)
        self.assertIn("/internal/transcripts/segments", paths)
        self.assertIn("/internal/transcripts/words", paths)
        self.assertIn("/internal/videos/{video_id}/transcript", paths)
        self.assertIn("/internal/intelligence/semantic-segments", paths)
        self.assertIn("/internal/intelligence/candidates", paths)
        self.assertIn("/internal/intelligence/hooks", paths)
        self.assertIn("/internal/intelligence/rank", paths)
        self.assertIn("/internal/intelligence/analyze", paths)

    def test_application_adapts_transcript_payload_to_existing_boundary(self):
        transcript = MagicMock(id="transcript-1", video_id="video-1")
        with patch(
            "media_intelligence.service.store_transcript",
            return_value=transcript,
        ) as store:
            service = MediaIntelligenceApplication(MagicMock())
            result = service.store_transcript(
                "video-1",
                [
                    {
                        "start": 0.0,
                        "end": 2.0,
                        "text": "Hello",
                        "words": [],
                    }
                ],
                {"language": "en", "duration": 2.0},
            )

        self.assertEqual(result, {"id": "transcript-1", "video_id": "video-1"})
        args = store.call_args.args
        self.assertEqual(args[0], service.db)
        self.assertEqual(args[1], "video-1")
        self.assertEqual(args[2][0].text, "Hello")
        self.assertEqual(args[3].language, "en")

    def test_internal_service_requires_processing_worker_identity(self):
        with self.assertRaisesRegex(Exception, "Missing internal caller identity"):
            require_internal_caller(None)

        self.assertEqual(require_internal_caller("processing-worker"), "processing-worker")

        from media_intelligence.main import require_workspace_asset_caller

        with self.assertRaisesRegex(Exception, "Missing workspace service identity"):
            require_workspace_asset_caller("processing-worker")
        self.assertEqual(require_workspace_asset_caller("workspace-asset"), "workspace-asset")


if __name__ == "__main__":
    unittest.main()
