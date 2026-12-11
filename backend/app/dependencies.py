from dataclasses import dataclass
from uuid import UUID
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db import get_db, set_tenant_context
from app.models.entities import User, Membership, MembershipRole
from app.core.security import decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

@dataclass
class TenantContext:
    user: User
    organisation_id: UUID
    role: MembershipRole

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_error = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials", headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = decode_token(token)
        if payload.get("type") != "access": raise credentials_error
        user_id = UUID(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise credentials_error
    user = db.scalar(select(User).where(User.id == user_id, User.is_active.is_(True)))
    if not user: raise credentials_error
    return user

def get_tenant_context(organisation_id: UUID, user: User, db: Session) -> TenantContext:
    membership = db.scalar(select(Membership).where(Membership.organisation_id == organisation_id, Membership.user_id == user.id))
    if not membership and not user.is_platform_admin:
        raise HTTPException(status_code=403, detail="You do not belong to this organisation")
    if membership is None:
        # Platform admins still need an explicit tenant context for tenant-scoped access.
        raise HTTPException(status_code=403, detail="Platform admin access must use an assigned organisation membership")
    set_tenant_context(db, str(organisation_id))
    return TenantContext(user=user, organisation_id=organisation_id, role=membership.role)

def get_current_tenant(token: str = Depends(oauth2_scheme), user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> TenantContext:
    try:
        payload = decode_token(token)
        if payload.get("type") != "access" or not payload.get("org"):
            raise ValueError("Missing workspace claim")
        organisation_id = UUID(payload["org"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise HTTPException(status_code=401, detail="Token does not identify a workspace")
    return get_tenant_context(organisation_id, user, db)
