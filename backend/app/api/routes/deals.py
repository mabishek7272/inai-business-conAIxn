from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone
from pydantic import BaseModel
from typing import Optional
from ...core.database import get_db
from ...core.deps import get_current_user
from ...models.user import User
from ...models.deal import Deal

router = APIRouter(prefix="/deals", tags=["deals"])

STAGES = ["intro", "meeting", "diligence", "term_sheet", "closed", "passed"]


class DealCreate(BaseModel):
    company_name: str
    contact_id: Optional[str] = None
    founder_name: Optional[str] = None
    sector: Optional[str] = None
    funding_stage: Optional[str] = None
    ask_amount: Optional[str] = None
    website: Optional[str] = None
    notes: Optional[str] = None


class DealUpdate(BaseModel):
    company_name: Optional[str] = None
    stage: Optional[str] = None
    sector: Optional[str] = None
    funding_stage: Optional[str] = None
    ask_amount: Optional[str] = None
    website: Optional[str] = None
    notes: Optional[str] = None
    founder_name: Optional[str] = None


def deal_schema(d: Deal) -> dict:
    return {
        "id": d.id,
        "user_id": d.user_id,
        "contact_id": d.contact_id,
        "company_name": d.company_name,
        "stage": d.stage,
        "sector": d.sector,
        "funding_stage": d.funding_stage,
        "ask_amount": d.ask_amount,
        "website": d.website,
        "notes": d.notes,
        "founder_name": d.founder_name,
        "created_at": d.created_at.isoformat(),
        "updated_at": d.updated_at.isoformat(),
    }


@router.get("")
async def list_deals(
    stage: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = select(Deal).where(Deal.user_id == user.id)
    if stage:
        q = q.where(Deal.stage == stage)
    q = q.order_by(Deal.created_at.desc())
    items = (await db.execute(q)).scalars().all()
    # Group by stage for Kanban
    kanban: dict = {s: [] for s in STAGES}
    for d in items:
        if d.stage in kanban:
            kanban[d.stage].append(deal_schema(d))
    return {"kanban": kanban, "items": [deal_schema(d) for d in items]}


@router.post("", status_code=201)
async def create_deal(
    body: DealCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    d = Deal(user_id=str(user.id), **body.model_dump())
    db.add(d)
    await db.commit()
    await db.refresh(d)
    return deal_schema(d)


@router.put("/{deal_id}")
async def update_deal(
    deal_id: str,
    body: DealUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    d = (await db.execute(
        select(Deal).where(Deal.id == deal_id, Deal.user_id == user.id)
    )).scalar_one_or_none()
    if not d:
        raise HTTPException(404, "Deal not found")
    for field, val in body.model_dump(exclude_none=True).items():
        setattr(d, field, val)
    d.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(d)
    return deal_schema(d)


@router.delete("/{deal_id}", status_code=204)
async def delete_deal(
    deal_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    d = (await db.execute(
        select(Deal).where(Deal.id == deal_id, Deal.user_id == user.id)
    )).scalar_one_or_none()
    if not d:
        raise HTTPException(404, "Deal not found")
    await db.delete(d)
    await db.commit()
