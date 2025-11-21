from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user, generate_invitation_token
from app.models.user import User
from app.models.case import Case
from app.models.party import Party
from app.models.invitation import Invitation, InvitationStatus
from app.schemas.invitation import InvitationCreate, InvitationResponse, AcceptInvitationRequest
from app.services.email import send_invitation_email
from app.services.notification import create_notification

router = APIRouter()


@router.post("/invitations", response_model=InvitationResponse, status_code=status.HTTP_201_CREATED)
async def create_invitation(
    invitation_data: InvitationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create and send an invitation to join a case"""
    case = db.query(Case).filter(Case.id == invitation_data.case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    if case.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only case owner can send invitations")

    # Check if user already invited or is a party
    existing_invitation = db.query(Invitation).filter(
        Invitation.case_id == invitation_data.case_id,
        Invitation.email == invitation_data.email,
        Invitation.status.in_([InvitationStatus.PENDING, InvitationStatus.SENT])
    ).first()

    if existing_invitation:
        raise HTTPException(status_code=400, detail="User already invited")

    # Check if user is already a party
    existing_user = db.query(User).filter(User.email == invitation_data.email).first()
    if existing_user:
        existing_party = db.query(Party).filter(
            Party.case_id == invitation_data.case_id,
            Party.user_id == existing_user.id
        ).first()
        if existing_party:
            raise HTTPException(status_code=400, detail="User is already a party in this case")

    # Create invitation
    token = generate_invitation_token()
    new_invitation = Invitation(
        case_id=invitation_data.case_id,
        email=invitation_data.email,
        name=invitation_data.name,
        token=token,
        invited_by_id=current_user.id,
        status=InvitationStatus.PENDING
    )

    db.add(new_invitation)
    db.commit()
    db.refresh(new_invitation)

    # Send invitation email
    await send_invitation_email(
        invitation_data.email,
        token,
        case.title,
        current_user.full_name
    )

    new_invitation.status = InvitationStatus.SENT
    db.commit()

    return new_invitation


@router.post("/invitations/accept")
async def accept_invitation(
    accept_data: AcceptInvitationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Accept an invitation to join a case"""
    invitation = db.query(Invitation).filter(Invitation.token == accept_data.token).first()

    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")

    if invitation.is_expired:
        raise HTTPException(status_code=400, detail="Invitation has expired")

    if invitation.status != InvitationStatus.SENT:
        raise HTTPException(status_code=400, detail="Invitation is not valid")

    # Check if email matches current user
    if invitation.email != current_user.email:
        raise HTTPException(
            status_code=400,
            detail="This invitation was sent to a different email address"
        )

    # Check if user is already a party
    existing_party = db.query(Party).filter(
        Party.case_id == invitation.case_id,
        Party.user_id == current_user.id
    ).first()

    if existing_party:
        raise HTTPException(status_code=400, detail="You are already a party in this case")

    # Create party
    new_party = Party(
        user_id=current_user.id,
        case_id=invitation.case_id
    )
    db.add(new_party)

    # Update invitation status
    invitation.status = InvitationStatus.ACCEPTED
    from datetime import datetime
    invitation.accepted_at = datetime.utcnow()

    db.commit()

    # Notify case owner
    case = db.query(Case).filter(Case.id == invitation.case_id).first()
    await create_notification(
        db,
        user_id=case.owner_id,
        notification_type="GENERAL",
        title="Invitation Accepted",
        message=f"{current_user.full_name} has joined case: {case.title}",
        case_id=case.id
    )

    return {"message": "Invitation accepted successfully", "case_id": invitation.case_id}


@router.get("/invitations/case/{case_id}", response_model=List[InvitationResponse])
async def list_case_invitations(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all invitations for a case (owner only)"""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    if case.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only case owner can view invitations")

    invitations = db.query(Invitation).filter(Invitation.case_id == case_id).all()
    return invitations


@router.delete("/invitations/{invitation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_invitation(
    invitation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cancel an invitation (owner only)"""
    invitation = db.query(Invitation).filter(Invitation.id == invitation_id).first()
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")

    case = db.query(Case).filter(Case.id == invitation.case_id).first()
    if case.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only case owner can cancel invitations")

    invitation.status = InvitationStatus.CANCELLED
    db.commit()
    return None
