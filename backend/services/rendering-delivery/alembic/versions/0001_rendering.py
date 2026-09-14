from alembic import op
import sqlalchemy as sa
revision = "0001_rendering"
down_revision = None
branch_labels = None
depends_on = None
def upgrade():
    op.create_table("clips", sa.Column("id", sa.String(), primary_key=True), sa.Column("job_id", sa.String()), sa.Column("category", sa.String()), sa.Column("score", sa.Integer()), sa.Column("start_time", sa.Float()), sa.Column("end_time", sa.Float()), sa.Column("reason", sa.String()), sa.Column("file_path", sa.String()), sa.Column("created_at", sa.DateTime()), sa.Column("clip_length_score", sa.Float()), sa.Column("hook_quality_score", sa.Float()), sa.Column("dialogue_strength_score", sa.Float()), sa.Column("emotional_intensity_score", sa.Float()), sa.Column("redundancy_score", sa.Float()), sa.Column("overall_quality_score", sa.Float()), sa.Column("selection_reason", sa.String()), sa.Column("failure_reason", sa.String()))
def downgrade(): op.drop_table("clips")
