def score_dialogue(text: str) -> float:
    """Score dialogue density."""
    words = len(text.split())
    if words > 50:
        return 1.0
    elif words > 20:
        return 0.7
    elif words > 5:
        return 0.3
    return 0.0
