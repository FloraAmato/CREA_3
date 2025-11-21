from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.case import Case, CaseStatus
from app.models.party import Party
from app.schemas.case import CaseCreate, CaseUpdate, CaseResponse, CaseListResponse
from app.services.notification import create_notification
from app.services.game_theory import request_allocation

router = APIRouter()


@router.post("/", response_model=CaseResponse, status_code=status.HTTP_201_CREATED)
async def create_case(
    case_data: CaseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new case"""
    new_case = Case(
        **case_data.dict(),
        owner_id=current_user.id,
        status=CaseStatus.DRAFT
    )

    db.add(new_case)
    db.commit()
    db.refresh(new_case)

    # Create party entry for the owner
    owner_party = Party(
        user_id=current_user.id,
        case_id=new_case.id,
        role="owner"
    )
    db.add(owner_party)
    db.commit()

    return new_case


@router.get("/", response_model=List[CaseListResponse])
async def list_cases(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all cases for current user (owned or participating)"""
    # Get all parties for current user
    parties = db.query(Party).filter(Party.user_id == current_user.id).all()
    case_ids = [p.case_id for p in parties]

    # Get cases
    cases = db.query(Case).filter(Case.id.in_(case_ids)).all()
    return cases


@router.get("/{case_id}", response_model=CaseResponse)
async def get_case(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get case details"""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    # Check if user has access
    party = db.query(Party).filter(
        Party.case_id == case_id,
        Party.user_id == current_user.id
    ).first()

    if not party:
        raise HTTPException(status_code=403, detail="Access denied")

    return case


@router.put("/{case_id}", response_model=CaseResponse)
async def update_case(
    case_id: int,
    case_update: CaseUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update case (owner only)"""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    if case.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only case owner can update case")

    for field, value in case_update.dict(exclude_unset=True).items():
        setattr(case, field, value)

    db.commit()
    db.refresh(case)
    return case


@router.delete("/{case_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_case(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete case (owner only)"""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    if case.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only case owner can delete case")

    db.delete(case)
    db.commit()
    return None


@router.post("/{case_id}/compute-allocation")
async def compute_allocation(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Trigger allocation computation using game theory API"""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    if case.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only case owner can compute allocation")

    # Check if all parties have submitted preferences
    parties = db.query(Party).filter(Party.case_id == case_id).all()
    for party in parties:
        if not party.has_submitted_preferences:
            raise HTTPException(
                status_code=400,
                detail="Not all parties have submitted their preferences"
            )

    # Call game theory API
    try:
        result = await request_allocation(case, parties, db)

        # Update case with results
        case.allocation_result = result.get("allocation_result")
        case.fairness_metrics = result.get("fairness_metrics")
        case.status = CaseStatus.PROPOSAL_AVAILABLE
        db.commit()

        # Notify all parties
        for party in parties:
            await create_notification(
                db,
                user_id=party.user_id,
                notification_type="PROPOSAL_READY",
                title="Allocation Proposal Ready",
                message=f"A fair allocation proposal has been computed for case: {case.title}",
                case_id=case.id
            )

        return {"message": "Allocation computed successfully", "result": result}

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error computing allocation: {str(e)}"
        )


@router.get("/{case_id}/parties", response_model=List)
async def get_case_parties(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all parties in a case"""
    # Check access
    party = db.query(Party).filter(
        Party.case_id == case_id,
        Party.user_id == current_user.id
    ).first()

    if not party:
        raise HTTPException(status_code=403, detail="Access denied")

    parties = db.query(Party).filter(Party.case_id == case_id).all()
    return parties
