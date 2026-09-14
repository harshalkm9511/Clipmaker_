import math


MIN_WINDOW_SIZE = 1
MAX_WINDOW_SIZE = 15


def _safe_float(value, default):
    try:
        result = float(value)

        if math.isfinite(result):
            return result

    except (TypeError, ValueError):
        pass

    return default


def _clamp(value):
    return max(
        0.0,
        min(
            1.0,
            _safe_float(value, 0.5),
        ),
    )


def smooth_track(track: list, window_size: int = 5):
    """
    Smooth the tracked face position using a centered triangular
    weighted moving average.

    A triangular window gives the center samples more influence than
    distant samples, reducing jitter while preserving subject movement.

    This function intentionally performs the main smoothing operation.
    crop_path.py should not apply another smoothing pass.
    """
    if not track:
        return []

    if not isinstance(track, list):
        return track

    try:
        window_size = int(window_size)
    except (TypeError, ValueError):
        window_size = 5

    window_size = max(
        MIN_WINDOW_SIZE,
        min(window_size, MAX_WINDOW_SIZE),
    )

    # Even windows create an asymmetric center.
    # Convert to the nearest odd window.
    if window_size % 2 == 0:
        window_size -= 1

    if window_size <= 1 or len(track) <= 2:
        return [
            {
                "time": point.get("time", 0.0),
                "x": _clamp(point.get("x", 0.5)),
                "y": _clamp(point.get("y", 0.5)),
            }
            for point in track
            if isinstance(point, dict)
        ]

    radius = window_size // 2

    smoothed = []

    for index, point in enumerate(track):
        if not isinstance(point, dict):
            continue

        start = max(0, index - radius)
        end = min(len(track), index + radius + 1)

        weighted_x = 0.0
        weighted_y = 0.0
        weight_total = 0.0

        for neighbor_index in range(start, end):
            neighbor = track[neighbor_index]

            if not isinstance(neighbor, dict):
                continue

            distance = abs(neighbor_index - index)

            # Triangular weights:
            # center = highest weight
            # farther samples = progressively lower weight
            weight = radius + 1 - distance

            x = _safe_float(
                neighbor.get("x"),
                0.5,
            )

            y = _safe_float(
                neighbor.get("y"),
                0.5,
            )

            weighted_x += x * weight
            weighted_y += y * weight
            weight_total += weight

        if weight_total <= 0:
            x = _clamp(point.get("x", 0.5))
            y = _clamp(point.get("y", 0.5))
        else:
            x = _clamp(weighted_x / weight_total)
            y = _clamp(weighted_y / weight_total)

        smoothed.append(
            {
                "time": _safe_float(
                    point.get("time"),
                    0.0,
                ),
                "x": x,
                "y": y,
            }
        )

    return smoothed