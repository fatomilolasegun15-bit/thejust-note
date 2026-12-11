"""Add launch trial and subscription status to church workspaces."""
from alembic import op
import sqlalchemy as sa

revision = "20261211_launch_trial"
down_revision = "20261211_storage_quota"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("organisations", sa.Column("subscription_status", sa.String(length=30), nullable=False, server_default="trialing"))
    op.add_column("organisations", sa.Column("trial_started_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("organisations", sa.Column("trial_ends_at", sa.DateTime(timezone=True), nullable=True))
    op.execute("UPDATE organisations SET storage_plan = 'launch_trial', storage_quota_bytes = 5368709120, trial_started_at = CURRENT_TIMESTAMP, trial_ends_at = CURRENT_TIMESTAMP + INTERVAL '90 days' WHERE trial_ends_at IS NULL")


def downgrade() -> None:
    op.drop_column("organisations", "trial_ends_at")
    op.drop_column("organisations", "trial_started_at")
    op.drop_column("organisations", "subscription_status")
