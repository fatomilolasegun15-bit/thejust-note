import asyncio
from pathlib import Path
from uuid import UUID

from sqlalchemy import desc, select, text

from app.celery_app import celery_app
from app.core.config import settings
from app.db import SessionLocal, set_tenant_context
from app.models.entities import AudioAsset, Sermon, SermonStatus, Transcript
from app.services.transcription import transcribe_audio


@celery_app.task(name="thejustnote.transcribe_sermon")
def transcribe_sermon_task(organisation_id: str, sermon_id: str, asset_id: str, duration_seconds: int = 0) -> dict:
    db = SessionLocal()
    try:
        set_tenant_context(db, organisation_id)
        organisation_uuid = UUID(organisation_id)
        sermon_uuid = UUID(sermon_id)
        asset_uuid = UUID(asset_id)

        sermon = db.scalar(
            select(Sermon).where(
                Sermon.id == sermon_uuid,
                Sermon.organisation_id == organisation_uuid,
            )
        )
        asset = db.scalar(
            select(AudioAsset).where(
                AudioAsset.id == asset_uuid,
                AudioAsset.sermon_id == sermon_uuid,
                AudioAsset.organisation_id == organisation_uuid,
            )
        )
        if sermon is None or asset is None:
            raise RuntimeError("Sermon audio was not found in the requested workspace")

        upload_dir = Path(settings.upload_dir).resolve()
        source = (upload_dir / asset.storage_key).resolve()
        if source.parent != upload_dir or not source.is_file():
            raise RuntimeError("The stored audio file is unavailable")

        sermon.status = SermonStatus.transcribing
        db.commit()

        result = asyncio.run(transcribe_audio(source))
        previous = db.scalar(
            select(Transcript)
            .where(
                Transcript.sermon_id == sermon_uuid,
                Transcript.organisation_id == organisation_uuid,
            )
            .order_by(desc(Transcript.version))
        )
        transcript = Transcript(
            organisation_id=organisation_uuid,
            sermon_id=sermon_uuid,
            version=(previous.version + 1 if previous else 1),
            full_text=result["full_text"],
            segments=result["segments"],
            language=result["language"],
            provider=settings.transcription_model,
        )
        db.add(transcript)
        sermon.status = SermonStatus.transcribed
        db.commit()
        db.refresh(transcript)
        return {
            "transcript_id": str(transcript.id),
            "sermon_id": str(sermon_uuid),
            "status": sermon.status.value,
        }
    except Exception:
        db.rollback()
        try:
            set_tenant_context(db, organisation_id)
            sermon = db.scalar(
                select(Sermon).where(
                    Sermon.id == UUID(sermon_id),
                    Sermon.organisation_id == UUID(organisation_id),
                )
            )
            if sermon is not None:
                sermon.status = SermonStatus.failed
                from app.models.entities import Organisation
                organisation = db.scalar(select(Organisation).where(Organisation.id == UUID(organisation_id)).with_for_update())
                if organisation is not None:
                    organisation.ai_transcription_seconds_used = max(0, organisation.ai_transcription_seconds_used - duration_seconds)
                db.commit()
        except Exception:
            db.rollback()
        raise
    finally:
        try:
            db.execute(text("RESET app.current_organisation_id"))
            db.commit()
        except Exception:
            db.rollback()
        db.close()
