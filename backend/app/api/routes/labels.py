from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
from typing import Optional
from ...core.database import get_db
from ...core.deps import get_current_user
from ...models.user import User
from ...models.label import Label, ContactLabel

router = APIRouter(prefix="/labels", tags=["labels"])


class LabelCreate(BaseModel):
    name: str
    colour: str = "#D4AF37"


class LabelUpdate(BaseModel):
    name: Optional[str] = None
    colour: Optional[str] = None


async def label_schema(label: Label, db: AsyncSession) -> dict:
    count_q = select(func.count()).where(ContactLabel.label_id == label.id)
    count = (await db.execute(count_q)).scalar_one()
    return {
        "id": label.id,
        "name": label.name,
        "colour": label.colour,
        "contact_count": count,
        "created_at": label.created_at.isoformat(),
    }


@router.get("")
async def list_labels(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    labels = (
        await db.execute(select(Label).where(Label.user_id == user.id).order_by(Label.name))
    ).scalars().all()
    return [await label_schema(l, db) for l in labels]


@router.post("", status_code=201)
async def create_label(
    body: LabelCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    label = Label(user_id=user.id, name=body.name, colour=body.colour)
    db.add(label)
    await db.flush()
    await db.refresh(label)
    return await label_schema(label, db)


@router.put("/{label_id}")
async def update_label(
    label_id: str,
    body: LabelUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    label = (
        await db.execute(select(Label).where(Label.id == label_id, Label.user_id == user.id))
    ).scalar_one_or_none()
    if not label:
        raise HTTPException(404, "Label not found")
    if body.name:
        label.name = body.name
    if body.colour:
        label.colour = body.colour
    return await label_schema(label, db)


@router.delete("/{label_id}", status_code=204)
async def delete_label(
    label_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    label = (
        await db.execute(select(Label).where(Label.id == label_id, Label.user_id == user.id))
    ).scalar_one_or_none()
    if not label:
        raise HTTPException(404, "Label not found")
    await db.delete(label)
