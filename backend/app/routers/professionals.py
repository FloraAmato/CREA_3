from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from typing import List, Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.professional import Professional
from app.schemas.professional import ProfessionalResponse, ProfessionalSearch

router = APIRouter()


@router.get("/", response_model=List[ProfessionalResponse])
async def search_professionals(
    country: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    professional_type: Optional[str] = Query(None),
    specialty: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Search for lawyers and mediators"""
    query = db.query(Professional)

    # Apply filters
    filters = []

    if country:
        filters.append(Professional.country.ilike(f"%{country}%"))

    if city:
        filters.append(Professional.city.ilike(f"%{city}%"))

    if professional_type:
        filters.append(Professional.professional_type == professional_type)

    if specialty:
        filters.append(Professional.specialties.ilike(f"%{specialty}%"))

    if filters:
        query = query.filter(and_(*filters))

    professionals = query.limit(50).all()
    return professionals


@router.get("/{professional_id}", response_model=ProfessionalResponse)
async def get_professional(
    professional_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get professional details"""
    professional = db.query(Professional).filter(Professional.id == professional_id).first()
    if not professional:
        raise HTTPException(status_code=404, detail="Professional not found")

    return professional
