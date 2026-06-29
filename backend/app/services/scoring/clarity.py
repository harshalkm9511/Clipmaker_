def score_clarity(text: str) -> float:
    score = 1.0
    
    # Penalize if it's too short (less than 10 words)
    words = text.split()
    if len(words) < 10:
        score -= 0.5
        
    # Penalize filler words
    filler_words = ["um", "uh", "like", "you know"]
    filler_count = sum(text.lower().count(f) for f in filler_words)
    score -= min(0.5, filler_count * 0.1)
    
    return max(0.0, score)
