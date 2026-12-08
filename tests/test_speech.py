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


def test_transcription_passes_decoded_pcm_to_model(monkeypatch):
    import io
    import wave
    from types import SimpleNamespace

    import numpy as np
    from fastapi.testclient import TestClient

    from services import speech
    from services.security import internal_token

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(16000)
        wav.writeframes(np.zeros(16000, dtype=np.int16).tobytes())

    class Model:
        def transcribe(self, audio, **kwargs):
            assert isinstance(audio, np.ndarray), (
                "Pass normalized PCM instead of incompatible PyAV file decoding"
            )
            assert audio.dtype == np.float32
            return iter([SimpleNamespace(text="A test question")]), None

    monkeypatch.setattr(speech, "whisper", lambda: Model())
    client = TestClient(speech.app)
    r = client.post(
        "/transcribe",
        headers={"X-Internal-Token": internal_token()},
        files={"file": ("test.wav", buffer.getvalue(), "audio/wav")},
        data={"language": "en"},
    )
    assert r.status_code == 200, r.text
    assert r.json()["text"] == "A test question"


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
