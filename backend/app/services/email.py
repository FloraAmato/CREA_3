import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


async def send_email(to_email: str, subject: str, html_content: str, text_content: str = None):
    """Send an email using SMTP"""
    try:
        message = MIMEMultipart("alternative")
        message["From"] = settings.SMTP_FROM
        message["To"] = to_email
        message["Subject"] = subject

        # Add text version if provided
        if text_content:
            text_part = MIMEText(text_content, "plain")
            message.attach(text_part)

        # Add HTML version
        html_part = MIMEText(html_content, "html")
        message.attach(html_part)

        # Send email
        await aiosmtplib.send(
            message,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER if settings.SMTP_USER else None,
            password=settings.SMTP_PASSWORD if settings.SMTP_PASSWORD else None,
        )

        logger.info(f"Email sent successfully to {to_email}")
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {str(e)}")
        # Don't raise exception - email failures shouldn't break the application


async def send_verification_email(email: str, token: str):
    """Send email verification link"""
    verification_url = f"{settings.APP_URL}/verify-email?token={token}"

    html_content = f"""
    <html>
      <body>
        <h2>Welcome to CREA!</h2>
        <p>Please verify your email address by clicking the link below:</p>
        <p><a href="{verification_url}">Verify Email Address</a></p>
        <p>If you didn't create an account, you can safely ignore this email.</p>
        <p>This link will expire in 24 hours.</p>
      </body>
    </html>
    """

    text_content = f"""
    Welcome to CREA!

    Please verify your email address by visiting:
    {verification_url}

    If you didn't create an account, you can safely ignore this email.
    This link will expire in 24 hours.
    """

    await send_email(
        to_email=email,
        subject="Verify your CREA account",
        html_content=html_content,
        text_content=text_content
    )


async def send_invitation_email(email: str, token: str, case_title: str, invited_by_name: str):
    """Send case invitation email"""
    invitation_url = f"{settings.APP_URL}/accept-invitation?token={token}"

    html_content = f"""
    <html>
      <body>
        <h2>You've been invited to join a case on CREA</h2>
        <p>{invited_by_name} has invited you to participate in a case: <strong>{case_title}</strong></p>
        <p>CREA is a platform for fair division of assets using game-theory algorithms.</p>
        <p>Click the link below to accept the invitation:</p>
        <p><a href="{invitation_url}">Accept Invitation</a></p>
        <p>This invitation will expire in {settings.INVITATION_EXPIRE_DAYS} days.</p>
      </body>
    </html>
    """

    text_content = f"""
    You've been invited to join a case on CREA

    {invited_by_name} has invited you to participate in a case: {case_title}

    CREA is a platform for fair division of assets using game-theory algorithms.

    Visit the link below to accept the invitation:
    {invitation_url}

    This invitation will expire in {settings.INVITATION_EXPIRE_DAYS} days.
    """

    await send_email(
        to_email=email,
        subject=f"Invitation to join case: {case_title}",
        html_content=html_content,
        text_content=text_content
    )
