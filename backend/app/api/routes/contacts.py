from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload
from datetime import datetime, timezone
from pydantic import BaseModel
from typing import Optional
from ...core.database import get_db
from ...core.deps import get_current_user
from ...models.user import User
from ...models.contact import Contact
from ...models.label import Label, ContactLabel
from ...models.enrichment import ContactEnrichmentRun, ContactEnrichmentSource

router = APIRouter(prefix="/contacts", tags=["contacts"])


class ContactUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    job_title: Optional[str] = None
    website: Optional[str] = None
    linkedin: Optional[str] = None
    instagram: Optional[str] = None
    address: Optional[str] = None
    department: Optional[str] = None
    notes: Optional[str] = None


class LabelAssign(BaseModel):
    label_ids: list[str]


def contact_schema(c: Contact) -> dict:
    import json as _json
    def _list_field(value):
        if not value:
            return None
        try:
            parsed = _json.loads(value)
            return parsed if isinstance(parsed, list) else [parsed]
        except Exception:
            return [value]

    key_facts = _list_field(c.key_facts)

    return {
        "id": c.id,
        "user_id": c.user_id,
        "tenant_id": c.tenant_id,
        "name": c.name,
        "email": c.email,
        "phone": c.phone,
        "company": c.company,
        "job_title": c.job_title,
        "website": c.website,
        "linkedin": c.linkedin,
        "address": c.address,
        "department": c.department,
        "card_image_path": c.card_image_path,
        "extraction_confidence": c.extraction_confidence,
        "notes": c.notes,
        # Enrichment
        "bio": c.bio,
        "twitter": c.twitter,
        "instagram": c.instagram,
        "company_description": c.company_description,
        "company_industry": c.company_industry,
        "company_size": c.company_size,
        "company_founded": c.company_founded,
        "company_headquarters": c.company_headquarters,
        "key_facts": key_facts,
        "interests": _list_field(c.interests),
        "achievements": _list_field(c.achievements),
        "business_points": _list_field(c.business_points),
        "selling_points": _list_field(c.selling_points),
        "notable_dates": _list_field(c.notable_dates),
        "relationship_insights": c.relationship_insights,
        "enrichment_status": c.enrichment_status,
        "enriched_at": c.enriched_at.isoformat() if c.enriched_at else None,
        "labels": [
            {"id": l.id, "name": l.name, "colour": l.colour}
            for l in c.labels
        ],
        "created_at": c.created_at.isoformat(),
        "updated_at": c.updated_at.isoformat(),
    }


@router.get("")
async def list_contacts(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None),
    label_id: Optional[str] = Query(None),
    sort: str = Query("date"),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = (
        select(Contact)
        .options(selectinload(Contact.contact_labels).selectinload(ContactLabel.label))
        .where(Contact.user_id == user.id, Contact.deleted_at.is_(None))
    )

    if search:
        q = q.where(
            or_(
                Contact.name.ilike(f"%{search}%"),
                Contact.company.ilike(f"%{search}%"),
                Contact.email.ilike(f"%{search}%"),
                Contact.job_title.ilike(f"%{search}%"),
            )
        )

    if label_id:
        q = q.join(ContactLabel, ContactLabel.contact_id == Contact.id).where(
            ContactLabel.label_id == label_id
        )

    order_map = {
        "name": Contact.name,
        "company": Contact.company,
        "date": Contact.created_at.desc(),
    }
    q = q.order_by(order_map.get(sort, Contact.created_at.desc()))

    count_q = select(func.count()).select_from(q.subquery())
    total = (await db.execute(count_q)).scalar_one()

    q = q.offset((page - 1) * per_page).limit(per_page)
    items = (await db.execute(q)).scalars().all()

    return {
        "items": [contact_schema(c) for c in items],
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": (total + per_page - 1) // per_page,
    }


@router.get("/stats")
async def contact_stats(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    from datetime import timedelta
    from sqlalchemy import cast, Date as SADate

    total = (await db.execute(
        select(func.count()).where(Contact.user_id == user.id, Contact.deleted_at.is_(None))
    )).scalar_one()

    week_ago = datetime.now(timezone.utc) - timedelta(days=7)
    this_week = (await db.execute(
        select(func.count()).where(
            Contact.user_id == user.id,
            Contact.deleted_at.is_(None),
            Contact.created_at >= week_ago,
        )
    )).scalar_one()

    date_rows = (await db.execute(
        select(func.cast(Contact.created_at, SADate).label("d"))
        .where(Contact.user_id == user.id, Contact.deleted_at.is_(None))
        .distinct()
        .order_by(func.cast(Contact.created_at, SADate).desc())
    )).scalars().all()

    streak = 0
    if date_rows:
        today = datetime.now(timezone.utc).date()
        yesterday = today - timedelta(days=1)
        if date_rows[0] in (today, yesterday):
            expected = date_rows[0]
            for d in date_rows:
                if d == expected:
                    streak += 1
                    expected = d - timedelta(days=1)
                else:
                    break

    if total < 10:
        level, level_name, next_milestone = 1, "Card Novice", 10
    elif total < 25:
        level, level_name, next_milestone = 2, "Connector", 25
    elif total < 50:
        level, level_name, next_milestone = 3, "Networker", 50
    elif total < 100:
        level, level_name, next_milestone = 4, "Power Networker", 100
    else:
        level, level_name, next_milestone = 5, "Contact Legend", None

    return {
        "total": total,
        "this_week": this_week,
        "streak": streak,
        "level": level,
        "level_name": level_name,
        "next_milestone": next_milestone,
    }


def _json_or_default(value: str | None, default):
    import json

    if not value:
        return default
    try:
        return json.loads(value)
    except Exception:
        return default


@router.get("/{contact_id}/enrichment")
async def get_contact_enrichment(
    contact_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    contact = (await db.execute(
        select(Contact).where(Contact.id == contact_id, Contact.user_id == user.id, Contact.deleted_at.is_(None))
    )).scalar_one_or_none()
    if not contact:
        raise HTTPException(404, "Contact not found")

    run = (await db.execute(
        select(ContactEnrichmentRun)
        .where(ContactEnrichmentRun.contact_id == contact_id)
        .order_by(ContactEnrichmentRun.started_at.desc())
        .limit(1)
    )).scalar_one_or_none()
    if not run:
        return {"contact_id": contact_id, "run": None, "fields": {}, "provider_errors": {}, "sources": []}

    sources = (await db.execute(
        select(ContactEnrichmentSource)
        .where(ContactEnrichmentSource.run_id == run.id)
        .order_by(ContactEnrichmentSource.observed_at.asc())
    )).scalars().all()

    return {
        "contact_id": contact_id,
        "run": {
            "id": run.id,
            "status": run.status,
            "started_at": run.started_at.isoformat() if run.started_at else None,
            "finished_at": run.finished_at.isoformat() if run.finished_at else None,
        },
        "fields": _json_or_default(run.normalized_fields_json, {}),
        "provider_errors": _json_or_default(run.provider_summary, {}),
        "sources": [
            {
                "id": source.id,
                "provider": source.provider,
                "source_type": source.source_type,
                "url": source.url,
                "title": source.title,
                "snippet": source.snippet,
                "confidence": source.confidence,
                "fields": _json_or_default(source.fields_json, {}),
                "raw": _json_or_default(source.raw_json, {}),
                "observed_at": source.observed_at.isoformat() if source.observed_at else None,
            }
            for source in sources
        ],
    }


@router.post("/{contact_id}/enrich/deep", status_code=202)
async def trigger_deep_enrichment(
    contact_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    contact = (await db.execute(
        select(Contact).where(Contact.id == contact_id, Contact.user_id == user.id, Contact.deleted_at.is_(None))
    )).scalar_one_or_none()
    if not contact:
        raise HTTPException(404, "Contact not found")

    contact.enrichment_status = "pending"
    await db.flush()

    from ...workers.tasks import enrich_contact_task

    enrich_contact_task.delay(str(contact.id), {
        "name": contact.name,
        "company": contact.company,
        "email": contact.email,
        "website": contact.website,
        "linkedin": contact.linkedin,
        "instagram": contact.instagram,
        "job_title": contact.job_title,
        "tenant_id": contact.tenant_id or user.tenant_id,
    })
    return {"contact_id": contact_id, "status": "queued"}


@router.get("/{contact_id}")
async def get_contact(
    contact_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = (
        select(Contact)
        .options(selectinload(Contact.contact_labels).selectinload(ContactLabel.label))
        .where(Contact.id == contact_id, Contact.user_id == user.id, Contact.deleted_at.is_(None))
    )
    c = (await db.execute(q)).scalar_one_or_none()
    if not c:
        raise HTTPException(404, "Contact not found")
    return contact_schema(c)


@router.put("/{contact_id}")
async def update_contact(
    contact_id: str,
    body: ContactUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    c = (
        await db.execute(
            select(Contact)
            .options(selectinload(Contact.contact_labels).selectinload(ContactLabel.label))
            .where(Contact.id == contact_id, Contact.user_id == user.id)
        )
    ).scalar_one_or_none()
    if not c:
        raise HTTPException(404, "Contact not found")

    for field, val in body.model_dump(exclude_none=True).items():
        setattr(c, field, val)
    c.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(c)
    return contact_schema(c)


@router.delete("/{contact_id}", status_code=204)
async def delete_contact(
    contact_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    c = (
        await db.execute(
            select(Contact).where(Contact.id == contact_id, Contact.user_id == user.id)
        )
    ).scalar_one_or_none()
    if not c:
        raise HTTPException(404, "Contact not found")
    c.deleted_at = datetime.now(timezone.utc)


@router.post("/{contact_id}/labels")
async def assign_labels(
    contact_id: str,
    body: LabelAssign,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    c = (
        await db.execute(
            select(Contact)
            .options(selectinload(Contact.contact_labels).selectinload(ContactLabel.label))
            .where(Contact.id == contact_id, Contact.user_id == user.id)
        )
    ).scalar_one_or_none()
    if not c:
        raise HTTPException(404, "Contact not found")

    # Only allow assigning labels the caller actually owns (prevents cross-user IDOR).
    owned_label_ids = set(
        (
            await db.execute(
                select(Label.id).where(Label.id.in_(body.label_ids), Label.user_id == user.id)
            )
        ).scalars().all()
    ) if body.label_ids else set()

    invalid = [lid for lid in body.label_ids if lid not in owned_label_ids]
    if invalid:
        raise HTTPException(400, f"Unknown or unauthorized label(s): {', '.join(invalid)}")

    existing_ids = {cl.label_id for cl in c.contact_labels}
    for lid in body.label_ids:
        if lid not in existing_ids:
            db.add(ContactLabel(contact_id=contact_id, label_id=lid))

    await db.flush()
    await db.refresh(c)
    return contact_schema(c)
