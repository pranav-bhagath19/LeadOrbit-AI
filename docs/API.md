# LeadOrbit AI — API Documentation

Base URL: `http://localhost:8000` (backend). All paths are under `/api`.

## Authentication

Endpoints except `GET /api/health` require a Bearer JWT.
- `POST /api/v1/auth/register` — create a user (body: email, password, role).
- `POST /api/v1/auth/login` — form-encoded (username=email, password), returns `access_token`.
- Role-based authorization: `admin` (ingestion trigger), `reviewer`/`admin` (approve/skip).

## Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/api/health` | public | Health check |
| POST | `/api/v1/auth/register` | public | Register user |
| POST | `/api/v1/auth/login` | public | Login, returns JWT |
| GET | `/api/v1/dashboard/overview` | authed | Dashboard KPIs + recent leads + activity |
| GET | `/api/v1/leads` | authed | List leads (page, page_size, subreddit, intent_category, qualification_status, urgency, search, sort_by, sort_order) |
| GET | `/api/v1/leads/{lead_id}` | authed | Lead detail (post, profile, assessment, draft) |
| GET | `/api/v1/leads/{lead_id}/profile` | authed | Applicant profile |
| GET | `/api/v1/leads/{lead_id}/assessment` | authed | Lead assessment |
| GET | `/api/v1/leads/{lead_id}/draft` | authed | Response draft |
| POST | `/api/v1/leads/{lead_id}/generate-draft` | reviewer+ | (Re)generate AI draft |
| PATCH | `/api/v1/leads/{lead_id}/draft` | reviewer+ | Edit draft text/status |
| POST | `/api/v1/leads/{lead_id}/approve` | reviewer+ | Approve draft (audit trail: reviewed_at, reviewed_by) |
| POST | `/api/v1/leads/{lead_id}/skip` | reviewer+ | Skip lead (optional rejection_reason) |
| GET | `/api/v1/analytics/overview` | authed | Intent/qualification/urgency distribution |
| GET | `/api/v1/analytics/leads` | authed | Leads collected over time |
| POST | `/api/v1/webhooks/n8n/lead-event` | webhook secret | n8n lead event (approve/skip/notify) |
| POST | `/api/v1/ingestion/run` | admin | Trigger Reddit ingestion (+ AI processing) |

## Response shape

Successful responses: `{ "data": ..., "meta": {...} }` (list endpoints) or the resource object (single endpoints).
Errors: `{ "error": { "code": ..., "message": ..., "field": ... } }`.

## Approval audit trail

Approving or skipping sets `reviewed_at` (timestamp) and `reviewed_by` (user id) on the response draft. Approval never publishes to Reddit.
