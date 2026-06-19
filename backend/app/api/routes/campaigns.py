import uuid
import io
import csv
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from pydantic import BaseModel, EmailStr
from typing import Optional
from ...core.database import get_db
from ...core.deps import get_current_user
from ...models.user import User
from ...models.campaign import Campaign
from ...models.contact import Contact
from ...models.label import ContactLabel
from ...workers.tasks import send_campaign_emails_task

router = APIRouter(tags=["campaigns"])


class EmailCampaignRequest(BaseModel):
    label_id: str
    subject: str
    body: str
    from_name: str
    from_email: EmailStr


class ExportRequest(BaseModel):
    label_id: str
    fields: Optional[list[str]] = None


@router.get("/campaigns")
async def list_campaigns(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rows = (await db.execute(
        select(Campaign)
        .where(Campaign.user_id == user.id)
        .order_by(Campaign.created_at.desc())
        .limit(50)
    )).scalars().all()
    return [
        {
            "id": c.id,
            "label_id": c.label_id,
            "type": c.type,
            "subject": c.subject,
            "recipient_count": c.recipient_count,
            "status": c.status,
            "sent_at": c.sent_at.isoformat() if c.sent_at else None,
            "created_at": c.created_at.isoformat(),
        }
        for c in rows
    ]


@router.post("/campaigns/email", status_code=202)
async def send_email_campaign(
    body: EmailCampaignRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    contacts_q = (
        select(Contact)
        .join(ContactLabel, ContactLabel.contact_id == Contact.id)
        .where(
            ContactLabel.label_id == body.label_id,
            Contact.user_id == user.id,
            Contact.deleted_at.is_(None),
        )
    )
    contacts = (await db.execute(contacts_q)).scalars().all()

    if not contacts:
        raise HTTPException(400, "No contacts found for this label")

    campaign = Campaign(
        user_id=user.id,
        label_id=body.label_id,
        type="email",
        subject=body.subject,
        body=body.body,
        recipient_count=len(contacts),
        status="queued",
    )
    db.add(campaign)
    await db.flush()

    contacts_data = [
        {"email": c.email, "name": c.name, "company": c.company}
        for c in contacts
        if c.email
    ]

    send_campaign_emails_task.delay(
        campaign.id,
        contacts_data,
        body.subject,
        body.body,
        body.from_name,
    )

    return {
        "campaign_id": campaign.id,
        "status": "queued",
        "recipient_count": len(contacts_data),
    }


@router.get("/campaigns/{campaign_id}/status")
async def get_campaign_status(
    campaign_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    campaign = (
        await db.execute(
            select(Campaign).where(Campaign.id == campaign_id, Campaign.user_id == user.id)
        )
    ).scalar_one_or_none()
    if not campaign:
        raise HTTPException(404, "Campaign not found")
    return {
        "id": campaign.id,
        "status": campaign.status,
        "recipient_count": campaign.recipient_count,
        "sent_at": campaign.sent_at.isoformat() if campaign.sent_at else None,
    }


@router.post("/export/csv")
async def export_csv(
    body: ExportRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    contacts_q = (
        select(Contact)
        .join(ContactLabel, ContactLabel.contact_id == Contact.id)
        .where(
            ContactLabel.label_id == body.label_id,
            Contact.user_id == user.id,
            Contact.deleted_at.is_(None),
        )
    )
    contacts = (await db.execute(contacts_q)).scalars().all()

    fields = body.fields or ["name", "email", "phone", "company", "job_title", "website", "linkedin", "address"]

    output = io.StringIO()
    output.write("﻿")
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()

    for c in contacts:
        row = {f: getattr(c, f, "") or "" for f in fields}
        writer.writerow(row)

    output.seek(0)
    filename = f"inai_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
