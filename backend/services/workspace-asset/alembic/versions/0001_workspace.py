from alembic import op
import sqlalchemy as sa
revision = "0001_workspace"
down_revision = None
branch_labels = None
depends_on = None
def upgrade():
    op.create_table("projects", sa.Column("id", sa.String(), primary_key=True), sa.Column("name", sa.String()), sa.Column("user_id", sa.String()), sa.Column("created_at", sa.DateTime()))
    op.create_index("ix_projects_name", "projects", ["name"])
    op.create_table("videos", sa.Column("id", sa.String(), primary_key=True), sa.Column("filename", sa.String()), sa.Column("file_path", sa.String()), sa.Column("project_id", sa.String(), nullable=True), sa.Column("uploaded_at", sa.DateTime()))
def downgrade():
    op.drop_table("videos")
    op.drop_index("ix_projects_name", table_name="projects")
    op.drop_table("projects")
