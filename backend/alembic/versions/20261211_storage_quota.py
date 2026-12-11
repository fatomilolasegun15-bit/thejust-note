"""Add monthly storage quotas to church workspaces.

Revision ID: 20261211_storage_quota
"""
from alembic import op
import sqlalchemy as sa

revision = "20261211_storage_quota"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "organisations",
        sa.Column("storage_plan", sa.String(length=40), nullable=False, server_default="free"),
    )
    op.add_column(
        "organisations",
        sa.Column("storage_quota_bytes", sa.Integer(), nullable=False, server_default="524288000"),
    )


def downgrade() -> None:
    op.drop_column("organisations", "storage_quota_bytes")
    op.drop_column("organisations", "storage_plan")
