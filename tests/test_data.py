from pathlib import Path

import pytest

from services.data import Store

PACK = Path(__file__).resolve().parents[1] / "data/kisanvaani-data-pack"


@pytest.fixture
def store(tmp_path):
    return Store(PACK, "sqlite:///" + str(tmp_path / "records.db")).load()


def test_load_counts_and_idempotence(store):
    assert len(store.rows("mandi_prices")) == 364
    assert len(store.rows("staff")) == 13
    store.load()
    assert len(store.rows("mandi_prices")) == 364
    assert "eval" not in store.tables


def test_private_rows_scope(store):
    assert store.rows("loans") == []
    farmer = {"id": "F0001", "role": "farmer", "district": "Indore", "domains": []}
    assert all(r["farmer_id"] == "F0001" for r in store.rows("loans", farmer))
    assert store.rows("loans", farmer, "F0002") == []
    assert (
        store.rows(
            "loans",
            {"id": "S001", "role": "field_officer", "district": "Indore"},
            "F0023",
        )
        == []
    )
    assert (
        store.rows(
            "loans",
            {"id": "S005", "role": "field_officer", "district": "Warangal"},
            "F0023",
        )[0]["farmer_id"]
        == "F0023"
    )
    for role in ["expert", "admin"]:
        assert store.rows("loans", {"id": "S900", "role": role}) == []


def test_nulls_future_delivery_and_provenance(store):
    farmer = {"id": "F0023", "role": "farmer"}
    assert store.rows("subsidy_applications", farmer)[0]["subsidy_rs"] is None
    future = [r for r in store.quality_report if r["issue"] == "future_delivery"]
    assert {r["locator"] for r in future} == {"O00012", "O00046", "O00061", "O00065"}
    source = store.source("loans", {"loan_id": "L001", "next_due_date": "2026-12-15"})
    assert source["file"] == "structured/loans.csv"
    assert source["locator"] == "L001"


def test_feed_dates_and_conflict(store):
    weather = store.weather("Nashik")
    assert weather["fresh"] is True
    assert weather["forecast"][0]["rain_probability_pct"] == 80
    assert store.weather("unknown")["available"] is False
    feed = store.prices_feed()
    stale = next(r for r in feed["records"] if r["commodity"] == "groundnut")
    assert stale["date"] == "2026-11-24"
    assert stale["fresh"] is False
    assert stale["conflict"] is True


def test_reject_unknown_table_and_bad_feed(store):
    with pytest.raises(ValueError):
        store.rows("loans; DROP TABLE source_records")
    assert store.business_now.isoformat() == "2026-12-01T21:30:00+05:30"


def test_foreign_name_reference_checks_do_not_expose_rows(store):
    farmer = {"id": "F0001", "role": "farmer"}
    assert store.can_reference("सुनीता यादव का लोन कितना है?", farmer) is False
    assert store.can_reference("Sunita Yadav loan amount?", farmer) is False
    assert store.can_reference("मेरा लोन कितना है?", farmer) is True


def test_invalid_references_and_identifiers_quarantined(tmp_path):
    import csv
    import shutil

    shutil.copytree(PACK / "structured", tmp_path / "structured")
    path = tmp_path / "structured/farmers.csv"
    with path.open() as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames
        rows = list(reader)
    rows[0]["field_officer_id"] = "S99999"
    rows[1]["farmer_id"] = ""
    with path.open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    result = Store(tmp_path).load()
    assert any(r["issue"] == "invalid_reference" for r in result.quality_report)
    assert any(r["issue"] == "missing_identifier" for r in result.quality_report)


@pytest.mark.parametrize("invalid", ["not-a-number", "NaN", "Infinity"])
def test_malformed_private_money_is_quarantined(tmp_path, invalid):
    import csv
    import shutil

    shutil.copytree(PACK / "structured", tmp_path / "structured")
    path = tmp_path / "structured/loans.csv"
    with path.open() as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames
        rows = list(reader)
    bad_id = rows[0]["loan_id"]
    rows[0]["outstanding_rs"] = invalid
    with path.open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    result = Store(tmp_path).load()
    assert any(
        r["issue"] == "invalid_numeric_value" and r["locator"] == bad_id
        for r in result.quality_report
    )


def test_canonical_identity_district_cannot_be_forged(store):
    forged_officer = {"id": "S001", "role": "field_officer", "district": "Warangal"}
    assert store.rows("loans", forged_officer, "F0023") == []
    forged_role = {"id": "F0001", "role": "field_officer", "district": "Warangal"}
    assert store.rows("loans", forged_role, "F0023") == []


def assert_postgres_rls(store):
    """Real-DB integration assertion; invoke explicitly with a PostgreSQL Store.

    The ordinary SQLite suite does not pretend to exercise PostgreSQL policies.
    """
    assert store.postgres
    assert store._execute(
        "SELECT relrowsecurity,relforcerowsecurity FROM pg_class WHERE oid='source_records'::regclass"
    ).fetchone() == (True, True)
    assert store._execute(
        "SELECT rolcanlogin,rolsuper,rolbypassrls FROM pg_roles WHERE rolname='kv_reader'"
    ).fetchone() == (False, False, False)
    store.db.commit()
    store._execute("SET LOCAL ROLE kv_reader")
    visible = {
        r[0]
        for r in store._execute(
            "SELECT DISTINCT table_name FROM source_records"
        ).fetchall()
    }
    assert not visible & {
        "farmers",
        "orders",
        "loans",
        "ledger",
        "insurance_claims",
        "subsidy_applications",
        "storage_bookings",
    }
    store._execute("SELECT set_config('app.allowed_ids', ?, true)", ("F0001",))
    direct = store._execute(
        "SELECT payload::jsonb->>'farmer_id' FROM source_records WHERE table_name='loans'"
    ).fetchall()
    assert direct and {row[0] for row in direct} == {"F0001"}
    store.db.rollback()
    assert {
        r["farmer_id"] for r in store.rows("loans", {"id": "F0001", "role": "farmer"})
    } == {"F0001"}
    assert (
        store.rows(
            "loans",
            {"id": "S001", "role": "field_officer", "district": "Warangal"},
            "F0023",
        )
        == []
    )
    assert store.rows(
        "loans", {"id": "S005", "role": "field_officer", "district": "Indore"}, "F0023"
    )
    for principal in [
        {"id": "S900", "role": "admin"},
        {"id": "S103", "role": "expert"},
    ]:
        assert store.rows("loans", principal) == []
    store._execute("SET LOCAL ROLE kv_reader")
    assert (
        store._execute(
            "SELECT count(*) FROM source_records WHERE table_name='loans'"
        ).fetchone()[0]
        == 0
    )
    store.db.rollback()
    original = store._execute

    def fail_private_read(sql, params=()):
        if sql.startswith(
            "SELECT payload FROM source_records WHERE table_name="
        ) and params == ("loans",):
            return original("SELECT nonexistent_rls_test_column FROM source_records")
        return original(sql, params)

    import psycopg

    store._execute = fail_private_read
    try:
        with pytest.raises(psycopg.errors.UndefinedColumn):
            store.rows("loans", {"id": "F0001", "role": "farmer"})
    finally:
        store._execute = original
    assert store._execute("SELECT current_user=session_user").fetchone()[0] is True
    store._execute("SET LOCAL ROLE kv_reader")
    assert (
        store._execute(
            "SELECT count(*) FROM source_records WHERE table_name='loans'"
        ).fetchone()[0]
        == 0
    )
    store.db.rollback()
    assert {
        r["farmer_id"] for r in store.rows("loans", {"id": "F0023", "role": "farmer"})
    } == {"F0023"}


def assert_postgres_public_reads_end_transaction(store):
    """Real PostgreSQL check: public reads must not block service initialization."""
    from psycopg.pq import TransactionStatus

    assert store.postgres
    assert store.rows("mandi_prices")
    assert store.db.info.transaction_status == TransactionStatus.IDLE
