from app.models import TranscriptSegment
import re

def create_semantic_segments(db_segments: list[TranscriptSegment], max_duration=45.0, pause_threshold=1.5):
    """
    Groups whisper segments into coherent conversational / semantic moments.
    Uses punctuation and pauses to define boundaries.
    """
    semantic_chunks = []
    current_chunk = []
    current_start = 0.0
    
    for i, seg in enumerate(db_segments):
        if not current_chunk:
            current_start = seg.start_time
            
        current_chunk.append(seg)
        
        is_last = i == len(db_segments) - 1
        
        # Determine if we should split
        should_split = False
        duration = seg.end_time - current_start
        
        # Force split if it's getting too long
        if duration > max_duration:
            should_split = True
            
        # Or split on natural boundaries (long pause) if we have enough duration
        if not is_last and duration > 15.0:
            next_seg = db_segments[i+1]
            pause = next_seg.start_time - seg.end_time
            if pause > pause_threshold:
                should_split = True
                
        # Or split on strong punctuation if it's long enough
        if duration > 20.0 and re.search(r'[.!?]$', seg.text.strip()):
            should_split = True
            
        if should_split or is_last:
            chunk_text = " ".join([s.text for s in current_chunk])
            semantic_chunks.append({
                "start_time": current_start,
                "end_time": seg.end_time,
                "text": chunk_text.strip(),
                "segments": current_chunk
            })
            current_chunk = []
            
    return semantic_chunks
