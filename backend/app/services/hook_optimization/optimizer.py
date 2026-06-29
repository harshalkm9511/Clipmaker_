import logging
import bisect
from sqlalchemy.orm import Session
from app.models import TranscriptWord, TranscriptSegment, Transcript
from .trimming import trim_dead_air
from .rescoring import score_opening

logger = logging.getLogger(__name__)

def get_words_for_video(db: Session, video_id: str):
    words = db.query(TranscriptWord)\
        .join(TranscriptSegment)\
        .join(Transcript)\
        .filter(Transcript.video_id == video_id)\
        .order_by(TranscriptWord.start_time).all()
    return words

def find_word_index_near(times, target_time):
    if not times: return 0
    idx = bisect.bisect_left(times, target_time)
    if idx == 0: return 0
    if idx == len(times): return len(times) - 1
    if abs(times[idx] - target_time) < abs(times[idx-1] - target_time):
        return idx
    return idx - 1

def optimize_candidate_hook(candidate: dict, all_words: list, times: list, search_range: list = [-1.0, -0.5, 0.0, 0.5, 1.0]) -> dict:
    original_start = candidate["start_time"]
    cand_end_time = candidate["end_time"]
    
    best_score = -1.0
    best_variation = None
    
    for offset in search_range:
        target_start = original_start + offset
        if target_start < 0: continue
        
        start_idx = find_word_index_near(times, target_start)
        
        # Grab words from this start_idx until candidate end
        variation_words = []
        for i in range(start_idx, len(all_words)):
            if all_words[i].start_time > cand_end_time:
                break
            variation_words.append(all_words[i])
            
        if not variation_words:
            continue
            
        # 1. Trim dead air and weak lead-ins
        trimmed_words = trim_dead_air(variation_words)
        if not trimmed_words:
            continue
            
        new_start = trimmed_words[0].start_time
        new_end = trimmed_words[-1].end_time
        
        # Duration check
        duration = new_end - new_start
        if duration < 2.0 or duration > 60.0:
            continue
            
        # 2. Extract first 5 seconds for opening analysis
        intro_words = [w for w in trimmed_words if w.end_time <= new_start + 5.0]
        intro_text = " ".join([w.word.strip() for w in intro_words])
        
        # 3. Score the opening
        score = score_opening(intro_text)
        
        # Slight penalty to offsets that deviate from the original boundary
        # to preserve the original semantic segmentation unless a better hook is found
        score -= abs(offset) * 0.2
        
        if score > best_score:
            best_score = score
            full_text = " ".join([w.word.strip() for w in trimmed_words])
            best_variation = {
                "start_time": new_start,
                "end_time": new_end,
                "text": full_text,
                "optimization_score_gain": score
            }
            
    if best_variation:
        logger.info(f"Optimized hook: {original_start:.2f} -> {best_variation['start_time']:.2f} (Score Gain: {best_variation['optimization_score_gain']:.2f})")
        # Ensure we return a dictionary structure identical to what the rest of the pipeline expects
        candidate["start_time"] = best_variation["start_time"]
        candidate["end_time"] = best_variation["end_time"]
        candidate["text"] = best_variation["text"]
        
    return candidate

def optimize_hooks(db: Session, video_id: str, candidates: list) -> list:
    """
    Optimizes the starting boundaries of all candidates to maximize hook strength.
    """
    logger.info("Fetching words for hook optimization...")
    all_words = get_words_for_video(db, video_id)
    
    if not all_words:
        return candidates
        
    times = [w.start_time for w in all_words]
    optimized_candidates = []
    
    for cand in candidates:
        opt_cand = optimize_candidate_hook(cand, all_words, times)
        optimized_candidates.append(opt_cand)
        
    logger.info(f"Optimized {len(optimized_candidates)} candidate hooks.")
    return optimized_candidates
