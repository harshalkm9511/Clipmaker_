import re

EMOTIONAL_WORDS = {
    "love", "hate", "crazy", "insane", "amazing", "terrible", "beautiful",
    "destroyed", "crying", "sad", "happy", "furious", "angry", "shocked"
}

def score_emotion(text: str) -> float:
    score = 0.0
    text_lower = text.lower()
    words = set(re.findall(r'\w+', text_lower))
    
    match_count = len(words.intersection(EMOTIONAL_WORDS))
    score += min(0.6, match_count * 0.2)
    
    # Exclamation density
    exclamations = text.count("!")
    score += min(0.4, exclamations * 0.1)
    
    return min(1.0, score)
