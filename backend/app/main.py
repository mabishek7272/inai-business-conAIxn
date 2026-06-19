from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from .core.database import engine, Base
from .core.config import settings
from .api.routes import admin, auth, contacts, labels, scan, campaigns, tasks, profiles, export, deals, events, org, reports, dashboard, credits, subscriptions, reputation

# Ensure all models are imported so Base.metadata knows about them
from .models import audit, tenant, user, contact, label, campaign, task, profile, deal, event, enrichment, subscription, reputation  # noqa: F401


ENRICHMENT_COLUMNS = [
    "ALTER TABLE users ADD COLUMN IF NOT EXISTS tenant_id VARCHAR",
    "ALTER TABLE users ADD COLUMN IF NOT EXISTS role VARCHAR DEFAULT 'user'",
    "ALTER TABLE users ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE",
    "ALTER TABLE users ADD COLUMN IF NOT EXISTS license_status VARCHAR DEFAULT 'active'",
    "ALTER TABLE users ADD COLUMN IF NOT EXISTS invited_by VARCHAR",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS tenant_id VARCHAR",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS bio TEXT",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS twitter VARCHAR",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS instagram VARCHAR",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS company_description TEXT",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS company_industry VARCHAR",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS company_size VARCHAR",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS company_founded VARCHAR",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS company_headquarters VARCHAR",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS key_facts TEXT",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS interests TEXT",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS achievements TEXT",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS business_points TEXT",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS selling_points TEXT",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS notable_dates TEXT",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS relationship_insights TEXT",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS enrichment_status VARCHAR",
    "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS enriched_at TIMESTAMPTZ",
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        from sqlalchemy import text
        for sql in ENRICHMENT_COLUMNS:
            await conn.execute(text(sql))
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    lifespan=lifespan,
)

_cors_origins = settings.cors_origins_list
_allow_all_origins = _cors_origins == ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    # Credentialed requests cannot use a wildcard origin per the CORS spec.
    # This API authenticates via Bearer tokens, so credentials are unnecessary.
    allow_credentials=not _allow_all_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    response.headers.setdefault("X-XSS-Protection", "0")
    response.headers.setdefault(
        "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
    )
    return response


PREFIX = "/v1"

app.include_router(auth.router, prefix=PREFIX)
app.include_router(contacts.router, prefix=PREFIX)
app.include_router(labels.router, prefix=PREFIX)
app.include_router(scan.router, prefix=PREFIX)
app.include_router(campaigns.router, prefix=PREFIX)
app.include_router(tasks.router, prefix=PREFIX)
app.include_router(profiles.router, prefix=PREFIX)
app.include_router(export.router, prefix=PREFIX)
app.include_router(deals.router, prefix=PREFIX)
app.include_router(events.router, prefix=PREFIX)
app.include_router(admin.router, prefix=PREFIX)
app.include_router(org.router, prefix=PREFIX)
app.include_router(reports.router, prefix=PREFIX)
app.include_router(credits.router)
app.include_router(subscriptions.router)
app.include_router(reputation.router)
app.include_router(dashboard.router)


@app.get("/health")
async def health():
    return {"status": "ok", "version": settings.VERSION}
