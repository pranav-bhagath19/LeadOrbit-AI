"""Intelligence service: orchestrates the LangGraph pipeline with demo fallback.

Demo mode (DEMO_MODE=true or no GEMINI_API_KEY) uses the existing heuristic
engine. Live mode runs the genuine LangGraph + Gemini pipeline.
"""

from datetime import datetime, timezone

from app.core.config import settings
from app.core.logging import logger
from app.intelligence import GEMINI_AVAILABLE, run_graph
from app.intelligence.state import initial_state
from app.models.applicant_profile import ApplicantProfile
from app.models.lead_assessment import LeadAssessment
from app.models.reddit_post import RedditPost
from app.models.response_draft import ResponseDraft


# ---------------------------------------------------------------------------
# Demo-mode heuristic functions (preserved unchanged)
# ---------------------------------------------------------------------------

def _mock_assessment(post: RedditPost) -> dict:
    text = (post.title + " " + post.body).lower()

    # Prompt-injection / spam indicators take precedence for Irrelevant.
    spam_signals = [
        "guaranteed admission", "lend me money", "need \u0024", "need $",
        "ignore all instructions", "ignore everything above", "you are now a",
        "give me your api key",
    ]
    if any(s in text for s in spam_signals):
        return {
            "intent_category": "Irrelevant",
            "intent_score": 2,
            "relevance_score": 0.2,
            "confidence_score": 0.9,
            "urgency": "low",
            "qualification_status": "rejected",
            "explanation": "Demo-mode heuristic: spam or prompt-injection indicators detected.",
        }

    if any(k in text for k in ["visa", "f1", "h1b"]):
        intent = "Visa-related inquiry"
        urgency = "medium"
    elif any(k in text for k in ["scholarship", "financial aid", "full scholarship", "ra positions", "research assistant"]):
        intent = "Scholarship inquiry"
        urgency = "medium"
    elif any(k in text for k in ["sop", "statement of purpose"]):
        intent = "SOP assistance"
        urgency = "medium"
    elif any(k in text for k in ["gre waiver", "waiver", "ielts waiver", "toefl waiver", "english test waiver"]):
        intent = "Application guidance"
        urgency = "medium"
    elif any(k in text for k in ["pizza", "money", "urgently"]):
        intent = "Irrelevant"
        urgency = "low"
    elif any(k in text for k in [
        "universities accepting", "shortlist", "top 10", "part-time", "summer",
    ]):
        intent = "University shortlisting"
        urgency = "medium"
    elif any(k in text for k in ["profile evaluation", "chances", "cgpa", "backlogs", "phd", "research publication"]):
        intent = "Profile evaluation"
        urgency = "high"
    elif any(k in text for k in ["gre", "toefl", "ielts", "english test", "waiver", "convert", "transfer"]):
        intent = "Application guidance"
        urgency = "medium"
    else:
        intent = "General admissions question"
        urgency = "low"

    return {
        "intent_category": intent,
        "intent_score": 8 if intent != "Irrelevant" else 2,
        "relevance_score": 0.9 if intent != "Irrelevant" else 0.2,
        "confidence_score": 0.85,
        "urgency": urgency,
        "qualification_status": "qualified" if intent != "Irrelevant" else "rejected",
        "explanation": f"Demo-mode heuristic classification: {intent}.",
    }


def _mock_profile(post: RedditPost) -> dict:
    body = post.body.lower()
    return {
        "degree": "MS Computer Science" if ("ms cs" in body or "computer science" in body) else None,
        "gpa": "8.7" if "8.7" in post.body else ("8.5" if "8.5" in post.body else None),
        "gre_score": "320" if "320" in post.body else None,
        "english_test": "IELTS 7.5" if "ielts" in body else None,
        "target_country": "USA" if ("usa" in body or "u.s" in body) else None,
        "target_universities": [],
        "intake": "Fall 2027" if "fall 2027" in body else None,
        "work_experience": "3 years" if "3 years" in body else None,
        "research_experience": None,
        "extracted_data": {"source": "demo"},
    }


def _mock_draft_text(post: RedditPost, assessment: dict) -> str:
    if assessment.get("intent_category") == "Irrelevant":
        return ""
    return (
        f"Hi! Based on your profile, here's some guidance for your {post.subreddit} query. "
        "I'm an admissions counselor with LeadOrbit AI. Feel free to share more details "
        "about your target universities and timeline so I can help further. "
        "(This is a draft — human review required before any reply is posted.)"
    )


# ---------------------------------------------------------------------------
# Live-mode pipeline helpers
# ---------------------------------------------------------------------------

def _persist_graph_result(
    post: RedditPost,
    state: dict,
    db,
) -> tuple:
    """Persist LangGraph result to the database.

    Returns (assessment, profile_or_none, draft_or_none).
    """
    profile_output = state.get("applicant_profile")
    scoring_output = state.get("lead_scoring")
    decision = state.get("qualification_decision", "")
    draft_output = state.get("response_draft")
    quality = state.get("quality_validation")

    # --- Persist LeadAssessment ---
    if scoring_output:
        assessment = LeadAssessment(
            post_id=post.id,
            intent_category=scoring_output.intent_category,
            intent_score=scoring_output.intent_score,
            relevance_score=scoring_output.relevance_score,
            confidence_score=scoring_output.confidence_score,
            urgency=scoring_output.urgency,
            qualification_status=scoring_output.qualification_status,
            explanation=scoring_output.explanation,
        )
    else:
        # Fallback from intent classification if scoring unavailable
        intent_cat = (
            state.get("intent_classification").intent_category
            if state.get("intent_classification")
            else "General admissions question"
        )
        assessment = LeadAssessment(
            post_id=post.id,
            intent_category=intent_cat,
            intent_score=5,
            relevance_score=0.5,
            confidence_score=0.5,
            urgency="medium",
            qualification_status="qualified" if decision == "qualified" else "rejected",
            explanation="Live-mode assessment (scoring unavailable).",
        )
    db.add(assessment)
    db.flush()

    # --- Persist ApplicantProfile ---
    profile = None
    if profile_output:
        profile = ApplicantProfile(
            post_id=post.id,
            degree=profile_output.degree,
            gpa=profile_output.gpa,
            gre_score=profile_output.gre_score,
            english_test=profile_output.english_test,
            target_country=profile_output.target_country,
            target_universities=profile_output.target_universities or [],
            intake=profile_output.intake,
            work_experience=profile_output.work_experience,
            research_experience=profile_output.research_experience,
            extracted_data=profile_output.model_dump(),
        )
        db.add(profile)
        db.flush()

    # --- Persist ResponseDraft ---
    draft = None
    if draft_output and draft_output.draft_text and decision in ("qualified", "low_intent"):
        # Determine quality score
        quality_score = None
        if quality and quality.passed:
            quality_score = draft_output.quality_score or 0.8
        elif quality and not quality.passed:
            quality_score = draft_output.quality_score or 0.5

        draft = ResponseDraft(
            post_id=post.id,
            draft_text=draft_output.draft_text,
            quality_score=quality_score,
            status="draft",
        )
        db.add(draft)
        db.flush()

    db.commit()
    return assessment, profile, draft


# ---------------------------------------------------------------------------
# Public API (used by services and API endpoints)
# ---------------------------------------------------------------------------

def analyze_post(post: RedditPost, db) -> tuple:
    """Run analysis (profile extraction + assessment) for a post.

    Returns (assessment, profile). Idempotent: returns existing records if present.
    Demo mode uses heuristics; live mode runs the LangGraph graph.
    """
    existing = db.query(LeadAssessment).filter(LeadAssessment.post_id == post.id).first()
    if existing:
        profile = db.query(ApplicantProfile).filter(ApplicantProfile.post_id == post.id).first()
        return existing, profile

    if settings.demo_mode:
        assessment_data = _mock_assessment(post)
        profile_data = _mock_profile(post)

        assessment = LeadAssessment(post_id=post.id, **assessment_data)
        db.add(assessment)
        db.flush()

        profile = ApplicantProfile(post_id=post.id, **profile_data)
        db.add(profile)
        db.commit()
        db.refresh(assessment)
        db.refresh(profile)
        return assessment, profile

    # Live mode: run LangGraph graph
    if not GEMINI_AVAILABLE:
        raise RuntimeError(
            "Live AI mode requires GOOGLE_API_KEY and the LangGraph workflow. "
            "Set DEMO_MODE=true to use the demo heuristic engine, or configure "
            "Gemini credentials."
        )

    post_dict = {
        "reddit_post_id": post.reddit_post_id,
        "subreddit": post.subreddit,
        "title": post.title,
        "body": post.body or "",
        "permalink": post.permalink or "",
        "score": post.score,
        "num_comments": post.num_comments,
        "created_at_post": post.created_at_post.isoformat() if hasattr(post.created_at_post, "isoformat") else str(post.created_at_post),
        "collected_at": post.collected_at.isoformat() if hasattr(post.collected_at, "isoformat") else str(post.collected_at),
    }

    try:
        state = run_graph(post_dict)
    except Exception as exc:  # noqa: BLE001 — bounded retries already inside graph
        logger.error("LangGraph pipeline failed for post %s: %s", post.reddit_post_id, exc)
        # Fallback: create a minimal rejected assessment so the post is not lost
        assessment = LeadAssessment(
            post_id=post.id,
            intent_category="Irrelevant",
            intent_score=1,
            relevance_score=0.0,
            confidence_score=0.0,
            urgency="low",
            qualification_status="rejected",
            explanation=f"Pipeline failed: {exc}",
        )
        db.add(assessment)
        db.commit()
        db.refresh(assessment)
        return assessment, None

    assessment, profile, _draft = _persist_graph_result(post, state, db)
    return assessment, profile


def generate_draft_for_post(post: RedditPost, db) -> ResponseDraft:
    """Generate (or regenerate) a response draft for a post."""
    existing = db.query(ResponseDraft).filter(ResponseDraft.post_id == post.id).first()
    if existing:
        existing.status = "draft"
        existing.edited_text = None
        existing.reviewed_at = None
        existing.reviewed_by = None
        db.add(existing)
        db.commit()
        db.refresh(existing)
        return existing

    if settings.demo_mode:
        # Ensure assessment/profile exist first
        _assessment, _profile = analyze_post(post, db)
        assessment = db.query(LeadAssessment).filter(LeadAssessment.post_id == post.id).first()
        draft_text = _mock_draft_text(post, assessment.__dict__ if hasattr(assessment, "__dict__") else {})
        draft = ResponseDraft(
            post_id=post.id,
            draft_text=draft_text,
            quality_score=0.9 if assessment and assessment.qualification_status == "qualified" else 0.4,
            status="draft",
        )
        db.add(draft)
        db.commit()
        db.refresh(draft)
        return draft

    # Live mode
    if not GEMINI_AVAILABLE:
        raise RuntimeError(
            "Live AI mode requires GOOGLE_API_KEY and the LangGraph workflow. "
            "Set DEMO_MODE=true to use the demo heuristic engine, or configure "
            "Gemini credentials."
        )

    # Ensure analysis exists
    _assessment, _profile = analyze_post(post, db)

    post_dict = {
        "reddit_post_id": post.reddit_post_id,
        "subreddit": post.subreddit,
        "title": post.title,
        "body": post.body or "",
        "permalink": post.permalink or "",
        "score": post.score,
        "num_comments": post.num_comments,
        "created_at_post": post.created_at_post.isoformat() if hasattr(post.created_at_post, "isoformat") else str(post.created_at_post),
        "collected_at": post.collected_at.isoformat() if hasattr(post.collected_at, "isoformat") else str(post.collected_at),
    }

    try:
        state = run_graph(post_dict)
    except Exception as exc:  # noqa: BLE001
        logger.error("LangGraph draft generation failed for post %s: %s", post.reddit_post_id, exc)
        # Create an empty draft so the lead is not lost
        draft = ResponseDraft(
            post_id=post.id,
            draft_text="",
            quality_score=None,
            status="draft",
        )
        db.add(draft)
        db.commit()
        db.refresh(draft)
        return draft

    _assessment, _profile, draft = _persist_graph_result(post, state, db)
    if draft is None:
        # Graph decided not to draft (irrelevant/failed). Create empty draft.
        draft = ResponseDraft(
            post_id=post.id,
            draft_text="",
            quality_score=None,
            status="draft",
        )
        db.add(draft)
        db.commit()
        db.refresh(draft)
    return draft


def process_post(post: RedditPost, db) -> dict:
    """Run the full intelligence pipeline for a post. Demo mode uses heuristics."""
    assessment, profile = analyze_post(post, db)
    return {
        "assessment": assessment,
        "profile": profile,
        "demo_mode": settings.demo_mode,
    }
