from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timedelta
from uuid import uuid4
from pydantic import BaseModel

from ...core.database import get_db
from ...core.security import get_current_user
from ...models.user import User
from ...models.subscription import (
    UserSubscription, SubscriptionPlan, CreditTransaction
)

router = APIRouter(prefix="/v1/subscriptions", tags=["subscriptions"])


# ===== SCHEMAS =====
class PlanResponse(BaseModel):
    id: str
    name: str
    credits_per_month: int
    monthly_price: float
    description: str
    features: str
    is_active: bool


class UserSubscriptionResponse(BaseModel):
    plan_name: str
    credits_per_month: int
    current_credits: int
    monthly_price: float
    renewal_date: datetime
    is_active: bool
    days_until_renewal: int


class PlanListResponse(BaseModel):
    plans: list[PlanResponse]
    current_subscription: UserSubscriptionResponse


# ===== USER ENDPOINTS =====
@router.get("/plans")
async def get_subscription_plans(db: AsyncSession = Depends(get_db)):
    """Get all active subscription plans"""
    result = await db.execute(
        select(SubscriptionPlan)
        .where(SubscriptionPlan.is_active == True)
        .order_by(SubscriptionPlan.display_order)
    )
    plans = result.scalars().all()

    return [
        {
            "id": p.id,
            "name": p.name,
            "credits_per_month": p.credits_per_month,
            "monthly_price": p.monthly_price,
            "yearly_price": p.yearly_price,
            "description": p.description,
            "features": p.features
        }
        for p in plans
    ]


@router.get("/current")
async def get_current_subscription(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's current subscription"""
    sub_result = await db.execute(
        select(UserSubscription).where(UserSubscription.user_id == current_user.id)
    )
    subscription = sub_result.scalar_one_or_none()

    if not subscription:
        return {"message": "No active subscription"}

    plan_result = await db.execute(
        select(SubscriptionPlan).where(SubscriptionPlan.id == subscription.plan_id)
    )
    plan = plan_result.scalar_one_or_none()

    days_until = (subscription.renewal_date - datetime.utcnow()).days

    return {
        "plan_name": plan.name if plan else "Unknown",
        "credits_per_month": plan.credits_per_month if plan else 0,
        "current_credits": subscription.current_credits,
        "monthly_price": plan.monthly_price if plan else 0,
        "renewal_date": subscription.renewal_date,
        "is_active": subscription.is_active,
        "days_until_renewal": max(0, days_until),
        "auto_renew": subscription.auto_renew
    }


@router.post("/upgrade/{plan_id}")
async def upgrade_subscription(
    plan_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Upgrade to a new subscription plan"""
    # Get target plan
    plan_result = await db.execute(
        select(SubscriptionPlan).where(SubscriptionPlan.id == plan_id)
    )
    target_plan = plan_result.scalar_one_or_none()

    if not target_plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    if not target_plan.is_active:
        raise HTTPException(status_code=400, detail="Plan is not available")

    # Get current subscription
    sub_result = await db.execute(
        select(UserSubscription).where(UserSubscription.user_id == current_user.id)
    )
    current_subscription = sub_result.scalar_one_or_none()

    if current_subscription:
        # Update existing subscription
        current_subscription.plan_id = plan_id
        current_subscription.total_credits_allocated = target_plan.credits_per_month
        current_subscription.current_credits = target_plan.credits_per_month
        current_subscription.renewal_date = datetime.utcnow() + timedelta(days=30)
        current_subscription.updated_at = datetime.utcnow()
    else:
        # Create new subscription
        current_subscription = UserSubscription(
            id=str(uuid4()),
            user_id=current_user.id,
            plan_id=plan_id,
            is_active=True,
            current_credits=target_plan.credits_per_month,
            total_credits_allocated=target_plan.credits_per_month,
            monthly_reset_date=datetime.utcnow(),
            renewal_date=datetime.utcnow() + timedelta(days=30),
            auto_renew=True
        )
        db.add(current_subscription)

    # Record transaction
    transaction = CreditTransaction(
        id=str(uuid4()),
        user_id=current_user.id,
        amount=target_plan.credits_per_month,
        transaction_type="subscription_upgrade",
        reference_id=plan_id,
        description=f"Upgraded to {target_plan.name} plan",
        balance_before=current_subscription.current_credits - target_plan.credits_per_month,
        balance_after=current_subscription.current_credits
    )
    db.add(transaction)
    await db.commit()

    return {
        "status": "upgraded",
        "plan": target_plan.name,
        "credits_allocated": target_plan.credits_per_month,
        "renewal_date": current_subscription.renewal_date,
        "message": f"Successfully upgraded to {target_plan.name} plan"
    }


@router.post("/renew")
async def renew_subscription(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Manually renew subscription (normally automatic)"""
    sub_result = await db.execute(
        select(UserSubscription).where(UserSubscription.user_id == current_user.id)
    )
    subscription = sub_result.scalar_one_or_none()

    if not subscription:
        raise HTTPException(status_code=404, detail="No subscription found")

    plan_result = await db.execute(
        select(SubscriptionPlan).where(SubscriptionPlan.id == subscription.plan_id)
    )
    plan = plan_result.scalar_one_or_none()

    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    # Reset credits and renewal date
    old_balance = subscription.current_credits
    subscription.current_credits = plan.credits_per_month
    subscription.total_credits_allocated = plan.credits_per_month
    subscription.renewal_date = datetime.utcnow() + timedelta(days=30)
    subscription.monthly_reset_date = datetime.utcnow()

    # Record transaction
    transaction = CreditTransaction(
        id=str(uuid4()),
        user_id=current_user.id,
        amount=plan.credits_per_month,
        transaction_type="subscription_renewal",
        reference_id=subscription.id,
        description=f"Monthly renewal - {plan.name} plan",
        balance_before=old_balance,
        balance_after=subscription.current_credits
    )
    db.add(transaction)
    await db.commit()

    return {
        "status": "renewed",
        "plan": plan.name,
        "credits_reset_to": subscription.current_credits,
        "next_renewal": subscription.renewal_date
    }


# ===== ADMIN ENDPOINTS =====
@router.post("/admin/plans")
async def create_subscription_plan(
    name: str,
    credits_per_month: int,
    monthly_price: float,
    description: str = "",
    features: str = "",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new subscription plan (admin only)"""
    if current_user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Superadmin only")

    # Check if plan already exists
    existing = await db.execute(
        select(SubscriptionPlan).where(SubscriptionPlan.name == name)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Plan name already exists")

    plan = SubscriptionPlan(
        id=str(uuid4()),
        name=name,
        credits_per_month=credits_per_month,
        monthly_price=monthly_price,
        description=description,
        features=features,
        is_active=True
    )
    db.add(plan)
    await db.commit()

    return {
        "id": plan.id,
        "name": plan.name,
        "credits_per_month": plan.credits_per_month,
        "monthly_price": plan.monthly_price,
        "status": "created"
    }


@router.get("/admin/plans")
async def get_all_plans(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all plans (admin only)"""
    if current_user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Superadmin only")

    result = await db.execute(
        select(SubscriptionPlan).order_by(SubscriptionPlan.display_order)
    )
    plans = result.scalars().all()

    return [
        {
            "id": p.id,
            "name": p.name,
            "credits_per_month": p.credits_per_month,
            "monthly_price": p.monthly_price,
            "description": p.description,
            "is_active": p.is_active,
            "display_order": p.display_order
        }
        for p in plans
    ]


@router.put("/admin/plans/{plan_id}")
async def update_subscription_plan(
    plan_id: str,
    update_data: dict,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a subscription plan (admin only)"""
    if current_user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Superadmin only")

    result = await db.execute(
        select(SubscriptionPlan).where(SubscriptionPlan.id == plan_id)
    )
    plan = result.scalar_one_or_none()

    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    for key, value in update_data.items():
        if hasattr(plan, key):
            setattr(plan, key, value)

    plan.updated_at = datetime.utcnow()
    await db.commit()

    return {"status": "updated", "plan_id": plan_id}


@router.delete("/admin/plans/{plan_id}")
async def delete_subscription_plan(
    plan_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Soft delete a plan (set inactive)"""
    if current_user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Superadmin only")

    result = await db.execute(
        select(SubscriptionPlan).where(SubscriptionPlan.id == plan_id)
    )
    plan = result.scalar_one_or_none()

    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    plan.is_active = False
    plan.updated_at = datetime.utcnow()
    await db.commit()

    return {"status": "deleted", "plan_id": plan_id}


@router.get("/admin/users/{user_id}/subscription")
async def get_user_subscription(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get any user's subscription (admin only)"""
    if current_user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Superadmin only")

    sub_result = await db.execute(
        select(UserSubscription).where(UserSubscription.user_id == user_id)
    )
    subscription = sub_result.scalar_one_or_none()

    if not subscription:
        return {"message": "User has no subscription"}

    plan_result = await db.execute(
        select(SubscriptionPlan).where(SubscriptionPlan.id == subscription.plan_id)
    )
    plan = plan_result.scalar_one_or_none()

    return {
        "user_id": user_id,
        "plan_name": plan.name if plan else None,
        "current_credits": subscription.current_credits,
        "total_allocated": subscription.total_credits_allocated,
        "renewal_date": subscription.renewal_date,
        "is_active": subscription.is_active
    }
