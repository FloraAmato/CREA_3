from sqlalchemy import Column, Integer, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class Preference(Base):
    """Stores a party's preference for a specific asset"""
    __tablename__ = "preferences"

    id = Column(Integer, primary_key=True, index=True)

    # Relationships
    party_id = Column(Integer, ForeignKey("parties.id"), nullable=False)
    asset_id = Column(Integer, ForeignKey("assets.id"), nullable=False)

    # Preference values
    # For point allocation: number of points allocated
    # For rating scale: rating value (1-5 or 1-10)
    value = Column(Float, nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    party = relationship("Party", back_populates="preferences")
    asset = relationship("Asset", back_populates="preferences")
