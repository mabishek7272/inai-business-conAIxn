# INAI Deep OSINT Implementation Plan

## Goal

Upgrade INAI from light enrichment into a deeper, source-backed contact intelligence system for business-card contacts. The upgraded system should combine structured enrichment APIs, SERP discovery, public website extraction, news intelligence, and LLM synthesis while preserving source evidence, confidence scores, rate limits, and compliance guardrails.

This plan intentionally does not store API keys, passwords, tokens, or account credentials. All sensitive values must live in environment variables or a secrets manager.

## Current State

The existing enrichment flow is:

1. Scan business card image.
2. Run PaddleOCR/OpenCV QR extraction.
3. Send OCR text to OpenRouter Gemini for structured contact extraction.
4. Run background enrichment using SerpAPI Google search.
5. Discover LinkedIn URLs from search results.
6. Scrape company website text with `httpx`, with Apify fallback.
7. Send gathered snippets to Gemini for profile/company synthesis.

This is useful, but it is shallow because evidence is mostly collapsed into prompt text. It does not keep strong provenance, does not rank competing sources, does not use structured people/company APIs, and treats LinkedIn as if it can provide richer data than it reliably can.

## LinkedIn Search Assessment

LinkedIn is useful as a discovery signal, not as the core enrichment API.

Use LinkedIn for:

- Finding likely public profile URLs from SERP queries.
- Reading search-result titles/snippets that mention role, company, or location.
- Storing the profile URL as an evidence link.
- Cross-checking whether name/company/title align.

Do not rely on LinkedIn for:

- Broad person search through the official API.
- Scraping logged-in LinkedIn pages.
- Automated access using user credentials.
- Building the main data layer from LinkedIn profile scraping.

Reason: LinkedIn official profile APIs are restricted and mostly centered around authenticated-member data or approved partner access. For INAI, LinkedIn should be one source among many, not the backbone.

## Security Prerequisite

Before any OSINT expansion:

1. Move all hardcoded secrets out of `backend/app/core/config.py`.
2. Replace defaults with environment-only settings.
3. Add `.env.example` containing names only, never values.
4. Rotate all keys that have appeared in local files or chat.
5. Disable secret logging.
6. Add provider-level timeout, retry, and quota controls.

Required environment variable names:

```env
OPENROUTER_API_KEY=
OPENROUTER_MODEL=
OPENAI_API_KEY=
PDL_API_KEY=
SERPAPI_API_KEY=
VALUE_SERP_API_KEY=
GNEWS_API_KEY=
GOOGLE_API_KEY=
GOOGLE_CSE_ID=
APIFY_API_TOKEN=
HUGGINGFACE_READ_TOKEN=
HUGGINGFACE_WRITE_TOKEN=
SMTP_HOST=
SMTP_PORT=
SMTP_USER=
SMTP_PASSWORD=
INSTAGRAM_CLIENT_USERNAME=
INSTAGRAM_CLIENT_PASSWORD=
```

Notes:

- `HUGGINGFACE_WRITE_TOKEN` should not be used in normal runtime. Keep it only for model/dataset publishing workflows.
- Instagram credentials should not be used for automated scraping. Keep Instagram enrichment disabled unless it uses an official API, user consent, or manually provided public profile URLs.

## Target Architecture

Create a new OSINT package:

```text
backend/app/services/osint/
├── __init__.py
├── orchestrator.py
├── models.py
├── scoring.py
├── cache.py
├── compliance.py
├── providers/
│   ├── base.py
│   ├── pdl.py
│   ├── serpapi.py
│   ├── valueserp.py
│   ├── google_search.py
│   ├── gnews.py
│   ├── scrapling_web.py
│   ├── apify.py
│   ├── linkedin_discovery.py
│   └── llm_synthesis.py
└── prompts/
    ├── contact_synthesis.md
    └── company_synthesis.md
```

The current `enrichment.py` should become a compatibility wrapper that calls `osint.orchestrator.enrich_contact_deep(...)`.

## Evidence Model

Introduce a source-first data model. The LLM should not be the database of truth; it should synthesize from stored evidence.

```python
class SourceEvidence:
    provider: str
    source_type: str
    url: str | None
    title: str | None
    snippet: str | None
    extracted_text: str | None
    observed_at: datetime
    confidence: float
    fields: dict
    raw: dict | None
```

Examples of `source_type`:

- `business_card`
- `pdl_person`
- `pdl_company`
- `serp_result`
- `valueserp_result`
- `google_result`
- `company_website`
- `news_article`
- `linkedin_serp`
- `apify_crawl`
- `llm_synthesis`

## Provider Strategy

### 1. People Data Labs

Use PDL as the first structured enrichment source when INAI has at least one strong identifier:

- Work email
- Name plus company
- LinkedIn URL
- Domain plus person name

Expected outputs:

- Person role/title
- Company
- Location
- LinkedIn URL if available
- Skills/interests if available and allowed
- Company domain and metadata

### 2. SERP Providers

Use two search providers for resilience:

- Primary: ValueSERP or SerpAPI, configurable by environment.
- Fallback: the other provider.
- Optional: Google Custom Search if `GOOGLE_CSE_ID` is configured.

Search query groups:

- Person identity: `"Name" "Company"`
- Person role: `"Name" "Company" "Title"`
- LinkedIn discovery: `"Name" "Company" site:linkedin.com/in`
- Company overview: `"Company" company overview`
- Company official site: `"Company" official website`
- Funding/news: `"Company" funding OR acquisition OR launch OR partnership`
- Person media: `"Name" "Company" interview OR podcast OR press release`

Store top results as evidence. Do not collapse them into plain text too early.

### 3. GNews

Use GNews for focused news intelligence:

- Company announcements
- Funding rounds
- Founder interviews
- Market expansion
- Regulatory or reputational events

Limit to the last 24 months by default, with source date stored.

### 4. Scrapling Website Extraction

Use the local `Scrapling-main` project for deeper public website extraction.

Initial targets:

- Company homepage
- `/about`
- `/team`
- `/leadership`
- `/careers`
- `/press`
- `/news`
- `/blog`
- `/contact`

Fetcher strategy:

- Start with lightweight static fetch.
- Use dynamic/browser fetch only when the page is JavaScript-heavy.
- Cache by URL and content hash.
- Respect robots/terms checks, rate limits, and a domain allowlist/blocklist.

Extract:

- Company description
- Products/services
- Leadership names
- Industry terms
- Headquarters/contact info
- Careers signals for company size/tech stack
- Press/news links
- Social profile links

### 5. LinkedIn Discovery

Keep LinkedIn handling conservative:

- Discover profile/company URLs from SERP results.
- Parse SERP title/snippet only.
- Store LinkedIn URL as evidence.
- Do not log in.
- Do not automate user-account scraping.
- Do not treat LinkedIn as authoritative unless corroborated by another source.

### 6. OpenAI / OpenRouter LLM Layer

Add a provider abstraction:

- `LLM_PROVIDER=openai|openrouter`
- `OPENAI_MODEL=...`
- `OPENROUTER_MODEL=...`

Use the LLM for:

- Field normalization
- Entity resolution
- Conflict explanation
- Final profile synthesis
- Confidence rationale

Do not use the LLM for:

- Inventing missing data without marking it as inferred.
- Overwriting high-confidence structured provider data.
- Returning facts without source references.

The synthesis response must be strict JSON.

### 7. Hugging Face

Use the read token only for optional local/NLP enhancement:

- Lightweight NER
- Company/industry classification
- Embeddings for duplicate detection
- Evidence clustering

Do not use the write token in the backend service runtime.

## Confidence Scoring

Each field should include:

- `value`
- `confidence`
- `sources`
- `status`: `verified`, `probable`, `inferred`, or `unknown`

Suggested scoring:

- Business-card OCR field: starts at OCR confidence.
- Work email domain match: high for company/domain, medium for company name.
- PDL exact email match: high.
- PDL name plus company match: medium-high.
- LinkedIn SERP URL match: medium.
- Website extracted company facts: medium-high.
- GNews facts: medium-high if from recognized publication.
- LLM-only inference: low unless supported by sources.

Conflict rules:

- Prefer exact identifiers over fuzzy name matches.
- Prefer recent sources over stale sources for role/company.
- Preserve conflicting values in evidence.
- Show conflict notes internally for debugging.

## Database Changes

Add new tables or JSONB-backed models:

```text
contact_enrichment_runs
contact_enrichment_sources
contact_enrichment_fields
company_profiles
company_profile_sources
```

Minimum fields:

- `run_id`
- `contact_id`
- `provider`
- `status`
- `started_at`
- `finished_at`
- `cost_estimate`
- `error`
- `raw_payload_hash`
- `evidence_json`
- `normalized_fields_json`

Keep existing columns for mobile compatibility, but populate them from the new normalized field layer.

## API Changes

Add backend endpoints:

```text
POST /v1/contacts/{contact_id}/enrich/deep
GET  /v1/contacts/{contact_id}/enrichment
GET  /v1/contacts/{contact_id}/enrichment/sources
GET  /v1/enrichment/jobs/{job_id}
POST /v1/enrichment/jobs/{job_id}/cancel
```

Mobile can first show existing enriched fields, then later expose a source/evidence view.

## Pipeline Flow

1. Input normalization:
   - Clean name, email, phone, company, website, LinkedIn URL.
   - Derive domain from work email.

2. Identity resolution:
   - Build candidate person/company entities.
   - Query PDL when identifiers are strong.
   - Query SERP providers in parallel.

3. Public web extraction:
   - Select official company website.
   - Crawl key public pages with Scrapling.
   - Fall back to Apify only when Scrapling fails or is disabled.

4. News enrichment:
   - Query GNews.
   - Rank articles by freshness and relevance.

5. LinkedIn discovery:
   - Query `site:linkedin.com/in`.
   - Store URL/snippet.
   - Do not use account automation.

6. Evidence scoring:
   - Normalize evidence.
   - Score field candidates.
   - Detect conflicts.

7. LLM synthesis:
   - Feed only summarized, source-tagged evidence.
   - Return strict JSON with citations to local source IDs.

8. Persist:
   - Store raw source evidence.
   - Store normalized field results.
   - Update existing contact columns.

9. Notify:
   - Push notification when enrichment finishes.

## Implementation Phases

### Phase 0: Secret Hygiene

- Remove hardcoded API keys from config.
- Add env-only settings.
- Add `.env.example`.
- Rotate exposed credentials.
- Add startup validation for required keys.

### Phase 1: OSINT Foundation

- Add `SourceEvidence` and provider base classes.
- Add provider timeouts, retries, and error wrapping.
- Add Redis cache for provider responses.
- Add DB tables/migrations for enrichment evidence.

### Phase 2: Provider Integrations

- Implement PDL provider.
- Implement ValueSERP provider.
- Keep SerpAPI as fallback.
- Implement GNews provider.
- Implement Google Custom Search provider if configured.
- Add provider health checks.

### Phase 3: Scrapling Integration

- Add Scrapling dependency or local package install strategy.
- Implement `scrapling_web.py`.
- Extract public website metadata and page text.
- Add domain rate limiting.
- Add cache and content-hash dedupe.

### Phase 4: LinkedIn Handling

- Replace direct LinkedIn page scraping with LinkedIn discovery evidence.
- Keep `site:linkedin.com/in` search.
- Store URL and snippet confidence.
- Disable authenticated LinkedIn/Instagram scraping.

### Phase 5: LLM Synthesis Upgrade

- Add OpenAI/OpenRouter provider abstraction.
- Add structured JSON response validation.
- Add source-ID references in output.
- Add conflict-aware synthesis prompt.

### Phase 6: API + Mobile Surface

- Add deep enrichment endpoints.
- Add job status and source listing.
- Update mobile contact detail to show:
  - AI summary
  - Company intelligence
  - Confidence
  - Key sources

### Phase 7: Evaluation

- Build a test set of 25-50 sample cards.
- Measure:
  - LinkedIn URL precision
  - Company match precision
  - Title accuracy
  - Company description accuracy
  - News relevance
  - Cost/contact
  - Latency/contact

## Acceptance Criteria

- No plaintext secrets in committed source.
- Deep enrichment can run from a Celery task.
- Each generated fact has at least one source ID or is explicitly marked inferred.
- LinkedIn is used only for discovery/snippet evidence unless approved API access exists.
- Scrapling extracts useful company-site content for at least 80% of reachable official websites in the test set.
- Provider failures do not fail the whole enrichment run.
- Existing mobile app still works with current contact fields.
- A new source/evidence endpoint returns provider evidence for a contact.

## Recommended First Build Order

1. Secret cleanup.
2. New evidence models.
3. PDL provider.
4. ValueSERP provider.
5. GNews provider.
6. Scrapling public website provider.
7. OpenAI/OpenRouter synthesis abstraction.
8. Deep enrichment endpoint.
9. Mobile source preview.

