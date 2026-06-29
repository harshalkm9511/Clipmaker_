import subprocess
import json
from .ffmpeg import logger

def get_video_metadata(video_path: str) -> dict:
    """Extract metadata using FFprobe."""
    command = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        video_path
    ]
    try:
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return json.loads(result.stdout)
    except Exception as e:
        logger.error(f"FFprobe metadata extraction failed: {e}")
        return {}

def get_video_duration(video_path: str) -> float:
    meta = get_video_metadata(video_path)
    format_info = meta.get("format", {})
    return float(format_info.get("duration", 0.0))
