from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.core.database import Base


class AuthProvider(enum.Enum):
    LOCAL = "local"
    GOOGLE = "google"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=True)  # Nullable for OAuth users
    full_name = Column(String, nullable=False)
    country = Column(String, nullable=True)
    preferred_language = Column(String, default="en")

    # Authentication
    auth_provider = Column(SQLEnum(AuthProvider), default=AuthProvider.LOCAL)
    oauth_id = Column(String, nullable=True, unique=True)  # External provider ID

    # Account status
    is_active = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    email_verification_token = Column(String, nullable=True)

    # Accessibility settings
    high_contrast_mode = Column(Boolean, default=False)
    text_size = Column(String, default="medium")  # small, medium, large, extra-large
    dyslexia_friendly_mode = Column(Boolean, default=False)
    screen_reader_mode = Column(Boolean, default=False)

    # Notification preferences
    email_notifications = Column(Boolean, default=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)

    # Relationships
    owned_cases = relationship("Case", back_populates="owner", foreign_keys="Case.owner_id")
    parties = relationship("Party", back_populates="user")
    notifications = relationship("Notification", back_populates="user")
    meeting_participations = relationship("MeetingParticipant", back_populates="user")
