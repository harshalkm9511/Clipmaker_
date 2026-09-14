"""
Robust FFmpeg crop-path generation.

The crop follows the detected subject horizontally while maintaining
a 9:16 aspect ratio and full video height.

Design goals:
- Avoid deeply nested FFmpeg if() expressions.
- Handle bad/missing tracking data safely.
- Handle duplicate/out-of-order timestamps.
- Do not apply a second smoothing pass.
- Limit expression complexity.
- Preserve first and last tracking points.
- Clamp crop coordinates to valid video bounds.
- Avoid overlapping segment conditions.
- Always provide a valid center-crop fallback.
"""

from __future__ import annotations

import math
from typing import Any


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

MAX_KEYFRAMES = 24

MIN_TIME_DELTA = 0.01

MIN_MOVEMENT_PIXELS = 1.0

# IMPORTANT:
# Smoothing is already performed by renderer.py.
# Keep this disabled here to avoid double smoothing.
SMOOTHING_WINDOW = 1

DECIMAL_PLACES = 3

MAX_EXPRESSION_LENGTH = 10000


# ---------------------------------------------------------------------------
# Formatting / validation helpers
# ---------------------------------------------------------------------------

def _format_number(value: float) -> str:
    """Format a finite number compactly for FFmpeg."""
    value = float(value)

    if not math.isfinite(value):
        value = 0.0

    formatted = (
        f"{value:.{DECIMAL_PLACES}f}"
        .rstrip("0")
        .rstrip(".")
    )

    if formatted in ("", "-0"):
        return "0"

    return formatted


def _has_balanced_parentheses(expression: str) -> bool:
    """Return True if parentheses are balanced."""
    depth = 0

    for char in expression:
        if char == "(":
            depth += 1

        elif char == ")":
            depth -= 1

            if depth < 0:
                return False

    return depth == 0


def _safe_float(
    value: Any,
    default: float = 0.0,
) -> float:
    """Safely convert a value to a finite float."""
    try:
        result = float(value)

        if not math.isfinite(result):
            return default

        return result

    except (TypeError, ValueError):
        return default


def _safe_center_crop(
    target_w: int,
    target_h: int,
) -> str:
    """Return a safe center-crop expression."""
    return (
        f"crop={target_w}:"
        f"{target_h}:"
        f"(in_w-out_w)/2:0"
    )


# ---------------------------------------------------------------------------
# Crop dimensions
# ---------------------------------------------------------------------------

def _calculate_target_size(
    video_width: int,
    video_height: int,
) -> tuple[int, int]:
    """
    Calculate a 9:16 crop.

    Height remains the full source height.
    Width becomes height * 9 / 16.
    """

    video_width = max(
        1,
        int(video_width),
    )

    video_height = max(
        1,
        int(video_height),
    )

    target_h = video_height

    target_w = int(
        round(
            video_height * 9.0 / 16.0
        )
    )

    target_w = max(
        1,
        min(
            target_w,
            video_width,
        ),
    )

    return target_w, target_h


# ---------------------------------------------------------------------------
# Tracking cleanup
# ---------------------------------------------------------------------------

def _sanitize_tracking_points(
    track: list,
    video_width: int,
    video_height: int,
    target_w: int,
) -> list[tuple[float, float]]:
    """
    Convert raw tracking data into safe:

        (relative_time, crop_x)

    points.

    Expected input:

        {
            "time": seconds,
            "x": normalized center-x
        }
    """

    if not isinstance(
        track,
        (list, tuple),
    ):
        return []

    if not track:
        return []

    max_x = max(
        0.0,
        float(
            video_width - target_w
        ),
    )

    cleaned: list[
        tuple[float, float]
    ] = []

    for point in track:

        if not isinstance(
            point,
            dict,
        ):
            continue

        if (
            "time" not in point
            or "x" not in point
        ):
            continue

        timestamp = _safe_float(
            point.get("time"),
            math.nan,
        )

        normalized_x = _safe_float(
            point.get("x"),
            math.nan,
        )

        if not math.isfinite(timestamp):
            continue

        if not math.isfinite(
            normalized_x
        ):
            continue

        normalized_x = max(
            0.0,
            min(
                1.0,
                normalized_x,
            ),
        )

        center_x = (
            normalized_x
            * float(video_width)
        )

        crop_x = (
            center_x
            - target_w / 2.0
        )

        crop_x = max(
            0.0,
            min(
                max_x,
                crop_x,
            ),
        )

        cleaned.append(
            (
                timestamp,
                crop_x,
            )
        )

    if not cleaned:
        return []

    # Sort chronologically.
    cleaned.sort(
        key=lambda item: item[0]
    )

    # Make timestamps relative to the first tracking point.
    first_timestamp = cleaned[0][0]

    normalized: list[
        tuple[float, float]
    ] = []

    for timestamp, crop_x in cleaned:

        relative_time = (
            timestamp
            - first_timestamp
        )

        if relative_time < 0:
            continue

        normalized.append(
            (
                relative_time,
                crop_x,
            )
        )

    return normalized


def _deduplicate_points(
    points: list[
        tuple[float, float]
    ],
) -> list[
    tuple[float, float]
]:
    """
    Remove timestamps that are too close together.

    When timestamps collide, retain the latest crop position.
    """

    if not points:
        return []

    result = [points[0]]

    for timestamp, crop_x in points[1:]:

        previous_time, _ = result[-1]

        if (
            timestamp
            - previous_time
        ) < MIN_TIME_DELTA:

            result[-1] = (
                timestamp,
                crop_x,
            )

        else:
            result.append(
                (
                    timestamp,
                    crop_x,
                )
            )

    return result


def _remove_redundant_movements(
    points: list[
        tuple[float, float]
    ],
) -> list[
    tuple[float, float]
]:
    """
    Remove tracking points that produce insignificant movement.

    First and last points are always preserved.
    """

    if len(points) <= 2:
        return points

    result = [points[0]]

    for index in range(
        1,
        len(points) - 1,
    ):

        previous_x = result[-1][1]

        current_x = points[index][1]

        next_x = points[index + 1][1]

        movement_from_previous = abs(
            current_x
            - previous_x
        )

        movement_to_next = abs(
            next_x
            - current_x
        )

        if (
            movement_from_previous
            < MIN_MOVEMENT_PIXELS
            and movement_to_next
            < MIN_MOVEMENT_PIXELS
        ):
            continue

        result.append(
            points[index]
        )

    result.append(
        points[-1]
    )

    return result


# ---------------------------------------------------------------------------
# Smoothing
# ---------------------------------------------------------------------------

def _smooth_positions(
    points: list[
        tuple[float, float]
    ],
) -> list[
    tuple[float, float]
]:
    """
    Smoothing is intentionally disabled here.

    renderer.py already performs the main tracking smoothing.
    Keeping this function as a no-op prevents double smoothing.
    """

    if (
        not points
        or SMOOTHING_WINDOW <= 1
    ):
        return points

    radius = (
        SMOOTHING_WINDOW // 2
    )

    result: list[
        tuple[float, float]
    ] = []

    for index, (
        timestamp,
        _,
    ) in enumerate(points):

        start = max(
            0,
            index - radius,
        )

        end = min(
            len(points),
            index + radius + 1,
        )

        values = [
            points[i][1]
            for i in range(
                start,
                end,
            )
        ]

        average_x = (
            sum(values)
            / len(values)
        )

        result.append(
            (
                timestamp,
                average_x,
            )
        )

    if result:
        result[0] = points[0]
        result[-1] = points[-1]

    return result


# ---------------------------------------------------------------------------
# Keyframe reduction
# ---------------------------------------------------------------------------

def _downsample_keyframes(
    points: list[
        tuple[float, float]
    ],
    max_keyframes: int,
) -> list[
    tuple[float, float]
]:
    """
    Evenly reduce tracking points while preserving endpoints.
    """

    if len(points) <= max_keyframes:
        return points

    if max_keyframes <= 2:
        return [
            points[0],
            points[-1],
        ]

    last_index = (
        len(points) - 1
    )

    result: list[
        tuple[float, float]
    ] = []

    for index in range(
        max_keyframes
    ):

        source_index = round(
            index
            * last_index
            / (max_keyframes - 1)
        )

        result.append(
            points[source_index]
        )

    return result


# ---------------------------------------------------------------------------
# FFmpeg expression generation
# ---------------------------------------------------------------------------

def _build_piecewise_expression(
    points: list[
        tuple[float, float]
    ],
) -> str:
    """
    Build a shallow FFmpeg piecewise expression.

    Every segment uses:

        start <= t < end

    so neighboring segments never overlap.
    """

    if not points:
        return "0"

    if len(points) == 1:
        return _format_number(
            points[0][1]
        )

    terms: list[str] = []

    for index in range(
        len(points) - 1
    ):

        t1, x1 = points[index]

        t2, x2 = points[index + 1]

        dt = t2 - t1

        if dt < MIN_TIME_DELTA:
            continue

        slope = (
            x2 - x1
        ) / dt

        t1_text = _format_number(t1)

        t2_text = _format_number(t2)

        x1_text = _format_number(x1)

        slope_text = _format_number(
            slope
        )

        interpolated = (
            f"({x1_text}+"
            f"(t-{t1_text})*"
            f"{slope_text})"
        )

        condition = (
            f"gte(t,{t1_text})*"
            f"lt(t,{t2_text})"
        )

        term = (
            f"if("
            f"{condition},"
            f"{interpolated},"
            f"0)"
        )

        terms.append(term)

    if not terms:
        return _format_number(
            points[-1][1]
        )

    first_time = _format_number(
        points[0][0]
    )

    first_x = _format_number(
        points[0][1]
    )

    last_time = _format_number(
        points[-1][0]
    )

    last_x = _format_number(
        points[-1][1]
    )

    segment_expression = "+".join(
        terms
    )

    expression = (
        f"if("
        f"lt(t,{first_time}),"
        f"{first_x},"
        f"if("
        f"gte(t,{last_time}),"
        f"{last_x},"
        f"{segment_expression}"
        f")"
        f")"
    )

    return expression


# ---------------------------------------------------------------------------
# Expression validation
# ---------------------------------------------------------------------------

def _validate_crop_expression(
    expression: str,
    target_w: int,
    target_h: int,
) -> bool:
    """Validate the generated FFmpeg crop expression."""

    if not expression:
        return False

    if not isinstance(
        expression,
        str,
    ):
        return False

    if len(expression) > MAX_EXPRESSION_LENGTH:
        return False

    if not expression.startswith(
        "crop="
    ):
        return False

    if not _has_balanced_parentheses(
        expression
    ):
        return False

    if target_w <= 0:
        return False

    if target_h <= 0:
        return False

    if "\n" in expression:
        return False

    if "\r" in expression:
        return False

    return True


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_crop_expression(
    track: list,
    video_width: int,
    video_height: int,
) -> str:
    """
    Generate a robust dynamic FFmpeg crop expression.

    The crop:

    - maintains 9:16 aspect ratio
    - uses the full source height
    - follows the detected subject horizontally
    - avoids double smoothing
    - clamps crop coordinates
    - limits keyframe count
    - avoids overlapping time intervals
    - avoids deeply nested FFmpeg expressions
    - falls back safely when tracking is unusable
    """

    # ------------------------------------------------------------------
    # 1. Validate dimensions
    # ------------------------------------------------------------------

    try:
        video_width = int(
            video_width
        )

        video_height = int(
            video_height
        )

    except (
        TypeError,
        ValueError,
    ):
        return _safe_center_crop(
            1,
            1,
        )

    if (
        video_width <= 0
        or video_height <= 0
    ):
        return _safe_center_crop(
            1,
            1,
        )

    # ------------------------------------------------------------------
    # 2. Calculate target crop dimensions
    # ------------------------------------------------------------------

    target_w, target_h = (
        _calculate_target_size(
            video_width,
            video_height,
        )
    )

    # ------------------------------------------------------------------
    # 3. Already vertical / narrow enough
    # ------------------------------------------------------------------

    if video_width <= target_w:
        return (
            f"crop="
            f"{video_width}:"
            f"{video_height}:"
            f"0:0"
        )

    # ------------------------------------------------------------------
    # 4. No tracking -> center crop
    # ------------------------------------------------------------------

    if not track:
        return _safe_center_crop(
            target_w,
            target_h,
        )

    # ------------------------------------------------------------------
    # 5. Sanitize tracking data
    # ------------------------------------------------------------------

    points = _sanitize_tracking_points(
        track=track,
        video_width=video_width,
        video_height=video_height,
        target_w=target_w,
    )

    if not points:
        return _safe_center_crop(
            target_w,
            target_h,
        )

    # ------------------------------------------------------------------
    # 6. Deduplicate timestamps
    # ------------------------------------------------------------------

    points = _deduplicate_points(
        points
    )

    if not points:
        return _safe_center_crop(
            target_w,
            target_h,
        )

    # ------------------------------------------------------------------
    # 7. Remove insignificant movement
    # ------------------------------------------------------------------

    points = _remove_redundant_movements(
        points
    )

    if not points:
        return _safe_center_crop(
            target_w,
            target_h,
        )

    # ------------------------------------------------------------------
    # 8. Smoothing
    # ------------------------------------------------------------------

    points = _smooth_positions(
        points
    )

    if not points:
        return _safe_center_crop(
            target_w,
            target_h,
        )

    # ------------------------------------------------------------------
    # 9. Limit expression complexity
    # ------------------------------------------------------------------

    points = _downsample_keyframes(
        points,
        MAX_KEYFRAMES,
    )

    if not points:
        return _safe_center_crop(
            target_w,
            target_h,
        )

    # ------------------------------------------------------------------
    # 10. Clamp again after processing
    # ------------------------------------------------------------------

    max_x = max(
        0.0,
        float(
            video_width
            - target_w
        ),
    )

    safe_points: list[
        tuple[float, float]
    ] = []

    for timestamp, crop_x in points:

        timestamp = max(
            0.0,
            _safe_float(
                timestamp,
                0.0,
            ),
        )

        crop_x = max(
            0.0,
            min(
                max_x,
                _safe_float(
                    crop_x,
                    0.0,
                ),
            ),
        )

        safe_points.append(
            (
                timestamp,
                crop_x,
            )
        )

    points = safe_points

    # ------------------------------------------------------------------
    # 11. Remove duplicate timestamps
    # ------------------------------------------------------------------

    points = _deduplicate_points(
        points
    )

    if not points:
        return _safe_center_crop(
            target_w,
            target_h,
        )

    # ------------------------------------------------------------------
    # 12. Single tracking point -> static crop
    # ------------------------------------------------------------------

    if len(points) == 1:

        x_value = int(
            round(
                points[0][1]
            )
        )

        x_value = max(
            0,
            min(
                int(max_x),
                x_value,
            ),
        )

        return (
            f"crop="
            f"{target_w}:"
            f"{target_h}:"
            f"{x_value}:0"
        )

    # ------------------------------------------------------------------
    # 13. Build dynamic X expression
    # ------------------------------------------------------------------

    x_expression = (
        _build_piecewise_expression(
            points
        )
    )

    crop_expression = (
        f"crop="
        f"{target_w}:"
        f"{target_h}:"
        f"'{x_expression}':0"
    )

    # ------------------------------------------------------------------
    # 14. Final validation
    # ------------------------------------------------------------------

    if not _validate_crop_expression(
        crop_expression,
        target_w,
        target_h,
    ):
        return _safe_center_crop(
            target_w,
            target_h,
        )

    return crop_expression