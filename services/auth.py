"""Explicit demo authentication, with hashed revocable server sessions."""

import csv
import hashlib
import json
import os
import secrets
import sqlite3
import time
from pathlib import Path

from fastapi import HTTPException

ROOT = Path(__file__).resolve().parents[1]


class Auth:
    def __init__(self, path=None, data_dir=None):
        self.path = Path(path or os.getenv("STATE_DB", str(ROOT / "runtime/state.db")))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.data_dir = Path(
            data_dir or os.getenv("DATA_DIR", str(ROOT / "data/kisanvaani-data-pack"))
        )
        with self.connect() as conn:
            conn.executescript("""
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, identity TEXT, expires REAL);
                CREATE TABLE IF NOT EXISTS ticket_events(id INTEGER PRIMARY KEY AUTOINCREMENT, ticket_id TEXT, author TEXT, event TEXT, body TEXT, created REAL);
                CREATE TABLE IF NOT EXISTS disabled(identity TEXT PRIMARY KEY);
                CREATE TABLE IF NOT EXISTS attempts(client TEXT, at REAL);
                CREATE TABLE IF NOT EXISTS messages(id TEXT PRIMARY KEY, identity TEXT, question TEXT, response TEXT, created REAL);
                CREATE TABLE IF NOT EXISTS tickets(id TEXT PRIMARY KEY, identity TEXT, district TEXT, domain TEXT, reason TEXT, question TEXT, status TEXT, assigned TEXT, version INTEGER, answer TEXT, created REAL);
                CREATE TABLE IF NOT EXISTS replays(identity TEXT, key TEXT, fingerprint TEXT, response TEXT, PRIMARY KEY(identity,key));
            """)
        self.users = {}
        for file, key, default_role in [
            ("farmers.csv", "farmer_id", "farmer"),
            ("staff.csv", "staff_id", None),
        ]:
            with (self.data_dir / "structured" / file).open(
                encoding="utf-8-sig"
            ) as stream:
                for row in csv.DictReader(stream):
                    self.users[row[key]] = {
                        "id": row[key],
                        "role": default_role or row["role"],
                        "district": row.get("district", ""),
                        "domains": row.get("domains", "").split("|")
                        if row.get("domains")
                        else [],
                        "language": row.get("preferred_language")
                        or (row.get("languages", "en").split("|")[0]),
                    }

    def connect(self):
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    def identities(self, include_disabled=False):
        if os.getenv("DEMO_MODE", "true").lower() != "true":
            return []
        with self.connect() as conn:
            disabled = {r[0] for r in conn.execute("SELECT identity FROM disabled")}
        return [
            dict(
                u, **({"enabled": u["id"] not in disabled} if include_disabled else {})
            )
            for u in self.users.values()
            if include_disabled or u["id"] not in disabled
        ]

    def login(self, identity):
        if (
            os.getenv("DEMO_MODE", "true").lower() != "true"
            or not isinstance(identity, str)
            or len(identity) > 16
        ):
            raise HTTPException(401, "Demo login unavailable or identity invalid")
        user = self.users.get(identity)
        with self.connect() as conn:
            disabled = conn.execute(
                "SELECT 1 FROM disabled WHERE identity=?", (identity,)
            ).fetchone()
            if not user or disabled:
                raise HTTPException(401, "Demo login unavailable or identity invalid")
            token = secrets.token_urlsafe(32)
            conn.execute(
                "INSERT INTO sessions VALUES(?,?,?)",
                (self.digest(token), identity, time.time() + 8 * 3600),
            )
        return token, dict(user)

    @staticmethod
    def digest(token):
        return hashlib.sha256(token.encode()).hexdigest()

    def principal(self, token):
        if not token or len(token) > 200:
            raise HTTPException(401, "Please sign in")
        with self.connect() as conn:
            row = conn.execute(
                "SELECT identity,expires FROM sessions WHERE token=?",
                (self.digest(token),),
            ).fetchone()
            if (
                not row
                or row["expires"] <= time.time()
                or conn.execute(
                    "SELECT 1 FROM disabled WHERE identity=?", (row["identity"],)
                ).fetchone()
            ):
                raise HTTPException(401, "Please sign in")
        return dict(self.users[row["identity"]])

    def logout(self, token):
        with self.connect() as conn:
            conn.execute(
                "DELETE FROM sessions WHERE token=?", (self.digest(token or ""),)
            )

    def set_enabled(self, identity, enabled):
        if identity not in self.users:
            raise HTTPException(400, "Unknown demo identity")
        with self.connect() as conn:
            if enabled:
                conn.execute("DELETE FROM disabled WHERE identity=?", (identity,))
            else:
                conn.execute("INSERT OR IGNORE INTO disabled VALUES(?)", (identity,))
                conn.execute("DELETE FROM sessions WHERE identity=?", (identity,))

    def rate_limit(self, client, limit=10):
        now = time.time()
        with self.connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            conn.execute("DELETE FROM attempts WHERE at<?", (now - 60,))
            count = conn.execute(
                "SELECT COUNT(*) FROM attempts WHERE client=?", (client,)
            ).fetchone()[0]
            if count >= limit:
                raise HTTPException(
                    429,
                    "Too many requests; retry in one minute",
                    headers={"Retry-After": "60"},
                )
            conn.execute("INSERT INTO attempts VALUES(?,?)", (client, now))

    def save_message(self, principal, question, response, connection=None):
        response = dict(response)
        response["id"] = secrets.token_hex(12)

        def insert(conn):
            conn.execute(
                "INSERT INTO messages VALUES(?,?,?,?,?)",
                (
                    response["id"],
                    principal["id"],
                    question,
                    json.dumps(response, ensure_ascii=False),
                    time.time(),
                ),
            )

        if connection is not None:
            insert(connection)
        else:
            with self.connect() as conn:
                insert(conn)
        return response

    def history(self, principal):
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT question,response FROM (SELECT question,response,created FROM messages WHERE identity=? ORDER BY created DESC LIMIT 100) ORDER BY created",
                (principal["id"],),
            ).fetchall()
        return [dict(json.loads(r["response"]), question=r["question"]) for r in rows]
