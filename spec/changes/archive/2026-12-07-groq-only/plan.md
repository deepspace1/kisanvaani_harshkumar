# Groq-only execution plan
Status: approved under user authorization

G1 adapter slice: services/providers.py + tests/test_providers.py; observed failing regression -> Groq-only implementation -> provider tests.
G2 deployment slice: compose.yaml, services/initialize.py, .env.example, tests/test_deployment.py; remove service/env/dependency/pull; verify deployment schema. Update ignored .env preserving every secret/value except selected provider and unused local/Gemini model options.
G3 status/doc slice: services/gateway.py, tests/test_api.py, README.md, AGENTS.md, AI_LOG.md; expose provider/model/key-present status without secret; update current architecture/setup. Preserve historical evidence as historical.
Verify: full pytest, Ruff, Compose config, rebuilt live health, no project Ollama container; optional real Groq call only after user supplies a key. Update submission archive after commit. No broader speech/model rewrite.
