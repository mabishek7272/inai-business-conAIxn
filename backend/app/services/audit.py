import json
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from ..models.audit import AuditLog
from ..models.user import User


def add_audit_log(
    db: AsyncSession,
    actor: User | None,
    action: str,
    entity_type: str | None = None,
    entity_id: str | None = None,
    tenant_id: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> None:
    db.add(
        AuditLog(
            actor_user_id=actor.id if actor else None,
            tenant_id=tenant_id or (actor.tenant_id if actor else None),
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            metadata_json=json.dumps(metadata or {}),
        )
    )
