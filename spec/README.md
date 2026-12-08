# KisanVaani specification review — V1

Status: approved — user authorized all remaining review gates for today on 2026-12-07.

The original assignment folder is the source of truth. These requirements describe the intended product, not a claim that implementation or verification has occurred.

## Review documents
- [Data foundation](SPEC-data-foundation.md): tables/feeds, provenance, fixed clock, OCR, vector retrieval and policy versions.
- [Identity and access](SPEC-identity-access.md): labelled demo login, server sessions, farmer ownership, district restrictions, assigned expert tickets and admin limits.
- [Assistant and safety](SPEC-assistant-core.md): orchestrator, seven specialist agents, actual LLM/photo-model use, grounded multilingual answers, chemical/weather checks and persisted handoffs.
- [Voice and browser experience](SPEC-voice-experience.md): five languages plus mixed Hindi-English, recorded STT, approved-answer TTS, text fallback, source cards, photos and role views.
- [Delivery and evaluation](SPEC-delivery-evaluation.md): one-command Docker startup, CI safety gates, Terraform and honest original 54-case reporting.

## Main assumptions submitted for approval
- Use all five supplied languages; unavailable or untested capabilities must be shown explicitly.
- Demo identity-by-ID follows the dataset instructions and is visibly labelled as a demo, not production identity proof.
- Extract document-only numeric policy facts into a validated derived table with document/version provenance; disclose this interpretation of the assignment's table/feed-only rule.
- Preserve future-delivery and stale/conflicting feed observations with warnings rather than invent corrections.
- Provide conditional sourced crop guidance without pretending unknown farmer spray history or harvest dates have been checked; personalized permission requires the relevant conditions.
- Free/local baseline; optional free-tier credentials only if needed. No paid inference or live cloud deployment.
- Preserve original data in reproducible submission packaging. Public repository publication and sending submission remain separate actions.

Once approved, use design-and-tasks to produce reviewable service/API/data contracts and atomic implementation tasks before coding, per the supplied skill workflow.
