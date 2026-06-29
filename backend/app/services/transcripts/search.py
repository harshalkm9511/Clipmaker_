from sqlalchemy.orm import Session
from app.models import TranscriptSegment

def search_transcript(db: Session, transcript_id: str, keyword: str):
    """Basic keyword search across transcript segments."""
    search_term = f"%{keyword}%"
    return db.query(TranscriptSegment)\
             .filter(TranscriptSegment.transcript_id == transcript_id)\
             .filter(TranscriptSegment.text.ilike(search_term))\
             .order_by(TranscriptSegment.start_time)\
             .all()
