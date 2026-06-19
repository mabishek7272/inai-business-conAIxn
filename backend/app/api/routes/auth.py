from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select
from datetime import datetime, timezone
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
from ...core.database import get_db
from ...core.deps import get_current_user
from ...core.ratelimit import rate_limit
from ...core.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from ...models.user import User
from ...models.tenant import Tenant
from ...core.config import settings

router = APIRouter(prefix="/auth", tags=["auth"])

# bcrypt only considers the first 72 bytes; cap input to avoid silent truncation surprises.
PASSWORD_MIN = 8
PASSWORD_MAX = 72


def validate_password(value: str) -> str:
    if value is None or len(value) < PASSWORD_MIN:
        raise ValueError(f"Password must be at least {PASSWORD_MIN} characters")
    if len(value.encode("utf-8")) > PASSWORD_MAX:
        raise ValueError(f"Password must be at most {PASSWORD_MAX} bytes")
    if not any(c.isalpha() for c in value) or not any(c.isdigit() for c in value):
        raise ValueError("Password must contain both letters and numbers")
    return value


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str = Field(min_length=1, max_length=120)

    _check_password = field_validator("password")(validate_password)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class PushTokenRequest(BaseModel):
    push_token: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

    _check_password = field_validator("new_password")(validate_password)


class BootstrapSuperadminRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=PASSWORD_MIN)
    name: str = Field(min_length=1, max_length=120)
    bootstrap_token: str

    _check_password = field_validator("password")(validate_password)


def user_response(user: User, access_token: str, refresh_token: str):
    return {
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "tenant_id": user.tenant_id,
            "role": user.role,
            "license_status": user.license_status,
            "created_at": user.created_at,
        },
        "access_token": access_token,
        "refresh_token": refresh_token,
    }


def _slug_from_email(email: str) -> str:
    import re

    base = email.lower().replace("@", "-")
    base = re.sub(r"[^a-z0-9]+", "-", base).strip("-") or "user"
    return f"personal-{base}"


@router.post(
    "/register",
    status_code=201,
    dependencies=[Depends(rate_limit("register", limit=5, window=3600))],
)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == body.email))
    if existing.scalar_one_or_none():
        raise HTTPException(400, detail="Email already registered")

    tenant = Tenant(
        name=f"{body.name}'s Workspace",
        slug=_slug_from_email(str(body.email)),
        plan="personal",
        license_limit=1,
    )
    db.add(tenant)
    await db.flush()

    user = User(
        email=body.email,
        password_hash=hash_password(body.password),
        name=body.name,
        tenant_id=tenant.id,
        role="user",
        license_status="active",
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)

    return user_response(user, create_access_token(user.id), create_refresh_token(user.id))


@router.post(
    "/bootstrap-superadmin",
    status_code=201,
    dependencies=[Depends(rate_limit("bootstrap", limit=5, window=3600))],
)
async def bootstrap_superadmin(body: BootstrapSuperadminRequest, db: AsyncSession = Depends(get_db)):
    if not settings.ADMIN_BOOTSTRAP_TOKEN or body.bootstrap_token != settings.ADMIN_BOOTSTRAP_TOKEN:
        raise HTTPException(403, detail="Bootstrap is not enabled")
    count = (await db.execute(select(func.count()).where(User.role == "superadmin"))).scalar_one()
    if count >= 2:
        raise HTTPException(400, detail="Only two superadmin accounts are allowed")
    existing = (await db.execute(select(User).where(User.email == body.email))).scalar_one_or_none()
    if existing:
        if existing.role != "superadmin":
            existing.role = "superadmin"
            existing.license_status = "active"
            existing.is_active = True
        return user_response(existing, create_access_token(existing.id), create_refresh_token(existing.id))

    user = User(
        email=body.email,
        password_hash=hash_password(body.password),
        name=body.name,
        role="superadmin",
        license_status="active",
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return user_response(user, create_access_token(user.id), create_refresh_token(user.id))


@router.post("/login", dependencies=[Depends(rate_limit("login", limit=100, window=300))])
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == body.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, detail="Invalid credentials")

    user.last_login = datetime.now(timezone.utc)
    return user_response(user, create_access_token(user.id), create_refresh_token(user.id))


@router.put("/push-token")
async def update_push_token(
    body: PushTokenRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    user.push_token = body.push_token
    await db.commit()
    return {"ok": True}


@router.get("/me")
async def me(user: User = Depends(get_current_user)):
    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "tenant_id": user.tenant_id,
        "role": user.role,
        "license_status": user.license_status,
        "created_at": user.created_at,
    }


@router.post("/change-password")
async def change_password(
    body: ChangePasswordRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if not verify_password(body.current_password, user.password_hash):
        raise HTTPException(400, detail="Current password is incorrect")
    user.password_hash = hash_password(body.new_password)
    return {"ok": True}


@router.post("/refresh", dependencies=[Depends(rate_limit("refresh", limit=120, window=300))])
async def refresh(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    user_id = decode_token(body.refresh_token, token_type="refresh")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(401, detail="User not found")
    return {
        "access_token": create_access_token(user.id),
        "refresh_token": create_refresh_token(user.id),
    }
