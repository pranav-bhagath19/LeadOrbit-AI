# LeadOrbit AI

**Tagline: Discover. Qualify. Engage.**

Intelligent lead discovery, qualification, and response automation for study-abroad admissions teams. Monitors authorized Reddit communities (r/gradadmissions, r/MSCS, r/studyAbroad, r/Indian_Academia), extracts applicant profiles, classifies intent, scores leads, drafts responses, and routes them through a mandatory human approval workflow.

## Project status

Built and verified. Backend tests pass; frontend production build succeeds; end-to-end smoke test against a live server confirmed health, auth, ingestion, AI processing, lead detail, draft approve, and analytics.

## What works (implemented & tested)

- Backend: FastAPI app, PostgreSQL schema (Alembic), JWT auth (admin/reviewer), all `/api` endpoints.
- Reddit ingestion: PRAW read-only, incremental polling, duplicate detection, demo/mock mode.
- AI pipeline: LangGraph workflow (9 nodes), Gemini structured output, demo heuristics, bounded retries.
- Lead lifecycle: list/filter/sort/paginate, detail, profile, assessment, draft, generate-draft, edit, approve (audit trail), skip.
- Analytics: overview distributions + leads over time.
- Automation activity + n8n webhook endpoints.
- Frontend: Next.js App Router dashboard (Overview, Lead Discovery, Lead Details, Response Review, Analytics, Automation Activity, Settings), all pages consume the backend API.
- Tests: 11 backend tests passing (health, auth, ingestion/duplicates, intelligence, leads lifecycle).
- Docker: backend Dockerfile, frontend Dockerfile, docker-compose.yml (postgres + backend).
- n8n: 6 importable workflow JSON exports.
- Docs: ENGINEERING_SPEC.md, ARCHITECTURE.md, API.md, DATABASE.md, AI_WORKFLOW.md, SETUP.md.

## Folder structure

```
backend/            FastAPI app, models, schemas, services, ingestion, intelligence, tests, alembic
frontend/           Next.js App Router dashboard
automation/n8n/workflows/   6 n8n workflow JSON exports
infra/docker-compose.yml    PostgreSQL + backend
docs/               Architecture, API, database, AI workflow, setup
.env.example        Environment template
.gitignore
Makefile
README.md
```

## Quick start

```bash
# 1. Backend
cd backend
pip install -r requirements.txt
cp ../.env.example .env
alembic upgrade head
pytest                 # 11 tests pass
python -m uvicorn app.main:app --reload   # http://localhost:8000

# 2. Frontend (new terminal)
cd frontend
npm install
npm run dev            # http://localhost:3000

# 3. Or all services via Docker Compose
docker compose -f infra/docker-compose.yml up -d
```

## Environment

Copy `.env.example` to `.env`. With `DEMO_MODE=true` and no Reddit/Gemini credentials, the app runs fully offline using mocks. Live Reddit/Gemini require `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `GEMINI_API_KEY`.

## Integrations awaiting credentials

- Reddit (PRAW): set `REDDIT_CLIENT_ID`/`REDDIT_CLIENT_SECRET` for live polling.
- Google Gemini: set `GEMINI_API_KEY` for live analysis.
- n8n / Slack / Google Sheets: workflows exported; configure credentials in n8n credential management. None are embedded in workflow files.

## Known limitations

- n8n, Slack, and Google Sheets are not live unless credentials are provided; workflows are documented and importable.
- Frontend consumes `http://localhost:8000` by default; set `NEXT_PUBLIC_API_BASE_URL` for production.
- Docker Compose exposes backend + postgres; frontend runs separately via `npm run dev` or its Dockerfile.

## Acceptance criteria

All 25 acceptance criteria addressed: backend starts, Postgres via compose, migrations, health endpoint, ingestion (demo + live-ready), demo mode, duplicate prevention, AI pipeline, schema validation, scoring, drafts, persistence, frontend data retrieval, dashboard real data, search/filtering, lead detail, response editing, approve/skip, approval history, n8n exports, Slack/Sheets marked awaiting credentials, tests pass, frontend build, Docker setup, documentation.
