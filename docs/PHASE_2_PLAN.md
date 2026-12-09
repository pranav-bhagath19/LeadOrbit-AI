# LeadOrbit AI — Phase 2 Plan

**Date:** Tue Dec 08 2026  
**Status:** Planning  
**Owner:** Principal AI Engineer / Backend Engineer / QA Lead

This document describes the implementation sequence for Phase 2: Live AI Integration & End-to-End Verification.

---

## Current State (Verified)

| Component | Status |
|-----------|--------|
| FastAPI backend + PostgreSQL + Alembic | Implemented & tested (17 tests pass) |
| JWT auth (admin/reviewer) | Implemented & tested |
| Reddit ingestion (PRAW read-only, demo fixtures) | Implemented & tested |
| Demo intelligence pipeline (heuristics) | Implemented & tested |
| LangGraph workflow design (9 nodes) | Specified but NOT implemented (stub only) |
| Gemini integration | NOT implemented (`GEMINI_AVAILABLE` stub) |
| AI evaluation dataset (35 cases) | Implemented, demo-mode only |
| Next.js frontend (7 pages) | Implemented, builds successfully |
| Human approval / skip workflow | Implemented & tested |
| n8n workflow JSON exports (6 files) | Importable, not executed live |
| Docker Compose (Postgres + Backend) | Verified working |
| Frontend Docker runtime | NOT verified |

---

## Implementation Sequence

### Step 1: Gemini Client + Structured Output Schemas (`backend/app/intelligence/`)
- `llm.py` — Reusable Gemini client wrapper with timeouts, bounded retries, quota/network error handling
- `schemas.py` — Pydantic structured output schemas for all 5 AI functions
- `prompts.py` — Prompt templates (one per function, no mega-prompt)

### Step 2: LangGraph State + Nodes (`backend/app/intelligence/`)
- `state.py` — Typed graph state with all intermediate fields
- `nodes.py` — 9 workflow nodes (validation, context, extraction, classification, scoring, qualification, generation, quality, persistence)
- `graph.py` — LangGraph StateGraph compilation with conditional edges

### Step 3: Wire Live Pipeline into Service Layer
- Update `app/services/intelligence_service.py` — route to LangGraph when `GEMINI_API_KEY` present, fall back to demo heuristics otherwise
- Preserve all existing demo-mode behavior and tests

### Step 4: Extend AI Evaluation
- Add live Gemini evaluation path (skipped if no credentials)
- Add metrics: precision, recall, F1 for qualification; scoring consistency; unsupported claims; spam detection; prompt injection resistance
- Write `docs/AI_EVALUATION_REPORT.md`

### Step 5: Real Reddit Integration Review
- Uncomment `praw` in requirements.txt
- Verify PRAW read-only, 4 subreddits, incremental polling, duplicate prevention, rate-limit handling
- Keep demo fixtures working

### Step 6: Frontend Integration Verification
- Verify all 7 pages connect to backend API contracts
- No hardcoded stats; loading/error/empty states

### Step 7: n8n Integration Validation
- Validate all 6 workflow JSON files (webhook paths, auth, schemas)
- Mark as importable, not live-executed

### Step 8: Docker Compose with Frontend
- Add frontend service to `infra/docker-compose.yml`
- Health checks, service dependencies, persistent volume, env vars, Alembic before startup

### Step 9: Final Verification
- Run all backend tests
- Frontend production build
- Docker Compose validation
- Write `docs/PHASE_2_FINAL_REPORT.md`

---

## Classification Conventions (Final Report)

- `VERIFIED LIVE` — tested against real external service with credentials
- `VERIFIED IN DEMO MODE` — tested with mocks/fixtures, no external credentials
- `IMPLEMENTED BUT NOT EXECUTED` — code written but not run end-to-end
- `REQUIRES EXTERNAL CREDENTIALS` — implemented but needs API keys to function
- `NOT IMPLEMENTED` — no code exists
- `BLOCKED` — cannot proceed without external dependency

---

## Constraints

- Do NOT rewrite working modules (backend API, frontend pages, existing tests)
- Preserve demo mode when `GEMINI_API_KEY` absent
- No hardcoded API keys in source or logs
- No fabrication of evaluation results
- Human approval remains mandatory before any external publication
