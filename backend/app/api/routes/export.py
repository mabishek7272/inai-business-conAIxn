from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import Optional
import csv, io
from ...core.database import get_db
from ...core.deps import get_current_user
from ...models.user import User
from ...models.contact import Contact
from ...models.label import ContactLabel

router = APIRouter(prefix="/export", tags=["export"])


@router.get("/csv")
async def export_csv(
    label_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = (
        select(Contact)
        .where(Contact.user_id == user.id, Contact.deleted_at.is_(None))
    )
    if label_id:
        q = q.join(ContactLabel, ContactLabel.contact_id == Contact.id).where(
            ContactLabel.label_id == label_id
        )
    contacts = (await db.execute(q)).scalars().all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Name", "Email", "Phone", "Company", "Job Title", "Website",
                     "LinkedIn", "Instagram", "Address", "Department", "Notes"])
    for c in contacts:
        writer.writerow([
            c.name or "", c.email or "", c.phone or "", c.company or "",
            c.job_title or "", c.website or "", c.linkedin or "", c.instagram or "",
            c.address or "", c.department or "", c.notes or "",
        ])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue().encode("utf-8-sig")]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=inai-contacts.csv"},
    )


@router.get("/vcf")
async def export_vcf(
    label_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = (
        select(Contact)
        .where(Contact.user_id == user.id, Contact.deleted_at.is_(None))
    )
    if label_id:
        q = q.join(ContactLabel, ContactLabel.contact_id == Contact.id).where(
            ContactLabel.label_id == label_id
        )
    contacts = (await db.execute(q)).scalars().all()

    lines = []
    for c in contacts:
        lines += ["BEGIN:VCARD", "VERSION:3.0"]
        if c.name:
            lines.append(f"FN:{c.name}")
        if c.company:
            lines.append(f"ORG:{c.company}")
        if c.job_title:
            lines.append(f"TITLE:{c.job_title}")
        if c.email:
            lines.append(f"EMAIL;type=WORK:{c.email}")
        if c.phone:
            lines.append(f"TEL;type=WORK:{c.phone}")
        if c.website:
            lines.append(f"URL:{c.website}")
        if c.linkedin:
            lines.append(f"X-SOCIALPROFILE;type=linkedin:{c.linkedin}")
        if c.instagram:
            lines.append(f"X-SOCIALPROFILE;type=instagram:{c.instagram}")
        if c.address:
            lines.append(f"ADR;type=WORK:;;{c.address};;;;")
        if c.notes:
            lines.append(f"NOTE:{c.notes}")
        lines.append("END:VCARD")

    content = "\r\n".join(lines).encode("utf-8")
    return StreamingResponse(
        iter([content]),
        media_type="text/vcard",
        headers={"Content-Disposition": "attachment; filename=inai-contacts.vcf"},
    )
