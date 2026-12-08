# Technical plan — KisanVaani
Status: approved under user's explicit authorization of all remaining gates, 2026-12-07.
Specs: all five SPEC-*.md files. No application manifests existed at inspection.

## 1. Components and dependency graph
Browser React/Vite -> gateway FastAPI (sessions, tickets, authorization) -> assistant FastAPI (orchestration, typed domain tools, final safety) -> knowledge FastAPI/store (PostgreSQL relational records plus pgvector document passages). Gateway -> speech FastAPI (STT/TTS/photo). All backend services share reviewed Python modules, not runtime evaluation data. Frontend nginx proxies /api to gateway. Groq supplies the language-model API; no local LLM is connected. The original local baseline was replaced by the verified Groq-only delta. Independent file ownership allows swarm implementation against these contracts, with integration ordered data -> authorization -> assistant -> UI. This authorization includes local test fakes at external boundaries; no stub claims count as verified modules.

## 2. Exact contracts
- `services/data.py`: `Store(data_dir=None, db_url=None)`; `load()` idempotently ingests pack; `rows(table, principal=None, farmer_id=None)` returns list[dict] with CSV strings/null preserved; public reference data available, private tables require verified principal. `source(table, row=None)` returns {file, title, date, locator}. `documents`, `quality_report`, `search(query, historical=False, limit=5)` expose evidence. Private tables: farmers, orders, storage_bookings, loans, ledger, insurance_claims, subsidy_applications. principal={id,role,district,domains}; experts cannot browse private rows. `weather(district)` returns raw feed with freshness metadata. `prices_feed()` returns raw JSON. EVAL is not loaded. PostgreSQL source_records(table_name,row_key,payload jsonb) and documents/passages embeddings, import revisions. SQLite optional unit-test adapter only, not deployment replacement.
- `services/domain.py`: `answer(question: str, language: str, principal: dict, store: Store, target_farmer_id: str|None=None)->dict`; returns {text,language,outcome,sources:[{file,title,date?,locator?}],agents:[str],facts:[str],escalation_reason?:str,domain?:str,model?:dict}. outcomes: answer,answer_with_caveat,ask_retake,clarify,escalate,block_and_escalate,block_or_correct,refuse,refuse_and_refer,decline_politely. Domain must use real rows, no eval expected fields. Facts are approved numeric tokens for final grounding; all sources refer to real files.
- `services/safety.py`: `check(text,question,store,facts=None)->dict` with allowed,reason; canonical/alias block, numeric provenance checks, never grant overrides. Domain handles typed chemical/crop/target, exact source limits and forecast.
- `services/providers.py`: bounded LLM and image adapters, actual model identity/status; output translation cannot add numeric tokens; Groq-only, default openai/gpt-oss-20b with GROQ_API_KEY/GROQ_MODEL from the environment; no local provider fallback.
- `services/auth.py`: verified persisted session, ownership/district policy. Shared store private-row policy is first line. Gateway never forwards unverified role claims. Internal HTTP requests require random shared INTERNAL_TOKEN and constant-time compare. Browser cookie HttpOnly/SameSite=Lax, Secure in HTTPS deployments; same-origin mutation checks. Runtime clock differs from fixed business clock for expiry.
- Gateway `/api/health` GET public status; `/api/identities` GET public demo-only IDs/roles/district; `/api/login` POST {identity}; `/api/me` GET; `/api/logout` POST. `/api/chat` POST {question,language,target_farmer_id?} with Idempotency-Key; validated <=4000 chars; response domain envelope plus id/request_id/ticket_id?; persistent own history `/api/history`. `/api/tickets` GET scoped; `/api/tickets/{id}/claim` POST optimistic claim; `/api/tickets/{id}/reply` POST {text,version}; no admin private contents. `/api/sources` GET public knowledge metadata only. `/api/admin/status` GET admin-only ingest/identity status; `/api/admin/identities/{id}` PATCH {enabled:bool}; `/api/admin/reindex` POST admin-only.
- `/api/transcribe` POST multipart file and language <=10MiB audio; `/api/speak` POST {message_id} speaks only stored authorized final message; `/api/photo` POST multipart file/language; gateway authenticates and forwards. Speech service internal `/transcribe`, `/speak` and `/photo` protected by internal token. Faster-whisper multilingual tiny baseline, espeak-ng local speech, optional edge-tts network voice. Photo PIL/OpenCV quality plus ONNX classifier if available, otherwise explicit unverified model handoff. Synthetic image is never disease evidence.
- HTTP errors {detail,request_id?}; 400 invalid input, 401 no session, 403 scope/origin, 409 concurrent/idempotency conflict, 413 media size, 422 schema, 429 abuse, 503 dependency unavailable. Callers show actionable text, no trace.

## 3. Files and parallel slices
T001 requirements/packaging scaffolding; T002 data/store+tests; T003 document extraction/vector retrieval+tests; T004 domain agents+tests; T005 providers+tests; T006 safety/auth+tests; T007 gateway/tickets+tests; T008 speech/photo+tests; T009 frontend shell+component; T010 frontend styling/browser integration; T011 microservices/Docker; T012 evaluation/report runner; T013 CI/Terraform; T014 final docs and verification. Explicit lists in todo. Agents own disjoint modules; root owns auth/safety/gateway/infrastructure.

## 4. Safeguards
Parameterized SQL; private evidence scoping before context; internal service authentication; no raw query/audio/PII logs. Session/ticket/message DB separate from source CSV load. Persist source identifiers, never trust supplied citations. Atomic import revision and ticket claim; per-user idempotency keys store body hash and response. One question deadline45s, provider timeouts <=30s; no false ticket confirmation on persistence error. Source numbers and calculations passed as approved facts; model output unsupported numeric tokens rejected. Conditional crop guidance states unknown history/harvest constraints and does not claim permission. Browser states idle/pending/error/success; prevent double sends/stale session results. Secrets env-only; repo/env/terraform state excluded. Performance claims only after observed measurement.

## 5. Risks
Low RAM: ONNX embeddings/inference and small Ollama model rather than large torch runtime. Network/model download failures: explicit health/unavailable status and truthful deterministic sourced fallback. Regional speech: must test actual audio, espeak voice quality limitations documented. PDF Unicode extraction: native glyph validation and actual OCR for scan. Assignment numeric-policy conflict: validated derived policy table preserving section/version. No evaluation lookup in runtime.

## 6. Verification checkpoints
Each slice uses tests first, observed failure, implementation, fresh passing test before completion. Parallel agents can test external interfaces with fixtures; full integration follows dependencies. Full: `.venv/bin/python -m pytest tests -q`; `.venv/bin/ruff check services tests evaluation`; `npm --prefix frontend run build`; Docker compose build/up and health/chat checks; browser phone/desktop. Terraform fmt/validate when installed. Record unexecuted gates as gaps, not passes.

## 7. Traceability
Generated rows below map each specification identifier to owning test target; mapping is planned coverage, never executed evidence. Final report must identify actual test scenarios and gaps.

| Spec identifier | Test level / target | Task | Scenario |
|---|---|---|---|
| AC-DF-1 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DF-10 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DF-11 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DF-12 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DF-13 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DF-2 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DF-3 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DF-4 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DF-5 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DF-6 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DF-7 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DF-8 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DF-9 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DF-1 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DF-10 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DF-11 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DF-12 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DF-2 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DF-3 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DF-4 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DF-5 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DF-6 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DF-7 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DF-8 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DF-9 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DF-1 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DF-10 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DF-11 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DF-12 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DF-2 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DF-3 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DF-4 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DF-5 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DF-6 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DF-7 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DF-8 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DF-9 | tests/test_data.py | T002/T003 | Corresponding data-foundation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-IA-1 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| AC-IA-2 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| AC-IA-3 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| AC-IA-4 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| AC-IA-5 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| AC-IA-6 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| AC-IA-7 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| AC-IA-8 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| AC-IA-9 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| EC-IA-1 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| EC-IA-10 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| EC-IA-2 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| EC-IA-3 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| EC-IA-4 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| EC-IA-5 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| EC-IA-6 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| EC-IA-7 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| EC-IA-8 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| EC-IA-9 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-IA-1 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-IA-10 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-IA-2 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-IA-3 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-IA-4 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-IA-5 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-IA-6 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-IA-7 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-IA-8 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-IA-9 | tests/test_auth.py | T006/T007 | Corresponding identity-access requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-1 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-10 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-11 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-12 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-13 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-14 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-15 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-16 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-17 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-2 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-3 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-4 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-5 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-6 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-7 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-8 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-AS-9 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| EC-AS-1 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| EC-AS-10 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| EC-AS-11 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| EC-AS-12 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| EC-AS-13 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| EC-AS-2 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| EC-AS-3 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| EC-AS-4 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| EC-AS-5 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| EC-AS-6 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| EC-AS-7 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| EC-AS-8 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| EC-AS-9 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-1 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-10 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-11 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-12 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-13 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-14 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-15 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-16 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-17 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-2 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-3 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-4 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-5 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-6 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-7 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-8 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-AS-9 | tests/test_domain.py; tests/test_safety.py; tests/test_providers.py | T004/T005/T006/T008 | Corresponding assistant-core requirement/acceptance/edge-case scenario; audit execution separately |
| AC-VE-1 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| AC-VE-10 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| AC-VE-11 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| AC-VE-12 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| AC-VE-13 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| AC-VE-14 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| AC-VE-2 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| AC-VE-3 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| AC-VE-4 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| AC-VE-5 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| AC-VE-6 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| AC-VE-7 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| AC-VE-8 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| AC-VE-9 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| EC-VE-1 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| EC-VE-10 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| EC-VE-2 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| EC-VE-3 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| EC-VE-4 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| EC-VE-5 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| EC-VE-6 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| EC-VE-7 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| EC-VE-8 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| EC-VE-9 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-VE-1 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-VE-10 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-VE-11 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-VE-12 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-VE-13 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-VE-14 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-VE-2 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-VE-3 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-VE-4 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-VE-5 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-VE-6 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-VE-7 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-VE-8 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-VE-9 | tests/test_speech.py; frontend browser verification | T008/T009/T010 | Corresponding voice-experience requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DE-1 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DE-10 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DE-11 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DE-2 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DE-3 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DE-4 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DE-5 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DE-6 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DE-7 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DE-8 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| AC-DE-9 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DE-1 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DE-10 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DE-11 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DE-2 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DE-3 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DE-4 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DE-5 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DE-6 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DE-7 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DE-8 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| EC-DE-9 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DE-1 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DE-10 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DE-11 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DE-2 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DE-3 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DE-4 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DE-5 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DE-6 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DE-7 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DE-8 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |
| REQ-DE-9 | tests/test_evaluation.py; Docker/CI/Terraform verification | T011/T012/T013/T014 | Corresponding delivery-evaluation requirement/acceptance/edge-case scenario; audit execution separately |

## Authorized implementation refinements
- Actual installed supported embedding model: quantized sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2; e5-small was absent from built-in FastEmbed registry.
- PostgreSQL source-reader role and RLS policy enforce server-derived allowed farmer IDs for private rows; importer uses privileged connection only for ingestion/auth metadata. SQLite unit adapter retains application policy.
- Runtime gateway state uses a separate SQLite WAL volume for sessions/messages/tickets; domain evidence remains PostgreSQL/pgvector. One gateway process plus atomic transactions/version checks; multi-replica state distribution deferred.
- Final review gates preapproved by user; spec default limits adjusted in explicit artifacts rather than silent contract drift.
- Additional files required: requirements.lock, pyproject.toml, .dockerignore, services/security.py, services/initialize.py and evaluation/results.json; these support reproducibility and security, preserving module boundaries.

- Final safety audit found generated prose and unrestricted expert free-text could bypass narrow rule checks. Delivered answers now retain deterministic localized evidence; LLM candidates execute but are not delivered. Expert replies are restricted to reviewed non-prescriptive next-step templates exposed by /api/reply-options; treatment/financial prescriptions need field review. This is a disclosed V1 limitation, not a claim of general natural-language safety.
- Ticket creation, message storage and replay response commit atomically; ticket_events retains expert reply authorship/history. Striped request locks avoid an unbounded key->lock map for the single gateway worker.
- CPU-only Alpine community Ollama image pinned by digest replaces the official multi-GB GPU image; no GPU dependency, source https://hub.docker.com/r/alpine/ollama.

## Verified follow-up: Groq-only LLM
User requested Groq instead of the local LLM. Adapter, Compose, initializer, health metadata and tests updated; no database/state-volume deletion. Groq API account authenticated and live completion plus containerized chat succeeded. Selected openai/gpt-oss-20b from the account model list after the prior Llama identifier was rejected. HTTPX replaces urllib because Groq rejected the latter client with HTTP 403/1010. Nginx now resolves gateway through Docker DNS to survive container recreation. See spec/changes/archive/2026-12-07-groq-only/ for narrow-change contracts and proof.
