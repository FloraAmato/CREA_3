from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum as SQLEnum, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.core.database import Base


class PartyRole(enum.Enum):
    OWNER = "owner"
    HEIR = "heir"
    SPOUSE = "spouse"
    CO_OWNER = "co_owner"
    OTHER = "other"


class Party(Base):
    """Represents a party's participation in a case"""
    __tablename__ = "parties"

    id = Column(Integer, primary_key=True, index=True)

    # Relationships
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)

    # Party information
    role = Column(SQLEnum(PartyRole), nullable=True)
    relationship_description = Column(String, nullable=True)  # e.g., "sibling", "ex-spouse"

    # Status
    has_submitted_preferences = Column(Boolean, default=False)
    accepted_proposal = Column(Boolean, nullable=True)
    comments = Column(String, nullable=True)

    # Timestamps
    joined_at = Column(DateTime, default=datetime.utcnow)
    preferences_submitted_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", back_populates="parties")
    case = relationship("Case", back_populates="parties")
    preferences = relationship("Preference", back_populates="party", cascade="all, delete-orphan")
