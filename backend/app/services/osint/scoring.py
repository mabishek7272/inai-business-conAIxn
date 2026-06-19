from typing import Any

from .models import EnrichedField, SourceEvidence


def infer_department(job_title: str | None) -> str | None:
    if not job_title:
        return None
    title = job_title.lower()
    mapping = [
        (("cto", "engineer", "developer", "architect", "devops", "software", "data scientist", "ml", "ai"), "Engineering"),
        (("cfo", "finance", "accountant", "controller", "audit"), "Finance"),
        (("cmo", "marketing", "brand", "growth", "seo", "content"), "Marketing"),
        (("sales", "account executive", "business development", "partnerships"), "Sales"),
        (("coo", "operations", "supply chain", "logistics"), "Operations"),
        (("hr", "people", "talent", "recruiter", "human resources"), "Human Resources"),
        (("product manager", "product owner", "product lead"), "Product"),
        (("legal", "counsel", "compliance", "attorney"), "Legal"),
        (("design", "ux", "ui ", "creative"), "Design"),
        (("customer success", "support", "client success"), "Customer Success"),
        (("ceo", "founder", "co-founder", "president", "managing director", "owner"), "Executive"),
    ]
    for keywords, department in mapping:
        if any(keyword in title for keyword in keywords):
            return department
    return "Business"


def fields_from_evidence(contact: dict[str, Any], evidence: list[SourceEvidence]) -> dict[str, EnrichedField]:
    fields: dict[str, EnrichedField] = {}

    for index, item in enumerate(evidence):
        for key, value in item.fields.items():
            if not value:
                continue
            target = {
                "company_website": "website",
                "location": "company_headquarters",
                "industry": "company_industry",
            }.get(key, key)
            if target not in fields or item.confidence > fields[target].confidence:
                fields[target] = EnrichedField(
                    value=value,
                    confidence=item.confidence,
                    status="probable" if item.confidence < 0.85 else "verified",
                    sources=[index],
                )

    if "department" not in fields:
        department = infer_department(contact.get("job_title"))
        if department:
            fields["department"] = EnrichedField(
                value=department,
                confidence=0.55,
                status="inferred",
                sources=[],
            )

    return fields


def merge_llm_fields(
    deterministic: dict[str, EnrichedField],
    llm_payload: dict[str, Any],
) -> dict[str, EnrichedField]:
    merged = dict(deterministic)
    for key, item in llm_payload.items():
        if not isinstance(item, dict):
            continue
        value = item.get("value")
        if value in (None, "", []):
            continue
        try:
            confidence = float(item.get("confidence") or 0.0)
        except Exception:
            confidence = 0.0
        existing = merged.get(key)
        if existing and existing.confidence > confidence and existing.status != "inferred":
            continue
        merged[key] = EnrichedField(
            value=value,
            confidence=max(0.0, min(confidence, 1.0)),
            status=item.get("status") or "probable",
            sources=[int(source) for source in item.get("sources", []) if isinstance(source, int)],
        )
    return merged
