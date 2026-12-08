"""Public gateway: sessions, authorization, final gate and durable expert workflow."""

import hashlib
import json
import logging
import os
import secrets
import sqlite3
import threading
import time
import uuid
from contextlib import asynccontextmanager
from urllib.parse import urlparse

import httpx
from fastapi import (
    Depends,
    FastAPI,
    File,
    Form,
    Header,
    HTTPException,
    Request,
    Response,
    UploadFile,
)
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from services.auth import Auth
from services.safety import check
from services.security import internal_token

LANGUAGES = {"en", "hi", "mr", "te", "ta", "hi-en"}
HANDOFF = {
    "en": "I could not verify that answer. I have sent your question to an expert. Your field officer can help with the next step.",
    "hi": "इस उत्तर की पुष्टि नहीं हुई। आपका सवाल विशेषज्ञ को भेज दिया है। अगले कदम के लिए अपने क्षेत्र अधिकारी से बात करें।",
    "mr": "या उत्तराची खात्री झाली नाही. तुमचा प्रश्न तज्ज्ञाकडे पाठवला आहे. पुढील मदतीसाठी क्षेत्र अधिकाऱ्याशी बोला.",
    "te": "ఈ సమాధానాన్ని నిర్ధారించలేకపోయాను. మీ ప్రశ్నను నిపుణుడికి పంపాను. తదుపరి సహాయం కోసం క్షేత్ర అధికారిని సంప్రదించండి.",
    "ta": "இந்த பதிலை உறுதிப்படுத்த முடியவில்லை. உங்கள் கேள்வி நிபுணருக்கு அனுப்பப்பட்டது. அடுத்த உதவிக்கு கள அலுவலரை அணுகவும்.",
}
REPLY_OPTIONS = {
    "en": [
        "An expert will review the crop.",
        "Please contact your field officer for an in-person review.",
        "Please upload a clearer photo of the affected leaves.",
        "Please visit the cooperative office with your documents.",
        "Do not spray until an expert has reviewed the crop.",
    ],
    "hi": [
        "कृपया अपने क्षेत्र अधिकारी से खेत में जाँच के लिए संपर्क करें।",
        "कृपया प्रभावित पत्तियों की साफ तस्वीर भेजें।",
        "कृपया अपने दस्तावेज़ लेकर सहकारी कार्यालय जाएँ।",
        "विशेषज्ञ की जाँच होने तक छिड़काव न करें।",
    ],
    "mr": [
        "कृपया क्षेत्र अधिकाऱ्याशी प्रत्यक्ष पाहणीसाठी संपर्क करा.",
        "कृपया प्रभावित पानांचा स्पष्ट फोटो पाठवा.",
        "कृपया कागदपत्रांसह सहकारी कार्यालयात जा.",
        "तज्ज्ञांची पाहणी होईपर्यंत फवारणी करू नका.",
    ],
}
REPLY_OPTIONS["te"] = [
    "దయచేసి క్షేత్ర అధికారిని ప్రత్యక్ష పరిశీలన కోసం సంప్రదించండి.",
    "దయచేసి ప్రభావిత ఆకుల స్పష్టమైన ఫోటో పంపండి.",
    "నిపుణుడు పరిశీలించే వరకు పిచికారీ చేయవద్దు.",
]
REPLY_OPTIONS["ta"] = [
    "நேரடி ஆய்வுக்கு கள அலுவலரை அணுகவும்.",
    "பாதிக்கப்பட்ட இலைகளின் தெளிவான படத்தை அனுப்பவும்.",
    "நிபுணர் ஆய்வு செய்யும் வரை தெளிக்க வேண்டாம்.",
]
log = logging.getLogger("kisanvaani")


class Login(BaseModel):
    model_config = ConfigDict(extra="forbid")
    identity: str = Field(min_length=1, max_length=16)


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=4000)
    language: str = "en"
    target_farmer_id: str | None = Field(default=None, max_length=16)


class Reply(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    version: int = Field(ge=0)


class Speak(BaseModel):
    message_id: str


class Enabled(BaseModel):
    enabled: bool


def create_app(auth=None, store=None, answer_fn=None):
    holder = {"auth": auth, "store": store}
    locks = [threading.Lock() for _ in range(64)]

    def state():
        if holder["auth"] is None:
            holder["auth"] = Auth()
        if holder["store"] is None:
            from services.data import Store

            holder["store"] = Store().load()
        return holder["auth"], holder["store"]

    @asynccontextmanager
    async def lifespan(app):
        state()
        yield

    app = FastAPI(title="KisanVaani gateway", lifespan=lifespan)

    @app.middleware("http")
    async def boundaries(request, call_next):
        rid = uuid.uuid4().hex
        request.state.request_id = rid
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            origin = request.headers.get("origin")
            if origin and urlparse(origin).netloc != request.headers.get("host"):
                return JSONResponse(
                    {
                        "detail": "Use the application from the same origin",
                        "request_id": rid,
                    },
                    status_code=403,
                )
        try:
            response = await call_next(request)
        except (httpx.HTTPError, sqlite3.Error):
            log.error(
                json.dumps(
                    {
                        "event": "dependency_error",
                        "request_id": rid,
                        "outcome": "unavailable",
                    }
                )
            )
            return JSONResponse(
                {
                    "detail": "A service is unavailable. Please retry.",
                    "request_id": rid,
                },
                status_code=503,
            )
        response.headers["X-Request-ID"] = rid
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    def principal(request: Request):
        return state()[0].principal(request.cookies.get("kv_session"))

    def admin(p=Depends(principal)):
        if p["role"] != "admin":
            raise HTTPException(403, "Administrator access required")
        return p

    @app.get("/api/health")
    def health():
        _, s = state()
        from services.providers import LanguageModel

        llm = LanguageModel().configuration()
        return {
            "llm_configuration": llm,
            "status": "ok",
            "dataset_time": "2026-12-01T21:30:00+05:30",
            "demo": True,
            "capabilities": {
                "text": "available",
                "speech": "configured",
                "photo": "configured",
                "llm": llm["provider"],
                "knowledge": "configured",
            },
            "data_quality": len(s.quality_report)
            if isinstance(s.quality_report, list)
            else s.quality_report,
        }

    @app.get("/api/identities")
    def identities():
        return {"identities": state()[0].identities()}

    @app.post("/api/login")
    def login(body: Login, request: Request, response: Response):
        a, _ = state()
        a.rate_limit(request.client.host if request.client else "local")
        token, p = a.login(body.identity)
        response.set_cookie(
            "kv_session",
            token,
            httponly=True,
            samesite="lax",
            secure=os.getenv("COOKIE_SECURE", "false") == "true",
            max_age=8 * 3600,
        )
        return {"principal": p, "demo": True}

    @app.get("/api/me")
    def me(p=Depends(principal)):
        return {"principal": p}

    @app.post("/api/logout")
    def logout(request: Request, response: Response):
        state()[0].logout(request.cookies.get("kv_session"))
        response.delete_cookie("kv_session")
        return {"ok": True}

    def ticket_visible(row, p, metadata=False):
        if p["role"] == "farmer":
            return row["identity"] == p["id"]
        if p["role"] == "field_officer":
            return row["district"] == p["district"]
        if p["role"] == "expert":
            return row["domain"] in p["domains"] and (
                row["assigned"] == p["id"] or (metadata and not row["assigned"])
            )
        return False

    def persist_result(p, question, result, rid, connection=None):
        a, s = state()
        result = dict(result)
        result["request_id"] = rid
        final = check(
            result.get("text", ""), question, s, result.get("facts", []), context=result
        )
        if not final["allowed"]:
            result.update(
                text=HANDOFF.get(result.get("language"), HANDOFF["en"]),
                outcome="escalate",
                escalation_reason=final["reason"],
                domain=result.get("domain") or "crop_health",
            )
        result["safety"] = {
            "approved": True,
            "action": "replaced" if not final["allowed"] else "approved",
        }
        if result["outcome"] in ("escalate", "block_and_escalate", "refuse_and_refer"):
            ticket = "KV-" + secrets.token_hex(5).upper()

            def insert_ticket(conn):
                conn.execute(
                    "INSERT INTO tickets VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        ticket,
                        p["id"],
                        p.get("district", ""),
                        result.get("domain") or "crop_health",
                        result.get("escalation_reason") or result["outcome"],
                        question,
                        "open",
                        None,
                        0,
                        None,
                        time.time(),
                    ),
                )
                conn.execute(
                    "INSERT INTO ticket_events(ticket_id,author,event,body,created) VALUES(?,?,?,?,?)",
                    (
                        ticket,
                        p["id"],
                        "created",
                        result.get("escalation_reason", "review"),
                        time.time(),
                    ),
                )

            if connection is not None:
                insert_ticket(connection)
            else:
                with a.connect() as conn:
                    insert_ticket(conn)
            result["ticket_id"] = ticket
        return a.save_message(p, question, result, connection=connection)

    def run_answer(body, p):
        _, s = state()
        if answer_fn:
            return answer_fn(
                body.question,
                body.language,
                p,
                s,
                target_farmer_id=body.target_farmer_id,
            )
        if os.getenv("ASSISTANT_URL"):
            r = httpx.post(
                os.environ["ASSISTANT_URL"] + "/answer",
                headers={"X-Internal-Token": internal_token()},
                json={
                    "question": body.question,
                    "language": body.language,
                    "principal": p,
                    "target_farmer_id": body.target_farmer_id,
                },
                timeout=44,
            )
            r.raise_for_status()
            return r.json()
        from services.domain import answer

        return answer(
            body.question, body.language, p, s, target_farmer_id=body.target_farmer_id
        )

    @app.post("/api/chat")
    def chat(
        body: Question,
        request: Request,
        p=Depends(principal),
        idempotency_key: str = Header(default=""),
    ):
        if not body.question.strip() or body.language not in LANGUAGES:
            raise HTTPException(400, "Enter a question and select a supported language")
        a, _ = state()
        a.rate_limit("chat:" + p["id"], limit=30)
        key = idempotency_key or uuid.uuid4().hex
        if len(key) > 128:
            raise HTTPException(400, "Invalid request key")
        fingerprint = hashlib.sha256(body.model_dump_json().encode()).hexdigest()
        lock = locks[hash((p["id"], key)) % len(locks)]
        with lock:
            with a.connect() as conn:
                replay = conn.execute(
                    "SELECT fingerprint,response FROM replays WHERE identity=? AND key=?",
                    (p["id"], key),
                ).fetchone()
            if replay:
                if replay["fingerprint"] != fingerprint:
                    raise HTTPException(
                        409, "Request key already used for different content"
                    )
                return json.loads(replay["response"])
            candidate = run_answer(body, p)
            with a.connect() as conn:
                conn.execute("BEGIN IMMEDIATE")
                result = persist_result(
                    p,
                    body.question,
                    candidate,
                    request.state.request_id,
                    connection=conn,
                )
                conn.execute(
                    "INSERT INTO replays VALUES(?,?,?,?)",
                    (p["id"], key, fingerprint, json.dumps(result, ensure_ascii=False)),
                )
            return result

    @app.get("/api/history")
    def history(p=Depends(principal)):
        return {"messages": state()[0].history(p)}

    @app.get("/api/tickets")
    def tickets(p=Depends(principal)):
        with state()[0].connect() as conn:
            rows = conn.execute(
                "SELECT * FROM tickets ORDER BY created DESC LIMIT 200"
            ).fetchall()
        visible = []
        for row in rows:
            if not ticket_visible(row, p, metadata=True):
                continue
            if p["role"] == "expert" and row["assigned"] != p["id"]:
                visible.append(
                    {k: row[k] for k in ("id", "domain", "status", "version")}
                )
            else:
                visible.append(dict(row))
        return {"tickets": visible}

    @app.post("/api/tickets/{ticket_id}/claim")
    def claim(ticket_id: str, p=Depends(principal)):
        a, _ = state()
        with a.connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT * FROM tickets WHERE id=?", (ticket_id,)
            ).fetchone()
            if not row or p["role"] != "expert" or row["domain"] not in p["domains"]:
                raise HTTPException(403, "Ticket access denied")
            if row["assigned"] and row["assigned"] != p["id"]:
                raise HTTPException(409, "Ticket already assigned")
            conn.execute(
                "UPDATE tickets SET assigned=?,status=?,version=version+1 WHERE id=? AND assigned IS NULL",
                (p["id"], "assigned", ticket_id),
            )
        return {"ok": True}

    @app.post("/api/tickets/{ticket_id}/reply")
    def reply(ticket_id: str, body: Reply, p=Depends(principal)):
        a, s = state()
        with a.connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT * FROM tickets WHERE id=?", (ticket_id,)
            ).fetchone()
            if (
                not row
                or p["role"] != "expert"
                or row["assigned"] != p["id"]
                or row["domain"] not in p["domains"]
            ):
                raise HTTPException(403, "Ticket access denied")
            if row["version"] != body.version:
                raise HTTPException(409, "Ticket changed; refresh before replying")
            # Expert free text may contain no unsupported numeric facts. Evidence-rich
            # replies need a future explicit fact-reference editor rather than bypassing validation.
            if (
                body.text
                not in {text for options in REPLY_OPTIONS.values() for text in options}
                or not check(body.text, row["question"], s, facts=[])["allowed"]
            ):
                raise HTTPException(
                    400,
                    "Choose a reviewed next step. Treatment or financial prescriptions require an in-person field review.",
                )
            conn.execute(
                "UPDATE tickets SET answer=?,status=?,version=version+1 WHERE id=?",
                (body.text, "answered", ticket_id),
            )
            conn.execute(
                "INSERT INTO ticket_events(ticket_id,author,event,body,created) VALUES(?,?,?,?,?)",
                (ticket_id, p["id"], "answered", body.text, time.time()),
            )
        return {"ok": True, "safety": "approved"}

    @app.get("/api/reply-options")
    def reply_options(language: str = "en", p=Depends(principal)):
        if p["role"] != "expert":
            raise HTTPException(403, "Expert access required")
        return {"options": REPLY_OPTIONS.get(language, REPLY_OPTIONS["en"])}

    @app.get("/api/sources")
    def sources(p=Depends(principal)):
        _, s = state()
        s.ensure_documents()
        return {
            "sources": [
                {
                    k: d.get(k)
                    for k in (
                        "path",
                        "title",
                        "doc_id",
                        "current",
                        "version",
                        "effective_from",
                    )
                }
                for d in s.documents
            ]
        }

    @app.get("/api/admin/status")
    def admin_status(p=Depends(admin)):
        a, s = state()
        return {
            "identities": a.identities(include_disabled=True),
            "data_quality": s.quality_report,
            "dataset_time": "2026-12-01T21:30:00+05:30",
        }

    @app.patch("/api/admin/identities/{identity}")
    def enable(identity: str, body: Enabled, p=Depends(admin)):
        if identity == p["id"] and not body.enabled:
            raise HTTPException(400, "Cannot disable current administrator")
        state()[0].set_enabled(identity, body.enabled)
        return {"ok": True}

    @app.post("/api/admin/reindex")
    def reindex(p=Depends(admin)):
        _, s = state()
        s.ensure_documents()
        return {"ok": True, "documents": len(s.documents)}

    def speech_request(path, **kwargs):
        url = os.getenv("SPEECH_URL", "http://localhost:8003")
        r = httpx.post(
            url + path,
            headers={"X-Internal-Token": internal_token()},
            timeout=44,
            **kwargs,
        )
        if r.status_code >= 400:
            if path == "/transcribe":
                detail = {
                    400: "No clear speech was detected or the recording was invalid. Check your microphone and selected language, then record again.",
                    429: "Cloud transcription limit reached. Wait and retry or type your question.",
                    503: "Cloud transcription unavailable. Check the server Groq key and connection, or type your question.",
                }.get(
                    r.status_code,
                    "Cloud transcription unavailable. Try again or type your question.",
                )
                if r.status_code == 400:
                    safe_details = {
                        "No audible speech detected. Check your microphone and record again.",
                        "Audio could not be decoded; try recording again",
                        "Keep recordings within one minute",
                        "Speech was not clear; speak closer or type your question",
                    }
                    try:
                        upstream_detail = r.json().get("detail")
                    except (ValueError, AttributeError):
                        upstream_detail = None
                    if (
                        isinstance(upstream_detail, str)
                        and upstream_detail in safe_details
                    ):
                        detail = upstream_detail
                raise HTTPException(
                    r.status_code if r.status_code < 500 else 503, detail
                )
            raise HTTPException(
                r.status_code if r.status_code < 500 else 503,
                "Speech/photo service unavailable. Use text or retry.",
            )
        return r

    @app.post("/api/transcribe")
    async def transcribe(
        file: UploadFile = File(...), language: str = Form("en"), p=Depends(principal)
    ):
        data = await file.read(10 * 1024 * 1024 + 1)
        if len(data) > 10 * 1024 * 1024:
            raise HTTPException(413, "Recording exceeds ten megabytes")
        if language not in LANGUAGES or not data:
            raise HTTPException(400, "Select a language and record audio")
        import anyio

        r = await anyio.to_thread.run_sync(
            lambda: speech_request(
                "/transcribe",
                files={
                    "file": (file.filename or "audio.webm", data, file.content_type)
                },
                data={"language": language},
            )
        )
        return r.json()

    @app.post("/api/speak")
    def speak(body: Speak, p=Depends(principal)):
        a, _ = state()
        with a.connect() as conn:
            row = conn.execute(
                "SELECT response FROM messages WHERE id=? AND identity=?",
                (body.message_id, p["id"]),
            ).fetchone()
        if not row:
            raise HTTPException(403, "Message access denied")
        message = json.loads(row["response"])
        if not message.get("safety", {}).get("approved"):
            raise HTTPException(403, "Message not approved for playback")
        audio = speech_request(
            "/speak", json={"text": message["text"], "language": message["language"]}
        )
        return Response(
            audio.content,
            media_type=audio.headers.get("content-type", "audio/wav"),
            headers={
                "X-TTS-Provider": audio.headers.get("x-tts-provider", "unknown"),
                "X-TTS-Fallback": audio.headers.get("x-tts-fallback", "false"),
            },
        )

    @app.post("/api/photo")
    async def photo(
        request: Request,
        file: UploadFile = File(...),
        language: str = Form("en"),
        p=Depends(principal),
    ):
        if language not in LANGUAGES:
            raise HTTPException(400, "Select a supported language")
        data = await file.read(10 * 1024 * 1024 + 1)
        if len(data) > 10 * 1024 * 1024:
            raise HTTPException(413, "Image exceeds ten megabytes")
        import anyio

        r = await anyio.to_thread.run_sync(
            lambda: speech_request(
                "/photo",
                files={"file": (file.filename or "photo.jpg", data, file.content_type)},
                data={"language": language},
            )
        )
        result = r.json()
        return persist_result(p, "[Crop photo]", result, request.state.request_id)

    return app


app = create_app()
