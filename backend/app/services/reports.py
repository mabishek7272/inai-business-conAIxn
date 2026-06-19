import json
import re
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.contact import Contact
from ..models.enrichment import ContactEnrichmentRun, ContactEnrichmentSource


def _json_or_default(value: str | None, default):
    if not value:
        return default
    try:
        return json.loads(value)
    except Exception:
        return default


def _list_field(value: str | None) -> list[Any]:
    parsed = _json_or_default(value, [])
    if isinstance(parsed, list):
        return parsed
    return [parsed] if parsed else []


async def build_contact_report(db: AsyncSession, contact: Contact) -> dict[str, Any]:
    run = (
        await db.execute(
            select(ContactEnrichmentRun)
            .where(ContactEnrichmentRun.contact_id == contact.id)
            .order_by(ContactEnrichmentRun.started_at.desc())
            .limit(1)
        )
    ).scalar_one_or_none()

    sources: list[ContactEnrichmentSource] = []
    if run:
        sources = (
            await db.execute(
                select(ContactEnrichmentSource)
                .where(ContactEnrichmentSource.run_id == run.id)
                .order_by(ContactEnrichmentSource.observed_at.asc())
            )
        ).scalars().all()

    confidence_values = [s.confidence for s in sources if s.confidence is not None]
    confidence = round(sum(confidence_values) / len(confidence_values), 2) if confidence_values else None

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "contact": {
            "id": contact.id,
            "name": contact.name,
            "email": contact.email,
            "phone": contact.phone,
            "company": contact.company,
            "job_title": contact.job_title,
            "website": contact.website,
            "linkedin": contact.linkedin,
            "instagram": contact.instagram,
            "address": contact.address,
            "department": contact.department,
            "notes": contact.notes,
            "raw_text": contact.raw_text,
            "card_image_path": contact.card_image_path,
            "extraction_confidence": contact.extraction_confidence,
        },
        "intelligence": {
            "bio": contact.bio,
            "company_description": contact.company_description,
            "company_industry": contact.company_industry,
            "company_size": contact.company_size,
            "company_founded": contact.company_founded,
            "company_headquarters": contact.company_headquarters,
            "key_facts": _list_field(contact.key_facts),
            "interests": _list_field(contact.interests),
            "achievements": _list_field(contact.achievements),
            "business_points": _list_field(contact.business_points),
            "selling_points": _list_field(contact.selling_points),
            "notable_dates": _list_field(contact.notable_dates),
            "relationship_insights": contact.relationship_insights,
        },
        "enrichment": {
            "status": contact.enrichment_status,
            "enriched_at": contact.enriched_at.isoformat() if contact.enriched_at else None,
            "confidence": confidence,
            "run_id": run.id if run else None,
            "provider_errors": _json_or_default(run.provider_summary if run else None, {}),
            "normalized_fields": _json_or_default(run.normalized_fields_json if run else None, {}),
        },
        "sources": [
            {
                "provider": s.provider,
                "source_type": s.source_type,
                "url": s.url,
                "title": s.title,
                "snippet": s.snippet,
                "confidence": s.confidence,
                "fields": _json_or_default(s.fields_json, {}),
                "observed_at": s.observed_at.isoformat() if s.observed_at else None,
            }
            for s in sources
        ],
    }


def _pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _flatten_lines(report: dict[str, Any]) -> list[str]:
    contact = report["contact"]
    intel = report["intelligence"]
    sources = report["sources"]
    lines = [
        "INAI Contact Intelligence Report",
        f"Generated: {report['generated_at']}",
        "",
        f"Name: {contact.get('name') or ''}",
        f"Title: {contact.get('job_title') or ''}",
        f"Company: {contact.get('company') or ''}",
        f"Email: {contact.get('email') or ''}",
        f"Phone: {contact.get('phone') or ''}",
        f"Website: {contact.get('website') or ''}",
        f"LinkedIn: {contact.get('linkedin') or ''}",
        f"Instagram: {contact.get('instagram') or ''}",
        "",
        "Summary",
        intel.get("bio") or "",
        "",
        "Company",
        intel.get("company_description") or "",
        f"Industry: {intel.get('company_industry') or ''}",
        f"Size: {intel.get('company_size') or ''}",
        f"Founded: {intel.get('company_founded') or ''}",
        f"Headquarters: {intel.get('company_headquarters') or ''}",
        "",
        "Relationship Insight",
        intel.get("relationship_insights") or "",
    ]
    for title, key in (
        ("Key Facts", "key_facts"),
        ("Professional Interests", "interests"),
        ("Achievements", "achievements"),
        ("Business Points", "business_points"),
        ("Selling Points", "selling_points"),
        ("Notable Dates", "notable_dates"),
    ):
        values = intel.get(key) or []
        if values:
            lines += ["", title]
            lines += [f"- {value}" for value in values]

    if sources:
        lines += ["", "Source Evidence"]
        for source in sources[:12]:
            title = source.get("title") or source.get("url") or source.get("source_type") or "Source"
            lines.append(f"- {title}")
            if source.get("url"):
                lines.append(f"  {source['url']}")
    return [re.sub(r"\s+", " ", str(line)).strip() for line in lines]


def report_to_pdf_bytes(report: dict[str, Any]) -> bytes:
    raw_lines = _flatten_lines(report)
    lines: list[str] = []
    for line in raw_lines:
        if len(line) <= 95:
            lines.append(line)
            continue
        while len(line) > 95:
            split_at = line.rfind(" ", 0, 95)
            if split_at < 30:
                split_at = 95
            lines.append(line[:split_at])
            line = line[split_at:].strip()
        if line:
            lines.append(line)

    pages = [lines[index : index + 42] for index in range(0, len(lines), 42)] or [[]]
    objects: list[bytes] = []
    catalog_id = 1
    pages_id = 2
    next_id = 3
    page_ids: list[int] = []
    content_ids: list[int] = []

    for _ in pages:
        page_ids.append(next_id)
        next_id += 1
        content_ids.append(next_id)
        next_id += 1

    objects.append(f"{catalog_id} 0 obj\n<< /Type /Catalog /Pages {pages_id} 0 R >>\nendobj\n".encode())
    kids = " ".join(f"{page_id} 0 R" for page_id in page_ids)
    objects.append(f"{pages_id} 0 obj\n<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>\nendobj\n".encode())

    for page_id, content_id, page_lines in zip(page_ids, content_ids, pages):
        objects.append(
            (
                f"{page_id} 0 obj\n"
                f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 612 792] "
                f"/Resources << /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >> "
                f"/Contents {content_id} 0 R >>\nendobj\n"
            ).encode()
        )
        stream_lines = ["BT", "/F1 10 Tf", "50 750 Td", "14 TL"]
        for idx, line in enumerate(page_lines):
            prefix = "" if idx == 0 else "T* "
            stream_lines.append(f"{prefix}({_pdf_escape(line)}) Tj")
        stream_lines.append("ET")
        stream = "\n".join(stream_lines).encode("utf-8")
        objects.append(
            f"{content_id} 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode()
            + stream
            + b"\nendstream\nendobj\n"
        )

    output = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(output))
        output.extend(obj)
    xref_offset = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode())
    output.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF\n"
        ).encode()
    )
    return bytes(output)
