from .signals import analyze_opening_signals

def score_opening(text: str) -> float:
    """
    Scores an opening variation based on extracted signals.
    Returns a score from 0.0 to 10.0
    """
    signals = analyze_opening_signals(text)
    
    score = 0.0
    if signals["audience_address"]: score += 2.5
    if signals["curiosity"]: score += 3.0
    if signals["numeric_hook"]: score += 1.5
    if signals["contrast"]: score += 2.0
    if signals["emotion"]: score += 2.0
    
    # Pacing / energy heuristic: shorter openings with more signals have higher density.
    if not text.strip():
        return 0.0
        
    return min(10.0, score)
