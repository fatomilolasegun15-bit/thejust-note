"""Ensure workspace storage quotas use 64-bit integers."""

from alembic import op
import sqlalchemy as sa

revision = "20261213_storage_quota_bigint"
down_revision = "20261212_trial_ai_usage"
branch_labels = None
depends_on = None


def upgrade() -> None:
    columns = {column["name"]: column for column in sa.inspect(op.get_bind()).get_columns("organisations")}
    if "storage_quota_bytes" in columns and not isinstance(columns["storage_quota_bytes"]["type"], sa.BigInteger):
        op.alter_column(
            "organisations",
            "storage_quota_bytes",
            existing_type=columns["storage_quota_bytes"]["type"],
            type_=sa.BigInteger(),
            existing_nullable=False,
        )


def downgrade() -> None:
    # Keep the wider type to avoid data loss for quotas above the 32-bit limit.
    pass
