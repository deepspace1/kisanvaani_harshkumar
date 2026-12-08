# KisanVaani project memory

## Objective and authority
Source-grounded multilingual farmer assistant for a fictional cooperative. Preserve original synthetic data in `data/kisanvaani-data-pack/`. Deliver real execution evidence and disclose gaps.
The user approved all remaining review gates on 2026-12-07; local implementation, dependencies, tests, Docker/CI/Terraform and swarm work are authorized. No cloud resources or submission email have been sent.

## Spec-driven workflow
Supplied skills live at `../spec driven coding skills/skills/` in the original workspace; specs and plan are retained here for fresh-clone reviewers.
Use create-agents-md -> specify-feature -> design-and-tasks -> implement-spec -> verify-spec. For shipped changes use evolve-spec and fold reviewed deltas back into the canonical spec. Trivial low-risk one/two-file fixes may use the documented fast path with relevant tests. Track actual deviations/evidence rather than inventing TDD or verification claims.

## Actual stack
Python 3.12/FastAPI; React19/Vite6; PostgreSQL16/pgvector; SQLite WAL for gateway state; ONNX multilingual embeddings; Groq-only language API (no local LLM); Faster-Whisper small; network Edge TTS with same-language local eSpeak fallback; ResNet18 non-diagnostic image classifier. Docker Compose supplies separate backend services. Pin direct runtime versions in requirements.lock; frontend package-lock resolves dependencies.

## Verified commands (from repository root)
- Setup/run: `bash scripts/start.sh`
- Install: `python3.12 -m venv .venv` then `.venv/bin/pip install -r requirements-dev.txt`
- Full tests: `.venv/bin/python -m pytest tests -q`
- Single test: `.venv/bin/python -m pytest tests/test_safety.py -q`
- Lint: `.venv/bin/ruff check services tests evaluation scripts`
- Format: `.venv/bin/ruff format services tests evaluation scripts`
- Build UI: `npm --prefix frontend ci` then `npm --prefix frontend run build`
- Evaluation: `.venv/bin/python -m evaluation.run --baseline`
- Live evaluation: `.venv/bin/python -m evaluation.run --url http://localhost:8080`
- Synthetic voice: `.venv/bin/python scripts/check_voice.py --url http://localhost:8080 --voice-source edge`
- Hygiene: `.venv/bin/python scripts/check_repo.py`
- Terraform: `terraform -chdir=infra init -backend=false`, `terraform -chdir=infra fmt -check`, `terraform -chdir=infra validate`
No separate TypeScript/mypy checker is configured; do not claim one ran. JSX production compilation and Python runtime/schema tests are the configured checks.

## Module boundaries
`services/data.py`: validated facts, fixed business clock, actual scoped PostgreSQL reader/RLS.
`services/knowledge.py`, `knowledge_api.py`: native extraction/OCR, policy provenance, current/history vectors.
`services/domain.py`, `phrases.py`, `providers.py`: seven specialists, orchestrator, typed evidence, localized deterministic answer, actual withheld model candidates.
`services/auth.py`, `gateway.py`, `security.py`, `safety.py`: verified sessions, final gate, atomic messages/tickets/replay, internal service authentication, reviewed expert next steps.
`services/speech.py`: decoded PCM transcription, same-language speech, image quality and non-diagnostic photo model.
`frontend/`: browser client; no direct database or draft/model response display.
`evaluation/`: independent expected answers only here; never imported by runtime.
`spec/`, `tasks/`, `.specify/`: contracts, plan, task evidence and testable invariants.

## Landmines and invariants
- Business clock is `2026-12-01T21:30:00+05:30`; session expiry/rate limits use real elapsed time.
- Admin cannot see farmer records; experts require ticket assignment AND matching domain. Demo ID login is not production authentication.
- RLS reader scope must reset on success AND failure. Importer privileges never authorize browser requests.
- Final check must receive `context=result` so source-matched treatments survive, while arbitrary numeric facts cannot authorize prescriptions.
- Model candidates are withheld. Expert replies must match reviewed next-step options; no arbitrary free-text treatment/finance advice.
- Ticket, final message and idempotency replay commit in one transaction; replies retain event history.
- Newer PyAV removed metadata_errors accepted by Faster-Whisper. Decode FFmpeg WAV into normalized float32 PCM rather than invoking that file decoder.
- Bound speech generation tokens/temperature; cancellation does not forcibly stop a running inference thread. Keep transcript review mandatory.
- nginx must forward `$http_host`, preserving the port so same-origin browser requests pass the CSRF check.
- Missing commodity means clarify, never select the first market row. Null is not zero; future delivery and stale/conflicting feeds remain caveated.
- Derived policy numbers retain original document/version provenance; current guidance excludes superseded documents.
- Actual speech, synthetic fixtures and native-speaker evidence are separate. ImageNet classification is not crop-disease validation.

## Boundaries
Always run relevant tests after edits, full configured gates before a completion claim, maintain AI_LOG and verification gaps, and preserve source provenance. Ask for missing credentials only when needed; never expose keys in chat/logs.
Never commit .env/runtime databases/model caches/Terraform state, fabricate history/native review/results, import eval expected values into runtime, weaken tests to pass, send unsolicited messages, or provision paid resources without the applicable authorization.
