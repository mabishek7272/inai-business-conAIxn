from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .database import get_db
from .security import decode_token
from ..models.user import User

bearer = HTTPBearer()

ROLE_SUPERADMIN = "superadmin"
ROLE_TENANT_ADMIN = "tenant_admin"
ROLE_USER = "user"
ACTIVE_LICENSE = "active"


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    db: AsyncSession = Depends(get_db),
) -> User:
    user_id = decode_token(credentials.credentials)
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="User is inactive")
    return user


def require_roles(*roles: str):
    async def _dependency(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user

    return _dependency


async def get_superadmin(user: User = Depends(get_current_user)) -> User:
    if user.role != ROLE_SUPERADMIN:
        raise HTTPException(status_code=403, detail="Superadmin access required")
    return user


async def get_tenant_admin_or_superadmin(user: User = Depends(get_current_user)) -> User:
    if user.role not in {ROLE_SUPERADMIN, ROLE_TENANT_ADMIN}:
        raise HTTPException(status_code=403, detail="Admin access required")
    if user.role == ROLE_TENANT_ADMIN and not user.tenant_id:
        raise HTTPException(status_code=403, detail="Tenant admin is not assigned to a tenant")
    return user


async def get_licensed_user(user: User = Depends(get_current_user)) -> User:
    if user.role != ROLE_SUPERADMIN and user.license_status != ACTIVE_LICENSE:
        raise HTTPException(status_code=403, detail="License is not active")
    return user


def can_access_tenant(user: User, tenant_id: str | None) -> bool:
    if user.role == ROLE_SUPERADMIN:
        return True
    return bool(tenant_id and user.tenant_id == tenant_id)
