import logging
import os
from types import SimpleNamespace

from sqlalchemy.orm import Session

from app.media import render_clip
from app.models import Clip
from app.services.reframing import generate_vertical_crop_filter
from app.services.media_intelligence_client import MediaIntelligenceClient
from app.services.subtitles.generator import generate_subtitles_from_words


logger = logging.getLogger(__name__)


class RenderingDeliveryService:
    """Application boundary for rendering a selected clip and staging its record."""

    def __init__(self, db: Session, storage_path: str, media_intelligence_client=None):
        self.db = db
        self.storage_path = storage_path
        self.media_intelligence_client = media_intelligence_client or MediaIntelligenceClient()

    def render_selected_clip(
        self,
        job_id: str,
        video_id: str,
        video_path: str,
        candidate: dict,
        clip_index: int,
    ) -> Clip:
        clip_filename = f"{job_id}_clip_{clip_index}.mp4"
        clip_path = os.path.join(self.storage_path, clip_filename)

        ass_filename = f"{job_id}_clip_{clip_index}.ass"
        ass_path = os.path.join(self.storage_path, ass_filename)

        words = self.media_intelligence_client.get_transcript_words(
            video_id, candidate["start_time"], candidate["end_time"]
        )
        subtitle_words = [SimpleNamespace(**word) for word in words]
        has_subs = generate_subtitles_from_words(
            subtitle_words, candidate["start_time"], ass_path, "shorts"
        )

        crop_filter = generate_vertical_crop_filter(
            video_path=video_path,
            start_time=candidate["start_time"],
            end_time=candidate["end_time"],
        )

        render_clip(
            input_video=video_path,
            output_video=clip_path,
            start_time=candidate["start_time"],
            end_time=candidate["end_time"],
            fast_seek=True,
            subtitle_path=ass_path if has_subs else None,
            vertical_crop_filter=crop_filter,
        )

        if has_subs and os.path.exists(ass_path):
            try:
                os.remove(ass_path)
            except Exception as error:
                logger.warning(
                    "Could not remove temporary ASS file %s: %s", ass_path, error
                )

        evaluation = candidate["evaluation"]
        clip = Clip(
            job_id=job_id,
            category=candidate["category"],
            score=candidate["score"],
            start_time=candidate["start_time"],
            end_time=candidate["end_time"],
            reason=candidate["reason"],
            file_path=clip_path,
            clip_length_score=evaluation["clip_length_score"],
            hook_quality_score=evaluation["hook_quality_score"],
            dialogue_strength_score=evaluation["dialogue_strength_score"],
            emotional_intensity_score=evaluation["emotional_intensity_score"],
            redundancy_score=evaluation["redundancy_score"],
            overall_quality_score=evaluation["overall_quality_score"],
            selection_reason=evaluation["selection_reason"],
            failure_reason=evaluation["failure_reason"],
        )
        self.db.add(clip)
        return clip
