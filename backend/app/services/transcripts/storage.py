from sqlalchemy.orm import Session
from app.models import Transcript, TranscriptSegment, TranscriptWord

def store_transcript(db: Session, video_id: str, segments: list, info: dict) -> Transcript:
    """Persist whisper transcript results efficiently to DB."""
    
    # 1. Create main transcript
    full_text = " ".join([s.text for s in segments])
    transcript = Transcript(
        video_id=video_id,
        language=info.language if hasattr(info, 'language') else None,
        duration=info.duration if hasattr(info, 'duration') else None,
        full_text=full_text
    )
    db.add(transcript)
    db.flush() # get transcript.id
    
    # 2. Prepare segment and word objects for bulk insert
    db_segments = []
    db_words = []
    
    for seg_idx, s in enumerate(segments):
        ts = TranscriptSegment(
            transcript_id=transcript.id,
            start_time=float(s.start),
            end_time=float(s.end),
            text=s.text.strip(),
            avg_confidence=float(s.avg_logprob) if hasattr(s, 'avg_logprob') else None,
            segment_index=seg_idx
        )
        db_segments.append(ts)
        
    db.add_all(db_segments)
    db.flush()
    
    # 3. Add words if available
    for seg_idx, s in enumerate(segments):
        if hasattr(s, 'words') and s.words:
            ts_id = db_segments[seg_idx].id
            for w_idx, w in enumerate(s.words):
                tw = TranscriptWord(
                    segment_id=ts_id,
                    word=w.word.strip(),
                    start_time=float(w.start),
                    end_time=float(w.end),
                    confidence=float(w.probability),
                    word_index=w_idx
                )
                db_words.append(tw)
                
    if db_words:
        db.add_all(db_words)
        
    db.commit()
    return transcript
