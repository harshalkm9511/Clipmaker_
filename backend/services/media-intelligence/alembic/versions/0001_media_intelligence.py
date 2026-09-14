from alembic import op
import sqlalchemy as sa
revision = "0001_media_intelligence"
down_revision = None
branch_labels = None
depends_on = None
def upgrade():
    op.create_table("transcripts", sa.Column("id", sa.String(), primary_key=True), sa.Column("video_id", sa.String(), nullable=True), sa.Column("language", sa.String()), sa.Column("full_text", sa.String()), sa.Column("duration", sa.Float()), sa.Column("created_at", sa.DateTime()))
    op.create_index("ix_transcripts_video_id", "transcripts", ["video_id"], unique=True)
    op.create_table("transcript_segments", sa.Column("id", sa.String(), primary_key=True), sa.Column("transcript_id", sa.String()), sa.Column("start_time", sa.Float()), sa.Column("end_time", sa.Float()), sa.Column("text", sa.String()), sa.Column("avg_confidence", sa.Float()), sa.Column("speaker", sa.String()), sa.Column("segment_index", sa.Integer()))
    op.create_index("ix_transcript_segments_transcript_id", "transcript_segments", ["transcript_id"])
    op.create_index("ix_transcript_segments_start_time", "transcript_segments", ["start_time"])
    op.create_index("ix_transcript_segments_segment_index", "transcript_segments", ["segment_index"])
    op.create_table("transcript_words", sa.Column("id", sa.String(), primary_key=True), sa.Column("segment_id", sa.String()), sa.Column("word", sa.String()), sa.Column("start_time", sa.Float()), sa.Column("end_time", sa.Float()), sa.Column("confidence", sa.Float()), sa.Column("word_index", sa.Integer()))
    op.create_index("ix_transcript_words_segment_id", "transcript_words", ["segment_id"])
def downgrade():
    op.drop_index("ix_transcript_words_segment_id", table_name="transcript_words")
    op.drop_table("transcript_words")
    op.drop_index("ix_transcript_segments_segment_index", table_name="transcript_segments")
    op.drop_index("ix_transcript_segments_start_time", table_name="transcript_segments")
    op.drop_index("ix_transcript_segments_transcript_id", table_name="transcript_segments")
    op.drop_table("transcript_segments")
    op.drop_index("ix_transcripts_video_id", table_name="transcripts")
    op.drop_table("transcripts")
