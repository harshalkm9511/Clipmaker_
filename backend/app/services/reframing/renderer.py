from .detection import detect_faces_in_video
from .tracking import interpolate_missing_detections
from .smoothing import smooth_track
from .crop_path import generate_crop_expression
import logging
from app.media.metadata import get_video_metadata

logger = logging.getLogger(__name__)

def generate_vertical_crop_filter(video_path: str, start_time: float, end_time: float) -> str:
    """
    Generates the FFmpeg crop filter string for a smooth vertical reframe.
    """
    try:
        # Get video dimensions
        meta = get_video_metadata(video_path)
        streams = meta.get("streams", [])
        video_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
        
        if not video_stream:
            logger.warning("No video stream found for metadata, defaulting to 1920x1080")
            width = 1920
            height = 1080
        else:
            width = int(video_stream.get("width", 1920))
            height = int(video_stream.get("height", 1080))
            
        # If it's already vertical or square, we might not need to crop 9:16
        if width <= height * 9/16:
            return None # No crop needed
            
        logger.info(f"Reframing: Detecting faces from {start_time} to {end_time}")
        detections = detect_faces_in_video(video_path, start_time, end_time, sample_interval=0.5)
        
        logger.info(f"Reframing: Interpolating {len(detections)} raw detections")
        track = interpolate_missing_detections(detections, start_time, end_time, sample_interval=0.5)
        
        logger.info(f"Reframing: Smoothing track")
        smoothed_track = smooth_track(track, window_size=5) # 2.5 seconds smoothing
        
        filter_expr = generate_crop_expression(smoothed_track, width, height)
        logger.info(f"Reframing: Generated crop filter successfully.")
        
        return filter_expr
        
    except Exception as e:
        logger.error(f"Failed to generate vertical crop filter: {e}")
        # Fallback to center crop
        return "crop=ih*9/16:ih:(iw-ih*9/16)/2:0"
