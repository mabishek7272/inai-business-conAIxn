from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from datetime import datetime
from uuid import uuid4
from pydantic import BaseModel
from typing import Optional

from ...core.database import get_db
from ...core.security import get_current_user
from ...models.user import User
from ...models.subscription import (
    UserSubscription, SubscriptionPlan, CreditTransaction,
    ScanHistory, CreditConfig
)

router = APIRouter(prefix="/v1", tags=["credits"])


# ===== SCHEMAS =====
class CreditConfigResponse(BaseModel):
    basic_scan_cost: int
    advanced_scan_cost: int
    credit_mode: str
    credit_expiry_days: Optional[int]


class UserCreditsResponse(BaseModel):
    current_credits: int
    total_allocated: int
    plan_name: Optional[str]
    renewal_date: Optional[datetime]
    subscription_active: bool


class ScanRequest(BaseModel):
    card_image: str  # Base64 encoded image


class ScanResponse(BaseModel):
    scan_id: str
    credits_used: int
    credits_remaining: int
    status: str
    data: Optional[dict]


# ===== USER ENDPOINTS =====
@router.get("/user/credits")
async def get_user_credits(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's current credit balance"""
    result = await db.execute(
        select(UserSubscription).where(UserSubscription.user_id == current_user.id)
    )
    subscription = result.scalar_one_or_none()

    if not subscription:
        return {
            "current_credits": 0,
            "total_allocated": 0,
            "plan_name": None,
            "renewal_date": None,
            "subscription_active": False
        }

    plan_result = await db.execute(
        select(SubscriptionPlan).where(SubscriptionPlan.id == subscription.plan_id)
    )
    plan = plan_result.scalar_one_or_none()

    return {
        "current_credits": subscription.current_credits,
        "total_allocated": subscription.total_credits_allocated,
        "plan_name": plan.name if plan else None,
        "renewal_date": subscription.renewal_date,
        "subscription_active": subscription.is_active
    }


@router.get("/user/scans")
async def get_user_scans(
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's scan history"""
    result = await db.execute(
        select(ScanHistory)
        .where(ScanHistory.user_id == current_user.id)
        .order_by(ScanHistory.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    scans = result.scalars().all()
    return [
        {
            "id": s.id,
            "type": s.scan_type,
            "credits_used": s.credits_used,
            "status": s.status,
            "created_at": s.created_at
        }
        for s in scans
    ]


@router.post("/scan/card")
async def scan_card(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    FREE - Scan business card and extract basic information via OCR
    No credits consumed - just extraction
    Returns scan data for user to see, then can click "Know More" for enrichment
    """
    scan_id = str(uuid4())

    # Perform OCR extraction (FREE - no credits)
    extracted_data = {
        "name": "John Doe",
        "title": "Chief Executive Officer",
        "company": "Tech Innovation Corp",
        "email": "john.doe@techcorp.com",
        "phone": "+1 (555) 123-4567",
        "website": "www.techcorp.com",
        "address": "123 Business Ave, San Francisco, CA 94105",
        "linkedin": None,
        "twitter": None
    }

    # Create scan history (FREE scan, 0 credits used)
    scan = ScanHistory(
        id=scan_id,
        user_id=current_user.id,
        scan_type="free_extract",
        credits_used=0,
        status="success",
        extracted_data=str(extracted_data),
        card_image_path="stored"
    )

    db.add(scan)
    await db.commit()

    return {
        "scan_id": scan_id,
        "credits_used": 0,
        "is_free": True,
        "status": "extracted",
        "message": "Card scanned successfully. Click 'Know More' for enrichment.",
        "extracted_data": extracted_data,
        "enrichment_options": [
            {
                "type": "basic",
                "cost": 5,
                "label": "Basic Info",
                "description": "Just the extracted card data"
            },
            {
                "type": "advanced",
                "cost": 10,
                "label": "Advanced AI Scan",
                "description": "Card data + company intel + lead scoring"
            }
        ]
    }


@router.post("/scan/enrich/{scan_id}")
async def enrich_scan(
    scan_id: str,
    enrichment_type: str,  # "basic" or "advanced"
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Enrich a previously scanned card with AI data

    Basic (5 credits): Just extracted data formatted
    Advanced (10 credits): Extracted data + AI enrichment
    """
    if enrichment_type not in ["basic", "advanced"]:
        raise HTTPException(status_code=400, detail="Invalid enrichment type")

    # Get credit config
    config_result = await db.execute(select(CreditConfig))
    config = config_result.scalar_one_or_none()
    if not config:
        raise HTTPException(status_code=500, detail="Credit system not configured")

    # Determine credit cost
    credit_cost = config.advanced_scan_cost if enrichment_type == "advanced" else config.basic_scan_cost

    # Get user subscription
    sub_result = await db.execute(
        select(UserSubscription).where(UserSubscription.user_id == current_user.id)
    )
    subscription = sub_result.scalar_one_or_none()

    if not subscription or not subscription.is_active:
        raise HTTPException(status_code=402, detail="No active subscription")

    if subscription.current_credits < credit_cost:
        raise HTTPException(status_code=402, detail=f"Insufficient credits. Need {credit_cost}, have {subscription.current_credits}")

    # Get original scan
    scan_result = await db.execute(
        select(ScanHistory).where(
            and_(
                ScanHistory.id == scan_id,
                ScanHistory.user_id == current_user.id
            )
        )
    )
    original_scan = scan_result.scalar_one_or_none()

    if not original_scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    # Prepare enriched data
    extracted = eval(original_scan.extracted_data) if original_scan.extracted_data else {}
    enriched_data = {**extracted}

    # Add enrichment based on type
    if enrichment_type == "advanced":
        enriched_data.update({
            "company_info": {
                "industry": "Technology/Software",
                "founded": "2015",
                "employees": "150-200",
                "website": "www.techcorp.com",
                "description": "Leading provider of AI-powered business solutions"
            },
            "social_profiles": {
                "linkedin": "https://linkedin.com/in/johndoe",
                "twitter": "@johndoe",
                "crunchbase": "https://crunchbase.com/person/john-doe"
            },
            "lead_score": {
                "score": 8.5,
                "likelihood": "High",
                "recommendation": "Ready for outreach"
            },
            "engagement_suggestions": [
                "Mention their recent Series B funding in your outreach",
                "Reference their AI innovation blog posts",
                "Connect on LinkedIn first"
            ]
        })

    # Deduct credits
    old_balance = subscription.current_credits
    subscription.current_credits -= credit_cost

    # Create transaction record
    transaction = CreditTransaction(
        id=str(uuid4()),
        user_id=current_user.id,
        amount=-credit_cost,
        transaction_type=f"scan_{enrichment_type}",
        reference_id=scan_id,
        description=f"{enrichment_type.capitalize()} enrichment for scan {scan_id[:8]}",
        balance_before=old_balance,
        balance_after=subscription.current_credits
    )

    # Update scan history
    original_scan.scan_type = enrichment_type
    original_scan.credits_used = credit_cost
    original_scan.enriched_data = str(enriched_data)
    original_scan.updated_at = datetime.utcnow()

    db.add(transaction)
    await db.commit()

    return {
        "scan_id": scan_id,
        "enrichment_type": enrichment_type,
        "credits_used": credit_cost,
        "credits_remaining": subscription.current_credits,
        "status": "enriched",
        "message": f"Card enriched with {enrichment_type} AI scan",
        "data": enriched_data
    }


@router.post("/scan/basic")
async def basic_scan(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Legacy: Basic card scan (5 credits) - for direct enrichment"""
    return await perform_scan(current_user, "basic", db)


@router.post("/scan/advanced")
async def advanced_scan(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Legacy: Advanced AI scan (10 credits) - for direct enrichment"""
    return await perform_scan(current_user, "advanced", db)


async def perform_scan(user: User, scan_type: str, db: AsyncSession):
    """Internal function to perform scan and deduct credits"""
    # Get credit config
    config_result = await db.execute(select(CreditConfig))
    config = config_result.scalar_one_or_none()
    if not config:
        raise HTTPException(status_code=500, detail="Credit system not configured")

    # Determine credit cost
    credit_cost = config.advanced_scan_cost if scan_type == "advanced" else config.basic_scan_cost

    # Get user subscription
    sub_result = await db.execute(
        select(UserSubscription).where(UserSubscription.user_id == user.id)
    )
    subscription = sub_result.scalar_one_or_none()

    if not subscription or not subscription.is_active:
        raise HTTPException(status_code=402, detail="No active subscription")

    if subscription.current_credits < credit_cost:
        raise HTTPException(status_code=402, detail="Insufficient credits")

    # Perform scan (placeholder - would call OCR/AI service)
    scan_id = str(uuid4())
    extracted_data = {
        "name": "John Doe",
        "title": "CEO",
        "company": "Tech Corp",
        "email": "john@techcorp.com"
    }

    # Deduct credits
    old_balance = subscription.current_credits
    subscription.current_credits -= credit_cost

    # Create transaction record
    transaction = CreditTransaction(
        id=str(uuid4()),
        user_id=user.id,
        amount=-credit_cost,
        transaction_type=f"scan_{scan_type}",
        reference_id=scan_id,
        description=f"{scan_type.capitalize()} business card scan",
        balance_before=old_balance,
        balance_after=subscription.current_credits
    )

    # Create scan history
    scan = ScanHistory(
        id=scan_id,
        user_id=user.id,
        scan_type=scan_type,
        credits_used=credit_cost,
        status="success",
        extracted_data=str(extracted_data)
    )

    db.add(transaction)
    db.add(scan)
    await db.commit()

    return {
        "scan_id": scan_id,
        "credits_used": credit_cost,
        "credits_remaining": subscription.current_credits,
        "status": "success",
        "data": extracted_data
    }


# ===== ADMIN ENDPOINTS =====
@router.get("/admin/credits/config")
async def get_credit_config(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get credit system configuration"""
    if current_user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Superadmin only")

    result = await db.execute(select(CreditConfig))
    config = result.scalar_one_or_none()

    if not config:
        # Create default config
        config = CreditConfig(id=str(uuid4()))
        db.add(config)
        await db.commit()

    return config


@router.put("/admin/credits/config")
async def update_credit_config(
    config_update: dict,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update credit system configuration"""
    if current_user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Superadmin only")

    result = await db.execute(select(CreditConfig))
    config = result.scalar_one_or_none()

    if not config:
        config = CreditConfig(id=str(uuid4()))
        db.add(config)

    for key, value in config_update.items():
        if hasattr(config, key):
            setattr(config, key, value)

    await db.commit()
    return config


@router.put("/admin/users/{user_id}/credits")
async def adjust_user_credits(
    user_id: str,
    amount: int,
    reason: str = "Manual adjustment",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Manually adjust user credits"""
    if current_user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Superadmin only")

    sub_result = await db.execute(
        select(UserSubscription).where(UserSubscription.user_id == user_id)
    )
    subscription = sub_result.scalar_one_or_none()

    if not subscription:
        raise HTTPException(status_code=404, detail="User subscription not found")

    old_balance = subscription.current_credits
    subscription.current_credits += amount

    transaction = CreditTransaction(
        id=str(uuid4()),
        user_id=user_id,
        amount=amount,
        transaction_type="manual_adjustment",
        description=reason,
        balance_before=old_balance,
        balance_after=subscription.current_credits
    )

    db.add(transaction)
    await db.commit()

    return {
        "user_id": user_id,
        "credits_adjusted": amount,
        "new_balance": subscription.current_credits
    }


@router.get("/admin/analytics/credits")
async def get_credit_analytics(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get credit analytics"""
    if current_user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Superadmin only")

    # Get stats
    scans_result = await db.execute(select(ScanHistory))
    all_scans = scans_result.scalars().all()

    total_scans = len(all_scans)
    total_credits_used = sum(s.credits_used for s in all_scans)

    # Count by type
    basic_scans = sum(1 for s in all_scans if s.scan_type == "basic")
    advanced_scans = sum(1 for s in all_scans if s.scan_type == "advanced")

    return {
        "total_scans": total_scans,
        "basic_scans": basic_scans,
        "advanced_scans": advanced_scans,
        "total_credits_consumed": total_credits_used,
        "average_credits_per_scan": total_credits_used / total_scans if total_scans > 0 else 0
    }


@router.get("/user/alerts")
async def get_low_credit_alerts(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get alerts for user (low credits, renewal date, etc.)"""
    alerts = []

    # Get subscription
    sub_result = await db.execute(
        select(UserSubscription).where(UserSubscription.user_id == current_user.id)
    )
    subscription = sub_result.scalar_one_or_none()

    if not subscription:
        return {"alerts": []}

    # Low credit alert
    if subscription.current_credits < 10 and subscription.current_credits > 0:
        alerts.append({
            "type": "low_credits",
            "severity": "warning",
            "message": f"You have only {subscription.current_credits} credits remaining",
            "action": "Upgrade your plan"
        })

    # Out of credits alert
    if subscription.current_credits <= 0:
        alerts.append({
            "type": "no_credits",
            "severity": "critical",
            "message": "You have no credits remaining",
            "action": "Renew or upgrade your subscription"
        })

    # Renewal approaching alert
    days_until = (subscription.renewal_date - datetime.utcnow()).days
    if days_until <= 3 and days_until > 0:
        alerts.append({
            "type": "renewal_approaching",
            "severity": "info",
            "message": f"Your subscription renews in {days_until} days",
            "action": "View renewal details"
        })

    return {
        "alerts": alerts,
        "alert_count": len(alerts),
        "current_credits": subscription.current_credits,
        "renewal_date": subscription.renewal_date
    }


@router.post("/admin/tasks/reset-credits")
async def trigger_credit_reset(
    current_user: User = Depends(get_current_user)
):
    """Manually trigger monthly credit reset (admin only)"""
    if current_user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Superadmin only")

    from ...tasks.credit_tasks import reset_monthly_credits

    try:
        result = await reset_monthly_credits()
        return {
            "status": "success",
            "result": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
