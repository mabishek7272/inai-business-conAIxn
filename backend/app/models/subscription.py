from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timedelta
from ..core.database import Base


class SubscriptionPlan(Base):
    """Subscription plan (Starter, Pro, Max)"""
    __tablename__ = "subscription_plans"

    id = Column(String, primary_key=True)
    name = Column(String, unique=True, nullable=False)  # Starter, Pro, Max
    credits_per_month = Column(Integer, nullable=False)
    monthly_price = Column(Float, nullable=False)
    yearly_price = Column(Float, nullable=True)
    description = Column(String, nullable=True)
    features = Column(String, nullable=True)  # JSON list
    is_active = Column(Boolean, default=True)
    display_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    subscriptions = relationship("UserSubscription", back_populates="plan")


class UserSubscription(Base):
    """User's current subscription"""
    __tablename__ = "user_subscriptions"

    id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    plan_id = Column(String, ForeignKey("subscription_plans.id"), nullable=False)
    is_active = Column(Boolean, default=True)
    current_credits = Column(Integer, default=0)  # Current month balance
    total_credits_allocated = Column(Integer, default=0)  # Total allocated this month
    monthly_reset_date = Column(DateTime, nullable=False)
    renewal_date = Column(DateTime, nullable=False)
    auto_renew = Column(Boolean, default=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="subscription")
    plan = relationship("SubscriptionPlan", back_populates="subscriptions")


class CreditTransaction(Base):
    """Track all credit transactions"""
    __tablename__ = "credit_transactions"

    id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    amount = Column(Integer, nullable=False)  # Positive = added, Negative = consumed
    transaction_type = Column(String, nullable=False)  # scan_basic, scan_advanced, subscription_renewal, manual_adjustment, purchase
    reference_id = Column(String, nullable=True)  # scan_id or subscription_id
    description = Column(String, nullable=True)
    balance_before = Column(Integer, nullable=False)
    balance_after = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="credit_transactions")


class ScanHistory(Base):
    """Track all scans and credit usage"""
    __tablename__ = "scan_history"

    id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    scan_type = Column(String, nullable=False)  # basic or advanced
    credits_used = Column(Integer, nullable=False)  # 5 or 10
    status = Column(String, default="success")  # success, failed, pending
    card_image_path = Column(String, nullable=True)
    extracted_data = Column(String, nullable=True)  # JSON
    enriched_data = Column(String, nullable=True)  # JSON
    error_message = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="scan_history")


class CreditConfig(Base):
    """Global credit configuration"""
    __tablename__ = "credit_config"

    id = Column(String, primary_key=True)
    basic_scan_cost = Column(Integer, default=5)
    advanced_scan_cost = Column(Integer, default=10)
    credit_mode = Column(String, default="limited")  # limited or unlimited
    credit_expiry_days = Column(Integer, nullable=True)  # Days until unused credits expire
    fair_usage_limit = Column(Integer, nullable=True)  # Max scans per day
    auto_refund_failed_scans = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
