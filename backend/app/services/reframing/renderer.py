import logging
import math
import os
from typing import Optional

from app.media.metadata import get_video_metadata

from .crop_path import generate_crop_expression
from .detection import detect_faces_in_video
from .smoothing import smooth_track
from .tracking import interpolate_missing_detections

logger = logging.getLogger(__name__)

DEFAULT_WIDTH = 1920
DEFAULT_HEIGHT = 1080

DEFAULT_SAMPLE_INTERVAL = 0.5
DEFAULT_TRACK_INTERVAL = 0.5
DEFAULT_SMOOTHING_WINDOW = 5

MIN_SAMPLE_INTERVAL = 0.1
MAX_SAMPLE_INTERVAL = 5.0

FALLBACK_CROP = "crop=ih*9/16:ih:(iw-ih*9/16)/2:0"


def _safe_float(value: float, name: str) -> float:
    """Convert a value to a finite float."""
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a valid number") from exc

    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")

    return result


def _get_video_dimensions(video_path: str) -> tuple[int, int]:
    """
    Read video dimensions safely.

    Falls back to 1920x1080 if metadata is unavailable or malformed.
    """
    try:
        if not video_path or not os.path.isfile(video_path):
            raise FileNotFoundError(
                f"Video file not found: {video_path}"
            )

        meta = get_video_metadata(video_path)

        if not isinstance(meta, dict):
            raise ValueError("Invalid metadata response")

        streams = meta.get("streams", [])

        if not isinstance(streams, list):
            raise ValueError("Invalid stream metadata")

        video_stream = next(
            (
                stream
                for stream in streams
                if isinstance(stream, dict)
                and stream.get("codec_type") == "video"
            ),
            None,
        )

        if not video_stream:
            raise ValueError("No video stream found")

        width = int(video_stream.get("width", DEFAULT_WIDTH))
        height = int(video_stream.get("height", DEFAULT_HEIGHT))

        if width <= 0 or height <= 0:
            raise ValueError(
                f"Invalid video dimensions: {width}x{height}"
            )

        return width, height

    except Exception as exc:
        logger.warning(
            "Reframing: Failed to read video dimensions (%s). "
            "Using fallback dimensions %sx%s.",
            exc,
            DEFAULT_WIDTH,
            DEFAULT_HEIGHT,
        )

        return DEFAULT_WIDTH, DEFAULT_HEIGHT


def _validate_crop_expression(expression: Optional[str]) -> Optional[str]:
    """
    Perform lightweight validation of the generated FFmpeg filter.

    This intentionally does not attempt to fully parse FFmpeg syntax.
    crop_path.py remains responsible for generating the expression.
    """
    if expression is None:
        return None

    if not isinstance(expression, str):
        raise ValueError("Generated crop expression must be a string")

    expression = expression.strip()

    if not expression:
        return None

    if "\n" in expression or "\r" in expression:
        raise ValueError("Crop expression contains invalid newline characters")

    if not expression.startswith("crop="):
        raise ValueError(
            f"Generated expression does not start with crop=: {expression[:100]}"
        )

    # Basic parenthesis validation.
    depth = 0

    for char in expression:
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1

            if depth < 0:
                raise ValueError(
                    "Generated crop expression has unbalanced parentheses"
                )

    if depth != 0:
        raise ValueError(
            "Generated crop expression has unbalanced parentheses"
        )

    return expression


def _fallback_crop(reason: str) -> str:
    """Return a safe center crop and log why it was required."""
    logger.warning(
        "Reframing: Using center-crop fallback. Reason: %s",
        reason,
    )

    return FALLBACK_CROP


def generate_vertical_crop_filter(
    video_path: str,
    start_time: float,
    end_time: float,
) -> Optional[str]:
    """
    Generate an FFmpeg crop filter for smooth 9:16 vertical reframing.

    Pipeline:

        metadata
          ↓
        face detection
          ↓
        interpolation
          ↓
        smoothing
          ↓
        crop expression

    If any reframing stage fails, a safe center crop is returned.
    """

    try:
        # ---------------------------------------------------------
        # 1. Validate time range
        # ---------------------------------------------------------

        start = _safe_float(start_time, "start_time")
        end = _safe_float(end_time, "end_time")

        if start < 0:
            raise ValueError("start_time cannot be negative")

        if end <= start:
            raise ValueError(
                f"Invalid clip range: start={start}, end={end}"
            )

        duration = end - start

        logger.info(
            "Reframing: Processing %.2fs clip from %.2fs to %.2fs",
            duration,
            start,
            end,
        )

        # ---------------------------------------------------------
        # 2. Validate source
        # ---------------------------------------------------------

        if not video_path:
            raise ValueError("video_path is required")

        if not os.path.isfile(video_path):
            raise FileNotFoundError(
                f"Video file not found: {video_path}"
            )

        # ---------------------------------------------------------
        # 3. Get video dimensions
        # ---------------------------------------------------------

        width, height = _get_video_dimensions(video_path)

        logger.info(
            "Reframing: Source dimensions %sx%s",
            width,
            height,
        )

        # ---------------------------------------------------------
        # 4. Already vertical / square
        # ---------------------------------------------------------

        target_width = height * 9 / 16

        if width <= target_width:
            logger.info(
                "Reframing: Source is already vertical/square. "
                "No crop required."
            )

            return None

        # ---------------------------------------------------------
        # 5. Detect faces
        # ---------------------------------------------------------

        logger.info(
            "Reframing: Detecting faces from %.2fs to %.2fs "
            "(sample_interval=%.2fs)",
            start,
            end,
            DEFAULT_SAMPLE_INTERVAL,
        )

        detections = detect_faces_in_video(
            video_path,
            start,
            end,
            sample_interval=DEFAULT_SAMPLE_INTERVAL,
        )

        if detections is None:
            return _fallback_crop(
                "face detector returned None"
            )

        logger.info(
            "Reframing: Face detector returned %d detections",
            len(detections),
        )

        if not detections:
            return _fallback_crop(
                "no faces detected"
            )

        # ---------------------------------------------------------
        # 6. Interpolate missing detections
        # ---------------------------------------------------------

        logger.info(
            "Reframing: Interpolating missing detections "
            "(sample_interval=%.2fs)",
            DEFAULT_TRACK_INTERVAL,
        )

        track = interpolate_missing_detections(
            detections,
            start,
            end,
            sample_interval=DEFAULT_TRACK_INTERVAL,
        )

        if track is None:
            return _fallback_crop(
                "tracking returned None"
            )

        logger.info(
            "Reframing: Interpolated track contains %d points",
            len(track),
        )

        if not track:
            return _fallback_crop(
                "tracking produced an empty track"
            )

        # ---------------------------------------------------------
        # 7. Smooth camera movement
        # ---------------------------------------------------------

        logger.info(
            "Reframing: Smoothing track with window=%d",
            DEFAULT_SMOOTHING_WINDOW,
        )

        smoothed_track = smooth_track(
            track,
            window_size=DEFAULT_SMOOTHING_WINDOW,
        )

        if smoothed_track is None:
            return _fallback_crop(
                "smoothing returned None"
            )

        if not smoothed_track:
            return _fallback_crop(
                "smoothing produced an empty track"
            )

        logger.info(
            "Reframing: Smoothed track contains %d points",
            len(smoothed_track),
        )

        # ---------------------------------------------------------
        # 8. Generate FFmpeg crop expression
        # ---------------------------------------------------------

        filter_expr = generate_crop_expression(
            smoothed_track,
            width,
            height,
        )

        # ---------------------------------------------------------
        # 9. Validate generated expression
        # ---------------------------------------------------------

        filter_expr = _validate_crop_expression(filter_expr)

        if not filter_expr:
            return _fallback_crop(
                "crop expression generation returned empty result"
            )

        logger.info(
            "Reframing: Crop expression generated successfully "
            "(length=%d characters)",
            len(filter_expr),
        )

        return filter_expr

    except FileNotFoundError as exc:
        logger.error(
            "Reframing: Source video unavailable: %s",
            exc,
        )

        return _fallback_crop(
            "source video unavailable"
        )

    except ValueError as exc:
        logger.warning(
            "Reframing: Validation failed: %s",
            exc,
        )

        return _fallback_crop(
            f"validation failure: {exc}"
        )

    except Exception as exc:
        logger.exception(
            "Reframing: Unexpected failure while generating "
            "vertical crop filter: %s",
            exc,
        )

        return _fallback_crop(
            f"unexpected error: {exc}"
        )