import re
from typing import List, Dict

def chunk_words(words, max_chars_per_line: int = 42, max_lines: int = 2) -> List[Dict]:
    """
    Intelligently chunk a list of TranscriptWord objects into readable subtitle blocks.
    Prioritizes punctuation, pause detection, and line length constraints.
    """
    blocks = []
    if not words:
        return blocks
        
    current_words = []
    current_char_count = 0
    current_lines = 1
    
    def finalize_block():
        nonlocal current_words, current_char_count, current_lines
        if current_words:
            text = " ".join([w["text"] for w in current_words])
            # Replace special newline tokens
            text = text.replace(" <BR> ", "\\N").replace("<BR> ", "\\N").replace(" <BR>", "\\N")
            blocks.append({
                "start": current_words[0]["obj"].start_time,
                "end": current_words[-1]["obj"].end_time,
                "text": text
            })
        current_words = []
        current_char_count = 0
        current_lines = 1

    for i, word_obj in enumerate(words):
        word = word_obj.word.strip()
        if not word:
            continue
            
        word_len = len(word)
        
        # Check natural breaks
        is_eos = bool(re.search(r'[.!?]$', word))
        is_pause = False
        if i < len(words) - 1:
            next_w = words[i+1]
            if (next_w.start_time - word_obj.end_time) > 0.8:
                is_pause = True
                
        if current_char_count + word_len + 1 > max_chars_per_line:
            if current_lines < max_lines:
                current_words.append({"text": "<BR>", "obj": word_obj}) # Marker
                current_lines += 1
                current_char_count = 0
            else:
                finalize_block()
                
        current_words.append({"text": word, "obj": word_obj})
        current_char_count += word_len + 1
        
        if is_eos or is_pause:
            finalize_block()

    finalize_block()
    return blocks
