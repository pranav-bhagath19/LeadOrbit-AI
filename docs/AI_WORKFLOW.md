# LeadOrbit AI — AI Workflow (LangGraph + Gemini)

## Pipeline

Reddit post → input validation → context preparation → applicant profile extraction → intent classification → lead scoring → qualification decision → response generation → quality validation → persistence.

## LangGraph nodes

1. **Input validation** — post present, non-empty.
2. **Context preparation** — normalize text, strip PII-ish tokens, prepare prompt context.
3. **Applicant profile extraction** — Gemini structured output (Pydantic). Missing values are null; no hallucination.
4. **Intent classification** — Gemini classifies into one of 8 categories (incl. Irrelevant).
5. **Lead scoring** — Gemini produces intent_score (1–10), relevance_score, confidence_score, urgency, qualification decision, evidence explanation.
6. **Qualification decision** — conditional edge on result.
7. **Response generation** — Gemini drafts a helpful, non-spammy response.
8. **Quality validation** — heuristic + LLM judge: spam check, unsupported claims, PII leakage.
9. **Persistence** — write assessment, profile, draft to PostgreSQL.

## Conditional edges

- Irrelevant → log only, no draft.
- Low intent → draft, mark low-priority.
- Qualified → full draft, queue for human review.
- Failed extraction → bounded retry (max 2), then log failure.
- Invalid LLM output → retry once, then fallback default.
- Response quality failure → regenerate once, then flag for manual review.

## Structured output schemas (Pydantic)

- ApplicantProfile: degree, gpa, gre_score, english_test, target_country, target_universities, intake, work_experience, research_experience, primary_query (all nullable).
- LeadAssessment: intent_category, intent_score (1–10), relevance_score, confidence_score, urgency, qualification_status, explanation.
- ResponseDraft: draft_text, quality_score.

## Safety

- Reddit content treated as untrusted; inserted as delimited data only; system instructions fixed; no execution of LLM output.
- No admission guarantees, no fabricated statistics, no pretending to be a student.
- Human approval required before any external use.

## Evaluation

Labelled test dataset with deterministic mocked Gemini responses. Metrics: extraction accuracy, intent classification accuracy, scoring consistency, response relevance/helpfulness, unsupported claims, spam-like language, structured output validity. Optional live Gemini evaluation. No fabricated accuracy percentages.
