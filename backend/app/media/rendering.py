import os
from .ffmpeg import run_ffmpeg

def render_clip(input_video: str, output_video: str, start_time: float, end_time: float, fast_seek: bool = True, subtitle_path: str = None, vertical_crop_filter: str = None):
    """Render a video clip using FFmpeg, optionally burning in subtitles and applying crop."""
    command = ["ffmpeg", "-y"]
    
    if fast_seek:
        command.extend(["-ss", str(start_time)])
        command.extend(["-i", input_video])
        command.extend(["-t", str(end_time - start_time)])
    else:
        command.extend(["-i", input_video])
        command.extend(["-ss", str(start_time)])
        command.extend(["-t", str(end_time - start_time)])

    filters = []

    if vertical_crop_filter:
        filters.append(vertical_crop_filter)

    if subtitle_path and os.path.exists(subtitle_path):
        # Escape path for FFmpeg filter on Windows
        # Replace backslashes with forward slashes
        safe_path = subtitle_path.replace('\\', '/')
        # Escape colon for FFmpeg filter syntax
        safe_path = safe_path.replace(':', '\\:')
        filters.append(f"ass='{safe_path}'")

    if filters:
        filter_str = ",".join(filters)
        command.extend(["-vf", filter_str])

    command.extend([
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-c:a", "aac",
        "-strict", "experimental",
        output_video
    ])
    
    run_ffmpeg(command, timeout=1800)
    return output_video
