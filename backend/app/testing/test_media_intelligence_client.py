import io
import json
import unittest
from unittest.mock import patch

from app.services.media_intelligence_client import MediaIntelligenceClient, MediaIntelligenceError


class FakeResponse:
    def __init__(self, body):
        self.body = body

    def read(self):
        return json.dumps(self.body).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False


class Segment:
    start = 1.0
    end = 4.0
    text = "Hello"
    avg_logprob = -0.1
    words = []


class Info:
    language = "en"
    duration = 4.0


class MediaIntelligenceClientTests(unittest.TestCase):
    def test_transcript_words_forwards_clip_range(self):
        client = MediaIntelligenceClient("http://media-intelligence:8003")
        with patch(
            "app.services.media_intelligence_client.urlopen",
            return_value=FakeResponse([{"word": "hello"}]),
        ) as urlopen:
            result = client.get_transcript_words("video-1", 1.5, 8.0)

        request = urlopen.call_args.args[0]
        self.assertEqual(result, [{"word": "hello"}])
        self.assertEqual(request.full_url, "http://media-intelligence:8003/internal/transcripts/words")
        self.assertEqual(
            json.loads(request.data.decode("utf-8")),
            {"video_id": "video-1", "clip_start": 1.5, "clip_end": 8.0},
        )
    def test_store_transcript_forwards_internal_caller_and_payload(self):
        client = MediaIntelligenceClient("http://media-intelligence:8003")

        with patch(
            "app.services.media_intelligence_client.urlopen",
            return_value=FakeResponse({"id": "transcript-1"}),
        ) as urlopen:
            result = client.store_transcript("video-1", [Segment()], Info())

        request = urlopen.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))
        self.assertEqual(result, {"id": "transcript-1"})
        self.assertEqual(request.full_url, "http://media-intelligence:8003/internal/transcripts")
        self.assertEqual(request.get_header("X-internal-caller"), "processing-worker")
        self.assertEqual(payload["video_id"], "video-1")
        self.assertEqual(payload["segments"][0]["text"], "Hello")
        self.assertEqual(payload["info"], {"language": "en", "duration": 4.0})

    def test_candidate_and_analysis_requests_use_internal_endpoints(self):
        client = MediaIntelligenceClient("http://media-intelligence:8003")

        with patch(
            "app.services.media_intelligence_client.urlopen",
            return_value=FakeResponse([]),
        ) as urlopen:
            client.create_semantic_segments([])
            client.generate_candidate_segments([], [])
            client.optimize_hooks("video-1", [])
            client.rank_candidates([], [], 10)
            client.analyze_with_llm("text")

        paths = [call.args[0].full_url for call in urlopen.call_args_list]
        self.assertEqual(
            paths,
            [
                "http://media-intelligence:8003/internal/intelligence/semantic-segments",
                "http://media-intelligence:8003/internal/intelligence/candidates",
                "http://media-intelligence:8003/internal/intelligence/hooks",
                "http://media-intelligence:8003/internal/intelligence/rank",
                "http://media-intelligence:8003/internal/intelligence/analyze",
            ],
        )

    def test_http_errors_preserve_status_and_detail(self):
        from urllib.error import HTTPError

        client = MediaIntelligenceClient("http://media-intelligence:8003")
        error = HTTPError(
            "http://media-intelligence:8003/internal/transcripts",
            500,
            "failure",
            {},
            io.BytesIO(b'{"detail":"transcript failed"}'),
        )

        with patch("app.services.media_intelligence_client.urlopen", side_effect=error):
            with self.assertRaises(MediaIntelligenceError) as context:
                client.get_transcript("video-1")

        self.assertEqual(context.exception.status_code, 500)
        self.assertEqual(context.exception.detail, "transcript failed")


if __name__ == "__main__":
    unittest.main()
