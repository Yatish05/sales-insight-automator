import smtplib
from email.message import EmailMessage
from app.utils.config import settings
import logging

logger = logging.getLogger(__name__)

def send_summary_email(recipient_email: str, narrative_summary: str):
    """
    Sends the generated sales narrative to the specified email utilizing SMTP.
    """
    if not settings.SMTP_SERVER or not settings.SMTP_USERNAME:
        logger.warning("SMTP configuration is incomplete. Email will not be sent.")
        # Alternatively, we could mock sending for local dev
        logger.info(f"MOCK EMAIL to {recipient_email}:\n{narrative_summary}")
        return

    msg = EmailMessage()
    msg.set_content(narrative_summary)
    msg['Subject'] = 'Your Automated Sales Insight Summary'
    msg['From'] = settings.SMTP_FROM_EMAIL or settings.SMTP_USERNAME
    msg['To'] = recipient_email

    try:
        with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.send_message(msg)
            
        logger.info(f"Successfully sent summary email to {recipient_email}")
    except Exception as e:
        logger.error(f"Failed to send email to {recipient_email}: {str(e)}")
        raise RuntimeError(f"Email delivery failed: {str(e)}")
