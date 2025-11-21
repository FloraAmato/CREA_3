from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.case import Case
from app.models.asset import Asset
from app.models.party import Party
from app.models.preference import Preference
from app.schemas.preference import PreferenceCreate, PreferenceResponse, PreferenceSubmission

router = APIRouter()


@router.post("/", response_model=PreferenceResponse, status_code=status.HTTP_201_CREATED)
async def create_preference(
    pref_data: PreferenceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create or update a single preference"""
    asset = db.query(Asset).filter(Asset.id == pref_data.asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    # Get party
    party = db.query(Party).filter(
        Party.case_id == asset.case_id,
        Party.user_id == current_user.id
    ).first()

    if not party:
        raise HTTPException(status_code=403, detail="Access denied")

    # Check if preference exists
    existing_pref = db.query(Preference).filter(
        Preference.party_id == party.id,
        Preference.asset_id == pref_data.asset_id
    ).first()

    if existing_pref:
        # Update existing
        existing_pref.value = pref_data.value
        db.commit()
        db.refresh(existing_pref)
        return existing_pref
    else:
        # Create new
        new_pref = Preference(
            party_id=party.id,
            asset_id=pref_data.asset_id,
            value=pref_data.value
        )
        db.add(new_pref)
        db.commit()
        db.refresh(new_pref)
        return new_pref


@router.post("/case/{case_id}/submit", status_code=status.HTTP_200_OK)
async def submit_preferences(
    case_id: int,
    submission: PreferenceSubmission,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit all preferences for a case"""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    # Get party
    party = db.query(Party).filter(
        Party.case_id == case_id,
        Party.user_id == current_user.id
    ).first()

    if not party:
        raise HTTPException(status_code=403, detail="Access denied")

    # Check if preferences are locked
    if case.preferences_locked:
        raise HTTPException(status_code=400, detail="Preferences are locked")

    # Validate total points for point allocation mode
    if case.preference_method.value == "point_allocation":
        total_points = sum(p["value"] for p in submission.preferences)
        if total_points != case.point_budget:
            raise HTTPException(
                status_code=400,
                detail=f"Total points must equal {case.point_budget}"
            )

    # Delete existing preferences
    db.query(Preference).filter(Preference.party_id == party.id).delete()

    # Create new preferences
    for pref in submission.preferences:
        new_pref = Preference(
            party_id=party.id,
            asset_id=pref["asset_id"],
            value=pref["value"]
        )
        db.add(new_pref)

    # Update party status
    party.has_submitted_preferences = True
    party.preferences_submitted_at = datetime.utcnow()

    db.commit()

    return {"message": "Preferences submitted successfully"}


@router.get("/case/{case_id}/my-preferences", response_model=List[PreferenceResponse])
async def get_my_preferences(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's preferences for a case"""
    party = db.query(Party).filter(
        Party.case_id == case_id,
        Party.user_id == current_user.id
    ).first()

    if not party:
        raise HTTPException(status_code=403, detail="Access denied")

    preferences = db.query(Preference).filter(Preference.party_id == party.id).all()
    return preferences


@router.delete("/case/{case_id}", status_code=status.HTTP_204_NO_CONTENT)
async def clear_preferences(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Clear all preferences for current user in a case"""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    if case.preferences_locked:
        raise HTTPException(status_code=400, detail="Preferences are locked")

    party = db.query(Party).filter(
        Party.case_id == case_id,
        Party.user_id == current_user.id
    ).first()

    if not party:
        raise HTTPException(status_code=403, detail="Access denied")

    db.query(Preference).filter(Preference.party_id == party.id).delete()
    party.has_submitted_preferences = False
    party.preferences_submitted_at = None
    db.commit()

    return None
