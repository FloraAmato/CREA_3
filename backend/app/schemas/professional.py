from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ProfessionalTypeEnum(str, Enum):
    LAWYER = "lawyer"
    MEDIATOR = "mediator"


class ProfessionalSpecialtyEnum(str, Enum):
    INHERITANCE_LAW = "inheritance_law"
    FAMILY_LAW = "family_law"
    PROPERTY_LAW = "property_law"
    MEDIATION = "mediation"
    OTHER = "other"


class ProfessionalSearch(BaseModel):
    country: Optional[str] = None
    city: Optional[str] = None
    professional_type: Optional[ProfessionalTypeEnum] = None
    specialty: Optional[str] = None
    postal_code: Optional[str] = None


class ProfessionalResponse(BaseModel):
    id: int
    full_name: str
    professional_type: str
    email: str
    phone: Optional[str]
    website: Optional[str]
    country: str
    city: str
    region: Optional[str]
    postal_code: Optional[str]
    address: Optional[str]
    specialties: Optional[str]
    jurisdiction: str
    languages: Optional[str]
    bio: Optional[str]
    affiliation: Optional[str]
    years_experience: Optional[int]
    is_verified: bool

    class Config:
        from_attributes = True
