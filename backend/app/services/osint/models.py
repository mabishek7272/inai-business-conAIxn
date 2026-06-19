from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass(slots=True)
class SourceEvidence:
    provider: str
    source_type: str
    url: str | None = None
    title: str | None = None
    snippet: str | None = None
    extracted_text: str | None = None
    confidence: float = 0.0
    fields: dict[str, Any] = field(default_factory=dict)
    raw: dict[str, Any] | None = None
    observed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def compact_text(self, limit: int = 1200) -> str:
        parts = [self.title or "", self.snippet or "", self.extracted_text or ""]
        text = "\n".join(p for p in parts if p).strip()
        return text[:limit]

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["observed_at"] = self.observed_at.isoformat()
        return data


@dataclass(slots=True)
class EnrichedField:
    value: Any
    confidence: float
    status: str
    sources: list[int] = field(default_factory=list)


@dataclass(slots=True)
class DeepEnrichmentResult:
    fields: dict[str, EnrichedField]
    evidence: list[SourceEvidence]
    provider_errors: dict[str, str] = field(default_factory=dict)

    def flat_fields(self) -> dict[str, Any]:
        return {key: field.value for key, field in self.fields.items() if field.value not in (None, "")}

    def to_dict(self) -> dict[str, Any]:
        return {
            "fields": {
                key: {
                    "value": item.value,
                    "confidence": item.confidence,
                    "status": item.status,
                    "sources": item.sources,
                }
                for key, item in self.fields.items()
            },
            "evidence": [item.to_dict() for item in self.evidence],
            "provider_errors": self.provider_errors,
        }
