import math


MAX_INTERPOLATION_GAP = 2.0


def _safe_float(value, default=0.0):
    try:
        result = float(value)
        if math.isfinite(result):
            return result
    except (TypeError, ValueError):
        pass

    return default


def _clamp(value):
    return max(0.0, min(1.0, _safe_float(value, 0.5)))


def _build_times(start_time, end_time, sample_interval):
    start = _safe_float(start_time, 0.0)
    end = _safe_float(end_time, start)
    step = max(0.1, min(_safe_float(sample_interval, 0.5), 5.0))

    if end <= start:
        return []

    times = [start]

    current = start + step

    while current < end:
        times.append(current)
        current += step

    if not math.isclose(times[-1], end, abs_tol=1e-6):
        times.append(end)

    return times


def _sanitize_detections(detections, start_time, end_time):
    result = []

    for detection in detections or []:
        if not isinstance(detection, dict):
            continue

        time = _safe_float(detection.get("time"), -1.0)
        x = _safe_float(detection.get("x"), 0.5)
        y = _safe_float(detection.get("y"), 0.5)

        if not math.isfinite(time):
            continue

        if time < start_time or time > end_time:
            continue

        result.append(
            {
                "time": time,
                "x": _clamp(x),
                "y": _clamp(y),
            }
        )

    result.sort(key=lambda point: point["time"])

    # Remove duplicate timestamps while keeping the latest detection.
    deduplicated = []

    for point in result:
        if deduplicated and math.isclose(
            deduplicated[-1]["time"],
            point["time"],
            abs_tol=1e-6,
        ):
            deduplicated[-1] = point
        else:
            deduplicated.append(point)

    return deduplicated


def _interpolate(left, right, time):
    left_time = left["time"]
    right_time = right["time"]

    if right_time <= left_time:
        return {
            "time": time,
            "x": left["x"],
            "y": left["y"],
        }

    ratio = (time - left_time) / (right_time - left_time)

    ratio = max(0.0, min(1.0, ratio))

    return {
        "time": time,
        "x": _clamp(
            left["x"] + (right["x"] - left["x"]) * ratio
        ),
        "y": _clamp(
            left["y"] + (right["y"] - left["y"]) * ratio
        ),
    }


def interpolate_missing_detections(
    detections: list,
    start_time: float,
    end_time: float,
    sample_interval: float = 0.5,
):
    """
    Build a continuous face-position track.

    Behavior:
    - No detections -> centered track.
    - Before first detection -> hold first known position.
    - Between detections -> interpolate when the gap is reasonable.
    - Large gaps -> hold the previous position until the next detection.
    - After last detection -> hold last known position.
    - Always includes exact clip start and end.
    """
    start = _safe_float(start_time, 0.0)
    end = _safe_float(end_time, start)

    if end <= start:
        return []

    times = _build_times(
        start,
        end,
        sample_interval,
    )

    if not times:
        return []

    clean_detections = _sanitize_detections(
        detections,
        start,
        end,
    )

    if not clean_detections:
        return [
            {
                "time": time,
                "x": 0.5,
                "y": 0.5,
            }
            for time in times
        ]

    track = []

    detection_index = 0

    for time in times:
        while (
            detection_index + 1 < len(clean_detections)
            and clean_detections[detection_index + 1]["time"] <= time
        ):
            detection_index += 1

        current = clean_detections[detection_index]

        # Before the first detection.
        if time < clean_detections[0]["time"]:
            track.append(
                {
                    "time": time,
                    "x": current["x"],
                    "y": current["y"],
                }
            )
            continue

        # After the last detection.
        if detection_index >= len(clean_detections) - 1:
            track.append(
                {
                    "time": time,
                    "x": current["x"],
                    "y": current["y"],
                }
            )
            continue

        next_detection = clean_detections[detection_index + 1]

        gap = next_detection["time"] - current["time"]

        if gap <= MAX_INTERPOLATION_GAP:
            point = _interpolate(
                current,
                next_detection,
                time,
            )
        else:
            # Large missing-detection interval.
            point = {
                "time": time,
                "x": current["x"],
                "y": current["y"],
            }

        track.append(point)

    return track