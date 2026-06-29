from .ffmpeg import run_ffmpeg
import os

def extract_frames(video_path: str, output_dir: str, fps: int = 1):
    """Extract frames from video at specific FPS."""
    os.makedirs(output_dir, exist_ok=True)
    output_pattern = os.path.join(output_dir, "frame_%04d.jpg")
    
    command = [
        "ffmpeg",
        "-y",
        "-i", video_path,
        "-vf", f"fps={fps}",
        output_pattern
    ]
    run_ffmpeg(command, timeout=1200)
    return output_dir
