from sqlalchemy.orm import Session
import logging
from typing import Optional

from app.models.notification import Notification, NotificationType
from app.models.user import User
from app.services.email import send_email

logger = logging.getLogger(__name__)


async def create_notification(
    db: Session,
    user_id: int,
    notification_type: str,
    title: str,
    message: str,
    case_id: Optional[int] = None,
    meeting_id: Optional[int] = None,
    send_email_notification: bool = True
):
    """Create a notification for a user"""
    # Create in-app notification
    notification = Notification(
        user_id=user_id,
        type=NotificationType[notification_type.upper()],
        title=title,
        message=message,
        case_id=case_id,
        meeting_id=meeting_id
    )

    db.add(notification)
    db.commit()
    db.refresh(notification)

    # Send email if user has email notifications enabled
    if send_email_notification:
        user = db.query(User).filter(User.id == user_id).first()
        if user and user.email_notifications:
            html_content = f"""
            <html>
              <body>
                <h2>{title}</h2>
                <p>{message}</p>
                <p><a href="{get_notification_link(notification)}">View Details</a></p>
              </body>
            </html>
            """
            await send_email(
                to_email=user.email,
                subject=f"CREA: {title}",
                html_content=html_content,
                text_content=message
            )
            notification.is_sent_via_email = True
            db.commit()

    logger.info(f"Notification created for user {user_id}: {title}")
    return notification


def get_notification_link(notification: Notification) -> str:
    """Generate a link to the notification's related resource"""
    from app.core.config import settings

    if notification.case_id:
        return f"{settings.APP_URL}/cases/{notification.case_id}"
    elif notification.meeting_id:
        return f"{settings.APP_URL}/meetings/{notification.meeting_id}"
    else:
        return f"{settings.APP_URL}/notifications"
