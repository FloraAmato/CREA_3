from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum as SQLEnum, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, timedelta
import enum

from app.core.database import Base
from app.core.config import settings


class InvitationStatus(enum.Enum):
    PENDING = "pending"
    SENT = "sent"
    ACCEPTED = "accepted"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


class Invitation(Base):
    """Represents an invitation to join a case"""
    __tablename__ = "invitations"

    id = Column(Integer, primary_key=True, index=True)

    # Case relationship
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)

    # Invitee information
    email = Column(String, nullable=False)
    name = Column(String, nullable=True)

    # Invitation details
    token = Column(String, unique=True, nullable=False, index=True)
    status = Column(SQLEnum(InvitationStatus), default=InvitationStatus.PENDING)

    # Invitation metadata
    invited_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    sent_at = Column(DateTime, nullable=True)
    accepted_at = Column(DateTime, nullable=True)
    expires_at = Column(
        DateTime,
        default=lambda: datetime.utcnow() + timedelta(days=settings.INVITATION_EXPIRE_DAYS)
    )

    # Relationships
    case = relationship("Case", back_populates="invitations")
    invited_by = relationship("User", foreign_keys=[invited_by_id])

    @property
    def is_expired(self) -> bool:
        """Check if invitation has expired"""
        return datetime.utcnow() > self.expires_at
