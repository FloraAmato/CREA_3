from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class AssetTypeEnum(str, Enum):
    REAL_ESTATE = "real_estate"
    MOVABLE_GOODS = "movable_goods"
    FINANCIAL = "financial"
    VEHICLE = "vehicle"
    ART = "art"
    JEWELRY = "jewelry"
    OTHER = "other"


class AssetCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    asset_type: AssetTypeEnum
    is_divisible: bool = False
    estimated_value: Optional[float] = None
    notes: Optional[str] = None
    legal_constraints: Optional[str] = None
    case_id: int


class AssetUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    asset_type: Optional[AssetTypeEnum] = None
    is_divisible: Optional[bool] = None
    estimated_value: Optional[float] = None
    notes: Optional[str] = None
    legal_constraints: Optional[str] = None


class AssetResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    asset_type: str
    is_divisible: bool
    estimated_value: Optional[float]
    notes: Optional[str]
    legal_constraints: Optional[str]
    case_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
