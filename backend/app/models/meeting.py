from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum as SQLEnum, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.core.database import Base


class MeetingStatus(enum.Enum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class VideoMeeting(Base):
    """Represents a video meeting for a case"""
    __tablename__ = "video_meetings"

    id = Column(Integer, primary_key=True, index=True)

    # Case relationship
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)

    # Meeting details
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    agenda = Column(Text, nullable=True)

    # Scheduling
    scheduled_at = Column(DateTime, nullable=True)  # Null for instant meetings
    duration_minutes = Column(Integer, default=60)

    # Jitsi room
    room_name = Column(String, unique=True, nullable=False)  # Unique room identifier

    # Status
    status = Column(SQLEnum(MeetingStatus), default=MeetingStatus.SCHEDULED)

    # Created by
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    ended_at = Column(DateTime, nullable=True)

    # Relationships
    case = relationship("Case", back_populates="meetings")
    created_by = relationship("User", foreign_keys=[created_by_id])
    participants = relationship("MeetingParticipant", back_populates="meeting", cascade="all, delete-orphan")


class ParticipantResponse(enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    MAYBE = "maybe"


class MeetingParticipant(Base):
    """Tracks participants in a video meeting"""
    __tablename__ = "meeting_participants"

    id = Column(Integer, primary_key=True, index=True)

    # Relationships
    meeting_id = Column(Integer, ForeignKey("video_meetings.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Response
    response = Column(SQLEnum(ParticipantResponse), default=ParticipantResponse.PENDING)

    # Attendance
    joined_at = Column(DateTime, nullable=True)
    left_at = Column(DateTime, nullable=True)

    # Relationships
    meeting = relationship("VideoMeeting", back_populates="participants")
    user = relationship("User", back_populates="meeting_participations")
