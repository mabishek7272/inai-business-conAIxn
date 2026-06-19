import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Float, DateTime, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..core.database import Base


class Contact(Base):
    __tablename__ = "contacts"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    tenant_id: Mapped[str] = mapped_column(String, nullable=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=True)
    email: Mapped[str] = mapped_column(String, nullable=True)
    phone: Mapped[str] = mapped_column(String, nullable=True)
    company: Mapped[str] = mapped_column(String, nullable=True)
    job_title: Mapped[str] = mapped_column(String, nullable=True)
    website: Mapped[str] = mapped_column(String, nullable=True)
    linkedin: Mapped[str] = mapped_column(String, nullable=True)
    address: Mapped[str] = mapped_column(Text, nullable=True)
    department: Mapped[str] = mapped_column(String, nullable=True)
    card_image_path: Mapped[str] = mapped_column(String, nullable=True)
    raw_text: Mapped[str] = mapped_column(Text, nullable=True)
    extraction_confidence: Mapped[float] = mapped_column(Float, nullable=True)
    notes: Mapped[str] = mapped_column(Text, nullable=True)

    # Enrichment fields (populated async after initial scan)
    bio: Mapped[str] = mapped_column(Text, nullable=True)
    twitter: Mapped[str] = mapped_column(String, nullable=True)
    instagram: Mapped[str] = mapped_column(String, nullable=True)
    company_description: Mapped[str] = mapped_column(Text, nullable=True)
    company_industry: Mapped[str] = mapped_column(String, nullable=True)
    company_size: Mapped[str] = mapped_column(String, nullable=True)
    company_founded: Mapped[str] = mapped_column(String, nullable=True)
    company_headquarters: Mapped[str] = mapped_column(String, nullable=True)
    key_facts: Mapped[str] = mapped_column(Text, nullable=True)
    interests: Mapped[str] = mapped_column(Text, nullable=True)
    achievements: Mapped[str] = mapped_column(Text, nullable=True)
    business_points: Mapped[str] = mapped_column(Text, nullable=True)
    selling_points: Mapped[str] = mapped_column(Text, nullable=True)
    notable_dates: Mapped[str] = mapped_column(Text, nullable=True)
    relationship_insights: Mapped[str] = mapped_column(Text, nullable=True)
    enrichment_status: Mapped[str] = mapped_column(String, nullable=True)
    enriched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    deleted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship(back_populates="contacts")
    contact_labels: Mapped[list["ContactLabel"]] = relationship(
        back_populates="contact", cascade="all, delete-orphan"
    )

    @property
    def labels(self):
        return [cl.label for cl in self.contact_labels if cl.label]
