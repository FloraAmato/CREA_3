from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum


class NotificationTypeEnum(str, Enum):
    CASE_INVITATION = "case_invitation"
    ASSET_UPDATED = "asset_updated"
    PREFERENCES_REMINDER = "preferences_reminder"
    PROPOSAL_READY = "proposal_ready"
    PARTY_ACCEPTED = "party_accepted"
    PARTY_REJECTED = "party_rejected"
    MEETING_SCHEDULED = "meeting_scheduled"
    MEETING_STARTING = "meeting_starting"
    CASE_STATUS_CHANGED = "case_status_changed"
    GENERAL = "general"


class NotificationResponse(BaseModel):
    id: int
    user_id: int
    type: str
    title: str
    message: str
    case_id: Optional[int]
    meeting_id: Optional[int]
    is_read: bool
    is_sent_via_email: bool
    created_at: datetime
    read_at: Optional[datetime]

    class Config:
        from_attributes = True
