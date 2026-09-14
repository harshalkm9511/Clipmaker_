from alembic import op
import sqlalchemy as sa
revision = "0001_processing"
down_revision = None
branch_labels = None
depends_on = None
def upgrade():
    op.create_table("processing_jobs", sa.Column("id", sa.String(), primary_key=True), sa.Column("video_id", sa.String()), sa.Column("status", sa.String()), sa.Column("error_message", sa.String(), nullable=True), sa.Column("created_at", sa.DateTime()), sa.Column("updated_at", sa.DateTime()), sa.Column("custom_instruction", sa.String(), nullable=True))
def downgrade(): op.drop_table("processing_jobs")
