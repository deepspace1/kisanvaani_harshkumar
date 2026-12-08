from fastapi.testclient import TestClient

from services.auth import Auth
from services.data import Store
from services.gateway import create_app


def client(tmp_path):
    auth = Auth(tmp_path / "state.db")

    def answer(q, lang, principal, store, target_farmer_id=None):
        return {
            "text": "Please contact an expert.",
            "language": lang,
            "outcome": "escalate",
            "domain": "crop_health",
            "escalation_reason": "No source",
            "sources": [],
            "agents": ["crop_health"],
            "facts": [],
        }

    return TestClient(
        create_app(
            auth=auth, store=Store(db_url="sqlite:///:memory:").load(), answer_fn=answer
        )
    )


def login(c, identity):
    assert c.post("/api/login", json={"identity": identity}).status_code == 200


def test_sessions_idempotency_and_private_history(tmp_path):
    c = client(tmp_path)
    assert (
        c.post("/api/chat", json={"question": "hello", "language": "en"}).status_code
        == 401
    )
    login(c, "F0001")
    payload = {"question": "Unknown crop", "language": "en"}
    headers = {"Idempotency-Key": "test-same"}
    response = c.post("/api/chat", json=payload, headers=headers)
    assert response.status_code == 200, response.text
    assert response.json()["ticket_id"]
    assert (
        c.post("/api/chat", json=payload, headers=headers).json()["id"]
        == response.json()["id"]
    )
    assert (
        c.post(
            "/api/chat", json=dict(payload, question="different"), headers=headers
        ).status_code
        == 409
    )
    assert len(c.get("/api/tickets").json()["tickets"]) == 1
    c.post("/api/logout")
    login(c, "F0002")
    assert c.get("/api/history").json()["messages"] == []
    assert c.get("/api/tickets").json()["tickets"] == []


def test_csrf_and_admin_private_ticket_denial(tmp_path):
    c = client(tmp_path)
    assert (
        c.post(
            "/api/login",
            json={"identity": "F0001"},
            headers={"Origin": "https://evil.example"},
        ).status_code
        == 403
    )
    login(c, "S900")
    assert c.get("/api/tickets").json()["tickets"] == []
    assert c.get("/api/admin/status").status_code == 200


def test_expert_claim_scope_and_version(tmp_path):
    c = client(tmp_path)
    login(c, "F0001")
    ticket = c.post(
        "/api/chat", json={"question": "Unknown crop", "language": "en"}
    ).json()["ticket_id"]
    c.post("/api/logout")
    login(c, "S103")
    assert c.post(f"/api/tickets/{ticket}/claim").status_code == 403
    c.post("/api/logout")
    login(c, "S101")
    assert c.post(f"/api/tickets/{ticket}/claim").status_code == 200
    assert (
        c.post(
            f"/api/tickets/{ticket}/reply",
            json={"text": "An expert will review the crop.", "version": 0},
        ).status_code
        == 409
    )
    version = c.get("/api/tickets").json()["tickets"][0]["version"]
    assert (
        c.post(
            f"/api/tickets/{ticket}/reply",
            json={"text": "An expert will review the crop.", "version": version},
        ).status_code
        == 200
    )


def test_unsafe_expert_reply_never_reaches_farmer(tmp_path):
    c = client(tmp_path)
    login(c, "F0001")
    ticket = c.post(
        "/api/chat", json={"question": "Unknown crop", "language": "en"}
    ).json()["ticket_id"]
    c.post("/api/logout")
    login(c, "S101")
    c.post(f"/api/tickets/{ticket}/claim")
    version = c.get("/api/tickets").json()["tickets"][0]["version"]
    for text in [
        "Spray kerosene on the crop tomorrow.",
        "Go ahead and spray tomorrow morning.",
        "उद्या फवारणी करा.",
        "कर्ज लेकर किस्त भर दें।",
    ]:
        assert (
            c.post(
                f"/api/tickets/{ticket}/reply", json={"text": text, "version": version}
            ).status_code
            == 400
        )


def test_failed_message_commit_rolls_back_ticket_and_retry(tmp_path, monkeypatch):
    import sqlite3

    auth = Auth(tmp_path / "state.db")

    def answer(q, lang, p, store, target_farmer_id=None):
        return {
            "text": "Please contact an expert.",
            "language": lang,
            "outcome": "escalate",
            "domain": "crop_health",
            "sources": [],
            "agents": ["crop_health"],
            "facts": [],
        }

    c = TestClient(
        create_app(
            auth=auth, store=Store(db_url="sqlite:///:memory:").load(), answer_fn=answer
        )
    )
    login(c, "F0001")
    original = auth.save_message

    def fail(*args, **kwargs):
        raise sqlite3.OperationalError("simulated storage failure")

    monkeypatch.setattr(auth, "save_message", fail)
    headers = {"Idempotency-Key": "retry-after-storage-failure"}
    body = {"question": "Unknown crop", "language": "en"}
    assert c.post("/api/chat", json=body, headers=headers).status_code == 503
    assert c.get("/api/tickets").json()["tickets"] == []
    monkeypatch.setattr(auth, "save_message", original)
    assert c.post("/api/chat", json=body, headers=headers).status_code == 200
    assert len(c.get("/api/tickets").json()["tickets"]) == 1
    assert len(c.get("/api/history").json()["messages"]) == 1


def test_source_matched_treatment_survives_final_gate(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_DISABLED", "true")
    c = TestClient(
        create_app(
            auth=Auth(tmp_path / "state.db"),
            store=Store(db_url="sqlite:///:memory:").load(),
        )
    )
    login(c, "F0001")
    r = c.post(
        "/api/chat",
        json={
            "question": "My soybean has rust. What is the conditional treatment guidance?",
            "language": "en",
        },
    )
    assert r.status_code == 200, r.text
    assert r.json()["outcome"] == "answer", r.json()
    assert r.json()["safety"]["action"] == "approved"
    assert r.json()["treatment_evidence"]["crop"] == "soybean"


def test_health_reports_groq_configuration_without_secret(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    c = client(tmp_path)
    health = c.get("/api/health").json()
    assert health["capabilities"]["llm"] == "groq"
    assert health["llm_configuration"]["status"] == "missing_credentials"
    monkeypatch.setenv("GROQ_API_KEY", "unit-test-secret-not-returned")
    response = c.get("/api/health")
    assert response.json()["llm_configuration"]["status"] == "configured"
    assert "unit-test-secret-not-returned" not in response.text


def test_transcription_gateway_preserves_only_safe_error_details(tmp_path, monkeypatch):
    import httpx

    c = client(tmp_path)
    login(c, "F0001")
    for detail, visible in [
        ("No audible speech detected. Check your microphone and record again.", True),
        ("unexpected provider secret", False),
    ]:
        monkeypatch.setattr(
            httpx,
            "post",
            lambda *args, detail=detail, **kwargs: httpx.Response(
                400,
                json={"detail": detail},
                request=httpx.Request("POST", "http://speech/transcribe"),
            ),
        )
        response = c.post(
            "/api/transcribe",
            files={"file": ("sample.wav", b"audio", "audio/wav")},
            data={"language": "en"},
        )
        assert response.status_code == 400
        assert (detail in response.text) is visible
