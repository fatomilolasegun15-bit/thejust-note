from pydantic import BaseModel, EmailStr, Field
from uuid import UUID

class RegisterRequest(BaseModel):
    organisation_name: str = Field(min_length=2, max_length=180)
    full_name: str = Field(min_length=2, max_length=180)
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    organisation_id: UUID

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    organisation_id: UUID

class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    full_name: str

class OrganisationResponse(BaseModel):
    id: UUID
    name: str
    slug: str


class RefreshRequest(BaseModel):
    refresh_token: str
