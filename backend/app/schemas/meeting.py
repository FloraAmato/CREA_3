from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class MeetingStatusEnum(str, Enum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class ParticipantResponseEnum(str, Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    MAYBE = "maybe"


class MeetingCreate(BaseModel):
    case_id: int
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    agenda: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    duration_minutes: int = 60


class MeetingUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    agenda: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    duration_minutes: Optional[int] = None
    status: Optional[MeetingStatusEnum] = None


class ParticipantResponse(BaseModel):
    id: int
    user_id: int
    response: str
    joined_at: Optional[datetime]
    left_at: Optional[datetime]

    class Config:
        from_attributes = True


class MeetingResponse(BaseModel):
    id: int
    case_id: int
    title: str
    description: Optional[str]
    agenda: Optional[str]
    scheduled_at: Optional[datetime]
    duration_minutes: int
    room_name: str
    status: str
    created_by_id: int
    created_at: datetime
    started_at: Optional[datetime]
    ended_at: Optional[datetime]
    participants: List[ParticipantResponse] = []

    class Config:
        from_attributes = True


class UpdateParticipantResponse(BaseModel):
    response: ParticipantResponseEnum
