from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone
from pydantic import BaseModel
from typing import Optional
from html import escape as _html_escape
from urllib.parse import urlsplit
import re
import random
import string


def _safe_text(value: Optional[str]) -> str:
    """HTML-escape arbitrary user text for safe inline rendering."""
    return _html_escape(value or "", quote=True)


def _safe_link(value: Optional[str], schemes: tuple[str, ...] = ("http", "https")) -> Optional[str]:
    """Return an href only if the URL uses an allowed scheme; blocks javascript:/data: etc."""
    if not value:
        return None
    candidate = value.strip()
    parsed = urlsplit(candidate)
    if not parsed.scheme and "." in candidate:
        candidate = f"https://{candidate}"
        parsed = urlsplit(candidate)
    if parsed.scheme.lower() not in schemes:
        return None
    # Escape for safe placement inside a double-quoted HTML attribute.
    return _html_escape(candidate, quote=True)
from ...core.database import get_db
from ...core.deps import get_current_user
from ...models.user import User
from ...models.profile import Profile

router = APIRouter(tags=["profiles"])


class ProfileUpdate(BaseModel):
    display_name: Optional[str] = None
    job_title: Optional[str] = None
    company: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    linkedin: Optional[str] = None
    bio: Optional[str] = None
    slug: Optional[str] = None


def profile_schema(p: Profile) -> dict:
    return {
        "id": p.id,
        "user_id": p.user_id,
        "slug": p.slug,
        "display_name": p.display_name,
        "job_title": p.job_title,
        "company": p.company,
        "email": p.email,
        "phone": p.phone,
        "website": p.website,
        "linkedin": p.linkedin,
        "bio": p.bio,
        "qr_scan_count": p.qr_scan_count,
        "view_count": p.view_count,
        "profile_url": f"https://inai.app/u/{p.slug}" if p.slug else None,
        "created_at": p.created_at.isoformat(),
        "updated_at": p.updated_at.isoformat(),
    }


async def get_or_create_profile(user: User, db: AsyncSession) -> Profile:
    p = (await db.execute(
        select(Profile).where(Profile.user_id == str(user.id))
    )).scalar_one_or_none()
    if not p:
        base = re.sub(r"[^a-z0-9]", "-", (user.name or user.email.split("@")[0]).lower())[:28]
        slug = base
        while (await db.execute(select(Profile).where(Profile.slug == slug))).scalar_one_or_none():
            slug = f"{base}-{''.join(random.choices(string.digits, k=4))}"
        p = Profile(user_id=str(user.id), display_name=user.name, email=user.email, slug=slug)
        db.add(p)
        await db.commit()
        await db.refresh(p)
    return p


@router.get("/profiles/me")
async def get_my_profile(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    p = await get_or_create_profile(user, db)
    return profile_schema(p)


@router.put("/profiles/me")
async def update_my_profile(
    body: ProfileUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    p = await get_or_create_profile(user, db)
    for field, val in body.model_dump(exclude_none=True).items():
        setattr(p, field, val)
    p.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(p)
    return profile_schema(p)


@router.get("/profiles/me/qr-data")
async def get_qr_data(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Return the vCard string that should be encoded in the QR code."""
    p = await get_or_create_profile(user, db)
    lines = ["BEGIN:VCARD", "VERSION:3.0"]
    if p.display_name:
        lines.append(f"FN:{p.display_name}")
    if p.job_title:
        lines.append(f"TITLE:{p.job_title}")
    if p.company:
        lines.append(f"ORG:{p.company}")
    if p.email:
        lines.append(f"EMAIL:{p.email}")
    if p.phone:
        lines.append(f"TEL:{p.phone}")
    if p.website:
        lines.append(f"URL:{p.website}")
    if p.slug:
        lines.append(f"X-SOCIALPROFILE;type=inai:https://inai.app/u/{p.slug}")
    lines.append("END:VCARD")
    vcard = "\n".join(lines)
    return {"vcard": vcard, "profile_url": f"https://inai.app/u/{p.slug}" if p.slug else None}


@router.post("/profiles/me/track-scan")
async def track_scan(
    db: AsyncSession = Depends(get_db),
):
    """Called when someone scans your QR — no auth required."""
    return {"ok": True}


@router.get("/u/{slug}", response_class=HTMLResponse)
async def public_profile(slug: str, db: AsyncSession = Depends(get_db)):
    p = (await db.execute(select(Profile).where(Profile.slug == slug))).scalar_one_or_none()
    if not p:
        raise HTTPException(404, "Profile not found")
    p.view_count = (p.view_count or 0) + 1
    await db.commit()

    # All values below are escaped/sanitised — never interpolate raw user input into HTML.
    display_name = _safe_text(p.display_name) or "INAI User"
    title = _safe_text(p.job_title)
    company = _safe_text(p.company)
    role = f"{title} · {company}" if title and company else (title or company or "")
    bio = _safe_text(p.bio)

    email_link = _safe_link(p.email, schemes=("mailto",)) or (
        f"mailto:{_safe_text(p.email)}" if p.email and "@" in p.email else None
    )
    phone_link = f"tel:{_safe_text(re.sub(r'[^0-9+]', '', p.phone))}" if p.phone else None
    website_link = _safe_link(p.website)
    linkedin_link = _safe_link(p.linkedin)

    rows = []
    if email_link:
        rows.append(f'<div class="field"><a href="{email_link}">{_safe_text(p.email)}</a></div>')
    if phone_link:
        rows.append(f'<div class="field"><a href="{phone_link}">{_safe_text(p.phone)}</a></div>')
    if website_link:
        rows.append(f'<div class="field"><a href="{website_link}" target="_blank" rel="noopener noreferrer nofollow">{_safe_text(p.website)}</a></div>')
    if linkedin_link:
        rows.append(f'<div class="field"><a href="{linkedin_link}" target="_blank" rel="noopener noreferrer nofollow">LinkedIn</a></div>')
    if bio:
        rows.append(f'<div class="field" style="margin-top:16px;color:#999;font-size:13px">{bio}</div>')

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{display_name}</title>
<style>
body{{margin:0;background:#0B0B0B;color:#fff;font-family:system-ui,sans-serif;display:flex;align-items:center;justify-content:center;min-height:100vh}}
.card{{background:#1A1A1A;border-radius:16px;padding:32px;max-width:360px;width:90%;text-align:center;border:1px solid #333}}
.name{{font-size:24px;font-weight:700;color:#D4AF37;margin-bottom:4px}}
.role{{color:#888;font-size:14px;margin-bottom:24px}}
.field{{margin:8px 0;font-size:14px;color:#ccc}}
.field a{{color:#D4AF37;text-decoration:none}}
.badge{{font-size:11px;color:#555;margin-top:24px}}
</style>
</head>
<body>
<div class="card">
  <div class="name">{display_name}</div>
  <div class="role">{role}</div>
  {"".join(rows)}
  <div class="badge">Powered by INAI · Scan. Know. Connect.</div>
</div>
</body>
</html>"""
    return HTMLResponse(
        html,
        headers={
            "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'",
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer",
        },
    )
