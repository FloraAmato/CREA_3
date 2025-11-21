from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SQLEnum, Float
from datetime import datetime
import enum

from app.core.database import Base


class ProfessionalType(enum.Enum):
    LAWYER = "lawyer"
    MEDIATOR = "mediator"


class ProfessionalSpecialty(enum.Enum):
    INHERITANCE_LAW = "inheritance_law"
    FAMILY_LAW = "family_law"
    PROPERTY_LAW = "property_law"
    MEDIATION = "mediation"
    OTHER = "other"


class Professional(Base):
    """Represents a lawyer or mediator in the directory"""
    __tablename__ = "professionals"

    id = Column(Integer, primary_key=True, index=True)

    # Basic information
    full_name = Column(String, nullable=False)
    professional_type = Column(SQLEnum(ProfessionalType), nullable=False)

    # Contact information
    email = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    website = Column(String, nullable=True)

    # Location
    country = Column(String, nullable=False)
    city = Column(String, nullable=False)
    region = Column(String, nullable=True)
    postal_code = Column(String, nullable=True)
    address = Column(Text, nullable=True)

    # For geolocation search
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    # Professional details
    specialties = Column(String, nullable=True)  # Comma-separated specialties
    jurisdiction = Column(String, nullable=False)  # Country/state
    languages = Column(String, nullable=True)  # Comma-separated languages

    # Additional information
    bio = Column(Text, nullable=True)
    affiliation = Column(String, nullable=True)  # Law firm, organization
    years_experience = Column(Integer, nullable=True)

    # Verification
    is_verified = Column(Integer, default=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
