"""Background tasks for credit system management"""
import asyncio
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import select
from uuid import uuid4

from ..core.database import get_db, async_session
from ..models.subscription import UserSubscription, SubscriptionPlan, CreditTransaction


async def reset_monthly_credits():
    """
    Background task: Reset monthly credits for all users
    Runs daily and checks if any subscriptions need renewal
    """
    async with async_session() as db:
        # Get all active subscriptions past renewal date
        result = await db.execute(
            select(UserSubscription).where(
                UserSubscription.is_active == True,
                UserSubscription.renewal_date <= datetime.utcnow(),
                UserSubscription.auto_renew == True
            )
        )
        subscriptions_to_reset = result.scalars().all()

        for subscription in subscriptions_to_reset:
            # Get the plan
            plan_result = await db.execute(
                select(SubscriptionPlan).where(
                    SubscriptionPlan.id == subscription.plan_id
                )
            )
            plan = plan_result.scalar_one_or_none()

            if not plan:
                continue

            old_balance = subscription.current_credits

            # Reset credits
            subscription.current_credits = plan.credits_per_month
            subscription.total_credits_allocated = plan.credits_per_month
            subscription.monthly_reset_date = datetime.utcnow()
            subscription.renewal_date = datetime.utcnow() + timedelta(days=30)

            # Record transaction
            transaction = CreditTransaction(
                id=str(uuid4()),
                user_id=subscription.user_id,
                amount=plan.credits_per_month,
                transaction_type="monthly_reset",
                reference_id=subscription.id,
                description=f"Monthly credit reset - {plan.name}",
                balance_before=old_balance,
                balance_after=subscription.current_credits
            )
            db.add(transaction)

        await db.commit()
        return {
            "status": "completed",
            "subscriptions_reset": len(subscriptions_to_reset)
        }


async def check_low_credits():
    """
    Background task: Check for users with low credits
    Identifies users with less than 10 credits remaining
    """
    async with async_session() as db:
        result = await db.execute(
            select(UserSubscription).where(
                UserSubscription.is_active == True,
                UserSubscription.current_credits < 10,
                UserSubscription.current_credits > 0
            )
        )
        low_credit_users = result.scalars().all()

        return {
            "status": "checked",
            "low_credit_count": len(low_credit_users),
            "user_ids": [u.user_id for u in low_credit_users]
        }


async def handle_expired_credits():
    """
    Background task: Handle credit expiry if configured
    Removes credits based on expiry configuration
    """
    from ..models.subscription import CreditConfig

    async with async_session() as db:
        # Get config
        config_result = await db.execute(select(CreditConfig))
        config = config_result.scalar_one_or_none()

        if not config or not config.credit_expiry_days:
            return {"status": "skipped", "reason": "Credit expiry not configured"}

        cutoff_date = datetime.utcnow() - timedelta(days=config.credit_expiry_days)

        # Get subscriptions with unused credits past expiry date
        result = await db.execute(
            select(UserSubscription).where(
                UserSubscription.updated_at < cutoff_date,
                UserSubscription.current_credits > 0
            )
        )
        expired_subscriptions = result.scalars().all()

        for subscription in expired_subscriptions:
            old_balance = subscription.current_credits

            # Remove expired credits
            transaction = CreditTransaction(
                id=str(uuid4()),
                user_id=subscription.user_id,
                amount=-subscription.current_credits,
                transaction_type="credit_expiry",
                reference_id=subscription.id,
                description=f"Unused credits expired",
                balance_before=old_balance,
                balance_after=0
            )
            subscription.current_credits = 0
            db.add(transaction)

        await db.commit()
        return {
            "status": "completed",
            "subscriptions_expired": len(expired_subscriptions)
        }


async def daily_credit_maintenance():
    """
    Master task: Run all daily credit maintenance tasks
    Should be scheduled to run once per day (e.g., 2 AM UTC)
    """
    results = {}

    try:
        results["reset_monthly"] = await reset_monthly_credits()
    except Exception as e:
        results["reset_monthly"] = {"status": "error", "message": str(e)}

    try:
        results["low_credits"] = await check_low_credits()
    except Exception as e:
        results["low_credits"] = {"status": "error", "message": str(e)}

    try:
        results["expired"] = await handle_expired_credits()
    except Exception as e:
        results["expired"] = {"status": "error", "message": str(e)}

    return results
