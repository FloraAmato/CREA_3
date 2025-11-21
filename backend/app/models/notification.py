from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.core.database import Base


class NotificationType(enum.Enum):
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


class Notification(Base):
    """Represents a notification for a user"""
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)

    # User relationship
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Notification content
    type = Column(SQLEnum(NotificationType), nullable=False)
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)

    # Related entities (optional)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=True)
    meeting_id = Column(Integer, ForeignKey("video_meetings.id"), nullable=True)

    # Status
    is_read = Column(Boolean, default=False)
    is_sent_via_email = Column(Boolean, default=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    read_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", back_populates="notifications")
