import io
import json
import unittest
from unittest.mock import patch

from app.services.workspace_asset_client import WorkspaceAssetClient, WorkspaceAssetError


class FakeResponse:
    def __init__(self, body):
        self.body = body

    def read(self):
        return json.dumps(self.body).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False


class WorkspaceAssetClientTests(unittest.TestCase):
    def test_create_project_forwards_identity_and_payload(self):
        client = WorkspaceAssetClient("http://workspace-asset:8002")

        with patch(
            "app.services.workspace_asset_client.urlopen",
            return_value=FakeResponse({"id": "project-1"}),
        ) as urlopen:
            result = client.create_project("Project", "user-1")

        request = urlopen.call_args.args[0]
        self.assertEqual(result, {"id": "project-1"})
        self.assertEqual(request.full_url, "http://workspace-asset:8002/internal/projects")
        self.assertEqual(request.get_header("X-internal-user-id"), "user-1")
        self.assertEqual(json.loads(request.data.decode("utf-8")), {"name": "Project"})

    def test_upload_forwards_identity_and_multipart_data(self):
        client = WorkspaceAssetClient("http://workspace-asset:8002")

        with patch(
            "app.services.workspace_asset_client.urlopen",
            return_value=FakeResponse({"id": "video-1"}),
        ) as urlopen:
            result = client.upload_video(
                "project-1", "source.mp4", io.BytesIO(b"video data"), "user-1"
            )

        request = urlopen.call_args.args[0]
        body = request.data.decode("utf-8")
        self.assertEqual(result, {"id": "video-1"})
        self.assertEqual(request.full_url, "http://workspace-asset:8002/internal/videos/upload")
        self.assertEqual(request.get_header("X-internal-user-id"), "user-1")
        self.assertIn('name="project_id"', body)
        self.assertIn("project-1", body)
        self.assertIn('filename="source.mp4"', body)
        self.assertIn("video data", body)

    def test_http_errors_preserve_status_and_detail(self):
        from urllib.error import HTTPError

        client = WorkspaceAssetClient("http://workspace-asset:8002")
        error = HTTPError(
            "http://workspace-asset:8002/internal/projects",
            404,
            "not found",
            {},
            io.BytesIO(b'{"detail":"Project not found"}'),
        )

        with patch("app.services.workspace_asset_client.urlopen", side_effect=error):
            with self.assertRaises(WorkspaceAssetError) as context:
                client.get_project("project-1", "user-1")

        self.assertEqual(context.exception.status_code, 404)
        self.assertEqual(context.exception.detail, "Project not found")

    def test_processing_context_forwards_user_identity(self):
        client = WorkspaceAssetClient("http://workspace-asset:8002")

        with patch(
            "app.services.workspace_asset_client.urlopen",
            return_value=FakeResponse({"video_id": "video-1", "file_path": "source.mp4"}),
        ) as urlopen:
            result = client.get_video_processing_context("video-1", "user-1")

        request = urlopen.call_args.args[0]
        self.assertEqual(result["video_id"], "video-1")
        self.assertEqual(
            request.full_url,
            "http://workspace-asset:8002/internal/videos/video-1/processing-context",
        )
        self.assertEqual(request.get_header("X-internal-user-id"), "user-1")

    def test_processing_context_uses_worker_identity_without_user_id(self):
        client = WorkspaceAssetClient("http://workspace-asset:8002")

        with patch(
            "app.services.workspace_asset_client.urlopen",
            return_value=FakeResponse({"video_id": "video-1", "file_path": "source.mp4"}),
        ) as urlopen:
            client.get_video_processing_context("video-1")

        request = urlopen.call_args.args[0]
        self.assertEqual(request.get_header("X-internal-caller"), "processing-worker")


if __name__ == "__main__":
    unittest.main()
