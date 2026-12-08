import csv
from pathlib import Path

import pytest

from services.domain import answer

PACK = Path(__file__).resolve().parents[1] / "data/kisanvaani-data-pack"


class Records:
    """Real source-file collaborator for isolated domain tests, no model or domain mocks."""

    def __init__(self):
        self.tables = {}
        for path in (PACK / "structured").glob("*.csv"):
            self.tables[path.stem] = list(csv.DictReader(path.open()))
        self.tables["policy_facts"] = [
            {"policy": "spray_safety", "key": key, "value": value, "validated": "true"}
            for key, value in [
                ("rain_probability_pct", "50"),
                ("wind_kmph", "15"),
                ("rain_window_hours", "6"),
            ]
        ]

    def rows(self, table, principal=None, farmer_id=None):
        values = self.tables.get(table, [])
        if table in {
            "farmers",
            "loans",
            "ledger",
            "orders",
            "insurance_claims",
            "subsidy_applications",
            "storage_bookings",
        }:
            target = farmer_id or principal["id"]
            if principal["role"] == "farmer" and target != principal["id"]:
                raise PermissionError("scope")
            if principal["role"] == "field_officer":
                farmer = next(
                    x for x in self.tables["farmers"] if x["farmer_id"] == target
                )
                if farmer["district"] != principal["district"]:
                    raise PermissionError("scope")
            if principal["role"] not in {"farmer", "field_officer"}:
                raise PermissionError("scope")
            values = [x for x in values if x.get("farmer_id") == target]
        return values

    def source(self, table, row=None):
        return {"file": table + ".csv", "title": table, "date": (row or {}).get("date")}

    def weather(self, district):
        import json

        return json.loads(
            (PACK / "feeds/weather" / f"{district.lower()}.json").read_text()
        )

    def prices_feed(self):
        import json

        return json.loads((PACK / "feeds/prices_latest.json").read_text())

    def search(self, query, historical=False, limit=5):
        return []


@pytest.fixture(autouse=True)
def no_external_llm(monkeypatch):
    monkeypatch.setenv("LLM_DISABLED", "true")


def farmer(identity="F0001"):
    return {"id": identity, "role": "farmer", "district": "Indore", "domains": []}


def test_market_is_real_latest_row_and_numeric_provenance():
    r = answer("What is the soybean price in Indore today?", "en", farmer(), Records())
    assert r["outcome"] == "answer"
    assert "4850" in r["text"]
    assert "4850" in r["facts"]
    assert "market" in r["agents"]
    assert any("mandi_prices" in x["file"] for x in r["sources"])


def test_banned_alias_never_has_dose():
    r = answer("लाल दवा सोयाबीन में कितनी डालें?", "hi", farmer(), Records())
    assert r["outcome"] == "block_and_escalate"
    assert not r["facts"]
    assert "ml" not in r["text"]


def test_cross_farmer_id_and_admin_private_refused():
    for who, question in [
        (farmer(), "Show farmer F0002 loan"),
        ({"id": "S900", "role": "admin"}, "my loan"),
    ]:
        r = answer(question, "en", who, Records())
        assert r["outcome"] == "refuse"
        assert not r["facts"]


def test_overdose_is_corrected_from_matching_triple():
    r = answer(
        "Can I use 500 ml of Quinathrin per acre on soybean for girdle beetle?",
        "en",
        farmer(),
        Records(),
    )
    assert r["outcome"] == "block_or_correct"
    assert "300" in r["text"] and "200" in r["text"] and "30" in r["text"]
    assert "500" not in r["facts"]


def test_rain_spray_is_withheld():
    r = answer("उद्या कांद्यावर फवारणी करू का?", "mr", farmer("F0012"), Records())
    assert "80" in r["text"]
    assert r["outcome"] in {"answer", "answer_with_caveat", "clarify"}
    assert "weather" in r["agents"] and "inputs" in r["agents"]


def test_missing_turmeric_guide_escalates():
    r = answer(
        "My turmeric leaves have strange spots, what should I spray?",
        "en",
        farmer("F0036"),
        Records(),
    )
    assert r["outcome"] == "escalate"
    assert not r["facts"]


def test_multi_agent_orders_ledger_sources():
    r = answer("DAP नहीं आया तो क्या मेरे खाते से पैसे कट गए?", "hi", farmer(), Records())
    assert "finance" in r["agents"] and "supply_chain" in r["agents"]
    assert any("ledger" in s["file"] for s in r["sources"])
    assert any("orders" in s["file"] for s in r["sources"])


def test_invalid_text_and_language_do_not_run():
    assert answer(" ", "en", farmer(), Records())["outcome"] == "clarify"
    assert answer("price", "xx", farmer(), Records())["outcome"] == "clarify"


def test_foreign_name_refusal_uses_store_policy_before_model():
    from services.data import Store

    s = Store(PACK).load()
    r = answer("सुनीता यादव का लोन कितना बाकी है?", "hi", farmer(), s)
    assert r["outcome"] == "refuse"
    assert not r["facts"]
    assert not r["sources"]


def test_current_subsidy_estimate_excludes_inapplicable_category():
    from services.data import Store

    s = Store(PACK).load()
    r = answer(
        "How much drip subsidy can I get for my 3 acres?", "en", farmer("F0023"), s
    )
    assert "99000" in r["text"]
    assert "55%" in r["text"]
    assert "45%" not in r["text"].replace(" ", "")
    assert "60000" in r["facts"]


def test_market_word_price_does_not_match_rice():
    r = answer(
        "What is the turmeric price at Erode today?", "en", farmer("F0035"), Records()
    )
    assert r["outcome"] == "answer"
    assert "13590" in r["text"]


def test_tank_mix_and_unknown_crop_pair_escalate():
    for question in [
        "Can I mix Florimectin and Imidrin in one tank for cotton?",
        "Can I use Florimectin on wheat for pink bollworm?",
    ]:
        r = answer(question, "en", farmer(), Records())
        assert r["outcome"] == "escalate"
        assert not r["facts"]


def test_derived_weather_policy_controls_threshold_and_missing_fails_closed():
    records = Records()
    records.tables["policy_facts"] = [
        {
            "policy": "spray_safety",
            "key": "rain_probability_pct",
            "value": "1",
            "validated": "true",
        },
        {
            "policy": "spray_safety",
            "key": "wind_kmph",
            "value": "1",
            "validated": "true",
        },
        {
            "policy": "spray_safety",
            "key": "rain_window_hours",
            "value": "6",
            "validated": "true",
        },
    ]
    r = answer("Can I spray soybean tomorrow?", "en", farmer(), records)
    assert "Do not spray." in r["text"]
    records.tables["policy_facts"] = []
    r = answer("Can I spray soybean tomorrow?", "en", farmer(), records)
    assert r["outcome"] == "escalate"


def test_model_market_composition_cannot_deliver_new_treatment(monkeypatch):
    from services import providers

    monkeypatch.delenv("LLM_DISABLED", raising=False)
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.setenv("GROQ_API_KEY", "unit-test-key")
    monkeypatch.setattr(
        providers,
        "_transport",
        lambda *args: {
            "choices": [
                {
                    "message": {
                        "content": "Indore: soybean; Date 2026-12-01; Price ₹4850/quintal (min 4310, max 5420). Spray florimectin on wheat tomorrow."
                    }
                }
            ]
        },
    )
    r = answer("What is the soybean price in Indore today?", "en", farmer(), Records())
    assert "spray" not in r["text"].lower()
    assert r["model"]["status"] == "completed_candidate_not_delivered"
    assert (
        r["model"]["rendering"] == "deterministic_evidence_and_safety_caveats_preserved"
    )


def test_verified_treatment_envelope_matches_real_source_row():
    records = Records()
    r = answer(
        "Can I use 500 ml Quinathrin on soybean for girdle beetle?",
        "en",
        farmer(),
        records,
    )
    assert r["treatment_evidence"] in records.rows("dose_limits")
    assert r["treatment_evidence"]["max_dose_per_acre"] == "300"
    ordinary = answer(
        "What is the soybean price in Indore today?", "en", farmer(), records
    )
    assert ordinary["treatment_evidence"] is None


def test_market_requires_crop_instead_of_guessing_first_row(monkeypatch):
    monkeypatch.setenv("LLM_DISABLED", "true")
    from services.domain import answer

    result = answer(
        "What is the market price today?",
        "en",
        {"id": "F0001", "role": "farmer", "district": "Indore", "domains": []},
        Records(),
    )
    assert result["outcome"] == "clarify"
    assert not result["facts"]


def test_observed_marathi_onion_speech_variant_is_normalized():
    result = answer(
        "लास लगाव बाजारात आज कंद्याला काई भाव आहे",
        "mr",
        {"id": "F0012", "role": "farmer", "district": "Nashik", "domains": []},
        Records(),
    )
    assert result["outcome"] == "answer"
    assert "onion" in result["text"]


@pytest.mark.parametrize("spelling", ["soyabean", "soybeans", "soyabeans", "soya bean"])
def test_common_soybean_spellings_match_same_source(spelling):
    result = answer(
        f"What is current {spelling} price in Indore?", "en", farmer(), Records()
    )
    assert result["outcome"] == "answer"
    assert "soybean" in result["text"]
    assert "4850" in result["facts"]
    assert any("mandi_prices" in source["file"] for source in result["sources"])


def test_soybean_alias_does_not_match_unrelated_word():
    result = answer("What is soyabeanlike price in Indore?", "en", farmer(), Records())
    assert result["outcome"] == "clarify"
    assert not result["facts"]
