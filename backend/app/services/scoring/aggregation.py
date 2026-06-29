from .hooks import score_hook
from .emotion import score_emotion
from .pacing import score_pacing
from .clarity import score_clarity
from .completion import score_completion
from .curiosity import score_curiosity
from .novelty import score_novelty
from .dialogue import score_dialogue
from .redundancy import calculate_redundancy_penalty
from .viral_keywords import score_viral_keywords
from .visual_energy import score_visual_energy

def calculate_candidate_score(cand: dict, existing_clips: list, visual_scenes: list) -> dict:
    text = cand.get("text", "")
    start = cand.get("start_time", 0.0)
    end = cand.get("end_time", 0.0)
    
    # Run deterministic engines
    scores = {
        "hook_score": score_hook(text),
        "emotion_score": score_emotion(text),
        "curiosity_score": score_curiosity(text),
        "clarity_score": score_clarity(text),
        "completion_score": score_completion(text),
        "dialogue_density_score": score_dialogue(text),
        "pause_score": score_pacing(start, end, text),
        "novelty_score": score_novelty(text),
        "visual_energy_score": score_visual_energy(start, end, visual_scenes),
        "viral_phrase_score": score_viral_keywords(text),
        "redundancy_penalty": calculate_redundancy_penalty(start, end, existing_clips)
    }
    
    # Weighted aggregation
    weights = {
        "hook_score": 0.20,
        "emotion_score": 0.15,
        "curiosity_score": 0.15,
        "clarity_score": 0.10,
        "completion_score": 0.10,
        "dialogue_density_score": 0.05,
        "pause_score": 0.10,
        "novelty_score": 0.05,
        "visual_energy_score": 0.05,
        "viral_phrase_score": 0.05
    }
    
    base_score = sum(scores[k] * weights[k] for k in weights)
    
    # Apply penalty
    final_score = base_score * (1.0 - scores["redundancy_penalty"])
    
    scores["final_score"] = final_score
    return scores
