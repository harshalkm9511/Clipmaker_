import cv2
import mediapipe as mp
import logging

logger = logging.getLogger(__name__)

def detect_faces_in_video(video_path: str, start_time: float, end_time: float, sample_interval: float = 0.5):
    """
    Samples frames and detects the dominant face.
    Returns a list of dicts: [{'time': t, 'x': center_x, 'y': center_y}]
    where x and y are normalized coordinates (0.0 to 1.0).
    """
    mp_face_detection = mp.solutions.face_detection
    face_detection = mp_face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5)
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        logger.error(f"Failed to open video: {video_path}")
        return []
        
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 30.0
        
    detections = []
    current_time = start_time
    
    while current_time <= end_time:
        frame_idx = int(current_time * fps)
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if not ret:
            # If fast seeking fails, we try grab
            break
            
        # Convert BGR to RGB for mediapipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_detection.process(rgb_frame)
        
        if results.detections:
            # Find dominant face (largest bounding box)
            dominant = max(
                results.detections, 
                key=lambda d: d.location_data.relative_bounding_box.width * d.location_data.relative_bounding_box.height
            )
            bbox = dominant.location_data.relative_bounding_box
            # Center of the face
            cx = bbox.xmin + (bbox.width / 2.0)
            cy = bbox.ymin + (bbox.height / 2.0)
            # Clamp between 0 and 1
            cx = max(0.0, min(1.0, cx))
            cy = max(0.0, min(1.0, cy))
            
            detections.append({
                "time": current_time,
                "x": cx,
                "y": cy
            })
        
        current_time += sample_interval
        
    cap.release()
    face_detection.close()
    
    return detections
