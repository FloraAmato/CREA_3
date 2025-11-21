from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from enum import Enum


class InvitationStatusEnum(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    ACCEPTED = "accepted"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


class InvitationCreate(BaseModel):
    case_id: int
    email: EmailStr
    name: Optional[str] = None


class InvitationResponse(BaseModel):
    id: int
    case_id: int
    email: str
    name: Optional[str]
    token: str
    status: str
    created_at: datetime
    sent_at: Optional[datetime]
    accepted_at: Optional[datetime]
    expires_at: datetime

    class Config:
        from_attributes = True


class AcceptInvitationRequest(BaseModel):
    token: str
