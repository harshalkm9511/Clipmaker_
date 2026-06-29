import re

def score_completion(text: str) -> float:
    """Scores whether the clip sounds complete and not cut off."""
    score = 0.5
    
    text = text.strip()
    if not text:
        return 0.0
        
    # Ends with proper punctuation
    if re.search(r'[.!?]$', text):
        score += 0.3
    elif text.endswith('...'):
        score += 0.1
    else:
        score -= 0.2
        
    # Starts with a capital letter or proper start (heuristic)
    if text[0].isupper():
        score += 0.2
        
    return max(0.0, min(1.0, score))
