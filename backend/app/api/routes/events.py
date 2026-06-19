from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timezone
from pydantic import BaseModel
from typing import Optional
import random, string
from ...core.database import get_db
from ...core.deps import get_current_user
from ...models.user import User
from ...models.event import Event, EventAttendee

router = APIRouter(prefix="/events", tags=["events"])


def gen_code(n=8):
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=n))


class EventCreate(BaseModel):
    name: str
    description: Optional[str] = None
    venue: Optional[str] = None
    event_date: Optional[str] = None
    expected_attendees: int = 0


class EventUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    venue: Optional[str] = None
    event_date: Optional[str] = None
    expected_attendees: Optional[int] = None


class AttendeeCreate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    company: Optional[str] = None
    contact_id: Optional[str] = None


def event_schema(e: Event, attendee_count: int = 0) -> dict:
    return {
        "id": e.id,
        "user_id": e.user_id,
        "name": e.name,
        "code": e.code,
        "description": e.description,
        "venue": e.venue,
        "event_date": e.event_date.isoformat() if e.event_date else None,
        "expected_attendees": e.expected_attendees,
        "checked_in_count": e.checked_in_count,
        "attendee_count": attendee_count,
        "created_at": e.created_at.isoformat(),
    }


def attendee_schema(a: EventAttendee) -> dict:
    return {
        "id": a.id,
        "event_id": a.event_id,
        "contact_id": a.contact_id,
        "name": a.name,
        "email": a.email,
        "company": a.company,
        "checked_in_at": a.checked_in_at.isoformat() if a.checked_in_at else None,
        "created_at": a.created_at.isoformat(),
    }


@router.get("")
async def list_events(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    events = (await db.execute(
        select(Event).where(Event.user_id == user.id).order_by(Event.created_at.desc())
    )).scalars().all()
    result = []
    for e in events:
        count = (await db.execute(
            select(func.count()).where(EventAttendee.event_id == e.id)
        )).scalar_one()
        result.append(event_schema(e, count))
    return result


@router.post("", status_code=201)
async def create_event(
    body: EventCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    code = gen_code()
    e = Event(user_id=str(user.id), code=code, **body.model_dump())
    db.add(e)
    await db.commit()
    await db.refresh(e)
    return event_schema(e)


@router.get("/{event_id}")
async def get_event(
    event_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    e = (await db.execute(
        select(Event).where(Event.id == event_id, Event.user_id == user.id)
    )).scalar_one_or_none()
    if not e:
        raise HTTPException(404, "Event not found")
    attendees = (await db.execute(
        select(EventAttendee).where(EventAttendee.event_id == event_id)
    )).scalars().all()
    return {**event_schema(e, len(attendees)), "attendees": [attendee_schema(a) for a in attendees]}


@router.put("/{event_id}")
async def update_event(
    event_id: str,
    body: EventUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    e = (await db.execute(
        select(Event).where(Event.id == event_id, Event.user_id == user.id)
    )).scalar_one_or_none()
    if not e:
        raise HTTPException(404, "Event not found")
    for field, val in body.model_dump(exclude_none=True).items():
        setattr(e, field, val)
    e.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(e)
    return event_schema(e)


@router.post("/{event_id}/check-in")
async def check_in(
    event_id: str,
    body: AttendeeCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    e = (await db.execute(
        select(Event).where(Event.id == event_id, Event.user_id == user.id)
    )).scalar_one_or_none()
    if not e:
        raise HTTPException(404, "Event not found")
    a = EventAttendee(
        event_id=event_id,
        checked_in_at=datetime.now(timezone.utc),
        **body.model_dump(),
    )
    db.add(a)
    e.checked_in_count = (e.checked_in_count or 0) + 1
    await db.commit()
    await db.refresh(a)
    return attendee_schema(a)


@router.delete("/{event_id}", status_code=204)
async def delete_event(
    event_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    e = (await db.execute(
        select(Event).where(Event.id == event_id, Event.user_id == user.id)
    )).scalar_one_or_none()
    if not e:
        raise HTTPException(404, "Event not found")
    await db.delete(e)
    await db.commit()
