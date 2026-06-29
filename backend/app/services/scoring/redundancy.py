def calculate_redundancy_penalty(cand_start: float, cand_end: float, existing_clips: list) -> float:
    """
    Returns a penalty score from 0.0 to 1.0. 
    1.0 means highly redundant (exact overlap).
    """
    penalty = 0.0
    for clip in existing_clips:
        overlap_start = max(cand_start, clip["start_time"])
        overlap_end = min(cand_end, clip["end_time"])
        overlap_duration = overlap_end - overlap_start
        
        if overlap_duration > 0:
            cand_duration = cand_end - cand_start
            ratio = overlap_duration / cand_duration if cand_duration > 0 else 0
            penalty = max(penalty, ratio)
            
    return min(1.0, penalty)
