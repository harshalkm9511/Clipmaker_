import json
import logging
from typing import List, Dict, Any
from openai import OpenAI
from app.core.config import settings

logger = logging.getLogger(__name__)

def calculate_length_score(duration: float) -> float:
    """Ideal 20-40 sec. Score from 0 to 1.0"""
    if 20 <= duration <= 40:
        return 1.0
    if duration < 20:
        return max(0, duration / 20.0)
    if duration > 40:
        # Penalize slowly for longer clips
        return max(0, 1.0 - (duration - 40) / 60.0)
    return 0.0

import urllib.request

def evaluate_clip_with_llm(transcript: str, hook_text: str) -> Dict[str, Any]:
    """Uses LLM to evaluate hook, dialogue, and emotion with focus on strong hooks."""
    if not settings.GEMINI_API_KEY or "your-gemini-api-key-here" in settings.GEMINI_API_KEY:
        return {
            "hook_score": 0.8,
            "dialogue_score": 0.8,
            "emotion_score": 0.8,
            "selection_reason": "No API key, used default values."
        }
    
    prompt = f"""
    Evaluate the following video clip transcript for quality metrics, with a focus on 'Hook Strength'.
    
    Hook (first 5 seconds): "{hook_text}"
    Full Transcript: "{transcript}"
    
    Analyze the Hook (first 5 seconds) for:
    - Strong emotional words (vibrant, shocking, terrifying, incredible)
    - Surprise or curiosity-inducing phrases ("You won't believe...", "The truth about...")
    - Direct questions to the audience
    - Immediate conflict or high-stakes statements
    
    Provide scores from 0.0 to 1.0 for:
    1. hook_score: How likely is this hook to stop someone from scrolling? (0.0=Generic/Boring, 1.0=Must-watch)
    2. dialogue_score: Is the speech clear and impactful?
    3. emotion_score: Is there strong emotion (joy, anger, surprise, etc.)?
    
    Also provide a brief 'selection_reason' explaining the hook's effectiveness.
    
    Return as JSON:
    {{
        "hook_score": float,
        "dialogue_score": float,
        "emotion_score": float,
        "selection_reason": string
    }}
    """
    
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={settings.GEMINI_API_KEY}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"}
        }
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req) as response:
            resp_data = json.loads(response.read().decode('utf-8'))
        
        content = resp_data['candidates'][0]['content']['parts'][0]['text']
        return json.loads(content)
    except Exception as e:
        logger.error(f"LLM Evaluation Error: {e}")
        return {
            "hook_score": 0.0,
            "dialogue_score": 0.0,
            "emotion_score": 0.0,
            "selection_reason": f"Evaluation failed: {str(e)}"
        }

def check_redundancy(start_time: float, end_time: float, existing_clips: List[Any]) -> float:
    """Check if this clip overlaps too much with existing clips. 0.0 is redundant, 1.0 is unique."""
    for clip in existing_clips:
        # Calculate Intersection over Union or simple overlap
        overlap_start = max(start_time, clip.start_time)
        overlap_end = min(end_time, clip.end_time)
        
        if overlap_start < overlap_end:
            overlap_duration = overlap_end - overlap_start
            clip_duration = end_time - start_time
            if overlap_duration / clip_duration > 0.5: # More than 50% overlap
                return 0.0
    return 1.0

def evaluate_clip(
    transcript: str, 
    start_time: float, 
    end_time: float, 
    full_transcripts: List[Dict],
    existing_clips: List[Any]
) -> Dict[str, Any]:
    """
    Main evaluation function with strong hook detection.
    Returns scores and reasons.
    """
    duration = end_time - start_time
    
    # 1. Length Score
    length_score = calculate_length_score(duration)
    
    # 2. Extract Hook Text (Analyze first 3–5 seconds of segment)
    hook_segments = [t["text"] for t in full_transcripts if start_time <= t["start"] <= start_time + 5.0]
    hook_text = " ".join(hook_segments)
    
    # 3. LLM Metrics
    llm_metrics = evaluate_clip_with_llm(transcript, hook_text)
    hook_score = llm_metrics.get("hook_score", 0)
    
    # 4. Redundancy Score
    redundancy_score = check_redundancy(start_time, end_time, existing_clips)
    
    # 5. Overall Calculation
    # Weights: Hook (40%), Dialogue (15%), Emotion (15%), Length (20%), Redundancy (10%)
    # Increased hook weight as per user goal.
    overall = (
        hook_score * 0.4 +
        llm_metrics.get("dialogue_score", 0) * 0.15 +
        llm_metrics.get("emotion_score", 0) * 0.15 +
        length_score * 0.2 +
        redundancy_score * 0.1
    )
    
    result = {
        "clip_length_score": length_score,
        "hook_quality_score": hook_score,
        "dialogue_strength_score": llm_metrics.get("dialogue_score", 0),
        "emotional_intensity_score": llm_metrics.get("emotion_score", 0),
        "redundancy_score": redundancy_score,
        "overall_quality_score": overall,
        "selection_reason": llm_metrics.get("selection_reason", "Selected by AI"),
        "failure_reason": None
    }
    
    # Logic for failure / rejection
    if hook_score < 0.6: # Reject clips with weak hook (Threshold 0.6)
        result["failure_reason"] = f"Weak hook detected (Score: {hook_score:.2f}). Needs more engagement in the first 5 seconds."
    elif overall < 0.4:
        result["failure_reason"] = "Overall quality score below threshold (0.4)"
    elif redundancy_score == 0.0:
        result["failure_reason"] = "Clip is redundant with an existing selection"
        
    return result
