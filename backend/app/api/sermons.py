from pathlib import Path
import subprocess
from datetime import datetime, timezone
from uuid import UUID, uuid4
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select, desc, func
from sqlalchemy.orm import Session
from app.db import get_db
from app.dependencies import TenantContext, get_current_tenant
from app.models.entities import AudioAsset, Sermon, SermonStatus, Transcript, SermonNote, MembershipRole, Organisation
from app.core.config import settings
from app.schemas.sermon import SermonCreate, SermonUpdate
from app.services.note_generation import generate_notes

router = APIRouter(prefix="/sermons", tags=["sermons"])

PLAN_CATALOG = [
    {"id": "starter", "name": "Starter", "price_ngn": 12500, "billing_period": "monthly", "storage_gb": 5, "transcription_hours": 5, "features": ["AI sermon notes", "Sermon library", "Manual editing"]},
    {"id": "church", "name": "Church", "price_ngn": 29500, "billing_period": "monthly", "storage_gb": 25, "transcription_hours": 20, "features": ["Everything in Starter", "Team collaboration", "Review and approval workflow"]},
    {"id": "ministry_plus", "name": "Ministry Plus", "price_ngn": 69500, "billing_period": "monthly", "storage_gb": 100, "transcription_hours": 60, "features": ["Everything in Church", "Advanced team management", "Priority support"]},
    {"id": "enterprise", "name": "Enterprise", "price_ngn": None, "billing_period": "custom", "storage_gb": None, "transcription_hours": None, "features": ["Multiple branches", "Custom storage and usage", "Dedicated support"]},
]


def refresh_ai_usage_period(organisation: Organisation, now: datetime) -> None:
    period_start = organisation.ai_usage_period_started_at or organisation.trial_started_at or now
    if (now - period_start).days >= 30:
        organisation.ai_usage_period_started_at = now
        organisation.ai_transcription_seconds_used = 0
        organisation.ai_note_generations_used = 0
    elif organisation.ai_usage_period_started_at is None:
        organisation.ai_usage_period_started_at = period_start


def require_workspace_entitlement(organisation: Organisation, now: datetime) -> tuple[int | None, int | None]:
    if organisation.subscription_status == "trialing":
        if not organisation.trial_ends_at or organisation.trial_ends_at <= now:
            raise HTTPException(402, "Your free trial has ended. Choose a plan to continue.")
        return 5 * 60 * 60, 20

    if organisation.subscription_status != "active":
        raise HTTPException(402, "An active subscription is required to continue.")

    plan_limits = {
        "starter": (5 * 60 * 60, None),
        "church": (20 * 60 * 60, None),
        "ministry_plus": (60 * 60 * 60, None),
        "enterprise": (None, None),
    }
    limits = plan_limits.get(organisation.storage_plan)
    if limits is None:
        raise HTTPException(402, "Your workspace plan is not active. Contact support.")
    return limits


@router.get("/plans")
def list_plans():
    return {"currency": "NGN", "plans": PLAN_CATALOG, "launch_trial": {"duration_days": 90, "storage_gb": 5, "transcription_hours_per_month": 5, "ai_note_generations_per_month": 20}}

@router.get("/storage/usage")
def get_storage_usage(ctx: TenantContext = Depends(get_current_tenant), db: Session = Depends(get_db)):
    organisation = db.scalar(select(Organisation).where(Organisation.id == ctx.organisation_id))
    if not organisation:
        raise HTTPException(404, "Church workspace not found")
    now = datetime.now(timezone.utc)
    refresh_ai_usage_period(organisation, now)
    db.commit()
    if organisation.subscription_status == "trialing":
        transcription_limit, note_limit = 18000, 20
    elif organisation.subscription_status == "active":
        plan_limits = {"starter": (18000, None), "church": (72000, None), "ministry_plus": (216000, None), "enterprise": (None, None)}
        transcription_limit, note_limit = plan_limits.get(organisation.storage_plan, (None, None))
    else:
        transcription_limit, note_limit = None, None
    used = db.scalar(select(func.coalesce(func.sum(AudioAsset.size_bytes), 0)).where(AudioAsset.organisation_id == ctx.organisation_id)) or 0
    trial_active = organisation.subscription_status == "trialing" and bool(organisation.trial_ends_at and organisation.trial_ends_at > now)
    return {
        "plan": organisation.storage_plan,
        "subscription_status": organisation.subscription_status,
        "trial_started_at": organisation.trial_started_at,
        "trial_ends_at": organisation.trial_ends_at,
        "trial_days_remaining": max((organisation.trial_ends_at - now).days, 0) if trial_active else 0,
        "trial_active": trial_active,
        "storage_used_bytes": used,
        "storage_quota_bytes": organisation.storage_quota_bytes,
        "storage_remaining_bytes": max(organisation.storage_quota_bytes - used, 0),
        "usage_percent": round((used / organisation.storage_quota_bytes) * 100, 1) if organisation.storage_quota_bytes else 0,
        "ai_usage": {"transcription_seconds_used": organisation.ai_transcription_seconds_used, "transcription_seconds_limit": transcription_limit, "transcription_seconds_remaining": max(transcription_limit - organisation.ai_transcription_seconds_used, 0) if transcription_limit is not None else None, "note_generations_used": organisation.ai_note_generations_used, "note_generations_limit": note_limit, "note_generations_remaining": max(note_limit - organisation.ai_note_generations_used, 0) if note_limit is not None else None, "period_started_at": organisation.ai_usage_period_started_at},
        "plans": PLAN_CATALOG,
    }

@router.post("", status_code=status.HTTP_201_CREATED)
def create_sermon(payload: SermonCreate, ctx: TenantContext = Depends(get_current_tenant), db: Session = Depends(get_db)):
    if ctx.role == MembershipRole.member:
        raise HTTPException(403, "Your role cannot create sermons")
    sermon = Sermon(organisation_id=ctx.organisation_id, created_by=ctx.user.id, **payload.model_dump())
    db.add(sermon); db.commit(); db.refresh(sermon)
    return sermon_payload(sermon)


@router.post("/{sermon_id}/audio", status_code=status.HTTP_201_CREATED)
async def upload_sermon_audio(
    sermon_id: UUID,
    file: UploadFile = File(...),
    ctx: TenantContext = Depends(get_current_tenant),
    db: Session = Depends(get_db),
):
    sermon = get_scoped_sermon(sermon_id, ctx, db)
    if ctx.role == MembershipRole.member:
        raise HTTPException(403, "Your role cannot upload sermon audio")

    # Lock the workspace row so simultaneous uploads cannot exceed its quota.
    organisation = db.scalar(
        select(Organisation)
        .where(Organisation.id == ctx.organisation_id)
        .with_for_update()
    )
    if not organisation:
        raise HTTPException(404, "Church workspace not found")
    require_workspace_entitlement(organisation, datetime.now(timezone.utc))

    allowed = {
        ".mp3": "audio/mpeg",
        ".wav": "audio/wav",
        ".m4a": "audio/mp4",
        ".mp4": "video/mp4",
        ".webm": "audio/webm",
    }
    original_name = Path(file.filename or "").name
    extension = Path(original_name).suffix.lower()
    if extension not in allowed:
        raise HTTPException(415, "Supported formats are MP3, WAV, M4A, MP4 and WEBM")

    accepted_types = {
        "audio/mpeg", "audio/mp3", "audio/wav", "audio/x-wav",
        "audio/mp4", "video/mp4", "audio/webm", "video/webm",
        "application/octet-stream",
    }
    if (file.content_type or "").lower() not in accepted_types:
        raise HTTPException(415, "Unsupported audio file content type")

    storage_dir = Path(settings.upload_dir).resolve()
    storage_dir.mkdir(parents=True, exist_ok=True)
    destination = storage_dir / f"{uuid4().hex}{extension}"
    total_bytes = 0
    header = b""

    try:
        with destination.open("wb") as output:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                total_bytes += len(chunk)
                if total_bytes > settings.max_upload_bytes:
                    raise HTTPException(413, "Audio file exceeds the 500 MB upload limit")
                if len(header) < 16:
                    header += chunk[:16 - len(header)]
                output.write(chunk)

        valid_signature = (
            (extension == ".wav" and header.startswith(b"RIFF") and header[8:12] == b"WAVE")
            or (extension == ".mp3" and (header.startswith(b"ID3") or (len(header) > 1 and header[0] == 0xFF and header[1] & 0xE0 == 0xE0)))
            or (extension in {".m4a", ".mp4"} and len(header) >= 8 and header[4:8] == b"ftyp")
            or (extension == ".webm" and header.startswith(bytes.fromhex("1A45DFA3")))
        )
        if not valid_signature:
            raise HTTPException(415, "The file content does not match its extension")
        if total_bytes == 0:
            raise HTTPException(400, "The uploaded file is empty")

        used_bytes = db.scalar(
            select(func.coalesce(func.sum(AudioAsset.size_bytes), 0))
            .where(AudioAsset.organisation_id == ctx.organisation_id)
        ) or 0
        if used_bytes + total_bytes > organisation.storage_quota_bytes:
            remaining = max(organisation.storage_quota_bytes - used_bytes, 0)
            raise HTTPException(
                413,
                detail={
                    "message": "Your church workspace has reached its storage limit. Upgrade your monthly plan to upload more audio.",
                    "storage_used_bytes": used_bytes,
                    "storage_quota_bytes": organisation.storage_quota_bytes,
                    "remaining_bytes": remaining,
                    "storage_plan": organisation.storage_plan,
                },
            )

        probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(destination)], check=True, capture_output=True, text=True, timeout=60)
        duration_seconds = max(1, int(float(probe.stdout.strip())))

        asset = AudioAsset(
            organisation_id=ctx.organisation_id,
            sermon_id=sermon.id,
            storage_key=destination.name,
            original_filename=original_name[:255],
            content_type=allowed[extension],
            size_bytes=total_bytes,
            duration_seconds=duration_seconds,
        )
        db.add(asset)
        sermon.status = SermonStatus.uploaded
        db.commit()
        db.refresh(asset)
        return {
            "id": str(asset.id),
            "sermon_id": str(sermon.id),
            "filename": asset.original_filename,
            "content_type": asset.content_type,
            "size_bytes": asset.size_bytes,
            "duration_seconds": asset.duration_seconds,
            "status": sermon.status.value,
        }
    except Exception:
        db.rollback()
        destination.unlink(missing_ok=True)
        raise
    finally:
        await file.close()


@router.post("/{sermon_id}/transcribe", status_code=status.HTTP_202_ACCEPTED)
def transcribe_sermon_audio(
    sermon_id: UUID,
    ctx: TenantContext = Depends(get_current_tenant),
    db: Session = Depends(get_db),
):
    sermon = get_scoped_sermon(sermon_id, ctx, db)
    if ctx.role == MembershipRole.member:
        raise HTTPException(403, "Your role cannot transcribe sermon audio")

    asset = db.scalar(
        select(AudioAsset)
        .where(
            AudioAsset.sermon_id == sermon.id,
            AudioAsset.organisation_id == ctx.organisation_id,
        )
        .order_by(desc(AudioAsset.created_at))
    )
    if not asset:
        raise HTTPException(409, "Upload an audio recording before transcription")

    storage_dir = Path(settings.upload_dir).resolve()
    source = (storage_dir / asset.storage_key).resolve()
    if source.parent != storage_dir or not source.is_file():
        raise HTTPException(404, "The stored audio file is unavailable")
    if not asset.duration_seconds:
        probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(source)], check=True, capture_output=True, text=True, timeout=60)
        asset.duration_seconds = max(1, int(float(probe.stdout.strip())))
        db.commit()
    if sermon.status == SermonStatus.transcribing:
        raise HTTPException(409, "Transcription is already in progress")

    organisation = db.scalar(select(Organisation).where(Organisation.id == ctx.organisation_id).with_for_update())
    now = datetime.now(timezone.utc)
    refresh_ai_usage_period(organisation, now)
    limit_seconds, _ = require_workspace_entitlement(organisation, now)
    if limit_seconds is not None and organisation.ai_transcription_seconds_used + asset.duration_seconds > limit_seconds:
        raise HTTPException(429, detail={"message": "Your monthly transcription allowance is used up.", "used_seconds": organisation.ai_transcription_seconds_used, "limit_seconds": limit_seconds, "remaining_seconds": max(limit_seconds - organisation.ai_transcription_seconds_used, 0)})
    organisation.ai_transcription_seconds_used += asset.duration_seconds
    sermon.status = SermonStatus.transcribing
    db.commit()

    from app.tasks.transcription import transcribe_sermon_task
    try:
        job = transcribe_sermon_task.delay(
            str(ctx.organisation_id), str(sermon.id), str(asset.id), asset.duration_seconds
        )
    except Exception as exc:
        sermon.status = SermonStatus.uploaded
        organisation.ai_transcription_seconds_used = max(0, organisation.ai_transcription_seconds_used - asset.duration_seconds)
        db.commit()
        raise HTTPException(503, "The transcription queue is unavailable") from exc

    return {"task_id": job.id, "sermon_id": str(sermon.id), "status": sermon.status.value}


@router.get("/{sermon_id}/transcription-status")
def get_transcription_status(
    sermon_id: UUID,
    ctx: TenantContext = Depends(get_current_tenant),
    db: Session = Depends(get_db),
):
    sermon = get_scoped_sermon(sermon_id, ctx, db)
    latest = db.scalar(
        select(Transcript)
        .where(
            Transcript.sermon_id == sermon.id,
            Transcript.organisation_id == ctx.organisation_id,
        )
        .order_by(desc(Transcript.version))
    )
    return {
        "sermon_id": str(sermon.id),
        "status": sermon.status.value,
        "transcript": ({
            "id": str(latest.id),
            "version": latest.version,
            "language": latest.language,
            "full_text": latest.full_text,
            "segments": latest.segments,
        } if latest else None),
    }

@router.get("")
def list_sermons(ctx: TenantContext = Depends(get_current_tenant), db: Session = Depends(get_db)):
    rows = db.scalars(select(Sermon).where(Sermon.organisation_id == ctx.organisation_id).order_by(desc(Sermon.created_at))).all()
    return [sermon_payload(row) for row in rows]

@router.get("/{sermon_id}")
def get_sermon(sermon_id: UUID, ctx: TenantContext = Depends(get_current_tenant), db: Session = Depends(get_db)):
    sermon = get_scoped_sermon(sermon_id, ctx, db)
    return sermon_payload(sermon)

@router.patch("/{sermon_id}")
def update_sermon(sermon_id: UUID, payload: SermonUpdate, ctx: TenantContext = Depends(get_current_tenant), db: Session = Depends(get_db)):
    sermon = get_scoped_sermon(sermon_id, ctx, db)
    for key, value in payload.model_dump(exclude_unset=True).items(): setattr(sermon, key, value)
    db.commit(); db.refresh(sermon)
    return sermon_payload(sermon)

@router.post("/{sermon_id}/transcript", status_code=201)
def save_transcript(sermon_id: UUID, payload: dict, ctx: TenantContext = Depends(get_current_tenant), db: Session = Depends(get_db)):
    sermon = get_scoped_sermon(sermon_id, ctx, db)
    if ctx.role == MembershipRole.member:
        raise HTTPException(403, "Your role cannot add transcripts")
    full_text = str(payload.get("full_text", "")).strip()
    if not full_text: raise HTTPException(422, "full_text is required")
    previous = db.scalar(select(Transcript).where(Transcript.sermon_id == sermon.id, Transcript.organisation_id == ctx.organisation_id).order_by(desc(Transcript.version)))
    transcript = Transcript(organisation_id=ctx.organisation_id, sermon_id=sermon.id, version=(previous.version + 1 if previous else 1), full_text=full_text, segments=payload.get("segments", []), language=payload.get("language"), provider=payload.get("provider", "manual"))
    sermon.status = SermonStatus.transcribed
    db.add(transcript); db.commit(); db.refresh(transcript)
    return {"id": str(transcript.id), "version": transcript.version, "full_text": transcript.full_text}

@router.post("/{sermon_id}/generate-notes", status_code=202)
async def create_notes(sermon_id: UUID, ctx: TenantContext = Depends(get_current_tenant), db: Session = Depends(get_db)):
    sermon = get_scoped_sermon(sermon_id, ctx, db)
    if ctx.role == MembershipRole.member:
        raise HTTPException(403, "Your role cannot generate sermon notes")
    transcript = db.scalar(select(Transcript).where(Transcript.sermon_id == sermon.id, Transcript.organisation_id == ctx.organisation_id).order_by(desc(Transcript.version)))
    if not transcript: raise HTTPException(409, "Add a transcript before generating notes")
    organisation = db.scalar(select(Organisation).where(Organisation.id == ctx.organisation_id).with_for_update())
    now = datetime.now(timezone.utc)
    refresh_ai_usage_period(organisation, now)
    _, note_limit = require_workspace_entitlement(organisation, now)
    if note_limit is not None and organisation.ai_note_generations_used >= note_limit:
        raise HTTPException(429, detail={"message": "Your monthly AI note allowance is used up.", "used": organisation.ai_note_generations_used, "limit": note_limit, "remaining": 0})
    organisation.ai_note_generations_used += 1
    sermon.status = SermonStatus.generating; db.commit()
    try:
        generated = await generate_notes(transcript.full_text)
    except Exception as exc:
        sermon.status = SermonStatus.failed; organisation.ai_note_generations_used = max(0, organisation.ai_note_generations_used - 1); db.commit()
        raise HTTPException(502, f"AI note generation failed: {str(exc)}")
    prior = db.scalar(select(SermonNote).where(SermonNote.sermon_id == sermon.id, SermonNote.organisation_id == ctx.organisation_id).order_by(desc(SermonNote.version)))
    note = SermonNote(organisation_id=ctx.organisation_id, sermon_id=sermon.id, version=(prior.version + 1 if prior else 1), content_json=generated.model_dump(mode="json"), created_by=ctx.user.id)
    sermon.status = SermonStatus.ready_for_review
    db.add(note); db.commit(); db.refresh(note)
    return {"note_id": str(note.id), "version": note.version, "content": note.content_json}

@router.put("/{sermon_id}/notes/{note_id}")
def save_edited_note(sermon_id: UUID, note_id: UUID, payload: dict, ctx: TenantContext = Depends(get_current_tenant), db: Session = Depends(get_db)):
    sermon = get_scoped_sermon(sermon_id, ctx, db)
    if ctx.role not in {MembershipRole.owner, MembershipRole.admin, MembershipRole.pastor, MembershipRole.editor}:
        raise HTTPException(403, "Your role cannot edit sermon notes")
    note = db.scalar(select(SermonNote).where(SermonNote.id == note_id, SermonNote.sermon_id == sermon.id, SermonNote.organisation_id == ctx.organisation_id))
    if not note: raise HTTPException(404, "Sermon note not found")
    note.editor_json = payload.get("editor_json")
    note.is_approved = False
    db.commit()
    return {"id": str(note.id), "saved": True, "is_approved": False}

def get_scoped_sermon(sermon_id: UUID, ctx: TenantContext, db: Session) -> Sermon:
    sermon = db.scalar(select(Sermon).where(Sermon.id == sermon_id, Sermon.organisation_id == ctx.organisation_id))
    if not sermon: raise HTTPException(404, "Sermon not found")
    return sermon

def sermon_payload(sermon: Sermon):
    return {"id": str(sermon.id), "organisation_id": str(sermon.organisation_id), "title": sermon.title, "preacher_name": sermon.preacher_name, "sermon_date": sermon.sermon_date, "primary_scripture": sermon.primary_scripture, "description": sermon.description, "status": sermon.status.value, "created_at": sermon.created_at}
