# Groq-only language model delta
Status: verified — live Groq and container chat succeeded; archival ready
Inherits: ../../../SPEC-assistant-core.md, ../../../../.specify/constitution.md

## MODIFIED Requirements
- REQ-AS-17 Before: the configured LLM executes within grounding/final-gate constraints.
- REQ-AS-17 After: WHEN language-model composition is requested, the assistant shall call only the configured Groq chat-completions endpoint with an environment-supplied key and bounded timeout; it shall never connect to a local language model or silently switch providers.

## ADDED Requirements
- REQ-AS-18: IF the Groq key is absent, THEN the adapter shall return explicit missing_credentials metadata without a network call; the gateway health shall expose this configuration state without revealing credentials.
- REQ-DE-12: The deployment shall contain no Ollama service/dependency/URL, and initialization shall not download or connect to a local LLM.

## Edge cases and acceptance
- EC-GR-1/AC-GR-1: Missing/blank key => missing_credentials, Groq model identity, no transport call, sourced text retained.
- EC-GR-2/AC-GR-2: Provider set to ollama or typo => unsupported_provider and zero transport calls.
- EC-GR-3/AC-GR-3: Valid configured key => only api.groq.com chat completions, correct model/auth header, timeout <=30s.
- EC-GR-4/AC-GR-4: API failure or unsupported numeric/language generation => explicit failure/rejection, same validated fallback and final-gate behavior.
- AC-GR-5: Compose has no local LLM; startup no longer waits for/pulls Ollama. Existing state/data retained.
- AC-GR-6: Regression suite, lint and deployment tests pass; live provider call is recorded separately and remains unverified until a key exists.
