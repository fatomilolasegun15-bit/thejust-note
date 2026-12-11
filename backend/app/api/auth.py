import re
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.entities import User, Organisation, Membership, MembershipRole
from app.schemas.auth import RegisterRequest, LoginRequest, RefreshRequest, TokenResponse, UserResponse, OrganisationResponse
from app.core.security import hash_password, verify_password, create_token, decode_token
from app.core.config import settings
from app.dependencies import get_current_user
import jwt

router = APIRouter(prefix="/auth", tags=["authentication"])

def make_slug(name: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "church"
    return base[:80]

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "An account with this email already exists")
    slug_base = make_slug(payload.organisation_name)
    slug, suffix = slug_base, 2
    while db.scalar(select(Organisation.id).where(Organisation.slug == slug)):
        slug = f"{slug_base}-{suffix}"; suffix += 1
    try:
        user = User(email=email, full_name=payload.full_name, password_hash=hash_password(payload.password))
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    trial_started_at = datetime.now(timezone.utc)
    org = Organisation(name=payload.organisation_name, slug=slug, storage_plan="launch_trial", storage_quota_bytes=5 * 1024 * 1024 * 1024, subscription_status="trialing", trial_started_at=trial_started_at, trial_ends_at=trial_started_at + timedelta(days=90))
    db.add_all([user, org]); db.flush()
    db.add(Membership(organisation_id=org.id, user_id=user.id, role=MembershipRole.owner))
    db.commit()
    return {"user": UserResponse(id=user.id, email=user.email, full_name=user.full_name), "organisation": OrganisationResponse(id=org.id, name=org.name, slug=org.slug)}

@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email.lower(), User.is_active.is_(True)))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    membership = db.scalar(select(Membership).where(Membership.user_id == user.id, Membership.organisation_id == payload.organisation_id))
    if not membership:
        raise HTTPException(403, "You do not have access to this church workspace")
    access = create_token(user.id, "access", timedelta(minutes=settings.access_token_minutes), membership.organisation_id)
    refresh = create_token(user.id, "refresh", timedelta(days=settings.refresh_token_days), membership.organisation_id)
    return TokenResponse(access_token=access, refresh_token=refresh, organisation_id=membership.organisation_id)

@router.post("/refresh", response_model=TokenResponse)
def refresh_token(payload: RefreshRequest, db: Session = Depends(get_db)):
    try:
        claims = decode_token(payload.refresh_token)
        if claims.get("type") != "refresh": raise ValueError("Wrong token type")
        from uuid import UUID
        user_id, org_id = UUID(claims["sub"]), UUID(claims["org"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise HTTPException(401, "Invalid refresh token")
    membership = db.scalar(select(Membership).where(Membership.user_id == user_id, Membership.organisation_id == org_id))
    if not membership: raise HTTPException(403, "Workspace access revoked")
    return TokenResponse(access_token=create_token(user_id, "access", timedelta(minutes=settings.access_token_minutes), org_id), refresh_token=create_token(user_id, "refresh", timedelta(days=settings.refresh_token_days), org_id), organisation_id=org_id)

@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)):
    return user
