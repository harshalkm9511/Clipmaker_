def score_visual_energy(start_time: float, end_time: float, visual_scenes: list) -> float:
    """Scores visual energy based on frequency of scene cuts within the clip."""
    if not visual_scenes:
        return 0.5
        
    cuts_inside = 0
    for s_start, s_end in visual_scenes:
        # If a visual scene starts inside this candidate
        if start_time < s_start < end_time:
            cuts_inside += 1
            
    duration = end_time - start_time
    if duration <= 0:
        return 0.0
        
    cuts_per_minute = (cuts_inside / duration) * 60
    
    # Ideally 10-20 cuts per minute (very dynamic)
    if cuts_per_minute > 10:
        return 1.0
    elif cuts_per_minute > 5:
        return 0.8
    elif cuts_per_minute > 0:
        return 0.5
    else:
        return 0.3 # Static shot
