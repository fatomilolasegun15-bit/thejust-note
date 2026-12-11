"""Track monthly AI usage for launch trials."""
from alembic import op
import sqlalchemy as sa

revision = "20261212_trial_ai_usage"
down_revision = "20261211_launch_trial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("organisations")}
    additions = [
        sa.Column("ai_usage_period_started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ai_transcription_seconds_used", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("ai_note_generations_used", sa.Integer(), nullable=False, server_default="0"),
    ]
    for column in additions:
        if column.name not in columns:
            op.add_column("organisations", column)
    audio_columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("audio_assets")}
    if "duration_seconds" not in audio_columns:
        op.add_column("audio_assets", sa.Column("duration_seconds", sa.Integer(), nullable=False, server_default="0"))


def downgrade() -> None:
    op.drop_column("audio_assets", "duration_seconds")
    op.drop_column("organisations", "ai_note_generations_used")
    op.drop_column("organisations", "ai_transcription_seconds_used")
    op.drop_column("organisations", "ai_usage_period_started_at")
