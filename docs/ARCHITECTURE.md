# LeadOrbit AI — Architecture

## Overview

LeadOrbit AI is a lead discovery, qualification, and response automation platform for study-abroad consultancies. It monitors authorized Reddit communities, extracts applicant information, classifies intent, scores leads, drafts responses, and routes them through a human approval workflow.

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, APScheduler |
| Database | PostgreSQL |
| Reddit ingestion | PRAW (read-only), Reddit API |
| AI / agentic | Google Gemini (genai SDK), LangGraph, LangChain-core |
| Automation | n8n, Slack API, Google Sheets API |
| Frontend | Next.js 14 App Router, TypeScript, Tailwind CSS, shadcn-style UI, Recharts, Lucide |
| Testing | Pytest, HTTPX TestClient |
| Infrastructure | Docker, Docker Compose |

## Folder structure

```
backend/          FastAPI app, models, schemas, services, ingestion, intelligence, tests, alembic
frontend/         Next.js App Router dashboard
automation/       n8n workflow JSON exports
infra/            docker-compose.yml
docs/             Engineering spec and guides
.env.example      Environment template (never commit .env)
.gitignore
Makefile
README.md
```

## Key design decisions

- **Human approval mandatory**: The platform never auto-publishes to Reddit. Approval only sets a draft's status to `approved` with reviewer identity and timestamp.
- **Demo mode**: `DEMO_MODE=true` runs without Reddit/Gemini credentials using mock Reddit posts and heuristic AI. Clearly distinguished from live integration.
- **No personal data**: Reddit usernames are not stored; only post metadata is collected.
- **Idempotent ingestion**: Unique constraint on `reddit_post_id` prevents duplicates; polling is incremental.
- **Prompt injection protection**: System instructions are fixed; user content is inserted only as delimited data, never executed.
- **Environment config**: All secrets via environment variables and `pydantic-settings`; `.env` is gitignored.

## Security

- JWT (HS256) access tokens, bcrypt password hashing.
- Roles: `admin`, `reviewer`; admin-only ingestion trigger; reviewer+ for approve/skip.
- Webhook endpoints validated with `N8N_WEBHOOK_SECRET`.
- No secrets in logs; no LLM-generated code execution.
