import re

def score_curiosity(text: str) -> float:
    """Estimates retention potential by detecting open loops or cliffhangers."""
    score = 0.0
    text_lower = text.lower()
    
    curiosity_triggers = [
        "but wait", "the secret is", "what if I told you",
        "you'll never guess", "the real reason", "why you should"
    ]
    
    for trigger in curiosity_triggers:
        if trigger in text_lower:
            score += 0.4
            
    # Open questions
    if re.search(r"why\s.*\?|how\s.*\?", text_lower):
        score += 0.3
        
    return min(1.0, score)
