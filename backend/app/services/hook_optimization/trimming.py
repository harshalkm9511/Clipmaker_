def trim_dead_air(words: list) -> list:
    """
    Removes weak lead-ins and excessive silence from the start.
    Weak lead-ins: "um", "uh", "so", "like", "and" if they appear alone.
    Returns the trimmed list of words.
    """
    if not words:
        return []
        
    start_idx = 0
    for i, w in enumerate(words):
        clean_word = w.word.strip().lower().strip('.,!?')
        
        if clean_word in {"um", "uh"}:
            start_idx = i + 1
            continue
            
        if clean_word in {"so", "like", "well", "and", "but"}:
            # Check if there's a pause after it
            if i < len(words) - 1:
                next_w = words[i+1]
                if (next_w.start_time - w.end_time) > 0.5:
                    start_idx = i + 1
                    continue
                    
        # If we hit a strong word, we stop trimming
        break
        
    return words[start_idx:]
