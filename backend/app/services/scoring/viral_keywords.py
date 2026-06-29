def score_viral_keywords(text: str) -> float:
    viral_words = {
        "viral", "hack", "trick", "insane", "billion", "million", 
        "money", "success", "mind-blowing", "genius", "leak"
    }
    
    words = set(text.lower().split())
    matches = len(words.intersection(viral_words))
    
    return min(1.0, matches * 0.3)
