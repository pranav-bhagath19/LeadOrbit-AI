# LeadOrbit AI — Engineering Specification

**Version:** 1.0
**Status:** Authoritative architecture contract
**Owner:** Tech Lead

This document is the single source of truth for architecture, folder structure, database design, API contracts, and naming conventions. All subagents must implement against this spec. Deviations require tech-lead approval.

---

## 1. Product constraints (from Master Build Prompt)

- Monorepo at repo root: `backend/`, `frontend/`, `automation/`, `infra/`, `docs/`.
- Backend: Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.x, PostgreSQL, Alembic, APScheduler, HTTPX, PRAW (read-only), Google Gen AI SDK, LangGraph.
- Frontend: Next.js App Router, TypeScript, Tailwind CSS, shadcn/ui, Recharts, Lucide icons.
- Infrastructure: Docker, Docker Compose, PostgreSQL.
- No auto-publish to Reddit. Human approval is mandatory before any response is used externally.
- No hardcoded credentials; `.env` in `.gitignore`; environment-based config.
- Missing external credentials → genuine demo/mock mode, clearly distinguished from live integration.
- No fabricated accuracy statistics.

---

## 2. Folder structure

```
LeadOrbit_AI/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI app, lifespan, middleware
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── deps.py             # DB session, auth deps
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── router.py       # mounts all v1 routers
│   │   │   │   ├── endpoints/
│   │   │   │   │   ├── __init__.py
│   │   │   │   │   ├── health.py
│   │   │   │   │   ├── dashboard.py
│   │   │   │   │   ├── leads.py
│   │   │   │   │   ├── analytics.py
│   │   │   │   │   ├── webhooks.py
│   │   │   │   │   └── ingestion.py
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py           # pydantic-settings env config
│   │   │   └── security.py         # password hashing, JWT
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── base.py             # declarative base + mixins
│   │   │   ├── user.py
│   │   │   ├── reddit_post.py
│   │   │   ├── applicant_profile.py
│   │   │   ├── lead_assessment.py
│   │   │   ├── response_draft.py
│   │   │   └── automation_log.py
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── common.py
│   │   │   ├── user.py
│   │   │   ├── reddit_post.py
│   │   │   ├── applicant_profile.py
│   │   │   ├── lead_assessment.py
│   │   │   ├── response_draft.py
│   │   │   └── automation_log.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── ingestion_service.py
│   │   │   ├── intelligence_service.py
│   │   │   └── automation_service.py
│   │   ├── ingestion/
│   │   │   ├── __init__.py
│   │   │   ├── client.py           # PRAW wrapper
│   │   │   ├── poller.py           # incremental polling
│   │   │   └── mock.py             # demo/mock Reddit data
│   │   ├── intelligence/
│   │   │   ├── __init__.py
│   │   │   ├── graph.py            # LangGraph workflow
│   │   │   ├── state.py            # graph state (TypedDict/Pydantic)
│   │   │   ├── nodes.py            # 9 workflow nodes
│   │   │   ├── prompts.py          # prompt templates
│   │   │   ├── schemas.py          # Pydantic structured outputs
│   │   │   ├── llm.py              # Gemini client wrapper
│   │   │   └── mock.py             # demo/mock LLM responses
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   └── base.py
│   │   ├── automation/
│   │   │   ├── __init__.py
│   │   │   └── webhooks.py         # n8n webhook handlers
│   │   ├── database/
│   │   │   ├── __init__.py
│   │   │   ├── session.py          # engine, session factory
│   │   │   └── init_db.py          # seed demo data
│   │   └── tasks/
│   │       ├── __init__.py
│   │       └── scheduler.py        # APScheduler ingestion job
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_health.py
│   │   ├── test_ingestion.py
│   │   ├── test_intelligence.py
│   │   ├── test_leads.py
│   │   ├── test_approval.py
│   │   └── test_duplicates.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── pytest.ini
│   └── alembic.ini
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx            # Overview Dashboard
│   │   │   ├── discovery/          # Lead Discovery
│   │   │   │   └── page.tsx
│   │   │   ├── leads/[id]/         # Lead Details
│   │   │   │   └── page.tsx
│   │   │   ├── leads/[id]/review/  # Response Review
│   │   │   │   └── page.tsx
│   │   │   ├── analytics/          # Analytics
│   │   │   │   └── page.tsx
│   │   │   ├── automation/         # Automation Activity
│   │   │   │   └── page.tsx
│   │   │   └── settings/           # Settings
│   │   │       └── page.tsx
│   │   ├── components/
│   │   │   ├── ui/                 # shadcn/ui primitives
│   │   │   ├── leads/
│   │   │   ├── dashboard/
│   │   │   ├── analytics/
│   │   │   └── navigation.tsx
│   │   ├── hooks/
│   │   │   └── useLeads.ts
│   │   ├── lib/
│   │   │   └── api.ts              # backend API client
│   │   ├── types/
│   │   │   └── index.ts            # shared TS types
│   │   └── middleware.ts
│   ├── public/
│   ├── package.json
│   ├── tailwind.config.ts
│   ├── next.config.ts
│   ├── tsconfig.json
│   ├── Dockerfile
│   └── .env.example
├── automation/
│   └── n8n/
│       └── workflows/
│           ├── reddit-ingestion.json
│           ├── qualified-lead-alerts.json
│           ├── slack-notifications.json
│           ├── google-sheets-sync.json
│           ├── approval-sync.json
│           └── error-notifications.json
├── infra/
│   ├── docker-compose.yml
│   └── backend.Dockerfile   (optional; backend/Dockerfile is canonical)
├── docs/
│   ├── ENGINEERING_SPEC.md
│   ├── ARCHITECTURE.md
│   ├── API.md
│   ├── DATABASE.md
│   ├── AI_WORKFLOW.md
│   └── SETUP.md
├── .env.example
├── .gitignore
├── README.md
└── Makefile
```

---

## 3. Database design (PostgreSQL, SQLAlchemy 2.x)

### Users
- id (PK, UUID)
- email (unique, indexed)
- password_hash
- role (enum: admin, reviewer; default reviewer)
- created_at

### RedditPosts
- id (PK, UUID)
- reddit_post_id (unique, indexed) — prevents duplicates
- subreddit (indexed)
- title
- body
- permalink
- score
- num_comments
- created_at (post creation)
- collected_at

### ApplicantProfiles
- id (PK, UUID)
- post_id (FK → RedditPosts.id, unique, indexed)
- degree (nullable)
- gpa (nullable)
- gre_score (nullable)
- english_test (nullable)
- target_country (nullable)
- target_universities (JSON array, nullable)
- intake (nullable)
- work_experience (nullable)
- research_experience (nullable)
- extracted_data (JSONB, full structured output)

### LeadAssessments
- id (PK, UUID)
- post_id (FK → RedditPosts.id, unique, indexed)
- intent_category (indexed)
- intent_score (int 1-10)
- relevance_score (float)
- confidence_score (float)
- urgency (enum: low, medium, high)
- qualification_status (enum: pending, qualified, skipped, rejected)
- explanation (text)

### ResponseDrafts
- id (PK, UUID)
- post_id (FK → RedditPosts.id, unique, indexed)
- draft_text
- quality_score (float, nullable)
- status (enum: draft, edited, approved, skipped, rejected)
- edited_text (nullable)
- created_at
- reviewed_at (nullable)
- reviewed_by (FK → Users.id, nullable)

### AutomationLogs
- id (PK, UUID)
- workflow_name (indexed)
- status (enum: success, failure, partial)
- message
- created_at

### Deletion behavior
- RedditPosts cascade to ApplicantProfiles, LeadAssessments, ResponseDrafts.
- Users SET NULL on ResponseDrafts.reviewed_by.

No usernames or personal identifiers are stored beyond what Reddit post metadata already contains.

---

## 4. Backend API contracts

Base path: `/api`

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| /health | GET | public | health check |
| /dashboard/overview | GET | authed | dashboard KPIs + recent activity |
| /leads | GET | authed | list leads (pagination, filter, sort) |
| /leads/{lead_id} | GET | authed | lead detail (post + profile + assessment + draft) |
| /leads/{lead_id}/profile | GET | authed | applicant profile |
| /leads/{lead_id}/assessment | GET | authed | lead assessment |
| /leads/{lead_id}/draft | GET | authed | response draft |
| /leads/{lead_id}/generate-draft | POST | authed | (re)generate AI draft |
| /leads/{lead_id}/draft | PATCH | authed | edit draft text |
| /leads/{lead_id}/approve | POST | authed (reviewer+) | approve draft (audit trail) |
| /leads/{lead_id}/skip | POST | authed (reviewer+) | skip lead |
| /analytics/overview | GET | authed | aggregate analytics |
| /analytics/leads | GET | authed | leads time series |
| /webhooks/n8n/lead-event | POST | webhook secret | n8n lead event webhook |
| /ingestion/run | POST | authed (admin) | trigger ingestion run |

Response shape (envelope): `{ "data": ..., "meta": {...} }` or `{ "error": {...} }`.

Approval never publishes to Reddit. Approval sets `ResponseDrafts.status = 'approved'` with `reviewed_at` and `reviewed_by`.

---

## 5. Authentication & authorization

- JWT access tokens (HS256), expiry from env (`ACCESS_TOKEN_EXPIRE_MINUTES`, default 30).
- Password hashing: bcrypt.
- Roles: `admin`, `reviewer`.
- Endpoints requiring auth: all except `/health`.
- Admin-only: `/ingestion/run`.
- Reviewer+: approve/skip.

---

## 6. LangGraph workflow (9 nodes)

1. `input_validation` — validate Reddit post present, non-empty.
2. `context_preparation` — normalize text, strip PII-ish tokens, prepare prompt context.
3. `applicant_profile_extraction` — Gemini structured output → ApplicantProfile.
4. `intent_classification` — Gemini → intent category.
5. `lead_scoring` — Gemini → intent/relevance/confidence/urgency + explanation.
6. `qualification_decision` — conditional edge: qualified / low-intent / irrelevant / failed.
7. `response_generation` — Gemini draft response.
8. `quality_validation` — heuristic + LLM judge: spam check, unsupported claims, PII.
9. `persistence` — write to PostgreSQL.

Conditional edges:
- Irrelevant → skip persistence (log only).
- Low intent → draft but mark low-priority.
- Qualified → full draft + queue for review.
- Failed extraction → retry (bounded, max 2) then log failure.
- Invalid LLM output → retry once, then fallback default.
- Response quality failure → regenerate once, then flag for manual review.

Prompt-injection protection: system instructions are fixed; user content is inserted only as data in a clearly delimited block; no execution of LLM output.

---

## 7. Reddit ingestion

- Subreddits: r/gradadmissions, r/MSCS, r/studyAbroad, r/Indian_Academia.
- PRAW read-only auth (client_id, client_secret, user_agent).
- Incremental polling: track `collected_at`; fetch `new` posts since last poll.
- Duplicate detection: unique `reddit_post_id`; idempotent upsert.
- Deleted/unavailable posts: skip, log.
- Rate-limit handling: respect PRAW's built-in throttling + bounded retries.
- No username collection beyond post metadata.
- Demo mode: mock Reddit client returns fixture posts when credentials absent.

---

## 8. n8n workflows

Six importable JSON exports under `automation/n8n/workflows/`:
1. `reddit-ingestion.json` — HTTP Request trigger → FastAPI `/api/ingestion/run`.
2. `qualified-lead-alerts.json` — webhook from `/api/webhooks/n8n/lead-event` → filter high-priority → notify.
3. `slack-notifications.json` — Slack API node → structured lead info + dashboard link.
4. `google-sheets-sync.json` — Google Sheets API → append/update lead row.
5. `approval-sync.json` — webhook → PATCH `/api/leads/{id}/approve|skip`.
6. `error-notifications.json` — catch-all → notify on failed automation runs.

Credentials via n8n credential management / env vars. None embedded in JSON. Webhook requests validated with secret header.

---

## 9. Configuration (.env)

```
DATABASE_URL=postgresql+psycopg://leadorbit:leadorbit@localhost:5432/leadorbit
SECRET_KEY=dev-secret-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
REDDIT_CLIENT_ID=
REDDIT_CLIENT_SECRET=
REDDIT_USER_AGENT=LeadOrbitAI/1.0
GEMINI_API_KEY=
N8N_WEBHOOK_SECRET=dev-webhook-secret
DEMO_MODE=true
LOG_LEVEL=INFO
```

`DEMO_MODE=true` runs without Reddit/Gemini credentials using mocks.

---

## 10. Testing

- Pytest + HTTPX TestClient.
- Mock external APIs (Reddit, Gemini).
- Tests: health, ingestion/duplicates, intelligence pipeline, leads CRUD, approve/skip, webhooks.
- Frontend: no unit tests required; production build is the check.
- `pytest.ini` at backend root.

---

## 11. Naming conventions

- Python: `snake_case` files, `CamelCase` classes, `snake_case` functions/vars.
- TypeScript: `PascalCase` components, `camelCase` functions/vars, `PascalCase` types/interfaces.
- DB tables: `snake_case` plural (`reddit_posts`, `applicant_profiles`, ...).
- API paths: `kebab-case` where multi-word? → spec uses snake for nested; keep consistent with spec table above.
- Env vars: `UPPER_SNAKE_CASE`.

---

## 12. Integration points owned by Tech Lead

- `core/config.py` (single env source of truth) — shared by backend services.
- `models/base.py` + Alembic env — shared by all model files.
- `api/deps.py` (get_db, get_current_user) — shared by all routers.
- `schemas/common.py` (envelope responses, pagination params).
- `intelligence/state.py` + `graph.py` — shared by nodes.
- `services/ingestion_service.py` ↔ `ingestion/client.py` ↔ persistence.
- `services/intelligence_service.py` ↔ `intelligence/graph.py`.
- Frontend `lib/api.ts` ↔ backend response envelopes.
- n8n webhook JSON ↔ `api/webhooks.py` contracts.

All other files are owned by the delegated subagent but must not modify the shared integration files above without tech-lead coordination.