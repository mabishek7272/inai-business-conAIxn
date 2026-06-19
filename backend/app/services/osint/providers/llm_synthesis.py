import json
import logging
import re
from typing import Any

import httpx

from ....core.config import settings
from ..models import SourceEvidence

logger = logging.getLogger(__name__)


def _json_from_text(text: str) -> dict[str, Any]:
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return {}
    try:
        return json.loads(match.group())
    except Exception:
        logger.warning("LLM returned non-JSON synthesis: %s", text[:300])
        return {}


def _build_prompt(contact: dict[str, Any], evidence: list[SourceEvidence]) -> str:
    source_lines = []
    for index, item in enumerate(evidence):
        text = item.compact_text(limit=900)
        if not text and not item.fields:
            continue
        source_lines.append(
            "\n".join(
                [
                    f"[S{index}] provider={item.provider} type={item.source_type} confidence={item.confidence}",
                    f"url={item.url or ''}",
                    f"fields={json.dumps(item.fields, ensure_ascii=True)}",
                    f"text={text}",
                ]
            )
        )
    sources = "\n\n".join(source_lines) or "No external evidence found."

    return f"""You are INAI's contact intelligence synthesis engine.

Use only the business card fields and source-tagged evidence below. If a fact is inferred, mark it as inferred. Do not invent facts.

Privacy and safety rules:
- Do not infer birthdays, wedding anniversaries, family details, religion, politics, health, sexuality, or other intimate personal data.
- Include notable dates only when they are explicitly present in the business card, user notes, company/professional pages, news, or public profile snippets.
- Interests must be professional/public interests from evidence, not private lifestyle assumptions.
- Social profiles must be URLs/handles found in evidence, not guessed.
- Keep company social accounts separate from personal social accounts when evidence labels them as company_linkedin or company_instagram.
- Write "relationship_insights" warmly and usefully, but keep it business-appropriate.

BUSINESS CARD:
{json.dumps(contact, ensure_ascii=True)}

SOURCE EVIDENCE:
{sources}

Return only valid JSON with this shape:
{{
  "bio": {{"value": "2-3 sentence person summary or null", "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "department": {{"value": "department or null", "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "twitter": {{"value": "@handle or null", "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "instagram": {{"value": "personal/public profile URL or @handle, or null", "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "linkedin": {{"value": "https://linkedin.com/in/... or null", "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "company_instagram": {{"value": "company Instagram profile URL or @handle, or null", "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "company_linkedin": {{"value": "company LinkedIn profile URL or null", "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "company_description": {{"value": "2-3 sentence company summary or null", "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "company_industry": {{"value": "industry or null", "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "company_size": {{"value": "employee range or null", "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "company_founded": {{"value": "year string or null", "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "company_headquarters": {{"value": "city, country or null", "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "key_facts": {{"value": ["3-5 concise facts"], "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "interests": {{"value": ["professional/public interests only"], "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "achievements": {{"value": ["career/company achievements from evidence"], "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "business_points": {{"value": ["business context, partnership angles, market relevance"], "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "selling_points": {{"value": ["ethical sales/conversation angles based on role and company"], "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "notable_dates": {{"value": ["explicit public/professional dates only, e.g. founded date, event date, product launch"], "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}},
  "relationship_insights": {{"value": "warm, concise relationship-building insight for follow-up or null", "confidence": 0.0, "status": "verified|probable|inferred|unknown", "sources": [0]}}
}}"""


async def synthesize_with_llm(contact: dict[str, Any], evidence: list[SourceEvidence]) -> dict[str, Any]:
    prompt = _build_prompt(contact, evidence)
    if settings.LLM_PROVIDER == "openai":
        return await _openai_responses(prompt)
    return await _openrouter_chat(prompt)


async def _openrouter_chat(prompt: str) -> dict[str, Any]:
    if not settings.OPENROUTER_API_KEY:
        logger.warning("OpenRouter synthesis skipped: OPENROUTER_API_KEY is not configured")
        return {}
    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://inai.app",
        "X-Title": "INAI Deep Contact Intelligence",
    }
    payload = {
        "model": settings.OPENROUTER_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1,
        "max_tokens": 1800,
    }
    async with httpx.AsyncClient(timeout=50) as client:
        resp = await client.post(settings.OPENROUTER_URL, headers=headers, json=payload)
        resp.raise_for_status()
    content = resp.json()["choices"][0]["message"]["content"]
    return _json_from_text(content)


async def _openai_responses(prompt: str) -> dict[str, Any]:
    if not settings.OPENAI_API_KEY:
        logger.warning("OpenAI synthesis skipped: OPENAI_API_KEY is not configured")
        return {}
    headers = {
        "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.OPENAI_MODEL,
        "input": prompt,
        "temperature": 0.1,
        "max_output_tokens": 1800,
    }
    async with httpx.AsyncClient(timeout=50) as client:
        resp = await client.post(settings.OPENAI_RESPONSES_URL, headers=headers, json=payload)
        resp.raise_for_status()
    body = resp.json()
    content = body.get("output_text")
    if not content:
        chunks: list[str] = []
        for item in body.get("output", []):
            for part in item.get("content", []):
                if part.get("type") in ("output_text", "text"):
                    chunks.append(part.get("text", ""))
        content = "\n".join(chunks)
    return _json_from_text(content or "")
