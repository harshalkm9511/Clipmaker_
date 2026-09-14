import io
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import mock_open, patch

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Base, Project, User, Video
SERVICE_ROOT = Path(__file__).resolve().parents[2] / "services" / "workspace-asset"
sys.path.insert(0, str(SERVICE_ROOT))

from workspace_asset.service import (
    ProjectNotFoundError,
    VideoNotFoundError,
    WorkspaceAssetService,
)
from workspace_asset import main as workspace_main


class WorkspaceAssetServiceTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.db = sessionmaker(bind=self.engine)()
        self.user = User(email="workspace@example.com", hashed_password="test")
        self.db.add(self.user)
        self.db.commit()
        self.project = WorkspaceAssetService(self.db).create_project(
            "Workspace test", self.user.id
        )

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def test_project_operations_are_scoped_to_owner(self):
        service = WorkspaceAssetService(self.db)

        self.assertEqual(service.get_project(self.project.id, self.user.id).id, self.project.id)
        self.assertEqual([item.id for item in service.list_projects(self.user.id)], [self.project.id])
        self.assertIsNone(service.get_project(self.project.id, "other-user"))
        self.assertEqual(service.list_projects("other-user"), [])

    def test_upload_creates_video_and_stores_file(self):
        with patch("workspace_asset.service.os.makedirs"), patch(
            "workspace_asset.service.open", mock_open()
        ) as open_file, patch("workspace_asset.service.shutil.copyfileobj") as copy_file:
            video = WorkspaceAssetService(self.db, "storage").create_video_upload(
                self.project.id,
                self.user.id,
                "source.mp4",
                io.BytesIO(b"video data"),
            )

        self.assertEqual(video.project_id, self.project.id)
        self.assertEqual(video.filename, "source.mp4")
        self.assertEqual(video.file_path, os.path.join("storage", f"{video.id}.mp4"))
        open_file.assert_called_once_with(video.file_path, "wb")
        copy_file.assert_called_once()

    def test_upload_uses_uuid_storage_name_for_long_filename(self):
        filename = f"{'长文件名' * 100}.mp4"
        with patch("workspace_asset.service.os.makedirs"), patch(
            "workspace_asset.service.open", mock_open()
        ) as open_file, patch("workspace_asset.service.shutil.copyfileobj"):
            video = WorkspaceAssetService(self.db, "storage").create_video_upload(
                self.project.id,
                self.user.id,
                filename,
                io.BytesIO(b"video data"),
            )

        self.assertEqual(video.filename, filename)
        self.assertEqual(video.file_path, os.path.join("storage", f"{video.id}.mp4"))
        open_file.assert_called_once_with(video.file_path, "wb")

    def test_upload_rejects_unowned_project(self):
        with self.assertRaisesRegex(ProjectNotFoundError, "Project not found"):
            WorkspaceAssetService(self.db, "storage").create_video_upload(
                self.project.id,
                "other-user",
                "source.mp4",
                io.BytesIO(b"video data"),
            )

        self.assertEqual(self.db.query(Video).count(), 0)

    def test_processing_context_returns_only_required_video_data(self):
        video = Video(
            project_id=self.project.id,
            filename="source.mp4",
            file_path="storage/video.mp4",
        )
        self.db.add(video)
        self.db.commit()

        context = WorkspaceAssetService(self.db).get_video_processing_context(
            video.id, self.user.id
        )

        self.assertEqual(
            context, {"video_id": video.id, "file_path": "storage/video.mp4"}
        )

    def test_processing_context_rejects_missing_or_unowned_video(self):
        with self.assertRaisesRegex(VideoNotFoundError, "Video not found"):
            WorkspaceAssetService(self.db).get_video_processing_context(
                "missing", self.user.id
            )

        video = Video(
            project_id=self.project.id,
            filename="source.mp4",
            file_path="storage/video.mp4",
        )
        self.db.add(video)
        self.db.commit()
        with self.assertRaisesRegex(VideoNotFoundError, "Video not found"):
            WorkspaceAssetService(self.db).get_video_processing_context(
                video.id, "other-user"
            )

    def test_processing_context_endpoint_is_private_and_owner_scoped(self):
        paths = {route.path for route in workspace_main.app.routes}
        self.assertIn("/internal/videos/{video_id}/processing-context", paths)
        with self.assertRaisesRegex(Exception, "Missing internal caller identity"):
            workspace_main.get_processing_context_identity(None, None)

    def test_delete_video_requires_owner_and_removes_file(self):
        video = Video(
            project_id=self.project.id,
            filename="source.mp4",
            file_path="storage/video.mp4",
        )
        self.db.add(video)
        self.db.commit()

        with patch("workspace_asset.service.MediaIntelligenceClient.delete_transcript_for_video"), patch("workspace_asset.service.os.path.exists", return_value=True), patch(
            "workspace_asset.service.os.remove"
        ) as remove_file:
            WorkspaceAssetService(self.db).delete_video(video.id, self.user.id)

        remove_file.assert_called_once_with("storage/video.mp4")
        self.assertIsNone(self.db.query(Video).filter_by(id=video.id).first())

    def test_delete_video_rejects_unowned_video(self):
        video = Video(
            project_id=self.project.id,
            filename="source.mp4",
            file_path="source.mp4",
        )
        self.db.add(video)
        self.db.commit()

        with self.assertRaisesRegex(VideoNotFoundError, "Video not found"):
            WorkspaceAssetService(self.db).delete_video(video.id, "other-user")


if __name__ == "__main__":
    unittest.main()
