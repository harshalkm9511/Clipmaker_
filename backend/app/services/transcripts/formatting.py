import math

def format_time_srt(seconds: float) -> str:
    """Convert seconds to SRT time format (HH:MM:SS,mmm)"""
    hours = int(seconds / 3600)
    minutes = int((seconds % 3600) / 60)
    secs = int(seconds % 60)
    msecs = int(math.modf(seconds)[0] * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{msecs:03d}"

def generate_srt(segments: list) -> str:
    """Generate an SRT file string from transcript segments."""
    lines = []
    for i, seg in enumerate(segments, 1):
        start = format_time_srt(seg.start_time)
        end = format_time_srt(seg.end_time)
        lines.append(f"{i}\n{start} --> {end}\n{seg.text.strip()}\n")
    return "\n".join(lines)
