import uuid
from datetime import datetime, timezone
from sqlalchemy import DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..core.database import Base


class ContactEnrichmentRun(Base):
    __tablename__ = "contact_enrichment_runs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    contact_id: Mapped[str] = mapped_column(String, ForeignKey("contacts.id"), nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False, default="running")
    provider_summary: Mapped[str] = mapped_column(Text, nullable=True)
    normalized_fields_json: Mapped[str] = mapped_column(Text, nullable=True)
    error: Mapped[str] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    finished_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    contact: Mapped["Contact"] = relationship()
    sources: Mapped[list["ContactEnrichmentSource"]] = relationship(
        back_populates="run", cascade="all, delete-orphan"
    )


class ContactEnrichmentSource(Base):
    __tablename__ = "contact_enrichment_sources"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    run_id: Mapped[str] = mapped_column(
        String, ForeignKey("contact_enrichment_runs.id"), nullable=False
    )
    contact_id: Mapped[str] = mapped_column(String, ForeignKey("contacts.id"), nullable=False)
    provider: Mapped[str] = mapped_column(String, nullable=False)
    source_type: Mapped[str] = mapped_column(String, nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=True)
    title: Mapped[str] = mapped_column(Text, nullable=True)
    snippet: Mapped[str] = mapped_column(Text, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=True)
    fields_json: Mapped[str] = mapped_column(Text, nullable=True)
    raw_json: Mapped[str] = mapped_column(Text, nullable=True)
    observed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    run: Mapped[ContactEnrichmentRun] = relationship(back_populates="sources")
