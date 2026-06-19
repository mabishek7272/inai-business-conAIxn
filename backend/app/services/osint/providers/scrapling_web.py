import logging
import re
import sys
from html import unescape
from pathlib import Path
from typing import Any

import httpx

from ....core.config import settings
from ....core.net_guard import is_safe_public_url
from ..models import SourceEvidence

logger = logging.getLogger(__name__)

PUBLIC_COMPANY_PATHS = ("", "/about", "/team", "/leadership", "/press", "/news", "/contact")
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


def _normalize_url(website: str) -> str:
    website = website.strip()
    if not website:
        return ""
    if not website.startswith(("http://", "https://")):
        website = f"https://{website}"
    return website.rstrip("/")


def _text_from_html(html: str, limit: int = 4000) -> str:
    html = re.sub(
        r"<(script|style|nav|footer|header|aside)[^>]*>.*?</\1>",
        " ",
        html,
        flags=re.DOTALL | re.IGNORECASE,
    )
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


def _clean_social_url(url: str) -> str:
    url = unescape(url.strip())
    if url.startswith("//"):
        url = f"https:{url}"
    if not url.startswith(("http://", "https://")):
        return ""
    return re.sub(r"[?#].*$", "", url).rstrip("/")


def _instagram_handle(url: str) -> str | None:
    match = re.search(r"instagram\.com/([A-Za-z0-9._]{2,30})", url)
    if not match:
        return None
    handle = match.group(1)
    if handle.lower() in INSTAGRAM_BLOCKED_PATHS:
        return None
    return handle


def _extract_social_links(html: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for match in re.finditer(r"""href=["']([^"']+)["']""", html, flags=re.IGNORECASE):
        url = _clean_social_url(match.group(1))
        if not url:
            continue
        if "linkedin.com/company/" in url and "company_linkedin" not in fields:
            fields["company_linkedin"] = url
        elif "linkedin.com/in/" in url and "linkedin" not in fields:
            fields["linkedin"] = url
        elif "instagram.com/" in url and "company_instagram" not in fields:
            handle = _instagram_handle(url)
            if handle:
                fields["company_instagram"] = url
                fields["company_instagram_handle"] = f"@{handle}"
    return fields


def _load_scrapling_fetcher():
    if settings.SCRAPLING_LOCAL_PATH:
        local_path = Path(settings.SCRAPLING_LOCAL_PATH)
        if local_path.exists() and str(local_path) not in sys.path:
            sys.path.insert(0, str(local_path))
    try:
        from scrapling.fetchers import AsyncFetcher  # type: ignore

        return AsyncFetcher
    except Exception:
        return None


async def _scrapling_fetch(url: str) -> tuple[str, dict[str, str]]:
    fetcher = _load_scrapling_fetcher()
    if not fetcher:
        return "", {}
    try:
        page = await fetcher.async_fetch(url, timeout=20)
        raw = (
            page.html
            if hasattr(page, "html")
            else page.text
            if hasattr(page, "text")
            else str(page)
        )
        return _text_from_html(raw), _extract_social_links(raw)
    except Exception as exc:
        logger.info("Scrapling fetch failed for %s: %s", url, exc)
        return "", {}


async def _httpx_fetch(url: str) -> tuple[str, dict[str, str]]:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,*/*;q=0.9",
        "Accept-Language": "en-US,en;q=0.9",
    }
    try:
        async with httpx.AsyncClient(timeout=18, follow_redirects=True) as client:
            resp = await client.get(url, headers=headers)
        if resp.status_code != 200 or "text/html" not in resp.headers.get("content-type", ""):
            return "", {}
        return _text_from_html(resp.text), _extract_social_links(resp.text)
    except Exception as exc:
        logger.info("HTTP website fetch failed for %s: %s", url, exc)
        return "", {}


async def scrape_company_site(contact: dict[str, Any]) -> list[SourceEvidence]:
    base = _normalize_url(contact.get("website") or "")
    if not base:
        email = (contact.get("email") or "").strip()
        if "@" in email:
            base = _normalize_url(email.split("@", 1)[1])
    if not base:
        return []

    if not is_safe_public_url(base):
        logger.warning("Skipping company-site scrape for unsafe/non-public URL: %s", base)
        return []

    evidence: list[SourceEvidence] = []
    for path in PUBLIC_COMPANY_PATHS:
        url = base + path
        if not is_safe_public_url(url):
            continue
        text, social_fields = await _scrapling_fetch(url)
        provider = "scrapling"
        if not text:
            text, social_fields = await _httpx_fetch(url)
            provider = "httpx"
        if len(text) < 120 and not social_fields:
            continue
        evidence.append(
            SourceEvidence(
                provider=provider,
                source_type="company_website",
                url=url,
                title=f"Company website{path or '/'}",
                extracted_text=text,
                confidence=0.72,
                fields=social_fields,
            )
        )
        if len(evidence) >= 3:
            break
    return evidence
