from sqlalchemy import Column, Integer, String, Text, Float, Boolean, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.core.database import Base


class AssetType(enum.Enum):
    REAL_ESTATE = "real_estate"
    MOVABLE_GOODS = "movable_goods"
    FINANCIAL = "financial"
    VEHICLE = "vehicle"
    ART = "art"
    JEWELRY = "jewelry"
    OTHER = "other"


class Asset(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, index=True)

    # Basic information
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    asset_type = Column(SQLEnum(AssetType), nullable=False)

    # Divisibility and value
    is_divisible = Column(Boolean, default=False)
    estimated_value = Column(Float, nullable=True)

    # Additional notes
    notes = Column(Text, nullable=True)
    legal_constraints = Column(Text, nullable=True)

    # Case relationship
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    case = relationship("Case", back_populates="assets")
    preferences = relationship("Preference", back_populates="asset", cascade="all, delete-orphan")
