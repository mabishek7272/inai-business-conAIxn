"""
Gmail SMTP email service using aiosmtplib.
Credentials configured via environment / settings.
"""
import asyncio
import re
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import aiosmtplib
from ..core.config import settings

logger = logging.getLogger(__name__)


def personalise(template: str, name: str | None, company: str | None) -> str:
    text = template.replace("{name}", name or "there")
    text = text.replace("{company}", company or "your company")
    return text


async def send_email(
    to_email: str,
    subject: str,
    body: str,
    from_name: str | None = None,
) -> bool:
    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        logger.error("SMTP_USER and SMTP_PASSWORD are required to send email")
        return False

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"{from_name or settings.SMTP_FROM_NAME} <{settings.SMTP_USER}>"
    msg["To"] = to_email
    msg.attach(MIMEText(body, "plain"))

    try:
        await aiosmtplib.send(
            msg,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            start_tls=True,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
        )
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {e}")
        return False


async def send_bulk_emails(
    contacts: list[dict],
    subject: str,
    body_template: str,
    from_name: str | None = None,
    rate_limit: float = 1.2,
) -> int:
    """Send personalised emails to a list of contacts. Returns count sent."""
    sent = 0
    for contact in contacts:
        if not contact.get("email"):
            continue
        personalised_body = personalise(
            body_template, contact.get("name"), contact.get("company")
        )
        ok = await send_email(
            to_email=contact["email"],
            subject=subject,
            body=personalised_body,
            from_name=from_name,
        )
        if ok:
            sent += 1
        await asyncio.sleep(rate_limit)
    return sent
