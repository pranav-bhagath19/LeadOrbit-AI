# LeadOrbit AI — Database Schema

PostgreSQL, SQLAlchemy 2.x, Alembic migrations. All tables have `id` (UUID PK), `created_at`, `updated_at`.

## Tables

**users**
- id UUID PK, email String unique+index, password_hash Text, role String (admin|reviewer, default reviewer), created_at

**reddit_posts**
- id UUID PK, reddit_post_id String(64) unique+index, subreddit String(64) index, title Text, body Text, permalink String(512), score Integer, num_comments Integer, created_at_post DateTime, collected_at DateTime
- Relationships (cascade delete): applicant_profile, lead_assessment, response_draft

**applicant_profiles**
- id UUID PK, post_id UUID FK→reddit_posts.id (unique+index, cascade), degree, gpa, gre_score, english_test, target_country, target_universities JSON, intake, work_experience Text, research_experience Text, extracted_data JSON

**lead_assessments**
- id UUID PK, post_id UUID FK→reddit_posts.id (unique+index, cascade), intent_category String index, intent_score Integer (1–10), relevance_score Float, confidence_score Float, urgency String (low|medium|high), qualification_status String (pending|qualified|skipped|rejected, default pending, index), explanation Text

**response_drafts**
- id UUID PK, post_id UUID FK→reddit_posts.id (unique+index, cascade), draft_text Text, quality_score Float, status String (draft|edited|approved|skipped|rejected, default draft, index), edited_text, reviewed_at DateTime, reviewed_by UUID FK→users.id (SET NULL)

**automation_logs**
- id UUID PK, workflow_name String index, status String (success|failure|partial), message Text

## Constraints & indexes

- Unique constraint on `reddit_posts.reddit_post_id` prevents duplicate ingestion.
- FK `ondelete=CASCADE` from profiles/assessments/drafts to reddit_posts; `SET NULL` for reviewed_by.
- Indexes on subreddit, intent_category, urgency, qualification_status, status, workflow_name.

## No personal data

Reddit usernames and personal identifiers are not stored. Only post metadata is collected.
