import logging
from typing import Any

import httpx

from ....core.config import settings
from ..models import SourceEvidence

logger = logging.getLogger(__name__)

PDL_PERSON_ENRICH_URL = "https://api.peopledatalabs.com/v5/person/enrich"


def _compact_person_fields(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "name": payload.get("full_name") or payload.get("name"),
        "job_title": payload.get("job_title"),
        "company": payload.get("job_company_name"),
        "company_website": payload.get("job_company_website"),
        "linkedin": payload.get("linkedin_url"),
        "location": payload.get("location_name"),
        "industry": payload.get("industry"),
    }


async def enrich_person_pdl(contact: dict[str, Any]) -> list[SourceEvidence]:
    if not settings.PDL_API_KEY:
        return []

    params: dict[str, Any] = {"pretty": "false"}
    if contact.get("email"):
        params["email"] = contact["email"]
    if contact.get("linkedin"):
        params["profile"] = contact["linkedin"]
    if contact.get("name"):
        params["name"] = contact["name"]
    if contact.get("company"):
        params["company"] = contact["company"]

    if not any(params.get(k) for k in ("email", "profile", "name")):
        return []

    try:
        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.get(
                PDL_PERSON_ENRICH_URL,
                params=params,
                headers={"X-Api-Key": settings.PDL_API_KEY},
            )
        if resp.status_code == 404:
            return []
        resp.raise_for_status()
        body = resp.json()
        data = body.get("data") or body
        if not isinstance(data, dict):
            return []
        fields = _compact_person_fields(data)
        return [
            SourceEvidence(
                provider="pdl",
                source_type="pdl_person",
                url=fields.get("linkedin"),
                title=fields.get("name"),
                snippet=f"{fields.get('job_title') or ''} {fields.get('company') or ''}".strip(),
                confidence=0.9 if contact.get("email") else 0.75,
                fields={k: v for k, v in fields.items() if v},
                raw={"likelihood": body.get("likelihood"), "status": body.get("status")},
            )
        ]
    except Exception as exc:
        logger.warning("PDL enrichment failed: %s", exc)
        return []
