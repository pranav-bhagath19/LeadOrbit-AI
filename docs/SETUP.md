# LeadOrbit AI — Setup

## Prerequisites

- Python 3.12+
- Node.js 18+ and npm
- Docker + Docker Compose (for PostgreSQL)

## Backend

```bash
cd backend
pip install -r requirements.txt
cp ../.env.example .env        # fill in live credentials, or leave DEMO_MODE=true
alembic upgrade head           # create schema
python -m uvicorn app.main:app --reload
```

Run tests:

```bash
cd backend
pytest
```

## Frontend

```bash
cd frontend
npm install
npm run dev        # http://localhost:3000
npm run build      # production build
```

## All services (Docker Compose)

```bash
docker compose -f infra/docker-compose.yml up -d
```

Backend: http://localhost:8000
Frontend: http://localhost:3000 (served separately; compose file exposes backend + postgres)
PostgreSQL: localhost:5432

## Environment variables

See `.env.example`. Key vars:

- `DATABASE_URL` — PostgreSQL connection (default `postgresql+psycopg2://leadorbit:leadorbit@localhost:5432/leadorbit`)
- `DEMO_MODE` — `true` runs without Reddit/Gemini credentials (mocks)
- `SECRET_KEY` — JWT signing key (change in production)
- `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` / `REDDIT_USER_AGENT` — PRAW read-only (leave blank for demo)
- `GEMINI_API_KEY` — Gemini (leave blank for demo)
- `N8N_WEBHOOK_SECRET` — validates n8n webhooks
- `NEXT_PUBLIC_API_BASE_URL` — frontend API base (default `http://localhost:8000`)

## Demo mode

With no Reddit/Gemini credentials and `DEMO_MODE=true`, the app uses mock Reddit posts and heuristic AI. No external calls are made. This is clearly distinguished from live integration.

## n8n

Import workflows from `automation/n8n/workflows/` into n8n. Configure credentials via n8n credential management; none are embedded in the JSON files. Point webhook targets at the FastAPI backend.
