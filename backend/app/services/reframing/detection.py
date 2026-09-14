import logging
import math
import os
from typing import Any

import cv2
import mediapipe as mp

logger = logging.getLogger(__name__)

MIN_CONFIDENCE = 0.5
MAX_DETECTIONS = 600
MAX_FACE_DISTANCE = 0.35


def _safe_float(value: Any, default: float) -> float:
    try:
        result = float(value)
        if math.isfinite(result):
            return result
    except (TypeError, ValueError):
        pass
    return default


def _clamp(value: float, minimum: float = 0.0, maximum: float = 1.0) -> float:
    return max(minimum, min(maximum, value))


def _face_info(detection):
    """Extract normalized center, area and confidence from a MediaPipe detection."""
    try:
        bbox = detection.location_data.relative_bounding_box

        width = max(0.0, _safe_float(bbox.width, 0.0))
        height = max(0.0, _safe_float(bbox.height, 0.0))
        xmin = _safe_float(bbox.xmin, 0.0)
        ymin = _safe_float(bbox.ymin, 0.0)

        center_x = _clamp(xmin + width / 2.0)
        center_y = _clamp(ymin + height / 2.0)

        area = min(1.0, width * height)

        confidence = 0.0
        if detection.score:
            confidence = _clamp(_safe_float(detection.score[0], 0.0))

        if confidence < MIN_CONFIDENCE:
            return None

        return {
            "x": center_x,
            "y": center_y,
            "area": area,
            "confidence": confidence,
        }

    except (AttributeError, IndexError, TypeError, ValueError):
        return None


def _select_face(faces: list[dict], previous: dict | None) -> dict:
    """
    Select the most likely subject.

    First frame:
        Prefer a large, confident face.

    Following frames:
        Prefer temporal continuity while still considering face size
        and detection confidence. This reduces switching between people.
    """
    if not previous:
        return max(
            faces,
            key=lambda face: (
                face["area"] * 0.65
                + face["confidence"] * 0.35
            ),
        )

    previous_x = previous["x"]
    previous_y = previous["y"]

    def score(face: dict) -> float:
        distance = math.hypot(
            face["x"] - previous_x,
            face["y"] - previous_y,
        )

        # A face far away from the previous subject is penalized.
        proximity = max(
            0.0,
            1.0 - min(distance / MAX_FACE_DISTANCE, 1.0),
        )

        return (
            proximity * 0.55
            + face["area"] * 0.25
            + face["confidence"] * 0.20
        )

    return max(faces, key=score)


def detect_faces_in_video(
    video_path: str,
    start_time: float,
    end_time: float,
    sample_interval: float = 0.5,
):
    """
    Detect the primary face throughout a clip.

    Returns:
        [
            {"time": float, "x": float, "y": float},
            ...
        ]

    x/y are normalized coordinates in the range [0, 1].

    The video is seeked once to the clip start and then processed
    sequentially. This is substantially more efficient than repeatedly
    calling VideoCapture.set() for every sample.
    """
    try:
        if not video_path or not os.path.isfile(video_path):
            logger.error("Face detection: video not found: %s", video_path)
            return []

        start_time = _safe_float(start_time, -1.0)
        end_time = _safe_float(end_time, -1.0)
        sample_interval = _safe_float(sample_interval, 0.5)

        if start_time < 0 or end_time <= start_time:
            logger.error(
                "Face detection: invalid range %.3f -> %.3f",
                start_time,
                end_time,
            )
            return []

        sample_interval = max(0.1, min(sample_interval, 5.0))

        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            logger.error("Face detection: failed to open %s", video_path)
            return []

        fps = _safe_float(cap.get(cv2.CAP_PROP_FPS), 30.0)

        if fps <= 0:
            fps = 30.0

        total_frames = int(
            max(0.0, _safe_float(cap.get(cv2.CAP_PROP_FRAME_COUNT), 0.0))
        )

        start_frame = max(0, int(round(start_time * fps)))
        end_frame = max(start_frame, int(round(end_time * fps)))

        if total_frames > 0:
            start_frame = min(start_frame, total_frames - 1)
            end_frame = min(end_frame, total_frames - 1)

        if not cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame):
            logger.warning(
                "Face detection: failed to seek to frame %d",
                start_frame,
            )

        logger.info(
            "Face detection: %.2fs -> %.2fs, fps=%.2f, sample=%.2fs",
            start_time,
            end_time,
            fps,
            sample_interval,
        )

        mp_face_detection = mp.solutions.face_detection

        detections = []
        previous_face = None

        next_sample_time = start_time
        frame_index = start_frame

        with mp_face_detection.FaceDetection(
            model_selection=1,
            min_detection_confidence=MIN_CONFIDENCE,
        ) as face_detection:

            while frame_index <= end_frame:
                ret, frame = cap.read()

                if not ret:
                    break

                current_time = frame_index / fps

                if current_time + (1.0 / fps) >= next_sample_time:
                    rgb_frame = cv2.cvtColor(
                        frame,
                        cv2.COLOR_BGR2RGB,
                    )

                    results = face_detection.process(rgb_frame)

                    faces = []

                    if results.detections:
                        for detection in results.detections:
                            face = _face_info(detection)

                            if face is not None:
                                faces.append(face)

                    if faces:
                        selected = _select_face(
                            faces,
                            previous_face,
                        )

                        previous_face = selected

                        detections.append(
                            {
                                "time": max(
                                    start_time,
                                    min(current_time, end_time),
                                ),
                                "x": selected["x"],
                                "y": selected["y"],
                            }
                        )

                    next_sample_time += sample_interval

                    if len(detections) >= MAX_DETECTIONS:
                        logger.warning(
                            "Face detection: maximum sample limit reached (%d)",
                            MAX_DETECTIONS,
                        )
                        break

                frame_index += 1

        cap.release()

        logger.info(
            "Face detection: completed with %d detections",
            len(detections),
        )

        return detections

    except Exception:
        logger.exception(
            "Face detection: unexpected failure for %s",
            video_path,
        )
        return []