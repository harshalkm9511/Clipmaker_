import re

HOOK_PATTERNS = [
    r"you won['']t believe",
    r"this changed everything",
    r"here['']s the (problem|secret|truth)",
    r"stop doing this",
    r"the crazy thing is",
    r"listen to this",
    r"how I (made|did|built)",
    r"^did you know",
    r"the biggest mistake",
    r"I['']m going to show you"
]

def score_hook(text: str) -> float:
    score = 0.0
    text_lower = text.lower()
    
    # Check for direct hook patterns
    for pattern in HOOK_PATTERNS:
        if re.search(pattern, text_lower):
            score += 0.4
            
    # Check for strong opening questions
    if "?" in text[:100]:
        score += 0.3
        
    # Check for exclamation/urgency
    if "!" in text[:50]:
        score += 0.2
        
    return min(1.0, score)
