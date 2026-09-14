import unittest
from pathlib import Path


class WorkerWorkspaceContextTests(unittest.TestCase):
    def test_worker_uses_workspace_context_instead_of_video_relationship(self):
        source = (
            Path(__file__).resolve().parents[1] / "workers" / "tasks.py"
        ).read_text(encoding="utf-8")

        self.assertIn("WorkspaceAssetClient", source)
        self.assertIn("get_video_processing_context", source)
        self.assertIn("ProcessingOrchestratorClient", source)
        self.assertIn("get_job_for_worker", source)
        self.assertIn("update_job_status_for_worker", source)
        self.assertNotIn("from app.models import ProcessingJob", source)
        self.assertNotIn("SessionLocal", source)
        self.assertNotIn("db.query", source)
        self.assertNotIn("job.video\n", source)


if __name__ == "__main__":
    unittest.main()
