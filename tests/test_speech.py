from pathlib import Path

import pytest

from services.speech import image_quality

ROOT = (
    Path(__file__).resolve().parents[1]
    / "data/kisanvaani-data-pack/images/quality_tests"
)


def test_actual_photo_quality_pixels():
    assert image_quality((ROOT / "leaf_too_dark.jpg").read_bytes())["reason"] == "dark"
    assert image_quality((ROOT / "leaf_blurry.jpg").read_bytes())["reason"] == "blurry"
    assert image_quality((ROOT / "leaf_clear_synthetic.jpg").read_bytes())["ok"]


def test_invalid_photo():
    with pytest.raises(ValueError):
        image_quality(b"not an image")


@pytest.mark.parametrize(
    "streaming_webm, language", [(False, "en"), (True, "en"), (True, "hi-en")]
)
def test_transcription_sends_decoded_audio_to_groq(
    monkeypatch, streaming_webm, language
):
    import io
    import wave

    import httpx
    import numpy as np
    from fastapi.testclient import TestClient

    from services import speech
    from services.security import internal_token

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(16000)
        wav.writeframes(
            (3000 * np.sin(2 * np.pi * 220 * np.arange(16000) / 16000))
            .astype(np.int16)
            .tobytes()
        )

    data = buffer.getvalue()
    if streaming_webm:
        import subprocess

        # MediaRecorder WebM commonly omits the optional container duration.
        data = subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                "pipe:0",
                "-c:a",
                "libopus",
                "-f",
                "webm",
                "-live",
                "1",
                "pipe:1",
            ],
            input=data,
            capture_output=True,
            check=True,
        ).stdout

    monkeypatch.setenv("GROQ_API_KEY", "test-groq-key")
    monkeypatch.setenv("GROQ_STT_MODEL", "whisper-large-v3-turbo")
    real_client = httpx.AsyncClient

    def provider(request):
        assert str(request.url) == "https://api.groq.com/openai/v1/audio/transcriptions"
        assert request.headers["Authorization"] == "Bearer test-groq-key"
        body = request.content
        assert b"RIFF" in body and b"WAVE" in body
        assert b"whisper-large-v3-turbo" in body
        assert b'name="prompt"' not in body
        assert (b"\r\n\r\nhi\r\n" if language == "hi-en" else b"\r\n\r\nen\r\n") in body
        return httpx.Response(200, json={"text": "A test question"})

    monkeypatch.setattr(
        speech.httpx,
        "AsyncClient",
        lambda **kwargs: real_client(transport=httpx.MockTransport(provider), **kwargs),
    )
    client = TestClient(speech.app)
    r = client.post(
        "/transcribe",
        headers={"X-Internal-Token": internal_token()},
        files={
            "file": (
                "question.webm" if streaming_webm else "test.wav",
                data,
                "audio/webm" if streaming_webm else "audio/wav",
            )
        },
        data={"language": language},
    )
    assert r.status_code == 200, r.text
    assert r.json()["text"] == "A test question"
    assert r.json()["model"] == "groq/whisper-large-v3-turbo"


def test_regional_transcript_script_validation():
    from services.speech import transcript_script_ok

    assert transcript_script_ok("इंदौर में सोयाबीन का भाव", "hi")
    assert transcript_script_ok("Soybean ka rate kya hai", "hi-en")
    assert not transcript_script_ok("Random English sentence", "hi")
    assert not transcript_script_ok("マランダル マー ケトロ", "te")
    assert transcript_script_ok("పత్తి ధర ఎంత", "te")
    assert transcript_script_ok("நெல் விலை என்ன", "ta")


def test_repetitive_recognition_is_not_a_valid_transcript():
    from services.speech import transcript_script_ok

    assert not transcript_script_ok("స్త్లు " * 12, "te")


@pytest.mark.parametrize("seconds", [0, 61])
def test_transcription_rejects_empty_or_overlong_decoded_audio(monkeypatch, seconds):
    import io
    import wave

    import numpy as np
    from fastapi.testclient import TestClient

    from services import speech
    from services.security import internal_token

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(16000)
        wav.writeframes(np.zeros(16000 * seconds, dtype=np.int16).tobytes())

    monkeypatch.setenv("GROQ_API_KEY", "test-groq-key")

    def unexpected_cloud_call(**kwargs):
        pytest.fail("Invalid duration must be rejected before cloud inference")

    monkeypatch.setattr(speech.httpx, "AsyncClient", unexpected_cloud_call)
    response = TestClient(speech.app).post(
        "/transcribe",
        headers={"X-Internal-Token": internal_token()},
        files={"file": ("question.wav", buffer.getvalue(), "audio/wav")},
        data={"language": "en"},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Keep recordings within one minute"


@pytest.mark.parametrize(
    "status, expected", [(401, 503), (403, 503), (429, 429), (500, 503)]
)
def test_cloud_transcription_errors_do_not_expose_secrets(
    monkeypatch, status, expected
):
    import httpx
    from fastapi.testclient import TestClient

    from services import speech
    from services.security import internal_token

    monkeypatch.setenv("GROQ_API_KEY", "test-secret-key")
    real_client = httpx.AsyncClient
    monkeypatch.setattr(
        speech.httpx,
        "AsyncClient",
        lambda **kwargs: real_client(
            transport=httpx.MockTransport(
                lambda request: httpx.Response(
                    status, json={"error": "provider message test-secret-key"}
                )
            ),
            **kwargs,
        ),
    )
    response = TestClient(speech.app).post(
        "/transcribe",
        headers={"X-Internal-Token": internal_token()},
        files={
            "file": (
                "sample.wav",
                Path("evaluation/audio/en-question.wav").read_bytes(),
                "audio/wav",
            )
        },
        data={"language": "en"},
    )
    assert response.status_code == expected
    assert "test-secret-key" not in response.text


def test_cloud_transcription_requires_server_key(monkeypatch):
    from fastapi.testclient import TestClient

    from services import speech
    from services.security import internal_token

    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    response = TestClient(speech.app).post(
        "/transcribe",
        headers={"X-Internal-Token": internal_token()},
        files={"file": ("sample.webm", b"audio", "audio/webm")},
        data={"language": "en"},
    )
    assert response.status_code == 503
    assert "GROQ_API_KEY" in response.json()["detail"]


@pytest.mark.parametrize("amplitude", [0, 2])
def test_silent_audio_is_rejected_before_cloud_request(monkeypatch, amplitude):
    import io
    import wave

    import numpy as np
    from fastapi.testclient import TestClient

    from services import speech
    from services.security import internal_token

    monkeypatch.setenv("GROQ_API_KEY", "test-key")

    def unexpected_cloud_request(**kwargs):
        pytest.fail("Silent input must not reach the transcription model")

    monkeypatch.setattr(speech.httpx, "AsyncClient", unexpected_cloud_request)
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(16000)
        wav.writeframes(np.full(16000, amplitude, dtype=np.int16).tobytes())
    response = TestClient(speech.app).post(
        "/transcribe",
        headers={"X-Internal-Token": internal_token()},
        files={"file": ("silence.wav", buffer.getvalue(), "audio/wav")},
        data={"language": "en"},
    )
    assert response.status_code == 400
    assert "No audible speech" in response.json()["detail"]
