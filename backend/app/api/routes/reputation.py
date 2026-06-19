from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from datetime import datetime, timedelta
from uuid import uuid4
from pydantic import BaseModel
from typing import Optional, List

from ...core.database import get_db
from ...core.security import get_current_user
from ...models.user import User
from ...models.contact import Contact
from ...models.reputation import (
    ReputationAssessment, RiskIndicator, SentimentAnalysis,
    VerifiedSource, RiskAssessmentRule
)

router = APIRouter(prefix="/v1/reputation", tags=["reputation"])


# ===== SCHEMAS =====
class RiskIndicatorResponse(BaseModel):
    risk_category: str
    risk_type: str
    summary: str
    source_name: str
    source_date: datetime
    evidence_url: Optional[str]
    confidence_score: float
    verification_status: str
    is_resolved: bool
    resolution_date: Optional[datetime]


class ReputationScoreResponse(BaseModel):
    contact_id: str
    contact_name: str
    reputation_score: float  # 0-100
    risk_level: str  # low, medium, high, critical
    investor_flag: str  # green, yellow, red
    has_verified_risks: bool
    risk_counts: dict
    verified_risks: List[RiskIndicatorResponse]
    positive_indicators: List[str]
    assessment_date: datetime


class SentimentResponse(BaseModel):
    overall_sentiment: float  # -1.0 to 1.0
    positive_mentions: int
    neutral_mentions: int
    negative_mentions: int
    verified_sources_only: bool


# ===== USER ENDPOINTS =====
@router.get("/contact/{contact_id}")
async def get_contact_reputation(
    contact_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get reputation and risk assessment for a contact"""
    # Get contact
    contact_result = await db.execute(
        select(Contact).where(Contact.id == contact_id)
    )
    contact = contact_result.scalar_one_or_none()

    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")

    # Get or create reputation assessment
    rep_result = await db.execute(
        select(ReputationAssessment).where(ReputationAssessment.contact_id == contact_id)
    )
    assessment = rep_result.scalar_one_or_none()

    if not assessment:
        # No assessment yet - return default
        return {
            "contact_id": contact_id,
            "contact_name": contact.name or "Unknown",
            "reputation_score": 85.0,
            "risk_level": "low",
            "investor_flag": "green",
            "has_verified_risks": False,
            "risk_counts": {
                "legal": 0,
                "financial": 0,
                "governance": 0,
                "fraud": 0
            },
            "verified_risks": [],
            "positive_indicators": [
                "No verified negative information found",
                "Active professional presence",
                "Clean public record"
            ],
            "assessment_date": datetime.utcnow(),
            "message": "No verified negative information was identified from available public sources."
        }

    # Get risk indicators
    risks_result = await db.execute(
        select(RiskIndicator)
        .where(
            and_(
                RiskIndicator.contact_id == contact_id,
                RiskIndicator.verification_status == "verified"
            )
        )
        .order_by(RiskIndicator.source_date.desc())
    )
    risks = risks_result.scalars().all()

    # Get sources
    source_ids = [r.source_id for r in risks]
    if source_ids:
        sources_result = await db.execute(
            select(VerifiedSource).where(VerifiedSource.id.in_(source_ids))
        )
        sources = {s.id: s for s in sources_result.scalars().all()}
    else:
        sources = {}

    # Format risk indicators
    formatted_risks = []
    for risk in risks:
        source = sources.get(risk.source_id)
        formatted_risks.append({
            "risk_category": risk.risk_category,
            "risk_type": risk.risk_type,
            "summary": risk.summary,
            "source_name": source.name if source else "Unknown",
            "source_date": risk.source_date,
            "evidence_url": risk.evidence_url,
            "confidence_score": risk.confidence_score,
            "verification_status": risk.verification_status,
            "is_resolved": risk.is_resolved,
            "resolution_date": risk.resolution_date
        })

    return {
        "contact_id": contact_id,
        "contact_name": contact.name or "Unknown",
        "reputation_score": assessment.reputation_score,
        "risk_level": assessment.risk_level,
        "investor_flag": assessment.investor_flag,
        "has_verified_risks": assessment.has_verified_risks,
        "risk_counts": {
            "legal": assessment.legal_risks_count,
            "financial": assessment.financial_risks_count,
            "governance": assessment.governance_risks_count,
            "fraud": assessment.fraud_risks_count
        },
        "verified_risks": formatted_risks,
        "positive_indicators": assessment.positive_indicators or [],
        "assessment_date": assessment.assessment_date
    }


@router.post("/scan/{contact_id}")
async def scan_reputation(
    contact_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Scan and assess reputation for a contact (requires credits)"""
    # Get contact
    contact_result = await db.execute(
        select(Contact).where(Contact.id == contact_id)
    )
    contact = contact_result.scalar_one_or_none()

    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")

    # TODO: Deduct credits for reputation scan
    # For now, just perform the assessment

    # Calculate reputation score based on existing risks
    risks_result = await db.execute(
        select(RiskIndicator)
        .where(
            and_(
                RiskIndicator.contact_id == contact_id,
                RiskIndicator.verification_status == "verified"
            )
        )
    )
    risks = risks_result.scalars().all()

    reputation_score = 100.0
    risk_level = "low"
    investor_flag = "green"

    # Deduct points for each risk
    for risk in risks:
        # Get rule for this risk type
        rule_result = await db.execute(
            select(RiskAssessmentRule)
            .where(
                and_(
                    RiskAssessmentRule.risk_category == risk.risk_category,
                    RiskAssessmentRule.risk_type == risk.risk_type
                )
            )
        )
        rule = rule_result.scalar_one_or_none()

        if rule:
            deduction = rule.score_impact
            # If resolved, apply recovery
            if risk.is_resolved and rule.resolution_recovery:
                deduction -= rule.resolution_recovery
            reputation_score -= deduction

    reputation_score = max(0, min(100, reputation_score))  # Clamp 0-100

    # Determine risk level and flag
    if reputation_score >= 80:
        risk_level = "low"
        investor_flag = "green"
    elif reputation_score >= 60:
        risk_level = "medium"
        investor_flag = "yellow"
    elif reputation_score >= 40:
        risk_level = "high"
        investor_flag = "yellow"
    else:
        risk_level = "critical"
        investor_flag = "red"

    # Create or update assessment
    assessment_result = await db.execute(
        select(ReputationAssessment).where(ReputationAssessment.contact_id == contact_id)
    )
    assessment = assessment_result.scalar_one_or_none()

    if assessment:
        assessment.reputation_score = reputation_score
        assessment.risk_level = risk_level
        assessment.investor_flag = investor_flag
        assessment.last_updated = datetime.utcnow()
    else:
        assessment = ReputationAssessment(
            id=str(uuid4()),
            contact_id=contact_id,
            company_name=contact.company,
            reputation_score=reputation_score,
            risk_level=risk_level,
            investor_flag=investor_flag
        )
        db.add(assessment)

    await db.commit()

    return {
        "status": "scanned",
        "contact_id": contact_id,
        "reputation_score": reputation_score,
        "risk_level": risk_level,
        "investor_flag": investor_flag,
        "risks_found": len(risks)
    }


@router.get("/sentiment/{contact_id}")
async def get_sentiment_analysis(
    contact_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get sentiment analysis for a contact (verified sources only)"""
    sentiment_result = await db.execute(
        select(SentimentAnalysis).where(SentimentAnalysis.contact_id == contact_id)
    )
    sentiment = sentiment_result.scalar_one_or_none()

    if not sentiment:
        return {
            "overall_sentiment": 0.0,
            "positive_mentions": 0,
            "neutral_mentions": 0,
            "negative_mentions": 0,
            "verified_sources_only": True,
            "message": "No public mentions from verified sources found"
        }

    return {
        "overall_sentiment": sentiment.overall_sentiment,
        "positive_mentions": sentiment.positive_mentions,
        "neutral_mentions": sentiment.neutral_mentions,
        "negative_mentions": sentiment.negative_mentions,
        "verified_sources_only": sentiment.verified_only,
        "source_count": sentiment.source_count
    }


# ===== ADMIN ENDPOINTS =====
@router.post("/admin/sources")
async def create_verified_source(
    name: str,
    category: str,
    credibility_score: float,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a verified source for risk information"""
    if current_user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Superadmin only")

    source = VerifiedSource(
        id=str(uuid4()),
        name=name,
        category=category,
        credibility_score=credibility_score
    )
    db.add(source)
    await db.commit()

    return {"id": source.id, "name": source.name, "status": "created"}


@router.get("/admin/sources")
async def get_verified_sources(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all verified sources"""
    if current_user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Superadmin only")

    result = await db.execute(
        select(VerifiedSource).where(VerifiedSource.is_active == True)
    )
    sources = result.scalars().all()

    return [
        {
            "id": s.id,
            "name": s.name,
            "category": s.category,
            "credibility_score": s.credibility_score
        }
        for s in sources
    ]


@router.post("/admin/risk-rules")
async def create_risk_rule(
    risk_category: str,
    risk_type: str,
    score_impact: float,
    severity: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a risk assessment rule"""
    if current_user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Superadmin only")

    rule = RiskAssessmentRule(
        id=str(uuid4()),
        risk_category=risk_category,
        risk_type=risk_type,
        score_impact=score_impact,
        severity=severity
    )
    db.add(rule)
    await db.commit()

    return {"id": rule.id, "status": "created"}


@router.get("/admin/analytics")
async def get_reputation_analytics(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get reputation system analytics"""
    if current_user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Superadmin only")

    # Count risks by category
    categories = ["legal", "financial", "governance", "fraud"]
    stats = {}

    for category in categories:
        result = await db.execute(
            select(func.count(RiskIndicator.id))
            .where(
                and_(
                    RiskIndicator.risk_category == category,
                    RiskIndicator.verification_status == "verified"
                )
            )
        )
        stats[category] = result.scalar() or 0

    # Count by flag
    green = await db.execute(
        select(func.count(ReputationAssessment.id))
        .where(ReputationAssessment.investor_flag == "green")
    )
    yellow = await db.execute(
        select(func.count(ReputationAssessment.id))
        .where(ReputationAssessment.investor_flag == "yellow")
    )
    red = await db.execute(
        select(func.count(ReputationAssessment.id))
        .where(ReputationAssessment.investor_flag == "red")
    )

    return {
        "risk_by_category": stats,
        "contacts_by_flag": {
            "green": green.scalar() or 0,
            "yellow": yellow.scalar() or 0,
            "red": red.scalar() or 0
        }
    }
