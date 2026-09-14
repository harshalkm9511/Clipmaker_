"""Owner-scoped SQLAlchemy metadata used only by service Alembic environments."""

from sqlalchemy import Column, DateTime, Float, Index, Integer, MetaData, String, Table, ForeignKey


def build_service_metadata(owner: str) -> MetaData:
    metadata = MetaData()

    if owner == "identity":
        users = Table(
            "users",
            metadata,
            Column("id", String, primary_key=True, nullable=False),
            Column("email", String),
            Column("hashed_password", String),
            Column("created_at", DateTime),
        )
        Index("ix_users_email", users.c.email, unique=True)
    elif owner == "workspace":
        projects = Table(
            "projects",
            metadata,
            Column("id", String, primary_key=True, nullable=False),
            Column("name", String),
            Column("user_id", String),
            Column("created_at", DateTime),
        )
        Index("ix_projects_name", projects.c.name)
        Table(
            "videos",
            metadata,
            Column("id", String, primary_key=True, nullable=False),
            Column("filename", String),
            Column("file_path", String),
            Column("project_id", String, ForeignKey("projects.id")),
            Column("uploaded_at", DateTime),
        )
    elif owner == "processing":
        Table(
            "processing_jobs",
            metadata,
            Column("id", String, primary_key=True, nullable=False),
            Column("video_id", String),
            Column("status", String),
            Column("error_message", String, nullable=True),
            Column("created_at", DateTime),
            Column("updated_at", DateTime),
            Column("custom_instruction", String, nullable=True),
        )
    elif owner == "media_intelligence":
        transcripts = Table(
            "transcripts",
            metadata,
            Column("id", String, primary_key=True, nullable=False),
            Column("video_id", String),
            Column("language", String, nullable=True),
            Column("full_text", String, nullable=True),
            Column("duration", Float, nullable=True),
            Column("created_at", DateTime),
        )
        Index("ix_transcripts_video_id", transcripts.c.video_id, unique=True)
        segments = Table(
            "transcript_segments",
            metadata,
            Column("id", String, primary_key=True, nullable=False),
            Column("transcript_id", String, ForeignKey("transcripts.id", ondelete="CASCADE")),
            Column("start_time", Float),
            Column("end_time", Float),
            Column("text", String),
            Column("avg_confidence", Float, nullable=True),
            Column("speaker", String, nullable=True),
            Column("segment_index", Integer, nullable=True),
        )
        Index("ix_transcript_segments_transcript_id", segments.c.transcript_id)
        Index("ix_transcript_segments_start_time", segments.c.start_time)
        Index("ix_transcript_segments_segment_index", segments.c.segment_index)
        words = Table(
            "transcript_words",
            metadata,
            Column("id", String, primary_key=True, nullable=False),
            Column("segment_id", String, ForeignKey("transcript_segments.id", ondelete="CASCADE")),
            Column("word", String),
            Column("start_time", Float),
            Column("end_time", Float),
            Column("confidence", Float),
            Column("word_index", Integer),
        )
        Index("ix_transcript_words_segment_id", words.c.segment_id)
    elif owner == "rendering":
        Table(
            "clips",
            metadata,
            Column("id", String, primary_key=True, nullable=False),
            Column("job_id", String),
            Column("category", String),
            Column("score", Integer),
            Column("start_time", Float),
            Column("end_time", Float),
            Column("reason", String),
            Column("file_path", String, nullable=True),
            Column("created_at", DateTime),
            Column("clip_length_score", Float),
            Column("hook_quality_score", Float),
            Column("dialogue_strength_score", Float),
            Column("emotional_intensity_score", Float),
            Column("redundancy_score", Float),
            Column("overall_quality_score", Float),
            Column("selection_reason", String, nullable=True),
            Column("failure_reason", String, nullable=True),
        )
    else:
        raise ValueError(f"Unknown database owner: {owner}")

    return metadata
