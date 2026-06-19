from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.database import get_db
from ...core.deps import ROLE_SUPERADMIN, ROLE_TENANT_ADMIN, get_current_user
from ...models.contact import Contact
from ...models.user import User
from ...services.audit import add_audit_log
from ...services.reports import build_contact_report, report_to_pdf_bytes

router = APIRouter(prefix="/reports", tags=["reports"])


async def _contact_for_report(db: AsyncSession, user: User, contact_id: str) -> Contact:
    q = select(Contact).where(Contact.id == contact_id, Contact.deleted_at.is_(None))
    if user.role == ROLE_SUPERADMIN:
        pass
    elif user.role == ROLE_TENANT_ADMIN:
        q = q.where(Contact.tenant_id == user.tenant_id)
    else:
        q = q.where(Contact.user_id == user.id)
    contact = (await db.execute(q)).scalar_one_or_none()
    if not contact:
        raise HTTPException(404, "Contact not found")
    return contact


@router.get("/contact/{contact_id}")
async def contact_report(
    contact_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    contact = await _contact_for_report(db, user, contact_id)
    report = await build_contact_report(db, contact)
    add_audit_log(db, user, "report.viewed", "contact", contact.id, contact.tenant_id)
    return report


@router.get("/contact/{contact_id}/pdf")
async def contact_report_pdf(
    contact_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    contact = await _contact_for_report(db, user, contact_id)
    report = await build_contact_report(db, contact)
    pdf = report_to_pdf_bytes(report)
    add_audit_log(db, user, "report.exported_pdf", "contact", contact.id, contact.tenant_id)
    filename = f"inai-contact-report-{contact.id}.pdf"
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
