from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.case import Case
from app.models.asset import Asset
from app.models.party import Party
from app.schemas.asset import AssetCreate, AssetUpdate, AssetResponse
from app.services.notification import create_notification

router = APIRouter()


@router.post("/", response_model=AssetResponse, status_code=status.HTTP_201_CREATED)
async def create_asset(
    asset_data: AssetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new asset"""
    # Check if case exists and user has access
    case = db.query(Case).filter(Case.id == asset_data.case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    # Check if user is owner or party
    party = db.query(Party).filter(
        Party.case_id == asset_data.case_id,
        Party.user_id == current_user.id
    ).first()

    if not party:
        raise HTTPException(status_code=403, detail="Access denied")

    # Only owner can add assets directly
    if case.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only case owner can add assets")

    new_asset = Asset(**asset_data.dict())
    db.add(new_asset)
    db.commit()
    db.refresh(new_asset)

    # Notify all parties
    parties = db.query(Party).filter(Party.case_id == asset_data.case_id).all()
    for p in parties:
        if p.user_id != current_user.id:
            await create_notification(
                db,
                user_id=p.user_id,
                notification_type="ASSET_UPDATED",
                title="New Asset Added",
                message=f"A new asset '{new_asset.name}' has been added to case: {case.title}",
                case_id=case.id
            )

    return new_asset


@router.get("/case/{case_id}", response_model=List[AssetResponse])
async def list_case_assets(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all assets for a case"""
    # Check access
    party = db.query(Party).filter(
        Party.case_id == case_id,
        Party.user_id == current_user.id
    ).first()

    if not party:
        raise HTTPException(status_code=403, detail="Access denied")

    assets = db.query(Asset).filter(Asset.case_id == case_id).all()
    return assets


@router.get("/{asset_id}", response_model=AssetResponse)
async def get_asset(
    asset_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get asset details"""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    # Check access
    party = db.query(Party).filter(
        Party.case_id == asset.case_id,
        Party.user_id == current_user.id
    ).first()

    if not party:
        raise HTTPException(status_code=403, detail="Access denied")

    return asset


@router.put("/{asset_id}", response_model=AssetResponse)
async def update_asset(
    asset_id: int,
    asset_update: AssetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update asset (owner only)"""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    case = db.query(Case).filter(Case.id == asset.case_id).first()
    if case.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only case owner can update assets")

    for field, value in asset_update.dict(exclude_unset=True).items():
        setattr(asset, field, value)

    db.commit()
    db.refresh(asset)

    # Notify all parties
    parties = db.query(Party).filter(Party.case_id == asset.case_id).all()
    for p in parties:
        if p.user_id != current_user.id:
            await create_notification(
                db,
                user_id=p.user_id,
                notification_type="ASSET_UPDATED",
                title="Asset Updated",
                message=f"Asset '{asset.name}' has been updated in case: {case.title}",
                case_id=case.id
            )

    return asset


@router.delete("/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_asset(
    asset_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete asset (owner only)"""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    case = db.query(Case).filter(Case.id == asset.case_id).first()
    if case.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only case owner can delete assets")

    db.delete(asset)
    db.commit()
    return None
