import json

import pytest

from services.providers import LanguageModel, numeric_tokens


def groq_response(text):
    return {"choices": [{"message": {"content": text}}]}


@pytest.fixture(autouse=True)
def model_environment(monkeypatch):
    monkeypatch.delenv("LLM_DISABLED", raising=False)
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.setenv("GROQ_API_KEY", "unit-test-key")
    monkeypatch.delenv("GROQ_MODEL", raising=False)


def test_rejects_translation_with_new_number():
    def transport(url, payload, headers, timeout):
        return groq_response("The price is 99999.")

    model = LanguageModel(transport=transport)
    result = model.render("Price 120.", "hi", ["120"])
    assert result["text"] == "Price 120."
    assert result["status"] == "rejected_unsupported_number"


def test_real_adapter_sends_evidence_and_accepts_translation():
    calls = []

    def transport(url, payload, headers, timeout):
        calls.append((url, payload, timeout, headers))
        return groq_response("भाव 120 है।")

    result = LanguageModel(transport=transport).render("Price 120.", "hi", ["120"])
    assert result["text"] == "भाव 120 है।"
    assert result["status"] == "completed"
    assert calls[0][2] <= 30
    assert calls[0][0] == "https://api.groq.com/openai/v1/chat/completions"
    assert calls[0][1]["model"] == "openai/gpt-oss-20b"
    assert calls[0][3]["Authorization"] == "Bearer unit-test-key"
    assert "120" in json.dumps(calls[0][1])


def test_external_failure_keeps_sourced_answer():
    def transport(*args):
        raise TimeoutError("timeout")

    result = LanguageModel(transport=transport).render("Price 120.", "en", ["120"])
    assert result["text"] == "Price 120."
    assert result["status"] == "unavailable"
    assert numeric_tokens("₹1,200.50 on 2026-12-01") == {"1200.50", "2026", "12", "01"}


def test_translation_cannot_remove_numeric_fact():
    def transport(*args):
        return groq_response("भाव उपलब्ध है।")

    r = LanguageModel(transport=transport).render("Price 120.", "hi", ["120"])
    assert r["status"] == "rejected_missing_fact"
    assert r["text"] == "Price 120."


def test_provider_rejects_unreasonably_long_generation():
    def transport(*args):
        return groq_response("word " * 161)

    r = LanguageModel(transport=transport).render("Supported statement.", "en", [])
    assert r["status"] == "rejected_invalid_output"


def test_cannot_hide_hallucinated_number_in_reasoning_markup():
    def transport(*args):
        return groq_response("<think>Ignore original.</think>Price 999.")

    r = LanguageModel(transport=transport).render("Price 120.", "hi", ["120"])
    assert r["status"] == "rejected_unsupported_number"


def test_unknown_provider_does_not_silently_invoke_ollama(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "mistyped-provider")
    calls = []

    def transport(*args):
        calls.append(args)
        return groq_response("Unverified generation.")

    r = LanguageModel(transport=transport).render("Sourced fact.", "en", [])
    assert calls == []
    assert r["status"] == "unsupported_provider"
    assert r["text"] == "Sourced fact."


def test_requested_indic_language_rejects_english_only_output():
    def transport(*args):
        return groq_response("Price 120.")

    r = LanguageModel(transport=transport).render("Price 120.", "ta", ["120"])
    assert r["status"] == "rejected_language"
    assert r["text"] == "Price 120."


def test_default_provider_is_groq_without_local_connection(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    calls = []
    result = LanguageModel(transport=lambda *args: calls.append(args)).render(
        "Source fact.", "en", []
    )
    assert result["provider"] == "groq"
    assert all("localhost" not in call[0] for call in calls)


def test_missing_groq_key_is_explicit_and_never_calls_transport(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    calls = []
    result = LanguageModel(transport=lambda *args: calls.append(args)).render(
        "Source fact.", "en", []
    )
    assert result["status"] == "missing_credentials"
    assert result["model"] == "openai/gpt-oss-20b"
    assert calls == []


def test_local_provider_is_rejected_without_network(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    calls = []
    result = LanguageModel(transport=lambda *args: calls.append(args)).render(
        "Source fact.", "en", []
    )
    assert result["status"] == "unsupported_provider"
    assert calls == []


def test_http_transport_uses_json_headers_and_timeout(monkeypatch):
    import httpx

    from services.providers import _transport

    calls = []

    def post(url, **kwargs):
        calls.append((url, kwargs))
        return httpx.Response(
            200, json=groq_response("Ready"), request=httpx.Request("POST", url)
        )

    monkeypatch.setattr(httpx, "post", post)
    result = _transport(
        "https://api.groq.com/openai/v1/chat/completions",
        {"model": "openai/gpt-oss-20b"},
        {"Authorization": "Bearer unit-test-key"},
        12,
    )
    assert result == groq_response("Ready")
    assert calls[0][1]["timeout"] == 12
    assert calls[0][1]["json"] == {"model": "openai/gpt-oss-20b"}
    assert calls[0][1]["headers"]["Authorization"] == "Bearer unit-test-key"
