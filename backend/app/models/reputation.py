from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base


class VerifiedSource(Base):
    """Credible sources for risk information"""
    __tablename__ = "verified_sources"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)  # Government, Court, SEC, etc.
    category = Column(String, nullable=False)  # legal, financial, regulatory, fraud
    jurisdiction = Column(String, nullable=True)  # Country/Region
    credibility_score = Column(Float, default=1.0)  # 0-1.0
    description = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    risk_indicators = relationship("RiskIndicator", back_populates="source")


class RiskIndicator(Base):
    """Verified risk findings for a person/company"""
    __tablename__ = "risk_indicators"

    id = Column(String, primary_key=True)
    contact_id = Column(String, ForeignKey("contacts.id"), nullable=True)
    company_name = Column(String, nullable=True)
    risk_category = Column(String, nullable=False)  # legal, financial, governance, fraud
    risk_type = Column(String, nullable=False)  # bankruptcy, regulatory_penalty, etc.
    summary = Column(String, nullable=False)

    # Evidence
    source_id = Column(String, ForeignKey("verified_sources.id"), nullable=False)
    source_date = Column(DateTime, nullable=False)
    evidence_url = Column(String, nullable=True)
    document_reference = Column(String, nullable=True)

    # Verification
    verification_status = Column(String, default="verified")  # verified, pending, disputed
    confidence_score = Column(Float, default=0.9)  # 0-1.0
    resolution_status = Column(String, nullable=True)  # resolved, ongoing, appealed
    resolution_date = Column(DateTime, nullable=True)

    is_resolved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    source = relationship("VerifiedSource", back_populates="risk_indicators")
    reputation_assessment = relationship("ReputationAssessment", back_populates="risk_indicators")


class ReputationAssessment(Base):
    """Overall reputation and risk score for a contact"""
    __tablename__ = "reputation_assessments"

    id = Column(String, primary_key=True)
    contact_id = Column(String, ForeignKey("contacts.id"), unique=True, nullable=False)
    company_name = Column(String, nullable=True)

    # Scores
    reputation_score = Column(Float, default=85.0)  # 0-100
    risk_level = Column(String, default="low")  # low, medium, high, critical

    # Flags
    investor_flag = Column(String, default="green")  # green, yellow, red

    # Counts
    legal_risks_count = Column(Integer, default=0)
    financial_risks_count = Column(Integer, default=0)
    governance_risks_count = Column(Integer, default=0)
    fraud_risks_count = Column(Integer, default=0)

    # Status
    has_verified_risks = Column(Boolean, default=False)
    positive_indicators = Column(JSON, nullable=True)  # List of positive findings

    assessment_date = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    next_review_date = Column(DateTime, nullable=True)

    risk_indicators = relationship(
        "RiskIndicator",
        secondary="reputation_risk_junction",
        back_populates="reputation_assessment"
    )


class ReputationRiskJunction(Base):
    """Junction table for reputation to risk indicators"""
    __tablename__ = "reputation_risk_junction"

    reputation_id = Column(String, ForeignKey("reputation_assessments.id"), primary_key=True)
    risk_id = Column(String, ForeignKey("risk_indicators.id"), primary_key=True)


class SentimentAnalysis(Base):
    """Sentiment and tone analysis of public mentions"""
    __tablename__ = "sentiment_analysis"

    id = Column(String, primary_key=True)
    contact_id = Column(String, ForeignKey("contacts.id"), nullable=True)
    company_name = Column(String, nullable=True)

    # Sentiment metrics
    overall_sentiment = Column(Float, default=0.0)  # -1.0 to 1.0
    positive_mentions = Column(Integer, default=0)
    neutral_mentions = Column(Integer, default=0)
    negative_mentions = Column(Integer, default=0)

    # Topics
    topics = Column(JSON, nullable=True)  # [{"topic": "innovation", "sentiment": 0.8}, ...]
    themes = Column(JSON, nullable=True)

    # Sources
    verified_only = Column(Boolean, default=True)
    source_count = Column(Integer, default=0)

    analysis_date = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class RiskAssessmentRule(Base):
    """Rules for calculating reputation score"""
    __tablename__ = "risk_assessment_rules"

    id = Column(String, primary_key=True)
    risk_category = Column(String, nullable=False)  # legal, financial, governance, fraud
    risk_type = Column(String, nullable=False)
    score_impact = Column(Float, nullable=False)  # How many points to deduct
    severity = Column(String, nullable=False)  # critical, high, medium, low
    resolution_recovery = Column(Float, nullable=True)  # Points regained if resolved
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
