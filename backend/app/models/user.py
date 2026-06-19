import uuid
from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING
from ..core.database import Base

if TYPE_CHECKING:
    from .subscription import UserSubscription, CreditTransaction, ScanHistory


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=True)
    tenant_id: Mapped[str] = mapped_column(String, ForeignKey("tenants.id"), nullable=True, index=True)
    role: Mapped[str] = mapped_column(String, default="user")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    license_status: Mapped[str] = mapped_column(String, default="active")
    invited_by: Mapped[str] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    last_login: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    push_token: Mapped[str] = mapped_column(String, nullable=True)

    tenant: Mapped["Tenant"] = relationship(back_populates="users")
    contacts: Mapped[list["Contact"]] = relationship(back_populates="user")
    labels: Mapped[list["Label"]] = relationship(back_populates="user")
    subscription: Mapped["UserSubscription"] = relationship(back_populates="user", uselist=False)
    credit_transactions: Mapped[list["CreditTransaction"]] = relationship(back_populates="user")
    scan_history: Mapped[list["ScanHistory"]] = relationship(back_populates="user")
