from pydantic import BaseModel
from typing import List, Dict
from datetime import datetime


class PreferenceCreate(BaseModel):
    asset_id: int
    value: float


class PreferenceUpdate(BaseModel):
    value: float


class PreferenceResponse(BaseModel):
    id: int
    party_id: int
    asset_id: int
    value: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PreferenceSubmission(BaseModel):
    """Batch submission of preferences for all assets"""
    preferences: List[Dict[str, float]]  # [{"asset_id": 1, "value": 30}, ...]
