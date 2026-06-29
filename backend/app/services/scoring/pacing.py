def score_pacing(start_time: float, end_time: float, text: str) -> float:
    duration = end_time - start_time
    if duration <= 0:
        return 0.0
        
    words = len(text.split())
    wpm = (words / duration) * 60
    
    # Ideal pacing is roughly 130-180 words per minute
    if 130 <= wpm <= 180:
        return 1.0
    elif 100 <= wpm < 130 or 180 < wpm <= 220:
        return 0.7
    elif wpm < 100:
        return max(0.0, 1.0 - (100 - wpm)/100.0) # Too slow, likely dead air
    else:
        return 0.5 # Too fast, might be unintelligible
