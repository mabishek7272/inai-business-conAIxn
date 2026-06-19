import logging
from typing import Any

import httpx

from ....core.config import settings
from ..models import SourceEvidence

logger = logging.getLogger(__name__)


async def fetch_gnews(contact: dict[str, Any]) -> list[SourceEvidence]:
    if not settings.GNEWS_API_KEY:
        return []

    company = (contact.get("company") or "").strip()
    name = (contact.get("name") or "").strip()
    query = company or name
    if not query:
        return []

    params = {
        "q": f'"{query}"',
        "apikey": settings.GNEWS_API_KEY,
        "lang": "en",
        "max": 8,
        "sortby": "publishedAt",
    }
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.get("https://gnews.io/api/v4/search", params=params)
        resp.raise_for_status()
        articles = resp.json().get("articles") or []
    except Exception as exc:
        logger.warning("GNews search failed: %s", exc)
        return []

    evidence: list[SourceEvidence] = []
    for article in articles[:8]:
        source = article.get("source") or {}
        evidence.append(
            SourceEvidence(
                provider="gnews",
                source_type="news_article",
                url=article.get("url"),
                title=article.get("title"),
                snippet=article.get("description") or article.get("content"),
                confidence=0.65,
                raw={
                    "published_at": article.get("publishedAt"),
                    "source": source.get("name"),
                },
            )
        )
    return evidence
