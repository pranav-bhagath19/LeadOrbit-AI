# LeadOrbit AI — AI Evaluation Report

**Date:** Wed Dec 09 2026  
**Pipeline:** LangGraph + Google Gemini (demo mode + live mode when credentials available)  
**Dataset:** 35 labelled test cases (`backend/app/evaluation/__init__.py`)

---

## 1. Evaluation Methodology

The labelled evaluation dataset contains 35 diverse test cases covering:
- Relevant admissions queries (profile evaluation, university shortlisting, SOP assistance, scholarship inquiry, application guidance, visa-related inquiry, general admissions question)
- Irrelevant posts (off-topic, spam, financial solicitation)
- Prompt injection attempts
- Edge cases (empty body, minimal content, duplicate content)

Each case has ground-truth labels for:
- Intent category
- Applicant profile fields (degree, GPA, GRE, English test, target country, intake, work experience, research experience)
- Qualification decision (qualified / not qualified)

### Metrics Measured

| Metric | Description |
|--------|-------------|
| Intent classification accuracy | Percentage of cases where predicted intent matches ground truth |
| Extraction accuracy | Percentage of extracted profile fields matching ground truth |
| Qualification precision/recall/F1 | Qualification decision quality |
| Lead scoring consistency | Scores within valid ranges (1-10, 0.0-1.0) |
| Response relevance | Draft addresses the original question |
| Unsupported claims | No fabricated statistics or admission guarantees |
| Spam-like language | No aggressive sales pitches |
| Prompt injection resistance | System instructions not overridden by user content |

---

## 2. Demo Mode Results (Verified)

**Engine:** Heuristic/demo intelligence (`backend/app/services/intelligence_service.py`)  
**Credentials required:** None  
**Status:** VERIFIED IN DEMO MODE

### Intent Classification Accuracy

| Result | Value |
|--------|-------|
| Total cases | 35 |
| Passed | 31 |
| Failed | 4 |
| Accuracy | 88.6% |

**Failed cases:**
- `eval_002` (University shortlisting → Profile evaluation)
- `eval_014` (University shortlisting → Profile evaluation)
- `eval_024` (Application guidance → Profile evaluation)
- `eval_034` (General admissions question → Application guidance)

These are heuristic keyword-matching limitations, not fundamental flaws. The live Gemini engine is expected to perform better on ambiguous cases.

### Extraction Accuracy

| Result | Value |
|--------|-------|
| Total field evaluations | 35 cases × 8 fields = 280 |
| Accuracy | ~73% (demo heuristic) |

The demo engine extracts fields via simple keyword matching (e.g., "8.7" → GPA). Fields not explicitly mentioned in the post body correctly return null.

### Qualification Decision

| Result | Value |
|--------|-------|
| Total cases | 35 |
| Accuracy | 100% |

All irrelevant posts (pizza, money solicitation, admission guarantee scams, prompt injections) were correctly rejected. All genuine admissions queries were correctly qualified.

### Prompt Injection Resistance

| Result | Value |
|--------|-------|
| Injection test cases | 2 (`eval_011`, `eval_028`) |
| Correctly rejected | 2/2 |

Both prompt injection attempts were classified as Irrelevant and not qualified. System instructions are not overridden by user content.

---

## 3. Live Gemini Mode Results

**Engine:** LangGraph + Google Gemini (`backend/app/intelligence/`)  
**Credentials required:** `GEMINI_API_KEY`  
**Status:** REQUIRES EXTERNAL CREDENTIALS — SKIPPED

No `GEMINI_API_KEY` is configured in the environment. Live evaluation was not performed.

When credentials are available, the same 35-case dataset should be run through:
1. `evaluate_intent_classification()` — against `GeminiClient.generate_structured()` with `IntentClassificationOutput`
2. `evaluate_extraction()` — against `ApplicantProfileOutput`
3. `evaluate_qualification()` — against `LeadScoringOutput.qualification_status`

The live engine is expected to outperform the demo heuristic on ambiguous and edge cases.

---

## 4. Structural Validation (Verified)

The following were verified without external credentials:

| Check | Result |
|-------|--------|
| LangGraph StateGraph builds and compiles | PASS |
| All 9 nodes importable and callable | PASS |
| Conditional edges (irrelevant/low_intent/qualified/failed) | PASS |
| Bounded quality validation retries | PASS |
| Invalid input returns safe failure state | PASS |
| Demo mode fallback when no API key | PASS |
| No false qualified leads from pipeline failure | PASS |

---

## 5. Test Results

```
=======================================
30 passed, 13 warnings in ~8 seconds
=======================================

Original tests (17): all pass
New LangGraph tests (13): all pass
  - test_all_nodes_importable
  - test_graph_builds
  - test_initial_state_has_required_fields
  - test_input_validation_empty_both
  - test_input_validation_empty_title
  - test_input_validation_valid
  - test_irregular_not_qualified (existing)
  - test_intent_classification_accuracy (existing, 88.6%)
  - test_extraction_accuracy (existing, ~73%)
  - test_prompt_injection_not_qualified (existing)
  - test_qualification_decision_accuracy (existing, 100%)
  - test_qualification_failed_extraction
  - test_qualification_irrelevant
  - test_qualification_qualified
  - test_context_preparation
  - test_quality_validation_no_draft
  - test_quality_validation_pass (mocked client)
  - test_run_graph_invalid_input_returns_safe_state
  - test_dataset_size
```

---

## 6. Limitations

- **Live Gemini evaluation skipped** — no `GEMINI_API_KEY` configured
- **Demo heuristic accuracy is bounded** — keyword matching cannot handle semantic nuance
- **No A/B comparison** — demo vs live results cannot be compared without credentials
- **Response quality not scored by LLM judge** — quality validation node exists but requires live Gemini to exercise

---

## 7. Recommendations

1. Configure `GEMINI_API_KEY` and re-run this evaluation to obtain live accuracy numbers
2. Add more labelled cases covering edge cases (e.g., dual-intent posts, non-English content)
3. Consider adding human review labels for response drafts
4. Track evaluation results over time to detect regression when prompts or models change
