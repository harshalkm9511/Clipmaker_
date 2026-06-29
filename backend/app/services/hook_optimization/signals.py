import re

def analyze_opening_signals(text: str) -> dict:
    """
    Analyzes the first 3-5 seconds of text for retention signals.
    """
    text_lower = text.lower()
    
    # 1. Direct audience address
    has_you = bool(re.search(r'\b(you|your|you\'re|y\'all)\b', text_lower))
    
    # 2. Curiosity phrases / Questions
    has_curiosity = bool(re.search(r'\b(why|how|what|secret|reason|truth|did you know)\b', text_lower)) or '?' in text
    
    # 3. Numeric hooks
    has_numeric = bool(re.search(r'\b\d+\b', text))
    
    # 4. Contrast phrases
    has_contrast = bool(re.search(r'\b(but|however|although|instead)\b', text_lower))
    
    # 5. Emotional intensity / strong verbs
    has_emotion = bool(re.search(r'\b(crazy|insane|stop|never|always|hate|love|worst|best)\b', text_lower))
    
    return {
        "audience_address": has_you,
        "curiosity": has_curiosity,
        "numeric_hook": has_numeric,
        "contrast": has_contrast,
        "emotion": has_emotion
    }
