import json
import unittest
from unittest.mock import patch

from app.services.rendering_delivery_client import RenderingDeliveryClient


class RenderingDeliveryClientTests(unittest.TestCase):
    @patch("app.services.rendering_delivery_client.urlopen")
    def test_sends_render_request_with_internal_identity(self, urlopen):
        response = urlopen.return_value.__enter__.return_value
        response.read.return_value = json.dumps({"id": "clip-1"}).encode()
        candidate = {"start_time": 1.0, "end_time": 3.0}

        result = RenderingDeliveryClient("http://rendering:8004").render_selected_clip(
            "job-1", "video-1", "/app/storage_data/source.mp4", candidate, 0
        )

        self.assertEqual(result, {"id": "clip-1"})
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "http://rendering:8004/internal/rendering/clips")
        self.assertEqual(request.get_header("X-internal-caller"), "processing-worker")
        self.assertEqual(
            json.loads(request.data),
            {
                "job_id": "job-1",
                "video_id": "video-1",
                "video_path": "/app/storage_data/source.mp4",
                "candidate": candidate,
                "clip_index": 0,
            },
        )

    @patch("app.services.rendering_delivery_client.urlopen")
    def test_reads_clip_metadata_with_internal_caller(self, urlopen):
        response = urlopen.return_value.__enter__.return_value
        response.read.return_value = json.dumps([{"id": "clip-1"}]).encode()

        result = RenderingDeliveryClient("http://rendering:8004").get_clips_for_job("job-1")

        self.assertEqual(result, [{"id": "clip-1"}])
        request = urlopen.call_args.args[0]
        self.assertEqual(
            request.full_url,
            "http://rendering:8004/internal/rendering/jobs/job-1/clips",
        )
        self.assertEqual(
            request.get_header("X-internal-caller"), "processing-orchestrator"
        )


if __name__ == "__main__":
    unittest.main()
