import json
import re
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, EmailStr
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ...core.database import get_db
from ...core.deps import ROLE_SUPERADMIN, get_superadmin
from ...core.security import hash_password
from ...models.audit import AuditLog
from ...models.contact import Contact
from ...models.label import ContactLabel
from ...models.tenant import Tenant
from ...models.user import User
from ...services.audit import add_audit_log
from .contacts import contact_schema

router = APIRouter(prefix="/admin", tags=["admin"])


class TenantCreate(BaseModel):
    name: str
    slug: Optional[str] = None
    plan: str = "business"
    license_limit: int = 5
    notes: Optional[str] = None


class TenantUpdate(BaseModel):
    name: Optional[str] = None
    slug: Optional[str] = None
    plan: Optional[str] = None
    status: Optional[str] = None
    license_limit: Optional[int] = None
    notes: Optional[str] = None


class AdminUserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str
    tenant_id: Optional[str] = None
    role: str = "tenant_admin"
    license_status: str = "active"


class AdminUserUpdate(BaseModel):
    name: Optional[str] = None
    tenant_id: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None
    license_status: Optional[str] = None


class PasswordReset(BaseModel):
    password: str


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "tenant"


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


def tenant_schema(tenant: Tenant, active_licenses: int = 0) -> dict:
    return {
        "id": tenant.id,
        "name": tenant.name,
        "slug": tenant.slug,
        "plan": tenant.plan,
        "status": tenant.status,
        "license_limit": tenant.license_limit,
        "active_licenses": active_licenses,
        "notes": tenant.notes,
        "created_at": tenant.created_at.isoformat() if tenant.created_at else None,
        "updated_at": tenant.updated_at.isoformat() if tenant.updated_at else None,
    }


def user_schema(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "tenant_id": user.tenant_id,
        "tenant": user.tenant.name if user.tenant else None,
        "role": user.role,
        "is_active": user.is_active,
        "license_status": user.license_status,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "last_login": user.last_login.isoformat() if user.last_login else None,
    }


@router.get("/dashboard")
async def dashboard(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_superadmin),
):
    tenant_count = (await db.execute(select(func.count()).select_from(Tenant))).scalar_one()
    user_count = (await db.execute(select(func.count()).select_from(User))).scalar_one()
    contact_count = (await db.execute(select(func.count()).select_from(Contact))).scalar_one()
    enriched_count = (
        await db.execute(select(func.count()).where(Contact.enrichment_status == "done"))
    ).scalar_one()
    pending_count = (
        await db.execute(select(func.count()).where(Contact.enrichment_status == "pending"))
    ).scalar_one()
    failed_count = (
        await db.execute(select(func.count()).where(Contact.enrichment_status == "failed"))
    ).scalar_one()

    recent_contacts = (
        await db.execute(
            select(Contact)
            .options(selectinload(Contact.contact_labels).selectinload(ContactLabel.label))
            .order_by(Contact.created_at.desc())
            .limit(10)
        )
    ).scalars().all()

    return {
        "totals": {
            "tenants": tenant_count,
            "users": user_count,
            "contacts": contact_count,
            "enriched_contacts": enriched_count,
            "pending_enrichment": pending_count,
            "failed_enrichment": failed_count,
        },
        "recent_contacts": [contact_schema(c) for c in recent_contacts],
    }


@router.get("/tenants")
async def list_tenants(
    search: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_superadmin),
):
    q = select(Tenant).order_by(Tenant.created_at.desc())
    if search:
        q = q.where(or_(Tenant.name.ilike(f"%{search}%"), Tenant.slug.ilike(f"%{search}%")))
    tenants = (await db.execute(q)).scalars().all()
    return {
        "items": [
            tenant_schema(tenant, await _active_license_count(db, tenant.id))
            for tenant in tenants
        ]
    }


@router.post("/tenants", status_code=201)
async def create_tenant(
    body: TenantCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_superadmin),
):
    slug = body.slug or _slug(body.name)
    existing = (await db.execute(select(Tenant).where(Tenant.slug == slug))).scalar_one_or_none()
    if existing:
        raise HTTPException(400, "Tenant slug already exists")
    tenant = Tenant(
        name=body.name,
        slug=slug,
        plan=body.plan,
        license_limit=max(1, body.license_limit),
        notes=body.notes,
    )
    db.add(tenant)
    await db.flush()
    add_audit_log(db, admin, "tenant.created", "tenant", tenant.id, tenant.id, body.model_dump())
    return tenant_schema(tenant)


@router.put("/tenants/{tenant_id}")
async def update_tenant(
    tenant_id: str,
    body: TenantUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_superadmin),
):
    tenant = (await db.execute(select(Tenant).where(Tenant.id == tenant_id))).scalar_one_or_none()
    if not tenant:
        raise HTTPException(404, "Tenant not found")
    changes = body.model_dump(exclude_none=True)
    if "slug" in changes:
        existing = (
            await db.execute(select(Tenant).where(Tenant.slug == changes["slug"], Tenant.id != tenant_id))
        ).scalar_one_or_none()
        if existing:
            raise HTTPException(400, "Tenant slug already exists")
    for field, value in changes.items():
        if field == "license_limit":
            value = max(1, int(value))
        setattr(tenant, field, value)
    tenant.updated_at = datetime.now(timezone.utc)
    add_audit_log(db, admin, "tenant.updated", "tenant", tenant.id, tenant.id, changes)
    return tenant_schema(tenant, await _active_license_count(db, tenant.id))


@router.get("/users")
async def list_users(
    tenant_id: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_superadmin),
):
    q = select(User).options(selectinload(User.tenant)).order_by(User.created_at.desc())
    if tenant_id:
        q = q.where(User.tenant_id == tenant_id)
    if role:
        q = q.where(User.role == role)
    if search:
        q = q.where(or_(User.email.ilike(f"%{search}%"), User.name.ilike(f"%{search}%")))
    users = (await db.execute(q)).scalars().all()
    return {"items": [user_schema(user) for user in users]}


@router.post("/users", status_code=201)
async def create_user(
    body: AdminUserCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_superadmin),
):
    if body.role == ROLE_SUPERADMIN:
        count = (await db.execute(select(func.count()).where(User.role == ROLE_SUPERADMIN))).scalar_one()
        if count >= 2:
            raise HTTPException(400, "Only two superadmin accounts are allowed")
    if body.tenant_id:
        tenant = (await db.execute(select(Tenant).where(Tenant.id == body.tenant_id))).scalar_one_or_none()
        if not tenant:
            raise HTTPException(404, "Tenant not found")
        if body.license_status == "active":
            active = await _active_license_count(db, body.tenant_id)
            if active >= tenant.license_limit:
                raise HTTPException(400, "Tenant license limit reached")
    existing = (await db.execute(select(User).where(User.email == body.email))).scalar_one_or_none()
    if existing:
        raise HTTPException(400, "Email already registered")
    user = User(
        email=body.email,
        password_hash=hash_password(body.password),
        name=body.name,
        tenant_id=body.tenant_id,
        role=body.role,
        license_status=body.license_status,
        invited_by=admin.id,
    )
    db.add(user)
    await db.flush()
    user = (
        await db.execute(select(User).options(selectinload(User.tenant)).where(User.id == user.id))
    ).scalar_one()
    add_audit_log(db, admin, "user.created", "user", user.id, user.tenant_id, body.model_dump(exclude={"password"}))
    return user_schema(user)


@router.put("/users/{user_id}")
async def update_user(
    user_id: str,
    body: AdminUserUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_superadmin),
):
    user = (
        await db.execute(select(User).options(selectinload(User.tenant)).where(User.id == user_id))
    ).scalar_one_or_none()
    if not user:
        raise HTTPException(404, "User not found")
    changes = body.model_dump(exclude_none=True)
    new_role = changes.get("role", user.role)
    if new_role == ROLE_SUPERADMIN and user.role != ROLE_SUPERADMIN:
        count = (await db.execute(select(func.count()).where(User.role == ROLE_SUPERADMIN))).scalar_one()
        if count >= 2:
            raise HTTPException(400, "Only two superadmin accounts are allowed")
    new_tenant_id = changes.get("tenant_id", user.tenant_id)
    new_license = changes.get("license_status", user.license_status)
    new_active = changes.get("is_active", user.is_active)
    if new_tenant_id and new_license == "active" and new_active:
        tenant = (await db.execute(select(Tenant).where(Tenant.id == new_tenant_id))).scalar_one_or_none()
        if not tenant:
            raise HTTPException(404, "Tenant not found")
        active = await _active_license_count(db, new_tenant_id)
        if user.tenant_id == new_tenant_id and user.license_status == "active" and user.is_active:
            active -= 1
        if active >= tenant.license_limit:
            raise HTTPException(400, "Tenant license limit reached")
    for field, value in changes.items():
        setattr(user, field, value)
    await db.flush()
    user = (
        await db.execute(select(User).options(selectinload(User.tenant)).where(User.id == user.id))
    ).scalar_one()
    add_audit_log(db, admin, "user.updated", "user", user.id, user.tenant_id, changes)
    return user_schema(user)


@router.post("/users/{user_id}/reset-password")
async def reset_user_password(
    user_id: str,
    body: PasswordReset,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_superadmin),
):
    if len(body.password) < 8:
        raise HTTPException(400, "Password must be at least 8 characters")
    user = (
        await db.execute(select(User).options(selectinload(User.tenant)).where(User.id == user_id))
    ).scalar_one_or_none()
    if not user:
        raise HTTPException(404, "User not found")
    user.password_hash = hash_password(body.password)
    add_audit_log(db, admin, "user.password_reset", "user", user.id, user.tenant_id)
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
    admin: User = Depends(get_superadmin),
):
    q = (
        select(Contact)
        .options(selectinload(Contact.contact_labels).selectinload(ContactLabel.label))
        .where(Contact.deleted_at.is_(None))
        .order_by(Contact.created_at.desc())
    )
    if tenant_id:
        q = q.where(Contact.tenant_id == tenant_id)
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


@router.get("/audit-logs")
async def audit_logs(
    tenant_id: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_superadmin),
):
    q = select(AuditLog).order_by(AuditLog.created_at.desc())
    if tenant_id:
        q = q.where(AuditLog.tenant_id == tenant_id)
    if action:
        q = q.where(AuditLog.action == action)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    rows = (await db.execute(q.offset((page - 1) * per_page).limit(per_page))).scalars().all()
    return {
        "items": [
            {
                "id": row.id,
                "actor_user_id": row.actor_user_id,
                "tenant_id": row.tenant_id,
                "action": row.action,
                "entity_type": row.entity_type,
                "entity_id": row.entity_id,
                "metadata": json.loads(row.metadata_json or "{}"),
                "created_at": row.created_at.isoformat() if row.created_at else None,
            }
            for row in rows
        ],
        "total": total,
        "page": page,
        "per_page": per_page,
    }
