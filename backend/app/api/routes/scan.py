import uuid
import json
import os
from typing import Optional
from fastapi import APIRouter, Depends, File, Form, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import aiofiles
import redis.asyncio as aioredis
from ...core.deps import get_licensed_user
from ...core.config import settings
from ...core.ratelimit import rate_limit
from ...models.user import User
from ...workers.tasks import process_scan_task

router = APIRouter(prefix="/scan", tags=["scan"])

ALLOWED_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/webp"}
MAX_SIZE = 5 * 1024 * 1024  # 5MB


@router.post("", dependencies=[Depends(rate_limit("scan", limit=60, window=60))])
async def upload_scan(
    image: UploadFile = File(...),
    extra_text: Optional[str] = Form(None),
    user: User = Depends(get_licensed_user),
):
    if image.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, "Only JPEG/PNG images allowed")

    contents = await image.read()
    if len(contents) > MAX_SIZE:
        raise HTTPException(413, "Image too large (max 5MB)")

    job_id = str(uuid.uuid4())
    upload_dir = settings.UPLOAD_DIR
    os.makedirs(upload_dir, exist_ok=True)
    image_path = os.path.join(upload_dir, f"{job_id}.jpg")

    async with aiofiles.open(image_path, "wb") as f:
        await f.write(contents)

    process_scan_task.delay(job_id, image_path, str(user.id), extra_text or "", user.tenant_id)

    return JSONResponse(
        status_code=202,
        content={"job_id": job_id, "status": "queued", "estimated_seconds": 2},
    )


@router.get("/status/{job_id}")
async def get_scan_status(
    job_id: str,
    user: User = Depends(get_licensed_user),
):
    r = aioredis.from_url(settings.REDIS_URL)
    status = await r.get(f"job:{job_id}:status")
    await r.aclose()

    if not status:
        raise HTTPException(404, "Job not found")

    status_str = status.decode()

    if status_str == "done":
        r2 = aioredis.from_url(settings.REDIS_URL)
        result_raw = await r2.get(f"job:{job_id}:result")
        await r2.aclose()
        contact = json.loads(result_raw) if result_raw else None
        return {"job_id": job_id, "status": "done", "contact": contact}

    if status_str == "failed":
        r2 = aioredis.from_url(settings.REDIS_URL)
        error = await r2.get(f"job:{job_id}:error")
        await r2.aclose()
        return {"job_id": job_id, "status": "failed", "error": error.decode() if error else "Unknown error"}

    return {"job_id": job_id, "status": status_str}
