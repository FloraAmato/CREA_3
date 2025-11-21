from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str
    country: Optional[str] = None
    preferred_language: str = "en"


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    country: Optional[str] = None
    preferred_language: Optional[str] = None
    email_notifications: Optional[bool] = None


class AccessibilitySettings(BaseModel):
    high_contrast_mode: bool = False
    text_size: str = "medium"
    dyslexia_friendly_mode: bool = False
    screen_reader_mode: bool = False


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    country: Optional[str]
    preferred_language: str
    is_active: bool
    is_verified: bool
    auth_provider: str
    high_contrast_mode: bool
    text_size: str
    dyslexia_friendly_mode: bool
    screen_reader_mode: bool
    email_notifications: bool
    created_at: datetime
    last_login: Optional[datetime]

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class GoogleAuthRequest(BaseModel):
    token: str


class EmailVerificationRequest(BaseModel):
    token: str
