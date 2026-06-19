import asyncio
import logging
from typing import Any

from .models import DeepEnrichmentResult, SourceEvidence
from .providers import (
    discover_instagram,
    discover_linkedin,
    enrich_person_pdl,
    fetch_gnews,
    scrape_company_site,
    search_company,
    search_person,
)
from .providers.llm_synthesis import synthesize_with_llm
from .scoring import fields_from_evidence, merge_llm_fields

logger = logging.getLogger(__name__)


async def _run_provider(name: str, coro) -> tuple[str, list[SourceEvidence], str | None]:
    try:
        evidence = await coro
        return name, evidence, None
    except Exception as exc:
        logger.warning("OSINT provider %s failed: %s", name, exc)
        return name, [], str(exc)


async def collect_evidence(contact_data: dict[str, Any]) -> tuple[list[SourceEvidence], dict[str, str]]:
    provider_tasks = [
        _run_provider("pdl", enrich_person_pdl(contact_data)),
        _run_provider("person_search", search_person(contact_data)),
        _run_provider("company_search", search_company(contact_data)),
        _run_provider("linkedin_discovery", discover_linkedin(contact_data)),
        _run_provider("instagram_discovery", discover_instagram(contact_data)),
        _run_provider("gnews", fetch_gnews(contact_data)),
        _run_provider("company_site", scrape_company_site(contact_data)),
    ]
    results = await asyncio.gather(*provider_tasks)

    evidence: list[SourceEvidence] = []
    errors: dict[str, str] = {}
    seen: set[tuple[str, str, str]] = set()
    for name, items, error in results:
        if error:
            errors[name] = error
        for item in items:
            dedupe_key = (item.provider, item.source_type, item.url or item.title or item.snippet or "")
            if dedupe_key in seen:
                continue
            seen.add(dedupe_key)
            evidence.append(item)
    return evidence, errors


async def enrich_contact_deep(contact_data: dict[str, Any]) -> DeepEnrichmentResult:
    evidence, errors = await collect_evidence(contact_data)
    deterministic = fields_from_evidence(contact_data, evidence)
    llm_payload = await synthesize_with_llm(contact_data, evidence)
    fields = merge_llm_fields(deterministic, llm_payload)
    return DeepEnrichmentResult(fields=fields, evidence=evidence, provider_errors=errors)


async def enrich_contact_compat(contact_data: dict[str, Any]) -> dict[str, Any]:
    result = await enrich_contact_deep(contact_data)
    flat = result.flat_fields()
    flat["_deep_enrichment"] = result.to_dict()
    return flat
