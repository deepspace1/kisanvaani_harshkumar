# Groq-only language model change
Status: approved — user requested this change and preauthorized today's review gates.

Replace the shipped local Ollama language-model connection with Groq. Keep the existing source grounding, candidate withholding, numeric/safety validation and deterministic text fallback. This change is for the language model; local embeddings, image processing and speech infrastructure are outside this request.

Affected: assistant model adapter, Docker environment/service graph, initializer, tests, current setup/model documentation. No database migration; preserve all model/data/state volumes. Remove the project's Ollama container without touching other local applications or models.

Rollback: restore the prior committed configuration explicitly; never silently fall back to Ollama. A missing/invalid Groq key produces explicit unavailable credentials/provider status while supported source-backed text remains usable. The key is environment supplied and never committed or printed. Live Groq verification needs the user's key.
