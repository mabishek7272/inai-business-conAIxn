import asyncio
import json
import logging
from datetime import datetime, timezone
from .celery_app import celery_app
from ..core.config import settings
from ..services.ai_pipeline import process_card
from ..services.email_service import send_bulk_emails

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="tasks.process_scan")
def process_scan_task(self, job_id: str, image_path: str, user_id: str, extra_text: str = "", tenant_id: str | None = None):
    import redis
    r = redis.from_url(settings.REDIS_URL)
    r.set(f"job:{job_id}:status", "processing", ex=3600)

    try:
        from ..models.contact import Contact
        from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
        from sqlalchemy.orm import sessionmaker
        from sqlalchemy.pool import NullPool

        async def run_pipeline():
            result = await process_card(image_path, extra_text=extra_text)
            engine = create_async_engine(settings.DATABASE_URL, poolclass=NullPool)
            try:
                Session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
                async with Session() as db:
                    contact = Contact(
                        user_id=user_id,
                        tenant_id=tenant_id,
                        card_image_path=image_path,
                        enrichment_status="pending",
                        **{k: v for k, v in result.items()
                           if k not in ("suggested_labels",) and not k.startswith("_")},
                    )
                    db.add(contact)
                    await db.flush()
                    await db.commit()
                    await db.refresh(contact)
                    return result, contact.id
            finally:
                await engine.dispose()

        result, contact_id = asyncio.run(run_pipeline())

        payload = json.dumps({
            "id": contact_id,
            "user_id": user_id,
            "tenant_id": tenant_id,
            "labels": [],
            "enrichment_status": "pending",
            **{k: v for k, v in result.items()},
        })
        r.set(f"job:{job_id}:status", "done", ex=300)
        r.set(f"job:{job_id}:result", payload, ex=300)

        # Fire enrichment in background
        enrich_contact_task.delay(str(contact_id), {
            "name": result.get("name"),
            "company": result.get("company"),
            "email": result.get("email"),
            "website": result.get("website"),
            "linkedin": result.get("linkedin"),
            "instagram": result.get("instagram"),
            "job_title": result.get("job_title"),
        })

    except Exception as e:
        logger.exception(f"Scan task failed: {e}")
        r.set(f"job:{job_id}:status", "failed", ex=300)
        r.set(f"job:{job_id}:error", str(e), ex=300)


@celery_app.task(bind=True, name="tasks.enrich_contact")
def enrich_contact_task(self, contact_id: str, contact_data: dict):
    """Async enrichment: SerpAPI search → Apify scrape → OpenAI synthesis → update contact."""
    from ..services.enrichment import enrich_contact
    from ..models.contact import Contact
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import NullPool
    from sqlalchemy import select

    async def run():
        enriched = await enrich_contact(contact_data)
        engine = create_async_engine(settings.DATABASE_URL, poolclass=NullPool)
        try:
            Session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
            async with Session() as db:
                contact = (await db.execute(
                    select(Contact).where(Contact.id == contact_id)
                )).scalar_one_or_none()
                if not contact:
                    return
                if contact_data.get("tenant_id") and not contact.tenant_id:
                    contact.tenant_id = contact_data["tenant_id"]

                deep_enrichment = enriched.pop("_deep_enrichment", None)
                if deep_enrichment:
                    from ..models.enrichment import ContactEnrichmentRun, ContactEnrichmentSource

                    run = ContactEnrichmentRun(
                        contact_id=contact_id,
                        status="done",
                        provider_summary=json.dumps(deep_enrichment.get("provider_errors", {})),
                        normalized_fields_json=json.dumps(deep_enrichment.get("fields", {})),
                        finished_at=datetime.now(timezone.utc),
                    )
                    db.add(run)
                    await db.flush()
                    for source in deep_enrichment.get("evidence", []):
                        db.add(
                            ContactEnrichmentSource(
                                run_id=run.id,
                                contact_id=contact_id,
                                provider=source.get("provider") or "unknown",
                                source_type=source.get("source_type") or "unknown",
                                url=source.get("url"),
                                title=source.get("title"),
                                snippet=source.get("snippet"),
                                confidence=source.get("confidence"),
                                fields_json=json.dumps(source.get("fields") or {}),
                                raw_json=json.dumps(source.get("raw") or {}),
                            )
                        )

                for field in ("bio", "twitter", "instagram", "company_description", "company_industry",
                              "company_size", "company_founded", "company_headquarters",
                              "relationship_insights"):
                    val = enriched.get(field)
                    if val:
                        setattr(contact, field, val)

                # Only fill department if the card didn't already have one
                if enriched.get("department") and not contact.department:
                    contact.department = enriched["department"]

                key_facts = enriched.get("key_facts")
                if key_facts and isinstance(key_facts, list):
                    contact.key_facts = json.dumps(key_facts)

                for list_field in ("interests", "achievements", "business_points",
                                   "selling_points", "notable_dates"):
                    val = enriched.get(list_field)
                    if val and isinstance(val, list):
                        setattr(contact, list_field, json.dumps(val))

                if enriched.get("linkedin") and not contact.linkedin:
                    contact.linkedin = enriched["linkedin"]

                contact.enrichment_status = "done"
                contact.enriched_at = datetime.now(timezone.utc)
                await db.commit()
                logger.info(f"Contact {contact_id} enriched: {list(enriched.keys())}")

                # Push notification
                from ..models.user import User as UserModel
                from ..services.push import send_push
                user_row = (await db.execute(
                    select(UserModel).where(UserModel.id == contact.user_id)
                )).scalar_one_or_none()
                if user_row and user_row.push_token:
                    name = contact.name or "Your contact"
                    company = f" · {contact.company}" if contact.company else ""
                    await send_push(
                        user_row.push_token,
                        "Contact Enriched",
                        f"{name}{company} is ready with AI insights",
                        {"type": "contact", "contact_id": contact_id},
                    )
        finally:
            await engine.dispose()

    async def mark_failed():
        from ..models.contact import Contact
        from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
        from sqlalchemy.orm import sessionmaker
        from sqlalchemy.pool import NullPool
        from sqlalchemy import select
        engine = create_async_engine(settings.DATABASE_URL, poolclass=NullPool)
        try:
            Session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
            async with Session() as db:
                contact = (await db.execute(
                    select(Contact).where(Contact.id == contact_id)
                )).scalar_one_or_none()
                if contact:
                    contact.enrichment_status = "failed"
                    await db.commit()
        finally:
            await engine.dispose()

    try:
        asyncio.run(run())
    except Exception as e:
        logger.exception(f"Enrichment failed for {contact_id}: {e}")
        try:
            asyncio.run(mark_failed())
        except Exception:
            pass


@celery_app.task(bind=True, name="tasks.send_campaign_emails")
def send_campaign_emails_task(self, campaign_id: str, contacts: list[dict],
                               subject: str, body: str, from_name: str):
    import redis
    from ..core.database import AsyncSessionLocal
    from ..models.campaign import Campaign
    from sqlalchemy import select

    r = redis.from_url(settings.REDIS_URL)

    async def run():
        sent = await send_bulk_emails(contacts, subject, body, from_name)
        async with AsyncSessionLocal() as db:
            campaign = (await db.execute(
                select(Campaign).where(Campaign.id == campaign_id)
            )).scalar_one_or_none()
            if campaign:
                campaign.status = "done"
                campaign.recipient_count = sent
                await db.commit()
        return sent

    try:
        sent = asyncio.run(run())
        logger.info(f"Campaign {campaign_id}: sent {sent} emails")

        # Push notification
        async def _push_campaign():
            from ..models.campaign import Campaign as CampaignModel
            from ..models.user import User as UserModel
            from ..services.push import send_push
            from ..core.database import AsyncSessionLocal
            async with AsyncSessionLocal() as db:
                from sqlalchemy import select
                camp = (await db.execute(select(CampaignModel).where(CampaignModel.id == campaign_id))).scalar_one_or_none()
                if camp:
                    user_row = (await db.execute(select(UserModel).where(UserModel.id == camp.user_id))).scalar_one_or_none()
                    if user_row and user_row.push_token:
                        subj = camp.subject or "Campaign"
                        await send_push(
                            user_row.push_token,
                            "Campaign Sent",
                            f'"{subj}" delivered to {sent} contacts',
                            {"type": "campaign", "campaign_id": campaign_id},
                        )
        asyncio.run(_push_campaign())
    except Exception as e:
        logger.exception(f"Campaign {campaign_id} failed: {e}")
