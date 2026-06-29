import os
import logging
from sqlalchemy.orm import Session
from app.models import TranscriptWord, TranscriptSegment, Transcript

from .chunking import chunk_words
from .ass_builder import generate_ass_script
from .styles import get_style_preset, format_style_line

logger = logging.getLogger(__name__)

def generate_subtitles_for_clip(db: Session, video_id: str, clip_start: float, clip_end: float, output_path: str, preset: str = "shorts") -> bool:
    """
    Queries words for a clip, chunks them, and generates an ASS file.
    All subtitle timestamps are shifted to be relative to the clip start (0.0).
    """
    try:
        # Get transcript words within the clip range
        words = db.query(TranscriptWord)\
            .join(TranscriptSegment)\
            .join(Transcript)\
            .filter(Transcript.video_id == video_id)\
            .filter(TranscriptWord.start_time < clip_end)\
            .filter(TranscriptWord.end_time > clip_start)\
            .order_by(TranscriptWord.start_time).all()
            
        if not words:
            logger.info(f"No words found for clip range {clip_start}-{clip_end}")
            return False
            
        logger.info(f"Found {len(words)} words for subtitle generation. Started chunking.")
        
        # Chunk words into blocks
        blocks = chunk_words(words)
        
        # Shift timestamps relative to clip start
        shifted_blocks = []
        for b in blocks:
            # Ensure we don't have negative timestamps if a word started slightly before the clip
            rel_start = max(0.0, b["start"] - clip_start)
            rel_end = max(0.0, b["end"] - clip_start)
            if rel_end > rel_start:
                shifted_blocks.append({
                    "start": rel_start,
                    "end": rel_end,
                    "text": b["text"]
                })
        
        if not shifted_blocks:
            return False

        # Generate ASS script
        style_config = get_style_preset(preset)
        style_line = format_style_line(style_config)
        ass_content = generate_ass_script(shifted_blocks, style_line, style_config["Name"])
        
        # Write to file (UTF-8)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(ass_content)
            
        logger.info(f"Generated ASS subtitle file: {output_path} with {len(shifted_blocks)} blocks.")
        return True
        
    except Exception as e:
        logger.error(f"Failed to generate subtitles: {e}")
        return False
