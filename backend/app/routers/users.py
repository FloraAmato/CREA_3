from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate, AccessibilitySettings

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user information"""
    for field, value in user_update.dict(exclude_unset=True).items():
        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)
    return current_user


@router.put("/me/accessibility", response_model=UserResponse)
async def update_accessibility_settings(
    settings: AccessibilitySettings,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update user accessibility settings"""
    current_user.high_contrast_mode = settings.high_contrast_mode
    current_user.text_size = settings.text_size
    current_user.dyslexia_friendly_mode = settings.dyslexia_friendly_mode
    current_user.screen_reader_mode = settings.screen_reader_mode

    db.commit()
    db.refresh(current_user)
    return current_user


@router.get("/me/accessibility", response_model=AccessibilitySettings)
async def get_accessibility_settings(current_user: User = Depends(get_current_user)):
    """Get user accessibility settings"""
    return AccessibilitySettings(
        high_contrast_mode=current_user.high_contrast_mode,
        text_size=current_user.text_size,
        dyslexia_friendly_mode=current_user.dyslexia_friendly_mode,
        screen_reader_mode=current_user.screen_reader_mode,
    )
