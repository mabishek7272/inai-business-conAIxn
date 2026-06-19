from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from datetime import datetime, timezone
from pydantic import BaseModel
from typing import Optional
from ...core.database import get_db
from ...core.deps import get_current_user
from ...models.user import User
from ...models.task import Task

router = APIRouter(prefix="/tasks", tags=["tasks"])


class TaskCreate(BaseModel):
    title: str
    notes: Optional[str] = None
    due_at: Optional[datetime] = None
    priority: str = "medium"
    category: str = "followup"
    contact_id: Optional[str] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    notes: Optional[str] = None
    due_at: Optional[datetime] = None
    priority: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = None


def task_schema(t: Task) -> dict:
    return {
        "id": t.id,
        "user_id": t.user_id,
        "contact_id": t.contact_id,
        "title": t.title,
        "notes": t.notes,
        "due_at": t.due_at.isoformat() if t.due_at else None,
        "priority": t.priority,
        "category": t.category,
        "status": t.status,
        "completed_at": t.completed_at.isoformat() if t.completed_at else None,
        "created_at": t.created_at.isoformat(),
        "updated_at": t.updated_at.isoformat(),
    }


@router.get("")
async def list_tasks(
    status: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = select(Task).where(Task.user_id == user.id)
    if status:
        q = q.where(Task.status == status)
    if category:
        q = q.where(Task.category == category)
    q = q.order_by(Task.due_at.asc().nulls_last(), Task.created_at.desc())
    items = (await db.execute(q)).scalars().all()
    return [task_schema(t) for t in items]


@router.post("", status_code=201)
async def create_task(
    body: TaskCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    t = Task(user_id=str(user.id), **body.model_dump())
    db.add(t)
    await db.commit()
    await db.refresh(t)
    return task_schema(t)


@router.put("/{task_id}")
async def update_task(
    task_id: str,
    body: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    t = (await db.execute(
        select(Task).where(Task.id == task_id, Task.user_id == user.id)
    )).scalar_one_or_none()
    if not t:
        raise HTTPException(404, "Task not found")
    for field, val in body.model_dump(exclude_none=True).items():
        setattr(t, field, val)
    t.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(t)
    return task_schema(t)


@router.post("/{task_id}/complete")
async def complete_task(
    task_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    t = (await db.execute(
        select(Task).where(Task.id == task_id, Task.user_id == user.id)
    )).scalar_one_or_none()
    if not t:
        raise HTTPException(404, "Task not found")
    t.status = "completed"
    t.completed_at = datetime.now(timezone.utc)
    t.updated_at = datetime.now(timezone.utc)
    await db.commit()
    return task_schema(t)


@router.delete("/{task_id}", status_code=204)
async def delete_task(
    task_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    t = (await db.execute(
        select(Task).where(Task.id == task_id, Task.user_id == user.id)
    )).scalar_one_or_none()
    if not t:
        raise HTTPException(404, "Task not found")
    await db.delete(t)
    await db.commit()
