from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import secrets

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.case import Case
from app.models.party import Party
from app.models.meeting import VideoMeeting, MeetingParticipant, MeetingStatus, ParticipantResponse as ParticipantResponseEnum
from app.schemas.meeting import MeetingCreate, MeetingUpdate, MeetingResponse, UpdateParticipantResponse
from app.services.notification import create_notification

router = APIRouter()


def generate_room_name() -> str:
    """Generate a unique room name for Jitsi"""
    return f"crea_{secrets.token_urlsafe(16)}"


@router.post("/", response_model=MeetingResponse, status_code=status.HTTP_201_CREATED)
async def create_meeting(
    meeting_data: MeetingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new video meeting"""
    # Check case access
    party = db.query(Party).filter(
        Party.case_id == meeting_data.case_id,
        Party.user_id == current_user.id
    ).first()

    if not party:
        raise HTTPException(status_code=403, detail="Access denied")

    # Create meeting
    room_name = generate_room_name()
    new_meeting = VideoMeeting(
        case_id=meeting_data.case_id,
        title=meeting_data.title,
        description=meeting_data.description,
        agenda=meeting_data.agenda,
        scheduled_at=meeting_data.scheduled_at,
        duration_minutes=meeting_data.duration_minutes,
        room_name=room_name,
        created_by_id=current_user.id,
        status=MeetingStatus.SCHEDULED if meeting_data.scheduled_at else MeetingStatus.IN_PROGRESS
    )

    db.add(new_meeting)
    db.commit()
    db.refresh(new_meeting)

    # Add all case parties as participants
    parties = db.query(Party).filter(Party.case_id == meeting_data.case_id).all()
    for p in parties:
        participant = MeetingParticipant(
            meeting_id=new_meeting.id,
            user_id=p.user_id,
            response=ParticipantResponseEnum.PENDING
        )
        db.add(participant)

    db.commit()

    # Notify all parties
    case = db.query(Case).filter(Case.id == meeting_data.case_id).first()
    for p in parties:
        if p.user_id != current_user.id:
            await create_notification(
                db,
                user_id=p.user_id,
                notification_type="MEETING_SCHEDULED",
                title="Video Meeting Scheduled",
                message=f"A video meeting '{new_meeting.title}' has been scheduled for case: {case.title}",
                case_id=case.id,
                meeting_id=new_meeting.id
            )

    db.refresh(new_meeting)
    return new_meeting


@router.get("/case/{case_id}", response_model=List[MeetingResponse])
async def list_case_meetings(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all meetings for a case"""
    # Check access
    party = db.query(Party).filter(
        Party.case_id == case_id,
        Party.user_id == current_user.id
    ).first()

    if not party:
        raise HTTPException(status_code=403, detail="Access denied")

    meetings = db.query(VideoMeeting).filter(VideoMeeting.case_id == case_id).all()
    return meetings


@router.get("/{meeting_id}", response_model=MeetingResponse)
async def get_meeting(
    meeting_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get meeting details"""
    meeting = db.query(VideoMeeting).filter(VideoMeeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    # Check access
    party = db.query(Party).filter(
        Party.case_id == meeting.case_id,
        Party.user_id == current_user.id
    ).first()

    if not party:
        raise HTTPException(status_code=403, detail="Access denied")

    return meeting


@router.put("/{meeting_id}", response_model=MeetingResponse)
async def update_meeting(
    meeting_id: int,
    meeting_update: MeetingUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update meeting details"""
    meeting = db.query(VideoMeeting).filter(VideoMeeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    if meeting.created_by_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only meeting creator can update meeting")

    for field, value in meeting_update.dict(exclude_unset=True).items():
        setattr(meeting, field, value)

    db.commit()
    db.refresh(meeting)
    return meeting


@router.post("/{meeting_id}/join")
async def join_meeting(
    meeting_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Join a meeting (marks as joined)"""
    meeting = db.query(VideoMeeting).filter(VideoMeeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    # Check access
    participant = db.query(MeetingParticipant).filter(
        MeetingParticipant.meeting_id == meeting_id,
        MeetingParticipant.user_id == current_user.id
    ).first()

    if not participant:
        raise HTTPException(status_code=403, detail="Access denied")

    # Update participant
    participant.joined_at = datetime.utcnow()
    participant.response = ParticipantResponseEnum.ACCEPTED

    # Update meeting status
    if meeting.status == MeetingStatus.SCHEDULED:
        meeting.status = MeetingStatus.IN_PROGRESS
        meeting.started_at = datetime.utcnow()

    db.commit()

    from app.core.config import settings
    return {
        "room_name": meeting.room_name,
        "jitsi_domain": settings.JITSI_DOMAIN,
        "meeting_url": f"https://{settings.JITSI_DOMAIN}/{meeting.room_name}"
    }


@router.post("/{meeting_id}/leave")
async def leave_meeting(
    meeting_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Leave a meeting"""
    participant = db.query(MeetingParticipant).filter(
        MeetingParticipant.meeting_id == meeting_id,
        MeetingParticipant.user_id == current_user.id
    ).first()

    if not participant:
        raise HTTPException(status_code=403, detail="Access denied")

    participant.left_at = datetime.utcnow()
    db.commit()

    return {"message": "Left meeting successfully"}


@router.put("/{meeting_id}/response")
async def update_meeting_response(
    meeting_id: int,
    response_data: UpdateParticipantResponse,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update participant response to meeting invitation"""
    participant = db.query(MeetingParticipant).filter(
        MeetingParticipant.meeting_id == meeting_id,
        MeetingParticipant.user_id == current_user.id
    ).first()

    if not participant:
        raise HTTPException(status_code=403, detail="Access denied")

    participant.response = response_data.response
    db.commit()

    return {"message": "Response updated successfully"}


@router.delete("/{meeting_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_meeting(
    meeting_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete/cancel a meeting"""
    meeting = db.query(VideoMeeting).filter(VideoMeeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    if meeting.created_by_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only meeting creator can delete meeting")

    meeting.status = MeetingStatus.CANCELLED
    db.commit()
    return None
