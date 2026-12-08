from pathlib import Path

import yaml


def test_containers_and_only_public_web_port():
    compose = yaml.safe_load(Path("compose.yaml").read_text())
    services = compose["services"]
    assert {
        "database",
        "knowledge",
        "assistant",
        "speech",
        "gateway",
        "web",
        "initialize",
    } <= services.keys()
    assert all("ports" not in v for k, v in services.items() if k != "web")
    assert "service_completed_successfully" in Path("compose.yaml").read_text()
    assert Path("scripts/start.sh").is_file()


def test_no_machine_specific_data_paths():
    for name in ("Dockerfile", "compose.yaml", "scripts/start.sh"):
        assert "/home/oxytocin" not in Path(name).read_text()


def test_no_local_llm_service_or_startup_download():
    text = Path("compose.yaml").read_text()
    assert "ollama" not in text.casefold()
    assert "OLLAMA_" not in text
    assert "LLM_PROVIDER: groq" in text
    init = Path("services/initialize.py").read_text()
    assert "/api/pull" not in init
    assert "/api/tags" not in init


def test_transcription_uses_cloud_without_local_whisper_dependency():
    assert "GROQ_STT_MODEL" in Path("compose.yaml").read_text()
    assert "faster-whisper" not in Path("requirements.lock").read_text()
    assert "faster_whisper" not in Path("services/speech.py").read_text()
    assert "whisper()" not in Path("services/initialize.py").read_text()
