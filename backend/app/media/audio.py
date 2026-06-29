from .ffmpeg import run_ffmpeg

def extract_audio(video_path: str, output_path: str) -> str:
    """Extract WAV audio, mono, 16kHz optimized for Whisper."""
    command = [
        "ffmpeg",
        "-y",
        "-i", video_path,
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", "16000",
        "-ac", "1",
        output_path
    ]
    run_ffmpeg(command, timeout=1200)
    return output_path
