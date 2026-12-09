"""Lead lifecycle tests: list, detail, draft, approve, skip, audit trail."""

LEADS = "/api/v1/leads"


def _admin_token(client):
    client.post("/api/v1/auth/register", json={
        "email": "admin@example.com",
        "password": "Str0ngPass!",
        "role": "admin",
    })
    r = client.post("/api/v1/auth/login", data={
        "username": "admin@example.com",
        "password": "Str0ngPass!",
    })
    assert r.status_code == 200
    return r.json()["access_token"]


def _seed_lead(db, reddit_post_id="lead_lifecycle_001"):
    from app.models.reddit_post import RedditPost
    from app.models.lead_assessment import LeadAssessment
    from app.models.response_draft import ResponseDraft
    from datetime import datetime, timezone

    post = RedditPost(
        reddit_post_id=reddit_post_id,
        subreddit="MSCS",
        title="Universities accepting 8.5 CGPA for MS CS",
        body="8.5 CGPA, no GRE, targeting Fall 2027.",
        permalink="https://reddit.com/r/MSCS/comments/lead_lifecycle_001/",
        score=10,
        num_comments=3,
        created_at_post=datetime.now(timezone.utc),
        collected_at=datetime.now(timezone.utc),
    )
    db.add(post)
    db.commit()
    db.refresh(post)

    db.add(LeadAssessment(
        post_id=post.id, intent_category="University shortlisting", intent_score=7,
        relevance_score=0.8, confidence_score=0.8, urgency="medium",
        qualification_status="qualified", explanation="test",
    ))
    db.add(ResponseDraft(
        post_id=post.id, draft_text="Draft response text.", quality_score=0.8, status="draft",
    ))
    db.commit()
    return post.id


def test_list_leads(client, db):
    token = _admin_token(client)
    lead_id = _seed_lead(db)
    r = client.get(LEADS, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200, r.text
    data = r.json()["data"]
    assert any(str(lead["id"]) == str(lead_id) for lead in data)


def test_lead_detail_and_related(client, db):
    token = _admin_token(client)
    lead_id = _seed_lead(db)

    r = client.get(f"{LEADS}/{lead_id}", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["data"]["id"] == str(lead_id)

    r = client.get(f"{LEADS}/{lead_id}/assessment", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["intent_category"] == "University shortlisting"

    r = client.get(f"{LEADS}/{lead_id}/draft", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["status"] == "draft"

    r = client.get(f"{LEADS}/{lead_id}/profile", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 404  # no profile seeded


def test_patch_and_approve(client, db):
    token = _admin_token(client)
    lead_id = _seed_lead(db)

    r = client.patch(f"{LEADS}/{lead_id}/draft",
                     headers={"Authorization": f"Bearer {token}"},
                     json={"draft_text": "Edited draft.", "status": "edited"})
    assert r.status_code == 200, r.text
    assert r.json()["draft_text"] == "Edited draft."
    assert r.json()["status"] == "edited"

    r = client.post(f"{LEADS}/{lead_id}/approve",
                    headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "approved"
    assert r.json()["reviewed_at"] is not None
    assert r.json()["reviewed_by"] is not None


def test_skip(client, db):
    token = _admin_token(client)
    lead_id = _seed_lead(db)

    r = client.post(f"{LEADS}/{lead_id}/skip",
                    headers={"Authorization": f"Bearer {token}"},
                    json={"rejection_reason": "Not relevant."})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "skipped"
    assert r.json()["edited_text"] == "Not relevant."

    # reviewer cannot access admin-only ingestion
    client.post("/api/v1/auth/register", json={
        "email": "reviewer@example.com",
        "password": "Str0ngPass!",
        "role": "reviewer",
    })
    r = client.post("/api/v1/auth/login", data={
        "username": "reviewer@example.com",
        "password": "Str0ngPass!",
    })
    reviewer_token = r.json()["access_token"]
    r = client.post("/api/v1/ingestion/run", headers={"Authorization": f"Bearer {reviewer_token}"})
    assert r.status_code == 403
