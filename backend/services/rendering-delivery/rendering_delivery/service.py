import os

from app.services.rendering_delivery import RenderingDeliveryService
from app.services.media_intelligence_client import MediaIntelligenceClient
from app.models import Clip


class RenderingDeliveryApplication:
    """HTTP application adapter for the existing rendering boundary."""

    def __init__(self, db, storage_path: str | None = None, media_intelligence_client=None):
        self.db = db
        self.storage_path = storage_path or os.environ.get("STORAGE_PATH", "./storage_data")
        self.media_intelligence_client = media_intelligence_client or MediaIntelligenceClient()

    def render_selected_clip(
        self,
        job_id: str,
        video_id: str,
        video_path: str,
        candidate: dict,
        clip_index: int,
    ) -> dict:
        try:
            clip = RenderingDeliveryService(
                self.db, self.storage_path, self.media_intelligence_client
            ).render_selected_clip(
                job_id=job_id,
                video_id=video_id,
                video_path=video_path,
                candidate=candidate,
                clip_index=clip_index,
            )
            self.db.commit()
            return {"id": clip.id, "job_id": clip.job_id, "file_path": clip.file_path}
        except Exception:
            self.db.rollback()
            raise

    def get_clip(self, clip_id: str):
        clip = self.db.query(Clip).filter_by(id=clip_id).first()
        if not clip:
            return None
        return {"id": clip.id, "job_id": clip.job_id, "file_path": clip.file_path}

    def delete_clip(self, clip_id: str) -> bool:
        clip = self.db.query(Clip).filter_by(id=clip_id).first()
        if not clip:
            return False

        try:
            if clip.file_path and os.path.exists(clip.file_path):
                os.remove(clip.file_path)
            self.db.delete(clip)
            self.db.commit()
            return True
        except Exception:
            self.db.rollback()
            raise

    def get_clips_for_job(self, job_id: str):
        return [
            {
                "id": clip.id,
                "job_id": clip.job_id,
                "category": clip.category,
                "score": clip.score,
                "start_time": clip.start_time,
                "end_time": clip.end_time,
                "reason": clip.reason,
                "file_path": clip.file_path,
                "created_at": clip.created_at,
            }
            for clip in self.db.query(Clip).filter(Clip.job_id == job_id).all()
        ]
