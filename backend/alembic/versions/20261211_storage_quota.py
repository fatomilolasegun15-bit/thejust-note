"""Add monthly storage quotas to church workspaces."""
from alembic import op
import sqlalchemy as sa

revision = "20261211_storage_quota"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("organisations")}
    if "storage_plan" not in columns:
        op.add_column("organisations", sa.Column("storage_plan", sa.String(length=40), nullable=False, server_default="free"))
    if "storage_quota_bytes" not in columns:
        op.add_column("organisations", sa.Column("storage_quota_bytes", sa.BigInteger(), nullable=False, server_default="524288000"))


def downgrade() -> None:
    columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("organisations")}
    if "storage_quota_bytes" in columns:
        op.drop_column("organisations", "storage_quota_bytes")
    if "storage_plan" in columns:
        op.drop_column("organisations", "storage_plan")
