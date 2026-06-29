from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import uuid

Base = declarative_base()

def generate_uuid():
    return str(uuid.uuid4())

class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    projects = relationship("Project", back_populates="owner")

class Project(Base):
    __tablename__ = "projects"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String, index=True)
    user_id = Column(String, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", back_populates="projects")
    videos = relationship("Video", back_populates="project")

class Video(Base):
    __tablename__ = "videos"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    filename = Column(String)
    file_path = Column(String)
    project_id = Column(String, ForeignKey("projects.id"))
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    
    project = relationship("Project", back_populates="videos")
    jobs = relationship("ProcessingJob", back_populates="video")
    transcript = relationship("Transcript", back_populates="video", uselist=False, cascade="all, delete-orphan")

class ProcessingJob(Base):
    __tablename__ = "processing_jobs"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    video_id = Column(String, ForeignKey("videos.id"))
    status = Column(String, default="uploaded") # uploaded, extracting_audio, transcribing, analyzing, clipping, completed, failed
    error_message = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # User intent
    custom_instruction = Column(String, nullable=True)
    
    video = relationship("Video", back_populates="jobs")
    clips = relationship("Clip", back_populates="job")

class Clip(Base):
    __tablename__ = "clips"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    job_id = Column(String, ForeignKey("processing_jobs.id"))
    category = Column(String)
    score = Column(Integer) # Original combined score
    start_time = Column(Float)
    end_time = Column(Float)
    reason = Column(String)
    file_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Evaluation Metrics
    clip_length_score = Column(Float, default=0.0)
    hook_quality_score = Column(Float, default=0.0)
    dialogue_strength_score = Column(Float, default=0.0)
    emotional_intensity_score = Column(Float, default=0.0)
    redundancy_score = Column(Float, default=0.0)
    overall_quality_score = Column(Float, default=0.0)
    
    # Logging / Analysis fields
    selection_reason = Column(String, nullable=True)
    failure_reason = Column(String, nullable=True)
    
    job = relationship("ProcessingJob", back_populates="clips")

class Transcript(Base):
    __tablename__ = "transcripts"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    video_id = Column(String, ForeignKey("videos.id", ondelete="CASCADE"), unique=True, index=True)
    language = Column(String, nullable=True)
    full_text = Column(String, nullable=True)
    duration = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    video = relationship("Video", back_populates="transcript")
    segments = relationship("TranscriptSegment", back_populates="transcript", cascade="all, delete-orphan")

class TranscriptSegment(Base):
    __tablename__ = "transcript_segments"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    transcript_id = Column(String, ForeignKey("transcripts.id", ondelete="CASCADE"), index=True)
    start_time = Column(Float, index=True)
    end_time = Column(Float)
    text = Column(String)
    avg_confidence = Column(Float, nullable=True)
    speaker = Column(String, nullable=True)
    segment_index = Column(Integer, index=True)
    
    transcript = relationship("Transcript", back_populates="segments")
    words = relationship("TranscriptWord", back_populates="segment", cascade="all, delete-orphan")

class TranscriptWord(Base):
    __tablename__ = "transcript_words"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    segment_id = Column(String, ForeignKey("transcript_segments.id", ondelete="CASCADE"), index=True)
    word = Column(String)
    start_time = Column(Float)
    end_time = Column(Float)
    confidence = Column(Float)
    word_index = Column(Integer)

    segment = relationship("TranscriptSegment", back_populates="words")

