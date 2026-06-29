from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)

def refine_boundaries(
    start_time: float, 
    end_time: float, 
    transcripts: List[Dict], 
    video_duration: float,
    max_extension: float = 5.0
) -> Tuple[float, float]:
    """
    Refines start and end times to align with speech starts and natural pauses.
    Avoids cutting mid-sentence by looking at gaps between transcript segments.
    """
    if not transcripts:
        return start_time, end_time

    # 1. Find segments that are relevant to this range
    # Include segments slightly outside the range to allow for expansion
    relevant = [
        t for t in transcripts 
        if (start_time - max_extension) <= t["end"] and t["start"] <= (end_time + max_extension)
    ]
    
    if not relevant:
        return start_time, end_time

    # 2. Refine Start Time
    # Find the first segment that starts AFTER or very near our original start
    # We want to catch the beginning of the sentence/phrase
    best_start = start_time
    for i, seg in enumerate(relevant):
        if seg["start"] >= start_time - 1.0: # Allow 1s look-behind
            best_start = seg["start"]
            # Look for a preceding gap to ensure we aren't cutting a sentence
            if i > 0:
                gap = seg["start"] - relevant[i-1]["end"]
                if gap < 0.4: # Very small gap, probably same sentence
                    # Go back one more if possible
                    best_start = relevant[i-1]["start"]
            break
            
    # 3. Refine End Time
    # Find the segment that is closest to our original end
    best_end = end_time
    found_end_idx = -1
    for i, seg in enumerate(relevant):
        if seg["end"] >= end_time:
            found_end_idx = i
            break
    
    if found_end_idx != -1:
        # We found where the original end lands. 
        # Now, look forward to find a "natural pause" (gap > 0.6s)
        curr_idx = found_end_idx
        while curr_idx < len(relevant) - 1:
            gap = relevant[curr_idx + 1]["start"] - relevant[curr_idx]["end"]
            
            # If gap is large enough, or we see sentence-ending punctuation (if model provides it)
            if gap > 0.6 or relevant[curr_idx]["text"].strip().endswith(('.', '!', '?')):
                best_end = relevant[curr_idx]["end"]
                break
            
            # If we've extended too far, stop
            if relevant[curr_idx]["end"] > end_time + max_extension:
                best_end = relevant[curr_idx]["end"]
                break
                
            curr_idx += 1
        else:
            # Reached the end of relevant segments
            best_end = relevant[-1]["end"]
    else:
        # Original end is beyond all relevant segments
        best_end = relevant[-1]["end"]

    # 4. Final Polish
    # Add a tiny bit of breathing room (padding)
    final_start = max(0, best_start - 0.2)
    final_end = min(video_duration, best_end + 0.3)
    
    logger.info(f"Refined boundaries: {start_time:.2f}-{end_time:.2f} -> {final_start:.2f}-{final_end:.2f}")
    
    return final_start, final_end
