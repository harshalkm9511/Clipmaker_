from sqlalchemy.orm import Session
from app.models import Transcript, TranscriptSegment

def get_transcript(db: Session, video_id: str) -> Transcript:
    return db.query(Transcript).filter(Transcript.video_id == video_id).first()

def get_transcript_segments(db: Session, transcript_id: str) -> list[TranscriptSegment]:
    return db.query(TranscriptSegment)\
             .filter(TranscriptSegment.transcript_id == transcript_id)\
             .order_by(TranscriptSegment.start_time).all()
