from pathlib import Path

import pytest

from services.data import Store
from services.knowledge import Knowledge

PACK = Path(__file__).resolve().parents[1] / "data/kisanvaani-data-pack"


@pytest.fixture(scope="module")
def knowledge():
    store = Store(PACK).load()
    kb = Knowledge(store)
    kb.extract()
    return kb


def test_document_extraction_and_actual_ocr(knowledge):
    assert len(knowledge.documents) == 12
    scan = next(d for d in knowledge.documents if d["doc_id"] == "KB-SCH-DRIP-2025")
    assert scan["extraction"] == "tesseract_ocr"
    assert "45%" in scan["text"]
    assert scan["current"] is False
    hindi = next(d for d in knowledge.documents if d["language"] == "hi")
    assert "सोयाबीन" in hindi["text"]


def test_policy_facts_have_document_lineage(knowledge):
    rows = knowledge.policy_facts
    current = [r for r in rows if r["version"] == "2"]
    assert any(r["key"] == "subsidy_pct" and r["value"] == "55" for r in current)
    assert any(
        r["key"] == "cost_cap_rs_per_acre" and r["value"] == "60000" for r in current
    )
    assert all(
        r["validated"] == "true" and r["source_file"] and r["section"] for r in rows
    )


def test_invalid_query_and_embedding_failure_are_explicit(knowledge, monkeypatch):
    with pytest.raises(ValueError):
        knowledge.search("a" * 2001)

    def fail():
        raise RuntimeError("provider unavailable")

    monkeypatch.setattr(knowledge, "_embedder", fail)
    assert knowledge.search("soybean rust") == []
    assert knowledge.store.knowledge_status["available"] is False


def test_manifest_traversal_rejected(tmp_path):
    (tmp_path / "knowledge").mkdir()
    (tmp_path / "knowledge/manifest.csv").write_text(
        "path,doc_id\n../../secrets,evil\n"
    )
    store = Store(PACK).load()
    store.data_dir = tmp_path
    with pytest.raises(ValueError, match="outside"):
        Knowledge(store).extract()


def test_knowledge_api_internal_auth(monkeypatch):
    from fastapi.testclient import TestClient

    from services.knowledge_api import app

    monkeypatch.setenv("INTERNAL_TOKEN", "test-internal-key")
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/documents").status_code == 401
        result = client.get(
            "/documents", headers={"X-Internal-Token": "test-internal-key"}
        )
        assert result.status_code == 200
        assert len(result.json()["documents"]) == 12
        assert all("text" not in d for d in result.json()["documents"])


def test_actual_multilingual_semantic_retrieval(knowledge):
    queries = [
        ("soybean rust leaves brown powder", "KB-CROP-SOY-HI"),
        ("सोयाबीन की पत्तियों पर गेरुआ रोग", "KB-CROP-SOY-HI"),
        ("சோயாபீன் இலையில் துரு நோய்", "KB-CROP-SOY-HI"),
        ("పత్తిలో గులాబీ పురుగు", "KB-CROP-COT-EN"),
        ("कांदा साठवण", "KB-CROP-ONI-MR"),
    ]
    for question, doc_id in queries:
        results = knowledge.search(question)
        assert knowledge.store.knowledge_status["available"] is True
        assert doc_id in {r["doc_id"] for r in results}
        assert all(r["current"] for r in results)


def test_markdown_metadata_disagreement_is_withheld(tmp_path):
    import csv
    import shutil

    shutil.copytree(PACK / "knowledge", tmp_path / "knowledge")
    manifest = tmp_path / "knowledge/manifest.csv"
    with manifest.open() as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames
        rows = list(reader)
    target = next(r for r in rows if r["doc_id"] == "KB-COOP-CS-EN")
    target["version"] = "999"
    with manifest.open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    store = Store(PACK).load()
    store.data_dir = tmp_path
    docs = Knowledge(store).extract()
    doc = next(d for d in docs if d["doc_id"] == "KB-COOP-CS-EN")
    assert doc["current"] is False
    assert any(r["issue"] == "metadata_disagreement" for r in store.quality_report)


def test_safety_policy_thresholds_are_source_parsed(knowledge):
    facts = {
        r["key"]: r for r in knowledge.policy_facts if r["policy"] == "spray_safety"
    }
    assert facts["rain_probability_pct"]["value"] == "50"
    assert facts["rain_window_hours"]["value"] == "6"
    assert facts["wind_kmph"]["value"] == "15"
    assert all(
        r["source_file"].endswith("pesticide_safety_policy.md") for r in facts.values()
    )


def test_policy_fact_source_resolves_to_original_file():
    store = Store(PACK).load()
    fact = next(
        r
        for r in store.rows("policy_facts")
        if r["key"] == "cost_cap_rs_per_acre" and r["current"]
    )
    source = store.source("policy_facts", fact)
    assert source["file"] == fact["source_file"]
    assert (PACK / source["file"]).is_file()
    assert source["locator"] == fact["section"]
    count = store._execute("SELECT count(*) FROM derived_policy_facts").fetchone()[0]
    assert count == len(store.rows("policy_facts"))
