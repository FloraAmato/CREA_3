from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SQLEnum, ForeignKey, Boolean, Float
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.core.database import Base


class CaseType(enum.Enum):
    INHERITANCE = "inheritance"
    SEPARATION = "separation"
    DIVORCE = "divorce"
    OTHER = "other"


class CaseStatus(enum.Enum):
    DRAFT = "draft"
    OPEN = "open"
    PREFERENCES_COLLECTION = "preferences_collection"
    PROPOSAL_AVAILABLE = "proposal_available"
    NEGOTIATION = "negotiation"
    RESOLVED = "resolved"
    UNRESOLVED = "unresolved"
    CLOSED = "closed"


class PreferenceMethod(enum.Enum):
    POINT_ALLOCATION = "point_allocation"
    RATING_SCALE = "rating_scale"


class Case(Base):
    __tablename__ = "cases"

    id = Column(Integer, primary_key=True, index=True)

    # Basic information
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    case_type = Column(SQLEnum(CaseType), nullable=False)
    status = Column(SQLEnum(CaseStatus), default=CaseStatus.DRAFT)

    # Location and legal context
    country = Column(String, nullable=False)  # Jurisdiction
    language = Column(String, default="en")

    # Metadata
    marital_regime = Column(String, nullable=True)
    has_minors = Column(Boolean, default=False)
    estimated_total_value = Column(Float, nullable=True)

    # Preferences configuration
    preference_method = Column(SQLEnum(PreferenceMethod), default=PreferenceMethod.POINT_ALLOCATION)
    point_budget = Column(Integer, default=100)  # For point allocation mode
    rating_scale_min = Column(Integer, default=1)  # For rating scale mode
    rating_scale_max = Column(Integer, default=5)  # For rating scale mode

    # Preferences deadline
    preferences_deadline = Column(DateTime, nullable=True)
    preferences_locked = Column(Boolean, default=False)

    # Algorithm results
    allocation_result = Column(Text, nullable=True)  # JSON string
    fairness_metrics = Column(Text, nullable=True)  # JSON string
    all_parties_accepted = Column(Boolean, nullable=True)

    # Blockchain (placeholder for future integration)
    blockchain_tx_hash = Column(String, nullable=True)

    # Ownership
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    closed_at = Column(DateTime, nullable=True)

    # Relationships
    owner = relationship("User", back_populates="owned_cases", foreign_keys=[owner_id])
    parties = relationship("Party", back_populates="case", cascade="all, delete-orphan")
    assets = relationship("Asset", back_populates="case", cascade="all, delete-orphan")
    invitations = relationship("Invitation", back_populates="case", cascade="all, delete-orphan")
    meetings = relationship("VideoMeeting", back_populates="case", cascade="all, delete-orphan")
