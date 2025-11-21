from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum


class PartyRoleEnum(str, Enum):
    OWNER = "owner"
    HEIR = "heir"
    SPOUSE = "spouse"
    CO_OWNER = "co_owner"
    OTHER = "other"


class PartyResponse(BaseModel):
    id: int
    user_id: int
    case_id: int
    role: Optional[str]
    relationship_description: Optional[str]
    has_submitted_preferences: bool
    accepted_proposal: Optional[bool]
    comments: Optional[str]
    joined_at: datetime
    preferences_submitted_at: Optional[datetime]

    class Config:
        from_attributes = True


class PartyUpdate(BaseModel):
    role: Optional[PartyRoleEnum] = None
    relationship_description: Optional[str] = None
    accepted_proposal: Optional[bool] = None
    comments: Optional[str] = None
