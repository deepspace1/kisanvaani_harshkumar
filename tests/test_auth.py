import pytest
from fastapi import HTTPException

from services.auth import Auth


def test_demo_session_and_no_public_pii(tmp_path):
    auth = Auth(tmp_path / "state.db")
    identities = auth.identities()
    assert any(i["id"] == "F0001" for i in identities)
    assert all("name" not in i and "phone" not in i for i in identities)
    token, principal = auth.login("F0001")
    assert principal["role"] == "farmer"
    assert auth.principal(token)["id"] == "F0001"
    auth.logout(token)
    with pytest.raises(HTTPException) as exc:
        auth.principal(token)
    assert exc.value.status_code == 401


def test_invalid_expired_disabled_and_role_injection(tmp_path):
    auth = Auth(tmp_path / "state.db")
    with pytest.raises(HTTPException):
        auth.login("F0001 admin")
    token, _ = auth.login("S900")
    auth.set_enabled("F0001", False)
    with pytest.raises(HTTPException):
        auth.login("F0001")
    assert auth.principal(token)["role"] == "admin"
    with pytest.raises(HTTPException):
        auth.principal("forged")


def test_rate_limit(tmp_path):
    auth = Auth(tmp_path / "state.db")
    for _ in range(10):
        auth.rate_limit("client")
    with pytest.raises(HTTPException) as exc:
        auth.rate_limit("client")
    assert exc.value.status_code == 429


def test_history_keeps_latest_hundred_messages(tmp_path):
    auth = Auth(tmp_path / "state.db")
    principal = {"id": "F0001", "role": "farmer"}
    for index in range(105):
        auth.save_message(
            principal, str(index), {"text": "Recorded answer", "outcome": "answer"}
        )
    history = auth.history(principal)
    assert len(history) == 100
    assert history[0]["question"] == "5"
    assert history[-1]["question"] == "104"
