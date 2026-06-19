"""
Contact enrichment pipeline:
  SerpAPI (multi-query) → website scrape → Gemini 2.5 Flash synthesis
"""
import httpx
import json
import re
import logging
import asyncio
from typing import Optional

from ..core.config import settings
from ..core.net_guard import is_safe_public_url

logger = logging.getLogger(__name__)


# ─── SerpAPI ─────────────────────────────────────────────────────────────────

async def _serpapi(query: str, num: int = 10, extra: dict | None = None) -> dict:
    if not settings.SERPAPI_API_KEY:
        return {}

    params = {
        "engine": "google",
        "q": query,
        "api_key": settings.SERPAPI_API_KEY,
        "num": num,
        "gl": "us",
        "hl": "en",
    }
    if extra:
        params.update(extra)
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get("https://serpapi.com/search", params=params)
        resp.raise_for_status()
        return resp.json()


def _organic_text(results: dict, limit: int = 8) -> str:
    lines = []
    for r in results.get("organic_results", [])[:limit]:
        t = r.get("title", "")
        s = r.get("snippet", "")
        if s:
            lines.append(f"• {t}: {s}")
    return "\n".join(lines)


def _knowledge_graph(results: dict) -> str:
    kg = results.get("knowledge_graph", {})
    parts = []
    for k in ("description", "type", "employees", "founded", "headquarters", "revenue", "industry"):
        if kg.get(k):
            parts.append(f"{k}: {kg[k]}")
    return "\n".join(parts)


# ─── LinkedIn extraction ───────────────────────────────────────────────────────

def _extract_linkedin_url(results: dict) -> Optional[str]:
    for r in results.get("organic_results", []):
        link = r.get("link", "")
        if "linkedin.com/in/" in link:
            return link.split("?")[0]
    return None


def _parse_linkedin_snippet(results: dict) -> str:
    """Extract structured text from LinkedIn search result snippets.
    Google snippets often contain: role, company, location, summary."""
    parts = []
    for r in results.get("organic_results", []):
        if "linkedin.com/in/" in r.get("link", ""):
            title = r.get("title", "")   # "Name - Job Title - Company | LinkedIn"
            snippet = r.get("snippet", "")
            rich = r.get("rich_snippet", {})
            # Rich snippet top may contain structured data
            top = rich.get("top", {}) if rich else {}
            detected = top.get("detected_extensions", {}) if top else {}
            extensions = top.get("extensions", []) if top else []
            extra = " ".join(extensions) if extensions else ""
            parts.append(f"LinkedIn title: {title}")
            if snippet:
                parts.append(f"LinkedIn snippet: {snippet}")
            if extra:
                parts.append(f"LinkedIn details: {extra}")
    return "\n".join(parts)


async def _find_linkedin(name: str, company: str, job_title: str) -> tuple[Optional[str], str]:
    """3-stage LinkedIn search. Returns (url, rich_text)."""
    queries = [
        (f'"{name}" "{company}" site:linkedin.com/in', 5),
        (f'"{name}" {company} linkedin.com/in', 5),
        (f'{name} {job_title} {company} linkedin', 10),
    ]
    for q, num in queries:
        try:
            results = await _serpapi(q, num=num)
            url = _extract_linkedin_url(results)
            if url:
                text = _parse_linkedin_snippet(results)
                logger.info(f"LinkedIn found: {url}")
                return url, text
        except Exception as e:
            logger.warning(f"LinkedIn search failed ({q}): {e}")
    return None, ""


async def _scrape_linkedin(url: str) -> str:
    """Try to extract meta tags from LinkedIn public page."""
    # Try multiple user-agents — some work on certain regions
    uas = [
        "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
        "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)",
        "Twitterbot/1.0",
    ]
    for ua in uas:
        try:
            headers = {
                "User-Agent": ua,
                "Accept": "text/html,application/xhtml+xml,*/*;q=0.9",
                "Accept-Language": "en-US,en;q=0.9",
            }
            async with httpx.AsyncClient(timeout=12, follow_redirects=True) as client:
                resp = await client.get(url, headers=headers)
            if resp.status_code == 200 and "linkedin.com" in str(resp.url):
                html = resp.text
                parts = []
                for pattern in (
                    r'<meta[^>]+property="og:title"[^>]+content="([^"]+)"',
                    r'<meta[^>]+property="og:description"[^>]+content="([^"]+)"',
                    r'<meta[^>]+name="description"[^>]+content="([^"]+)"',
                    r'<title[^>]*>([^<]+)</title>',
                ):
                    m = re.search(pattern, html, re.IGNORECASE)
                    if m and m.group(1).strip() not in ("LinkedIn", ""):
                        parts.append(m.group(1).strip())
                if parts:
                    return " | ".join(parts)
        except Exception:
            pass
    return ""


# ─── Website scraping ─────────────────────────────────────────────────────────

async def _scrape_url(url: str) -> str:
    if not is_safe_public_url(url):
        logger.warning("Skipping scrape for unsafe/non-public URL: %s", url)
        return ""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,*/*;q=0.9",
        "Accept-Language": "en-US,en;q=0.9",
    }
    try:
        async with httpx.AsyncClient(timeout=18, follow_redirects=True) as client:
            resp = await client.get(url, headers=headers)
        if resp.status_code != 200:
            return ""
        html = resp.text
        html = re.sub(r"<(script|style|nav|footer|header|aside)[^>]*>.*?</\1>", " ", html, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r"<[^>]+>", " ", html)
        text = re.sub(r"\s+", " ", text).strip()
        return text[:3000]
    except Exception as e:
        logger.warning(f"Website scrape failed for {url}: {e}")
    # Apify fallback
    if not settings.APIFY_API_TOKEN:
        return ""

    try:
        async with httpx.AsyncClient(timeout=90) as client:
            r = await client.post(
                "https://api.apify.com/v2/acts/apify~website-content-crawler/runs",
                params={"token": settings.APIFY_API_TOKEN},
                json={"startUrls": [{"url": url}], "maxCrawlPages": 1},
            )
            if r.status_code not in (200, 201):
                return ""
            run_id = r.json()["data"]["id"]
            dataset_id = r.json()["data"]["defaultDatasetId"]
            for _ in range(12):
                await asyncio.sleep(5)
                sr = await client.get(
                    f"https://api.apify.com/v2/actor-runs/{run_id}",
                    params={"token": settings.APIFY_API_TOKEN},
                )
                if sr.json().get("data", {}).get("status") in ("SUCCEEDED", "FAILED"):
                    break
            items_r = await client.get(
                f"https://api.apify.com/v2/datasets/{dataset_id}/items",
                params={"token": settings.APIFY_API_TOKEN},
            )
            items = items_r.json()
            if items:
                return (items[0].get("text") or items[0].get("markdown") or "")[:3000]
    except Exception as e:
        logger.warning(f"Apify fallback failed for {url}: {e}")
    return ""


# ─── Twitter extraction ───────────────────────────────────────────────────────

def _extract_twitter(results: dict) -> Optional[str]:
    kg = results.get("knowledge_graph", {})
    if kg.get("twitter"):
        t = kg["twitter"]
        return t if t.startswith("@") else f"@{t}"
    for r in results.get("organic_results", []):
        m = re.search(r"(?:twitter|x)\.com/([A-Za-z0-9_]{1,15})(?:/|$)", r.get("link", ""))
        if m and m.group(1).lower() not in ("search", "share", "intent", "home", "i", "explore"):
            return f"@{m.group(1)}"
    return None


# ─── Gemini synthesis ─────────────────────────────────────────────────────────

DEPT_HINT = """
DEPARTMENT MAPPING (use this when inferring department):
- CEO, Founder, Co-founder, Managing Director, President → Executive / Leadership
- CTO, VP Engineering, Head of Engineering, Software Engineer, Developer, Architect, DevOps, SRE, QA → Engineering / Technology
- CFO, Finance Director, Controller, Accountant, FP&A, Treasurer → Finance
- CMO, Marketing Director, Brand Manager, Growth, Content, SEO, Social Media, Digital Marketing → Marketing
- Sales Director, Account Executive, Business Development, SDR, AE, VP Sales → Sales
- COO, Operations Manager, Supply Chain, Logistics → Operations
- HR Director, People, Talent, Recruiter, CHRO → Human Resources
- CPO, Product Manager, Product Owner → Product
- Legal, Counsel, Compliance → Legal
- Design, UX, Creative Director → Design / Creative
- CIO, IT Manager, Systems Administrator, Network → IT / Infrastructure
- Customer Success, Support, Service → Customer Success
- Research, Scientist, Data Scientist, Analyst → Research / Data
"""


async def _gemini_synthesize(
    contact: dict,
    person_text: str,
    company_text: str,
    website_text: str,
    linkedin_url: Optional[str],
    linkedin_search_text: str,
    linkedin_page_text: str,
    news_text: str,
) -> dict:
    if not settings.OPENROUTER_API_KEY:
        logger.warning("Gemini synthesis skipped: OPENROUTER_API_KEY is not configured")
        return {}

    name = contact.get("name", "Unknown")
    company = contact.get("company", "N/A")
    job_title = contact.get("job_title", "N/A")
    email = contact.get("email", "N/A")
    website = contact.get("website", "N/A")

    sections = []
    if person_text:
        sections.append(f"PERSON SEARCH RESULTS:\n{person_text}")
    if company_text:
        sections.append(f"COMPANY SEARCH RESULTS:\n{company_text}")
    if website_text:
        sections.append(f"COMPANY WEBSITE:\n{website_text[:1500]}")
    if linkedin_url:
        li_data = []
        if linkedin_search_text:
            li_data.append(f"Search data:\n{linkedin_search_text}")
        if linkedin_page_text:
            li_data.append(f"Page meta:\n{linkedin_page_text}")
        sections.append(f"LINKEDIN DATA (URL: {linkedin_url}):\n" + "\n".join(li_data))
    if news_text:
        sections.append(f"NEWS / MEDIA:\n{news_text}")

    gathered = "\n\n".join(sections) if sections else "No additional data found."

    prompt = f"""You are an elite contact intelligence engine. Analyze ALL information to build the richest possible profile for {name}.

BUSINESS CARD:
Name: {name}
Title: {job_title}
Company: {company}
Email: {email}
Website: {website}

GATHERED INTELLIGENCE:
{gathered}

{DEPT_HINT}

TASK: Extract and infer as much as possible. Use the job title and LinkedIn data to determine department. If LinkedIn search results show "{name}" at a company, use the snippet text to find their current role, department, and location. Even if data is sparse, make intelligent inferences from the job title.

Return ONLY a valid JSON object (no markdown, no explanation):
{{
  "bio": "2-3 sentence professional summary of {name} — their role, expertise, and what they do at {company}",
  "department": "Specific department based on job title mapping above (e.g. Engineering, Sales, Finance, Marketing, Operations, HR, Product, Legal, Design, Customer Success, Research) — NEVER null, always infer from job title",
  "twitter": "Twitter/X handle with @ prefix, or null",
  "linkedin": "Full LinkedIn profile URL (https://linkedin.com/in/...) or null",
  "company_description": "2-3 sentence description of what {company} does, their market position, and products/services",
  "company_industry": "Precise industry sector (e.g. SaaS / B2B Software, Healthcare Technology, Investment Banking, E-commerce, Digital Marketing Agency)",
  "company_size": "Employee count range (e.g. 1-10, 11-50, 51-200, 201-500, 501-1000, 1000+) or null",
  "company_founded": "Year as string or null",
  "company_headquarters": "City, Country (e.g. San Francisco, USA) or null",
  "key_facts": ["3-5 specific, non-generic facts about {name} or {company} from the intelligence gathered"]
}}"""

    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://inai.app",
        "X-Title": "INAI Contact Intelligence",
    }
    payload = {
        "model": "google/gemini-2.5-flash",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1,
        "max_tokens": 900,
    }
    async with httpx.AsyncClient(timeout=45) as client:
        resp = await client.post(settings.OPENROUTER_URL, headers=headers, json=payload)
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"].strip()

    # Strip markdown fences if present
    content = re.sub(r"^```(?:json)?\s*", "", content)
    content = re.sub(r"\s*```$", "", content)
    try:
        return json.loads(content)
    except Exception:
        logger.warning(f"Gemini returned non-JSON: {content[:300]}")
        return {}


# ─── Main pipeline ─────────────────────────────────────────────────────────────

async def enrich_contact(contact_data: dict) -> dict:
    """Full enrichment pipeline. Returns dict of enriched fields. Never raises."""
    try:
        from .osint.orchestrator import enrich_contact_compat

        return await enrich_contact_compat(contact_data)
    except Exception as e:
        logger.warning(f"Deep OSINT enrichment failed, falling back to legacy pipeline: {e}")

    name = (contact_data.get("name") or "").strip()
    company = (contact_data.get("company") or "").strip()
    job_title = (contact_data.get("job_title") or "").strip()
    website = (contact_data.get("website") or "").strip()

    if not name and not company:
        return {}

    person_search: dict = {}
    company_search: dict = {}
    company_li_search: dict = {}
    news_search: dict = {}
    website_text = ""
    linkedin_url: Optional[str] = None
    linkedin_search_text = ""
    linkedin_page_text = ""

    # Run searches concurrently for speed
    async def _safe_search(query, num=10, extra=None):
        try:
            return await _serpapi(query, num=num, extra=extra)
        except Exception as e:
            logger.warning(f"Search failed '{query}': {e}")
            return {}

    person_q = f'"{name}" {company}'.strip() if name else company
    company_q = f'"{company}" company overview' if company else ""
    company_li_q = f'"{company}" site:linkedin.com/company' if company else ""
    news_q = f'"{name}" {company} interview OR "press release" OR announcement OR profile' if name else ""

    tasks = [
        _safe_search(person_q) if person_q else asyncio.sleep(0, result={}),
        _safe_search(company_q) if company_q else asyncio.sleep(0, result={}),
        _safe_search(company_li_q, num=3) if company_li_q else asyncio.sleep(0, result={}),
        _safe_search(news_q, num=5) if news_q else asyncio.sleep(0, result={}),
    ]
    results = await asyncio.gather(*tasks)
    person_search, company_search, company_li_search, news_search = results

    logger.info(f"Searches: person={len(person_search.get('organic_results',[]))}, "
                f"company={len(company_search.get('organic_results',[]))}, "
                f"news={len(news_search.get('organic_results',[]))}")

    # Scrape website
    if website:
        if not website.startswith("http"):
            website = f"https://{website}"
        ws = website.rstrip("/")
        try:
            website_text = await _scrape_url(ws + "/about")
            if len(website_text) < 100:
                website_text = await _scrape_url(ws)
        except Exception as e:
            logger.warning(f"Website scrape failed: {e}")

    # LinkedIn discovery
    linkedin_url = _extract_linkedin_url(person_search)
    linkedin_search_text = _parse_linkedin_snippet(person_search)

    if not linkedin_url and (name or company):
        linkedin_url, linkedin_search_text = await _find_linkedin(name, company, job_title)

    # Scrape LinkedIn profile page
    if linkedin_url:
        linkedin_page_text = await _scrape_linkedin(linkedin_url)
        logger.info(f"LinkedIn page: {len(linkedin_page_text)} chars")

    # Build news text
    news_text = _organic_text(news_search, limit=5)

    # Build person + company context
    person_text = _organic_text(person_search) + "\n" + _knowledge_graph(person_search)
    company_text = (_organic_text(company_search) + "\n" + _knowledge_graph(company_search)
                    + "\n" + _organic_text(company_li_search, limit=3))

    # Gemini synthesis
    try:
        result = await _gemini_synthesize(
            contact_data, person_text.strip(), company_text.strip(),
            website_text, linkedin_url, linkedin_search_text,
            linkedin_page_text, news_text,
        )
    except Exception as e:
        logger.warning(f"Gemini synthesis failed: {e}")
        result = {}

    # Guarantees: always have linkedin and twitter from search even if LLM missed
    if not result.get("linkedin") and linkedin_url:
        result["linkedin"] = linkedin_url

    if not result.get("twitter"):
        tw = _extract_twitter(person_search) or _extract_twitter(company_search)
        if tw:
            result["twitter"] = tw

    # Department fallback: map job title directly if LLM returned null
    if not result.get("department") and job_title:
        result["department"] = _infer_department(job_title)

    return result


def _infer_department(job_title: str) -> str:
    """Fallback department inference from job title keywords."""
    t = job_title.lower()
    mapping = [
        (["cto", "engineer", "developer", "architect", "devops", "sre", "software", "backend", "frontend", "fullstack", "data scientist", "ml", "ai", "security"], "Engineering"),
        (["cfo", "finance", "accountant", "controller", "fp&a", "treasurer", "audit"], "Finance"),
        (["cmo", "marketing", "brand", "growth", "seo", "content", "digital", "social media", "demand gen", "pr ", "communications"], "Marketing"),
        (["sales", "account executive", "business development", "sdr", "bdr", "revenue", "partnerships"], "Sales"),
        (["coo", "operations", "supply chain", "logistics", "procurement"], "Operations"),
        (["hr", "people", "talent", "recruiter", "human resources", "chro", "culture"], "Human Resources"),
        (["cpo", "product manager", "product owner", "product lead"], "Product"),
        (["legal", "counsel", "compliance", "general counsel", "attorney"], "Legal"),
        (["design", "ux", "ui ", "creative", "art director", "brand designer"], "Design"),
        (["cio", "it ", "information technology", "sysadmin", "network", "infrastructure", "helpdesk"], "IT"),
        (["customer success", "customer support", "client", "support engineer", "cx "], "Customer Success"),
        (["research", "analyst", "data analyst", "scientist", "insights", "intelligence"], "Research & Analytics"),
        (["ceo", "founder", "co-founder", "president", "managing director", "owner", "chairman", "chief executive"], "Executive"),
    ]
    for keywords, dept in mapping:
        if any(kw in t for kw in keywords):
            return dept
    return "Business"  # Generic fallback, never null
