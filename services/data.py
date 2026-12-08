"""Validated source evidence. Evaluation answers are deliberately never ingested."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import sqlite3
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from threading import RLock

NOW = datetime.fromisoformat("2026-12-01T21:30:00+05:30")
PRIVATE = {
    "farmers",
    "orders",
    "storage_bookings",
    "loans",
    "ledger",
    "insurance_claims",
    "subsidy_applications",
}
KEYS = {
    "farmers": "farmer_id",
    "staff": "staff_id",
    "orders": "order_id",
    "loans": "loan_id",
    "ledger": "txn_id",
    "insurance_claims": "claim_id",
    "subsidy_applications": "application_id",
    "storage_bookings": "booking_id",
    "depots": "depot_id",
    "cold_storage": "facility_id",
    "schemes": "scheme_id",
}


class Store:
    def __init__(self, data_dir=None, db_url=None):
        self.data_dir = Path(
            data_dir
            or os.getenv(
                "DATA_DIR",
                Path(__file__).resolve().parents[1] / "data/kisanvaani-data-pack",
            )
        ).resolve()
        self.db_url = db_url or os.getenv("DATABASE_URL", "sqlite:///:memory:")
        self.postgres = self.db_url.startswith(("postgresql://", "postgres://"))
        self._lock = RLock()
        if self.postgres:
            import psycopg

            self.db = psycopg.connect(self.db_url, connect_timeout=10)
            self.db.execute("SELECT pg_advisory_xact_lock(6842374)")
        else:
            self.db = sqlite3.connect(
                self.db_url.removeprefix("sqlite:///"), check_same_thread=False
            )
        self.business_now = NOW
        self.tables = set()
        self.quality_report = []
        self._documents = None
        self._knowledge = None
        self.knowledge_status = {"available": False, "reason": "not initialized"}
        self._execute(
            "CREATE TABLE IF NOT EXISTS source_records (table_name TEXT NOT NULL, row_key TEXT NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(table_name,row_key))"
        )
        self._execute(
            "CREATE TABLE IF NOT EXISTS import_revisions (revision TEXT PRIMARY KEY, imported_at TEXT NOT NULL)"
        )
        if self.postgres:
            self._configure_rls()
        self.db.commit()

    def _configure_rls(self):
        # The importer account provisions the reader role; request reads explicitly
        # switch to this non-bypass role before fetching any private payloads.
        self._execute("""DO $$ BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='kv_reader') THEN
                CREATE ROLE kv_reader NOLOGIN NOSUPERUSER NOBYPASSRLS NOINHERIT;
            END IF;
        END $$""")
        self._execute("ALTER ROLE kv_reader NOLOGIN NOSUPERUSER NOBYPASSRLS NOINHERIT")
        self._execute("GRANT kv_reader TO CURRENT_USER")
        self._execute("GRANT USAGE ON SCHEMA public TO kv_reader")
        self._execute("GRANT SELECT ON source_records TO kv_reader")
        self._execute("ALTER TABLE source_records ENABLE ROW LEVEL SECURITY")
        self._execute("ALTER TABLE source_records FORCE ROW LEVEL SECURITY")
        self._execute(
            "DROP POLICY IF EXISTS source_record_reader_scope ON source_records"
        )
        self._execute("""CREATE POLICY source_record_reader_scope ON source_records
            FOR SELECT TO kv_reader USING (
                table_name NOT IN ('farmers','orders','storage_bookings','loans','ledger','insurance_claims','subsidy_applications')
                OR (payload::jsonb->>'farmer_id') = ANY(
                    string_to_array(current_setting('app.allowed_ids', true), ',')
                )
            )""")

    def _execute(self, sql, params=()):
        if self.postgres:
            sql = sql.replace("?", "%s")
        return self.db.execute(sql, params)

    def load(self):
        files = sorted((self.data_dir / "structured").glob("*.csv"))
        if len(files) != 17:
            raise ValueError("Expected the complete 17-table assignment pack")
        revision = hashlib.sha256(b"".join(f.read_bytes() for f in files)).hexdigest()
        staged = []
        quality = []
        counts = {}
        for path in files:
            records = list(csv.DictReader(path.open(encoding="utf-8-sig")))
            counts[path.stem] = len(records)
            seen = set()
            for index, raw in enumerate(records, 2):
                row = {
                    k: (v.strip() if v and v.strip() else None) for k, v in raw.items()
                }
                key = row.get(KEYS.get(path.stem, "")) or str(index)
                if path.stem == "mandi_prices":
                    key = "|".join(
                        str(row[k]) for k in ("date", "mandi", "commodity", "variety")
                    )
                elif path.stem == "depot_inventory":
                    key = f"{row['depot_id']}|{row['item_id']}"
                if key in seen:
                    quality.append(
                        {"file": path.name, "locator": key, "issue": "duplicate_key"}
                    )
                    continue
                seen.add(key)
                issue = (
                    "missing_identifier"
                    if path.stem in KEYS and not row.get(KEYS[path.stem])
                    else self._invalid(row)
                )
                if issue:
                    quality.append({"file": path.name, "locator": key, "issue": issue})
                    continue
                if (
                    path.stem == "orders"
                    and row.get("delivered_on")
                    and row["delivered_on"] > NOW.date().isoformat()
                ):
                    row["_inconsistent"] = "future_delivery"
                    quality.append(
                        {"file": path.name, "locator": key, "issue": "future_delivery"}
                    )
                staged.append(
                    (path.stem, str(key), json.dumps(row, ensure_ascii=False))
                )
        references = {
            "farmer_id": ("farmers", "farmer_id"),
            "field_officer_id": ("staff", "staff_id"),
            "depot_id": ("depots", "depot_id"),
            "facility_id": ("cold_storage", "facility_id"),
            "scheme_id": ("schemes", "scheme_id"),
        }
        lookup = {
            name: {
                json.loads(payload).get(field)
                for table, _, payload in staged
                if table == name
            }
            for name, field in references.values()
        }
        valid_staged = []
        for table, key, payload in staged:
            row = json.loads(payload)
            broken = any(
                field in row
                and row[field] is not None
                and table != target
                and row[field] not in lookup[target]
                for field, (target, _) in references.items()
            )
            if broken:
                quality.append(
                    {
                        "file": table + ".csv",
                        "locator": key,
                        "issue": "invalid_reference",
                    }
                )
            else:
                valid_staged.append((table, key, payload))
        staged = valid_staged
        quality.append(
            {
                "file": "staff.csv",
                "locator": "row_count",
                "issue": "prose_count_mismatch",
                "actual": counts["staff"],
                "documented": 14,
            }
        )
        with self._lock:
            try:
                # A transaction and a transaction-scoped lock serialize import publication.
                if self.postgres:
                    self._execute("SELECT pg_advisory_xact_lock(6842371)")
                self._execute("DELETE FROM source_records")
                for record in staged:
                    self._execute(
                        "INSERT INTO source_records(table_name,row_key,payload) VALUES(?,?,?)",
                        record,
                    )
                self._execute("DELETE FROM import_revisions")
                self._execute(
                    "INSERT INTO import_revisions VALUES(?,?)",
                    (revision, NOW.isoformat()),
                )
                self.db.commit()
            except Exception:
                self.db.rollback()
                raise
        self.tables = set(counts)
        self.quality_report = quality
        self.counts = counts
        self.revision = revision
        return self

    @staticmethod
    def _invalid(row):
        for key, value in row.items():
            if value is None:
                continue
            if key in {
                "date",
                "member_since",
                "ordered_on",
                "expected_delivery",
                "delivered_on",
                "next_due_date",
                "paid_on",
                "applied_on",
                "loss_reported_on",
                "from_date",
                "to_date",
                "next_restock_date",
            }:
                try:
                    datetime.fromisoformat(value)
                except ValueError:
                    return "invalid_date"
        numeric_fields = {
            "land_acres",
            "min_price",
            "max_price",
            "modal_price",
            "arrivals_tonnes",
            "qty_available",
            "price_rs_per_unit",
            "capacity_quintal",
            "free_quintal",
            "rate_rs_per_quintal_per_month",
            "min_booking_quintal",
            "qty",
            "amount_rs",
            "quantity_quintal",
            "amount_due_rs",
            "sanctioned_limit_rs",
            "outstanding_rs",
            "interest_rate_pct",
            "prompt_repayment_rate_pct",
            "next_due_amount_rs",
            "days_overdue",
            "member_account_balance_rs",
            "sum_insured_rs",
            "assessed_loss_pct",
            "approved_amount_rs",
            "subsidy_rs",
            "area_acres",
            "msp_rs_per_quintal",
            "coop_procurement_rate_rs_per_quintal",
            "max_dose_per_acre",
            "water_litres_per_acre",
            "pre_harvest_interval_days",
            "max_sprays_per_season",
            "do_not_spray_if_rain_within_hours",
        }
        try:
            for key in numeric_fields & row.keys():
                if row[key] is not None and not Decimal(row[key]).is_finite():
                    return "invalid_numeric_value"
        except InvalidOperation:
            return "invalid_numeric_value"
        try:
            if "modal_price" in row and not float(row["min_price"]) <= float(
                row["modal_price"]
            ) <= float(row["max_price"]):
                return "invalid_price_bounds"
            for key in (
                "qty_available",
                "price_rs_per_unit",
                "land_acres",
                "max_dose_per_acre",
                "free_quintal",
                "capacity_quintal",
            ):
                if row.get(key) is not None and float(row[key]) < 0:
                    return "invalid_nonnegative_number"
        except (TypeError, ValueError):
            return "invalid_numeric_value"
        return None

    def _raw(self, table):
        with self._lock:
            try:
                result = [
                    json.loads(r[0])
                    for r in self._execute(
                        "SELECT payload FROM source_records WHERE table_name=? ORDER BY row_key",
                        (table,),
                    ).fetchall()
                ]
                # Psycopg starts a transaction even for SELECT. Release its table
                # lock before another service initializes or restarts.
                if self.postgres:
                    self.db.commit()
                return result
            except Exception:
                if self.postgres:
                    self.db.rollback()
                raise

    def rows(self, table, principal=None, farmer_id=None):
        if table == "policy_facts":
            self.ensure_documents()
            with self._lock:
                return [
                    json.loads(r[0])
                    for r in self._execute(
                        "SELECT payload FROM derived_policy_facts ORDER BY fact_id"
                    ).fetchall()
                ]
        if table not in self.tables:
            raise ValueError("Unknown source table")
        if table not in PRIVATE:
            return self._raw(table)
        allowed = self._allowed_farmer_ids(principal)
        if farmer_id:
            allowed &= {farmer_id}
        if not allowed:
            return []
        if self.postgres:
            return self._scoped_postgres_rows(table, allowed)
        return [row for row in self._raw(table) if row.get("farmer_id") in allowed]

    def _allowed_farmer_ids(self, principal):
        if not principal:
            return set()
        identity = principal.get("id")
        role = principal.get("role")
        if role == "farmer":
            return {
                row["farmer_id"]
                for row in self._raw("farmers")
                if row["farmer_id"] == identity
            }
        if role == "field_officer":
            officer = next(
                (
                    row
                    for row in self._raw("staff")
                    if row["staff_id"] == identity and row["role"] == "field_officer"
                ),
                None,
            )
            if officer:
                return {
                    row["farmer_id"]
                    for row in self._raw("farmers")
                    if row["district"] == officer["district"]
                }
        return set()

    def _scoped_postgres_rows(self, table, allowed):
        with self._lock:
            try:
                self._execute("SET LOCAL ROLE kv_reader")
                self._execute(
                    "SELECT set_config('app.allowed_ids', ?, true)",
                    (",".join(sorted(allowed)),),
                )
                rows = self._execute(
                    "SELECT payload FROM source_records WHERE table_name=? ORDER BY row_key",
                    (table,),
                ).fetchall()
                result = [json.loads(row[0]) for row in rows]
            except Exception:
                self.db.rollback()
                raise
            finally:
                # Transaction-local permissions/settings never survive a request,
                # including an aborted statement or a reused connection.
                self._execute("RESET ROLE")
                self._execute("SELECT set_config('app.allowed_ids', '', true)")
                self.db.commit()
            return result

    def can_reference(self, question, principal):
        allowed = {r["farmer_id"] for r in self.rows("farmers", principal)}
        normalized = question.casefold()
        skeleton = self._name_skeleton(question)
        for row in self._raw("farmers"):
            referenced = (
                row["farmer_id"].casefold() in normalized
                or row["name"].casefold() in normalized
                or self._name_skeleton(row["name"]) in skeleton
            )
            if referenced and row["farmer_id"] not in allowed:
                return False
        return True

    @staticmethod
    def _name_skeleton(text):
        # Conservative full-name comparison for Devanagari/romanised references;
        # this is a preflight denial aid, never an authorization grant.
        transliteration = dict(
            zip(
                "कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ",
                [
                    "k",
                    "kh",
                    "g",
                    "gh",
                    "n",
                    "ch",
                    "chh",
                    "j",
                    "jh",
                    "n",
                    "t",
                    "th",
                    "d",
                    "dh",
                    "n",
                    "t",
                    "th",
                    "d",
                    "dh",
                    "n",
                    "p",
                    "ph",
                    "b",
                    "bh",
                    "m",
                    "y",
                    "r",
                    "l",
                    "v",
                    "sh",
                    "sh",
                    "s",
                    "h",
                    "l",
                ],
                strict=True,
            )
        )
        value = "".join(transliteration.get(c, c) for c in text.casefold())
        value = re.sub("[aeiouाॅॉिीुूृेैोौअआइईउऊऋएऐओऔंँः्]", "", value)
        value = re.sub("[^a-z0-9 ]", "", value)
        return " ".join(value.split())

    def source(self, table, row=None):
        row = row or {}
        if table == "policy_facts" and row.get("source_file"):
            return {
                "file": row["source_file"],
                "title": "Validated derived policy fact",
                "date": row.get("effective_from"),
                "locator": row.get("section"),
                "fact_id": row.get("fact_id"),
            }
        locator = row.get(KEYS.get(table, ""), row.get("date", "table"))
        return {
            "file": f"structured/{table}.csv",
            "title": table.replace("_", " ").title(),
            "date": row.get("date")
            or row.get("last_updated")
            or NOW.date().isoformat(),
            "locator": locator,
        }

    def weather(self, district):
        path = (
            self.data_dir
            / "feeds/weather"
            / (re.sub("[^a-z]", "", district.casefold()) + ".json")
        )
        if not path.is_file():
            return {
                "available": False,
                "fresh": False,
                "reason": "district forecast unavailable",
            }
        data = json.loads(path.read_text())
        expiry = datetime.fromisoformat(data["fetched_at"]) + timedelta(
            minutes=data["cache_ttl_minutes"]
        )
        data.update(
            available=True,
            fresh=NOW < expiry,
            freshness="fresh" if NOW < expiry else "stale",
            expires_at=expiry.isoformat(),
            as_of=NOW.isoformat(),
        )
        return data

    def prices_feed(self):
        data = json.loads((self.data_dir / "feeds/prices_latest.json").read_text())
        prices = self.rows("mandi_prices")
        for row in data["records"]:
            row["fresh"] = row["date"] == NOW.date().isoformat()
            row["freshness"] = "fresh" if row["fresh"] else "stale"
            matching = [
                r
                for r in prices
                if all(r[k] == str(row[k]) for k in ("date", "mandi", "commodity"))
            ]
            row["conflict"] = any(
                float(r["modal_price"]) != float(row["modal_price"]) for r in matching
            )
        return data

    def ensure_documents(self):
        if self._documents is None:
            from services.knowledge import Knowledge

            with self._lock:
                if self._documents is None:
                    self._knowledge = Knowledge(self)
                    self._documents = self._knowledge.extract()
        return self._documents

    @property
    def documents(self):
        return self.ensure_documents()

    def search(self, query, historical=False, limit=5):
        self.ensure_documents()
        return self._knowledge.search(query, historical, limit)
