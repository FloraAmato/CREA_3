from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class CaseTypeEnum(str, Enum):
    INHERITANCE = "inheritance"
    SEPARATION = "separation"
    DIVORCE = "divorce"
    OTHER = "other"


class CaseStatusEnum(str, Enum):
    DRAFT = "draft"
    OPEN = "open"
    PREFERENCES_COLLECTION = "preferences_collection"
    PROPOSAL_AVAILABLE = "proposal_available"
    NEGOTIATION = "negotiation"
    RESOLVED = "resolved"
    UNRESOLVED = "unresolved"
    CLOSED = "closed"


class PreferenceMethodEnum(str, Enum):
    POINT_ALLOCATION = "point_allocation"
    RATING_SCALE = "rating_scale"


class CaseCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    case_type: CaseTypeEnum
    country: str
    language: str = "en"
    marital_regime: Optional[str] = None
    has_minors: bool = False
    estimated_total_value: Optional[float] = None
    preference_method: PreferenceMethodEnum = PreferenceMethodEnum.POINT_ALLOCATION
    point_budget: int = 100
    rating_scale_min: int = 1
    rating_scale_max: int = 5


class CaseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[CaseStatusEnum] = None
    marital_regime: Optional[str] = None
    has_minors: Optional[bool] = None
    estimated_total_value: Optional[float] = None
    preferences_deadline: Optional[datetime] = None
    preferences_locked: Optional[bool] = None


class CaseResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    case_type: str
    status: str
    country: str
    language: str
    marital_regime: Optional[str]
    has_minors: bool
    estimated_total_value: Optional[float]
    preference_method: str
    point_budget: int
    rating_scale_min: int
    rating_scale_max: int
    preferences_deadline: Optional[datetime]
    preferences_locked: bool
    allocation_result: Optional[str]
    fairness_metrics: Optional[str]
    all_parties_accepted: Optional[bool]
    blockchain_tx_hash: Optional[str]
    owner_id: int
    created_at: datetime
    updated_at: datetime
    closed_at: Optional[datetime]

    class Config:
        from_attributes = True


class CaseListResponse(BaseModel):
    id: int
    title: str
    case_type: str
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AllocationRequest(BaseModel):
    """Request to compute allocation using game theory API"""
    pass


class AllocationResponse(BaseModel):
    """Response from allocation computation"""
    allocation_result: dict
    fairness_metrics: dict
