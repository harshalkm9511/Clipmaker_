import unittest
import os
from unittest.mock import MagicMock, patch

from app.models import Clip
from app.services.rendering_delivery import RenderingDeliveryService


class FakeSession:
    def __init__(self):
        self.added = []

    def add(self, value):
        self.added.append(value)


class RenderingDeliveryServiceTests(unittest.TestCase):
    def test_renders_selected_clip_and_stages_clip_record(self):
        db = FakeSession()
        candidate = {
            "start_time": 1.5,
            "end_time": 8.0,
            "category": "funny",
            "score": 9,
            "reason": "strong hook",
            "evaluation": {
                "clip_length_score": 1.0,
                "hook_quality_score": 2.0,
                "dialogue_strength_score": 3.0,
                "emotional_intensity_score": 4.0,
                "redundancy_score": 5.0,
                "overall_quality_score": 6.0,
                "selection_reason": "selected",
                "failure_reason": None,
            },
        }

        with patch(
            "app.services.rendering_delivery.generate_subtitles_from_words",
            return_value=True,
        ) as subtitles, patch(
            "app.services.rendering_delivery.generate_vertical_crop_filter",
            return_value="crop=vertical",
        ) as crop, patch(
            "app.services.rendering_delivery.render_clip",
        ) as render, patch(
            "app.services.rendering_delivery.os.path.exists",
            return_value=False,
        ):
            clip = RenderingDeliveryService(
                db, "storage", MagicMock(get_transcript_words=MagicMock(return_value=[]))
            ).render_selected_clip(
                job_id="job-1",
                video_id="video-1",
                video_path="source.mp4",
                candidate=candidate,
                clip_index=2,
            )

        subtitles.assert_called_once()
        crop.assert_called_once_with(
            video_path="source.mp4", start_time=1.5, end_time=8.0
        )
        render.assert_called_once_with(
            input_video="source.mp4",
            output_video=os.path.join("storage", "job-1_clip_2.mp4"),
            start_time=1.5,
            end_time=8.0,
            fast_seek=True,
            subtitle_path=os.path.join("storage", "job-1_clip_2.ass"),
            vertical_crop_filter="crop=vertical",
        )
        self.assertIsInstance(clip, Clip)
        self.assertEqual(db.added, [clip])
        self.assertEqual(clip.job_id, "job-1")
        self.assertEqual(
            clip.file_path, os.path.join("storage", "job-1_clip_2.mp4")
        )
        self.assertEqual(clip.overall_quality_score, 6.0)

    def test_false_subtitle_result_keeps_subtitle_out_of_render(self):
        db = FakeSession()
        candidate = {
            "start_time": 0.0,
            "end_time": 2.0,
            "category": "general",
            "score": 1,
            "reason": "reason",
            "evaluation": {
                "clip_length_score": 0.0,
                "hook_quality_score": 0.0,
                "dialogue_strength_score": 0.0,
                "emotional_intensity_score": 0.0,
                "redundancy_score": 0.0,
                "overall_quality_score": 0.0,
                "selection_reason": "selected",
                "failure_reason": None,
            },
        }

        with patch(
            "app.services.rendering_delivery.generate_subtitles_from_words",
            return_value=False,
        ), patch(
            "app.services.rendering_delivery.generate_vertical_crop_filter",
            return_value=None,
        ), patch("app.services.rendering_delivery.render_clip") as render:
            RenderingDeliveryService(
                db, "storage", MagicMock(get_transcript_words=MagicMock(return_value=[]))
            ).render_selected_clip(
                "job-1", "video-1", "source.mp4", candidate, 0
            )

        self.assertIsNone(render.call_args.kwargs["subtitle_path"])


if __name__ == "__main__":
    unittest.main()
