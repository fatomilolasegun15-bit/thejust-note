"""initial schema and tenant RLS"""
from alembic import op
from app.db import Base
from app.models import entities  # noqa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)
    for table in ("sermons", "audio_assets", "transcripts", "sermon_notes"):
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
        op.execute(f"CREATE POLICY tenant_isolation_{table} ON {table} USING (organisation_id = NULLIF(current_setting('app.current_organisation_id', true), '')::uuid) WITH CHECK (organisation_id = NULLIF(current_setting('app.current_organisation_id', true), '')::uuid)")

def downgrade():
    for table in ("sermon_notes", "transcripts", "audio_assets", "sermons"):
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation_{table} ON {table}")
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY")
    Base.metadata.drop_all(bind=op.get_bind())
