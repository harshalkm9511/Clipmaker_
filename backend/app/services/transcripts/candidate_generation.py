def generate_candidate_segments(semantic_chunks: list, visual_scenes: list = None) -> list:
    """
    Produce 40-100 high-quality candidate segments by combining semantic chunks
    with advanced heuristics (emotional spikes, visual cuts).
    For now, we yield the semantic chunks and combinations of them to produce many candidates.
    """
    candidates = []
    
    # Base candidates: the raw semantic chunks
    for chunk in semantic_chunks:
        if chunk["end_time"] - chunk["start_time"] >= 2.0:
            candidates.append({
                "start_time": chunk["start_time"],
                "end_time": chunk["end_time"],
                "text": chunk["text"]
            })
            
    # Combine adjacent chunks for longer narrative context (e.g., setup + punchline)
    for i in range(len(semantic_chunks) - 1):
        c1 = semantic_chunks[i]
        c2 = semantic_chunks[i+1]
        
        # If the combined duration is reasonable (e.g., under 60 seconds)
        combined_duration = c2["end_time"] - c1["start_time"]
        if 5.0 <= combined_duration <= 60.0:
            combined_text = c1["text"] + " " + c2["text"]
            candidates.append({
                "start_time": c1["start_time"],
                "end_time": c2["end_time"],
                "text": combined_text.strip()
            })
            
    # TODO: In the future, align candidates with visual cuts from `visual_scenes`
    # and perform NLP on `chunk["text"]` to detect hook phrases.
    
    return candidates
