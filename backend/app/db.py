from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker, Session
from app.core.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        try:
            db.execute(text("RESET app.current_organisation_id"))
            db.commit()
        except Exception:
            db.rollback()
            try:
                db.execute(text("RESET app.current_organisation_id"))
                db.commit()
            except Exception:
                db.rollback()
        db.close()

def set_tenant_context(db: Session, organisation_id: str) -> None:
    # PostgreSQL RLS reads this transaction-local setting. Application queries
    # are also explicitly tenant-scoped as defence in depth.
    db.execute(text("SELECT set_config('app.current_organisation_id', :org_id, false)"), {"org_id": organisation_id})
