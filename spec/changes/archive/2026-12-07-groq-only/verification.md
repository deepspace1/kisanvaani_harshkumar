# Groq-only verification
Verdict: VERIFIED for this narrow change; unrelated original specification gaps remain.

- Observed Red: 3 adapter regressions failed for old default, missing-key status and local-provider acceptance; health metadata regression failed before implementation.
- Green: full suite `.venv/bin/python -m pytest tests -q`: exit0, 79 passed, zero skips, one pre-existing TestClient warning. Output: tasks/groq-tests.txt.
- Ruff lint: exit0, All checks passed. Format check: exit0,27 files already formatted.
- Focused hygiene scan: exit0,zero findings. .env remains ignored, mode0600; key never appears in artifacts.
- Compose build/start: exit0. No Ollama service/dependency/URL, no startup model pull. The former project's Ollama container was removed; data/model volumes retained.
- User key authenticated. Model list exposed openai/gpt-oss-20b; live completion status completed and preserved supplied120 test fact (live-check.json).
- Running app health HTTP200, Groq/configured; authenticated chat HTTP200, model Groq/openai/gpt-oss-20b, completed_candidate_not_delivered and approved source-backed answer (app-check.json).
- Missing key produces explicit missing_credentials/no transport; unsupported/local provider produces no transport; failure/numeric/language regression tests retain sourced text. Existing candidate withholding remains.
- Backend recreation no longer leaves nginx pointing to a stale gateway IP; Docker resolver is configured and public health/chat were exercised after recreation.
