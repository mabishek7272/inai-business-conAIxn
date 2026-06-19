from datetime import datetime, timezone
import csv
import io
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, EmailStr
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ...core.database import get_db
from ...core.deps import ROLE_SUPERADMIN, ROLE_TENANT_ADMIN, get_tenant_admin_or_superadmin
from ...core.security import hash_password
from ...models.contact import Contact
from ...models.label import ContactLabel
from ...models.tenant import Tenant
from ...models.user import User
from ...services.audit import add_audit_log
from .admin import user_schema
from .contacts import contact_schema

router = APIRouter(prefix="/org", tags=["organization"])


class OrgUserInvite(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: str = "user"


class OrgUserUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None
    license_status: Optional[str] = None


class OrgPasswordReset(BaseModel):
    password: str


def _tenant_id_for(user: User, tenant_id: str | None = None) -> str:
    if user.role == ROLE_SUPERADMIN:
        if not tenant_id:
            raise HTTPException(400, "tenant_id is required for superadmin organization view")
        return tenant_id
    if not user.tenant_id:
        raise HTTPException(403, "User is not assigned to a tenant")
    return user.tenant_id


async def _tenant_or_404(db: AsyncSession, tenant_id: str) -> Tenant:
    tenant = (await db.execute(select(Tenant).where(Tenant.id == tenant_id))).scalar_one_or_none()
    if not tenant:
        raise HTTPException(404, "Tenant not found")
    return tenant


async def _active_license_count(db: AsyncSession, tenant_id: str) -> int:
    return (
        await db.execute(
            select(func.count()).where(
                User.tenant_id == tenant_id,
                User.is_active.is_(True),
                User.license_status == "active",
            )
        )
    ).scalar_one()


@router.get("/dashboard")
async def dashboard(
    tenant_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_tenant_admin_or_superadmin),
):
    target_tenant_id = _tenant_id_for(admin, tenant_id)
    tenant = await _tenant_or_404(db, target_tenant_id)
    users = (await db.execute(select(func.count()).where(User.tenant_id == target_tenant_id))).scalar_one()
    active_licenses = await _active_license_count(db, target_tenant_id)
    contacts = (
        await db.execute(select(func.count()).where(Contact.tenant_id == target_tenant_id, Contact.deleted_at.is_(None)))
    ).scalar_one()
    enriched = (
        await db.execute(
            select(func.count()).where(
                Contact.tenant_id == target_tenant_id,
                Contact.deleted_at.is_(None),
                Contact.enrichment_status == "done",
            )
        )
    ).scalar_one()
    pending = (
        await db.execute(
            select(func.count()).where(
                Contact.tenant_id == target_tenant_id,
                Contact.deleted_at.is_(None),
                Contact.enrichment_status == "pending",
            )
        )
    ).scalar_one()
    recent_contacts = (
        await db.execute(
            select(Contact)
            .options(selectinload(Contact.contact_labels).selectinload(ContactLabel.label))
            .where(Contact.tenant_id == target_tenant_id, Contact.deleted_at.is_(None))
            .order_by(Contact.created_at.desc())
            .limit(10)
        )
    ).scalars().all()
    return {
        "tenant": {
            "id": tenant.id,
            "name": tenant.name,
            "plan": tenant.plan,
            "status": tenant.status,
            "license_limit": tenant.license_limit,
        },
        "totals": {
            "users": users,
            "active_licenses": active_licenses,
            "available_licenses": max(tenant.license_limit - active_licenses, 0),
            "contacts": contacts,
            "enriched_contacts": enriched,
            "pending_enrichment": pending,
        },
        "recent_contacts": [contact_schema(contact) for contact in recent_contacts],
    }


@router.get("/users")
async def list_users(
    tenant_id: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_tenant_admin_or_superadmin),
):
    target_tenant_id = _tenant_id_for(admin, tenant_id)
    q = select(User).options(selectinload(User.tenant)).where(User.tenant_id == target_tenant_id)
    if search:
        q = q.where(or_(User.email.ilike(f"%{search}%"), User.name.ilike(f"%{search}%")))
    rows = (await db.execute(q.order_by(User.created_at.desc()))).scalars().all()
    return {"items": [user_schema(user) for user in rows]}


@router.post("/users/invite", status_code=201)
async def invite_user(
    body: OrgUserInvite,
    tenant_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_tenant_admin_or_superadmin),
):
    target_tenant_id = _tenant_id_for(admin, tenant_id)
    tenant = await _tenant_or_404(db, target_tenant_id)
    if body.role not in {"user", ROLE_TENANT_ADMIN}:
        raise HTTPException(400, "Invalid organization role")
    if admin.role != ROLE_SUPERADMIN and body.role != "user":
        raise HTTPException(403, "Tenant admins can create only normal users")
    active = await _active_license_count(db, target_tenant_id)
    if active >= tenant.license_limit:
        raise HTTPException(400, "Tenant license limit reached")
    existing = (await db.execute(select(User).where(User.email == body.email))).scalar_one_or_none()
    if existing:
        raise HTTPException(400, "Email already registered")
    user = User(
        email=body.email,
        password_hash=hash_password(body.password),
        name=body.name,
        tenant_id=target_tenant_id,
        role=body.role,
        license_status="active",
        invited_by=admin.id,
    )
    db.add(user)
    await db.flush()
    user = (
        await db.execute(select(User).options(selectinload(User.tenant)).where(User.id == user.id))
    ).scalar_one()
    add_audit_log(db, admin, "org.user.invited", "user", user.id, target_tenant_id, body.model_dump(exclude={"password"}))
    return user_schema(user)


@router.put("/users/{user_id}")
async def update_user(
    user_id: str,
    body: OrgUserUpdate,
    tenant_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_tenant_admin_or_superadmin),
):
    target_tenant_id = _tenant_id_for(admin, tenant_id)
    user = (
        await db.execute(
            select(User).options(selectinload(User.tenant)).where(User.id == user_id, User.tenant_id == target_tenant_id)
        )
    ).scalar_one_or_none()
    if not user:
        raise HTTPException(404, "User not found")
    changes = body.model_dump(exclude_none=True)
    if changes.get("role") == ROLE_SUPERADMIN:
        raise HTTPException(400, "Organization admins cannot assign superadmin role")
    if changes.get("license_status", user.license_status) == "active" and changes.get("is_active", user.is_active):
        tenant = await _tenant_or_404(db, target_tenant_id)
        active = await _active_license_count(db, target_tenant_id)
        if user.license_status == "active" and user.is_active:
            active -= 1
        if active >= tenant.license_limit:
            raise HTTPException(400, "Tenant license limit reached")
    for field, value in changes.items():
        setattr(user, field, value)
    await db.flush()
    user = (
        await db.execute(select(User).options(selectinload(User.tenant)).where(User.id == user.id))
    ).scalar_one()
    add_audit_log(db, admin, "org.user.updated", "user", user.id, target_tenant_id, changes)
    return user_schema(user)


@router.post("/users/{user_id}/reset-password")
async def reset_user_password(
    user_id: str,
    body: OrgPasswordReset,
    tenant_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_tenant_admin_or_superadmin),
):
    if len(body.password) < 8:
        raise HTTPException(400, "Password must be at least 8 characters")
    target_tenant_id = _tenant_id_for(admin, tenant_id)
    user = (
        await db.execute(
            select(User).options(selectinload(User.tenant)).where(User.id == user_id, User.tenant_id == target_tenant_id)
        )
    ).scalar_one_or_none()
    if not user:
        raise HTTPException(404, "User not found")
    if admin.role != ROLE_SUPERADMIN and user.role != "user":
        raise HTTPException(403, "Tenant admins can reset only normal user passwords")
    user.password_hash = hash_password(body.password)
    add_audit_log(db, admin, "org.user.password_reset", "user", user.id, target_tenant_id)
    return {"ok": True, "user": user_schema(user)}


@router.get("/contacts")
async def list_contacts(
    tenant_id: Optional[str] = Query(None),
    user_id: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    enrichment_status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(25, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_tenant_admin_or_superadmin),
):
    target_tenant_id = _tenant_id_for(admin, tenant_id)
    q = (
        select(Contact)
        .options(selectinload(Contact.contact_labels).selectinload(ContactLabel.label))
        .where(Contact.tenant_id == target_tenant_id, Contact.deleted_at.is_(None))
        .order_by(Contact.created_at.desc())
    )
    if user_id:
        q = q.where(Contact.user_id == user_id)
    if enrichment_status:
        q = q.where(Contact.enrichment_status == enrichment_status)
    if search:
        q = q.where(
            or_(
                Contact.name.ilike(f"%{search}%"),
                Contact.company.ilike(f"%{search}%"),
                Contact.email.ilike(f"%{search}%"),
                Contact.job_title.ilike(f"%{search}%"),
            )
        )
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    contacts = (await db.execute(q.offset((page - 1) * per_page).limit(per_page))).scalars().all()
    return {
        "items": [contact_schema(contact) for contact in contacts],
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": (total + per_page - 1) // per_page,
    }


@router.get("/contacts/{contact_id}")
async def get_contact(
    contact_id: str,
    tenant_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_tenant_admin_or_superadmin),
):
    target_tenant_id = _tenant_id_for(admin, tenant_id)
    contact = (
        await db.execute(
            select(Contact)
            .options(selectinload(Contact.contact_labels).selectinload(ContactLabel.label))
            .where(Contact.id == contact_id, Contact.tenant_id == target_tenant_id, Contact.deleted_at.is_(None))
        )
    ).scalar_one_or_none()
    if not contact:
        raise HTTPException(404, "Contact not found")
    add_audit_log(db, admin, "org.contact.viewed", "contact", contact.id, target_tenant_id)
    return contact_schema(contact)


@router.post("/contacts/{contact_id}/enrich", status_code=202)
async def enrich_contact(
    contact_id: str,
    tenant_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_tenant_admin_or_superadmin),
):
    target_tenant_id = _tenant_id_for(admin, tenant_id)
    contact = (
        await db.execute(
            select(Contact).where(Contact.id == contact_id, Contact.tenant_id == target_tenant_id, Contact.deleted_at.is_(None))
        )
    ).scalar_one_or_none()
    if not contact:
        raise HTTPException(404, "Contact not found")
    contact.enrichment_status = "pending"
    contact.updated_at = datetime.now(timezone.utc)
    from ...workers.tasks import enrich_contact_task

    enrich_contact_task.delay(
        str(contact.id),
        {
            "name": contact.name,
            "company": contact.company,
            "email": contact.email,
            "website": contact.website,
            "linkedin": contact.linkedin,
            "instagram": contact.instagram,
            "job_title": contact.job_title,
            "tenant_id": contact.tenant_id,
        },
    )
    add_audit_log(db, admin, "org.contact.enrichment_queued", "contact", contact.id, target_tenant_id)
    return {"contact_id": contact_id, "status": "queued"}


@router.get("/export/contacts.csv")
async def export_contacts_csv(
    tenant_id: Optional[str] = Query(None),
    user_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_tenant_admin_or_superadmin),
):
    target_tenant_id = _tenant_id_for(admin, tenant_id)
    q = select(Contact).where(Contact.tenant_id == target_tenant_id, Contact.deleted_at.is_(None))
    if user_id:
        q = q.where(Contact.user_id == user_id)
    contacts = (await db.execute(q.order_by(Contact.created_at.desc()))).scalars().all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "Name",
            "Email",
            "Phone",
            "Company",
            "Job Title",
            "Website",
            "LinkedIn",
            "Instagram",
            "Department",
            "Enrichment Status",
            "Scanned By User ID",
            "Created At",
        ]
    )
    for contact in contacts:
        writer.writerow(
            [
                contact.name or "",
                contact.email or "",
                contact.phone or "",
                contact.company or "",
                contact.job_title or "",
                contact.website or "",
                contact.linkedin or "",
                contact.instagram or "",
                contact.department or "",
                contact.enrichment_status or "",
                contact.user_id or "",
                contact.created_at.isoformat() if contact.created_at else "",
            ]
        )
    add_audit_log(
        db,
        admin,
        "org.contacts.exported_csv",
        "tenant",
        target_tenant_id,
        target_tenant_id,
        {"count": len(contacts), "user_id": user_id},
    )
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue().encode("utf-8-sig")]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=inai-organization-contacts.csv"},
    )
