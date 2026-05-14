from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class LearnerCreateSchema(BaseModel):
    email: EmailStr
    password: str
    name: str


class LearnerUpdateSchema(BaseModel):
    name: Optional[str] = None
    display_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    timezone: Optional[str] = None
    preferred_language: Optional[str] = None


class LearnerLoginSchema(BaseModel):
    email: EmailStr
    password: str


class TokenResponseSchema(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
