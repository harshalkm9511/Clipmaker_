from .ffmpeg import run_ffmpeg
import re

def detect_silence_regions(audio_path: str, silence_thresh: str = "-40dB", silence_duration: float = 0.5):
    """Detect silence regions in audio using FFmpeg's silencedetect filter."""
    command = [
        "ffmpeg",
        "-i", audio_path,
        "-af", f"silencedetect=noise={silence_thresh}:d={silence_duration}",
        "-f", "null",
        "-"
    ]
    
    try:
        output = run_ffmpeg(command)
        silence_starts = re.findall(r'silence_start: ([\d\.]+)', output)
        silence_ends = re.findall(r'silence_end: ([\d\.]+)', output)
        
        regions = []
        for start, end in zip(silence_starts, silence_ends):
            regions.append({
                "start": float(start),
                "end": float(end)
            })
        return regions
    except Exception:
        return []
