from .aggregation import calculate_candidate_score

def rank_candidates(candidates: list, visual_scenes: list, top_n: int = 15) -> list:
    """Rank candidates deterministically and return the top N."""
    ranked = []
    selected = [] # to track redundancy
    
    # First pass: Score all individually without redundancy
    for cand in candidates:
        scores = calculate_candidate_score(cand, [], visual_scenes)
        cand["scores"] = scores
        cand["final_score"] = scores["final_score"]
        
    # Sort by pure score
    candidates.sort(key=lambda x: x["final_score"], reverse=True)
    
    # Second pass: Select top N, updating redundancy dynamically
    for cand in candidates:
        if len(ranked) >= top_n:
            break
            
        # Recalculate score with current selected list to apply real redundancy penalties
        updated_scores = calculate_candidate_score(cand, selected, visual_scenes)
        if updated_scores["final_score"] >= 0.0: # Minimum threshold
            cand["scores"] = updated_scores
            cand["final_score"] = updated_scores["final_score"]
            
            ranked.append(cand)
            selected.append(cand)
            
    # Final sort
    ranked.sort(key=lambda x: x["final_score"], reverse=True)
    return ranked
