import logging
import re
from urllib.parse import urlparse
from typing import Any

import httpx

from ....core.config import settings
from ..models import SourceEvidence

logger = logging.getLogger(__name__)

INSTAGRAM_BLOCKED_PATHS = {
    "about",
    "accounts",
    "api",
    "challenge",
    "developer",
    "directory",
    "direct",
    "explore",
    "graphql",
    "legal",
    "locations",
    "oauth",
    "p",
    "reel",
    "reels",
    "stories",
    "tags",
    "tv",
    "web",
}


def _organic_from_serpapi(payload: dict[str, Any]) -> list[dict[str, Any]]:
    return payload.get("organic_results") or []


def _organic_from_valueserp(payload: dict[str, Any]) -> list[dict[str, Any]]:
    return payload.get("organic_results") or payload.get("organic") or []


async def _serpapi(query: str, num: int = 8) -> list[dict[str, Any]]:
    if not settings.SERPAPI_API_KEY:
        return []
    params = {
        "engine": "google",
        "q": query,
        "api_key": settings.SERPAPI_API_KEY,
        "num": num,
        "gl": "us",
        "hl": "en",
    }
    async with httpx.AsyncClient(timeout=25) as client:
        resp = await client.get("https://serpapi.com/search", params=params)
        resp.raise_for_status()
        return _organic_from_serpapi(resp.json())


async def _valueserp(query: str, num: int = 8) -> list[dict[str, Any]]:
    if not settings.VALUE_SERP_API_KEY:
        return []
    params = {
        "api_key": settings.VALUE_SERP_API_KEY,
        "q": query,
        "num": num,
        "gl": "us",
        "hl": "en",
    }
    async with httpx.AsyncClient(timeout=25) as client:
        resp = await client.get("https://api.valueserp.com/search", params=params)
        resp.raise_for_status()
        return _organic_from_valueserp(resp.json())


async def _google_cse(query: str, num: int = 8) -> list[dict[str, Any]]:
    if not settings.GOOGLE_API_KEY or not settings.GOOGLE_CSE_ID:
        return []
    params = {
        "key": settings.GOOGLE_API_KEY,
        "cx": settings.GOOGLE_CSE_ID,
        "q": query,
        "num": min(num, 10),
    }
    async with httpx.AsyncClient(timeout=25) as client:
        resp = await client.get("https://www.googleapis.com/customsearch/v1", params=params)
        resp.raise_for_status()
        items = resp.json().get("items") or []
    return [
        {
            "title": item.get("title"),
            "link": item.get("link"),
            "snippet": item.get("snippet"),
        }
        for item in items
    ]


async def _search(query: str, num: int = 8) -> list[dict[str, Any]]:
    for provider in (_valueserp, _serpapi, _google_cse):
        try:
            results = await provider(query, num=num)
            if results:
                return results
        except Exception as exc:
            logger.warning("Search provider failed for %r: %s", query, exc)
    return []


async def _search_many(queries: list[str], num: int = 8, limit: int = 12) -> list[dict[str, Any]]:
    combined: list[dict[str, Any]] = []
    seen_queries: set[str] = set()
    seen_results: set[str] = set()
    for query in queries:
        query = re.sub(r"\s+", " ", query).strip()
        if not query or query.lower() in seen_queries:
            continue
        seen_queries.add(query.lower())
        results = await _search(query, num=num)
        for item in results:
            key = (item.get("link") or item.get("url") or item.get("title") or "").lower()
            if not key or key in seen_results:
                continue
            seen_results.add(key)
            combined.append(item)
            if len(combined) >= limit:
                return combined
    return combined


def _clean_url(url: str) -> str:
    url = url.strip()
    if not url:
        return ""
    if url.startswith("//"):
        url = f"https:{url}"
    if not url.startswith(("http://", "https://")):
        url = f"https://{url}"
    return re.sub(r"[?#].*$", "", url).rstrip("/")


def _email_local(contact: dict[str, Any]) -> str:
    email = (contact.get("email") or "").strip()
    if "@" not in email:
        return ""
    local = email.split("@", 1)[0]
    local = re.sub(r"[^A-Za-z0-9._-]+", " ", local)
    return local.strip()


def _quote(value: str) -> str:
    value = re.sub(r"\s+", " ", value).strip()
    return f'"{value}"' if value else ""


def _text_for_match(item: dict[str, Any]) -> str:
    return " ".join(
        str(item.get(key) or "")
        for key in ("title", "snippet", "description", "displayed_link", "link", "url")
    ).lower()


def _token_match_score(item: dict[str, Any], contact: dict[str, Any], base: float) -> float:
    text = _text_for_match(item)
    score = base
    name = (contact.get("name") or "").strip().lower()
    company = (contact.get("company") or "").strip().lower()
    title = (contact.get("job_title") or "").strip().lower()
    email_local = _email_local(contact).lower()

    if name:
        name_tokens = [t for t in re.split(r"\W+", name) if len(t) > 1]
        if name in text or (name_tokens and all(t in text for t in name_tokens[:3])):
            score += 0.18
        elif name_tokens and any(t in text for t in name_tokens):
            score += 0.06
    if company and company in text:
        score += 0.10
    if title and any(t in text for t in re.split(r"\W+", title) if len(t) > 3):
        score += 0.05
    if email_local and email_local.lower() in text:
        score += 0.07

    return min(score, 0.95)


def _to_evidence(provider: str, source_type: str, results: list[dict[str, Any]], limit: int = 8) -> list[SourceEvidence]:
    evidence: list[SourceEvidence] = []
    for result in results[:limit]:
        evidence.append(
            SourceEvidence(
                provider=provider,
                source_type=source_type,
                url=result.get("link") or result.get("url"),
                title=result.get("title"),
                snippet=result.get("snippet") or result.get("description"),
                confidence=0.55,
                raw={
                    k: v
                    for k, v in result.items()
                    if k in ("position", "displayed_link", "date", "source")
                },
            )
        )
    return evidence


async def search_person(contact: dict[str, Any]) -> list[SourceEvidence]:
    name = (contact.get("name") or "").strip()
    company = (contact.get("company") or "").strip()
    title = (contact.get("job_title") or "").strip()
    query = " ".join(part for part in (f'"{name}"' if name else "", f'"{company}"' if company else "", title) if part)
    if not query:
        return []
    results = await _search(query, num=8)
    return _to_evidence("search", "person_search", results)


async def search_company(contact: dict[str, Any]) -> list[SourceEvidence]:
    company = (contact.get("company") or "").strip()
    website = (contact.get("website") or "").strip()
    query = f'"{company}" company overview' if company else website
    if not query:
        return []
    results = await _search(query, num=8)
    return _to_evidence("search", "company_search", results)


async def discover_linkedin(contact: dict[str, Any]) -> list[SourceEvidence]:
    name = (contact.get("name") or "").strip()
    company = (contact.get("company") or "").strip()
    title = (contact.get("job_title") or "").strip()

    existing = _clean_url(contact.get("linkedin") or "")
    if existing and "linkedin.com/" in existing:
        return [
            SourceEvidence(
                provider="card",
                source_type="linkedin_card",
                url=existing,
                title="LinkedIn from scanned card",
                confidence=0.95,
                fields={"linkedin": existing},
            )
        ]

    if not (name or company or title):
        return []

    queries = [
        " ".join(part for part in (_quote(name), _quote(company), "site:linkedin.com/in") if part),
        " ".join(part for part in (_quote(name), _quote(title), "site:linkedin.com/in") if part),
        " ".join(part for part in (_quote(name), _quote(company), '"LinkedIn"') if part),
        " ".join(part for part in (_quote(name), company, "linkedin profile") if part),
    ]
    local = _email_local(contact)
    if local:
        queries.append(" ".join(part for part in (_quote(local), _quote(company), "site:linkedin.com/in") if part))

    results = await _search_many(queries, num=6, limit=12)
    evidence = []
    seen_urls: set[str] = set()
    for item in results:
        link = item.get("link") or item.get("url") or ""
        if "linkedin.com/in/" not in link:
            continue
        clean_link = _clean_url(link)
        if clean_link in seen_urls:
            continue
        seen_urls.add(clean_link)
        confidence = _token_match_score(item, contact, base=0.64)
        evidence.append(
            SourceEvidence(
                provider="search",
                source_type="linkedin_serp",
                url=clean_link,
                title=item.get("title"),
                snippet=item.get("snippet") or item.get("description"),
                confidence=confidence,
                fields={"linkedin": clean_link},
                raw={
                    k: v
                    for k, v in item.items()
                    if k in ("position", "displayed_link", "date", "source")
                },
            )
        )
        if len(evidence) >= 5:
            break
    return evidence


def _is_instagram_profile(url: str) -> bool:
    clean = _clean_url(url)
    if "instagram.com/" not in clean:
        return False
    parsed = urlparse(clean)
    path_parts = [part for part in parsed.path.strip("/").split("/") if part]
    if not path_parts:
        return False
    first = path_parts[0].lower()
    if first in INSTAGRAM_BLOCKED_PATHS:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9._]{2,30}", path_parts[0]))


async def discover_instagram(contact: dict[str, Any]) -> list[SourceEvidence]:
    name = (contact.get("name") or "").strip()
    company = (contact.get("company") or "").strip()
    title = (contact.get("job_title") or "").strip()

    existing = (contact.get("instagram") or "").strip()
    if existing:
        if existing.startswith("@"):
            handle = existing
            clean = f"https://www.instagram.com/{existing[1:]}"
        else:
            clean = _clean_url(existing)
            handle_match = re.search(r"instagram\.com/([A-Za-z0-9._]+)", clean)
            handle = f"@{handle_match.group(1)}" if handle_match else existing
        return [
            SourceEvidence(
                provider="card",
                source_type="instagram_card",
                url=clean if "instagram.com/" in clean else None,
                title="Instagram from scanned card",
                confidence=0.95,
                fields={"instagram": clean if "instagram.com/" in clean else handle},
            )
        ]

    if not (name or company or title):
        return []

    queries = [
        " ".join(part for part in (_quote(name), _quote(company), "site:instagram.com") if part),
        " ".join(part for part in (_quote(name), _quote(title), "site:instagram.com") if part),
        " ".join(part for part in (_quote(name), _quote(company), '"Instagram"') if part),
        " ".join(part for part in (_quote(name), company, "instagram profile") if part),
        " ".join(part for part in (_quote(company), "site:instagram.com") if part and (company and not name)),
    ]
    local = _email_local(contact)
    if local:
        queries.append(" ".join(part for part in (_quote(local), _quote(company), "site:instagram.com") if part))

    results = await _search_many(queries, num=8, limit=15)
    evidence = []
    seen_urls: set[str] = set()
    person_profile_found = False
    for item in results:
        link = item.get("link") or item.get("url") or ""
        if not _is_instagram_profile(link):
            continue
        clean_link = _clean_url(link)
        if clean_link in seen_urls:
            continue
        seen_urls.add(clean_link)
        handle_match = re.search(r"instagram\.com/([A-Za-z0-9._]+)", clean_link)
        handle = f"@{handle_match.group(1)}" if handle_match else None
        confidence = _token_match_score(item, contact, base=0.50)
        field_key = "instagram"
        if name and confidence < 0.62:
            field_key = "company_instagram"
        else:
            person_profile_found = True
        evidence.append(
            SourceEvidence(
                provider="search",
                source_type="instagram_serp",
                url=clean_link,
                title=item.get("title"),
                snippet=item.get("snippet") or item.get("description"),
                confidence=confidence,
                fields={field_key: clean_link, "instagram_handle": handle} if handle else {field_key: clean_link},
                raw={
                    k: v
                    for k, v in item.items()
                    if k in ("position", "displayed_link", "date", "source")
                },
            )
        )
        if len(evidence) >= 5 or person_profile_found:
            break
    return evidence
