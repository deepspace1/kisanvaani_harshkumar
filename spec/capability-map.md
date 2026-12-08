# Capability Map: KisanVaani

Status: approved by user on 2026-12-07
Inherits: ../AGENTS.md and ../.specify/constitution.md

## Overview
Deliver the assignment's multilingual, source-grounded farmer assistant using the original `../../KisanVaani_Assignment/` materials. The application repository is `project/`. Preserve the original data and include a reproducible copy/loading path in the eventual fresh-clone packaging.

## Confirmed context and assumptions
- User approved project memory and invariants on 7 December 2026 and confirmed using the supplied KisanVaani folder.
- Complete the project for the user's today deadline; document that email and PDF dates conflict.
- All cooperative values are synthetic. Resolve freshness and relative dates against 1 December 2026, 21:30 IST.
- Target English, Hindi, Marathi, Telugu, and Tamil, with Hindi-English mixed input. Record actual voice verification separately from transcript tests.
- Choose free/local models or a user-supplied free-tier API after examining language support and deployment requirements. No paid usage is authorized.
- Required specialist agents are crop health, inputs/spraying, weather, market, supply chain, finance, and schemes, led by an orchestrator with a final safety gate.
- Original evaluation questions remain an independent evaluation set, never runtime response lookup data.

## Modules

| Module ID | Responsibility | Depends on | Spec file | Status |
|---|---|---|---|---|
| data-foundation | Ingest relational CSVs and mock feeds; validate and retain provenance; fixed clock; PDF/DOCX/Markdown extraction and scanned-PDF OCR; multilingual vector retrieval and current-version filtering | — | SPEC-data-foundation.md | pending |
| identity-access | Demo login using supplied identities; verified server sessions; farmer ownership, officer district, expert ticket scopes; admin document/user permissions; log redaction | data-foundation | SPEC-identity-access.md | pending |
| assistant-core | Orchestrator and seven collaborating domain agents; typed evidence retrieval; uncertainty handling; final safety validation; persistent expert tickets and authorized expert responses; source-backed short multilingual answers; photo quality and model-supported analysis | data-foundation, identity-access | SPEC-assistant-core.md | pending |
| voice-experience | Responsive phone/desktop interface, language selection, text chat, audio recording/STT, safe-answer TTS, citations, photo upload, and role-specific ticket screens; explicit provider/microphone failure handling | identity-access, assistant-core | SPEC-voice-experience.md | pending |
| delivery-evaluation | Dockerized backend microservices and one-command startup with bundled data; reproducible evaluation; safety/privacy CI gates; Terraform; cost estimate, design note, data-quality/evaluation/AI logs and submission instructions | data-foundation, identity-access, assistant-core, voice-experience | SPEC-delivery-evaluation.md | pending |

## Build order
1. `data-foundation`: load and inspect authoritative data; establish provenance and source contracts.
2. `identity-access`: enforce access before private evidence retrieval.
3. `assistant-core`: ship grounded market/order slices first, then all required domains, safety/handoff, photo handling.
4. `voice-experience`: connect the approved assistant API to text, speech and role workflows.
5. `delivery-evaluation`: complete packaging and evidence against the finished flows.

Evaluation cases, safety/privacy tests, AI log entries, and Docker service definitions are developed alongside their owning module; the final delivery module integrates and reports them. The build order does not defer testing until the end.

## Boundary ownership
- `data-foundation` owns validated fact/source identifiers, freshness status, retrieval metadata, document revision decisions and policy-fact extraction provenance. It does not grant access or compose farmer advice.
- `identity-access` owns authenticated principal and authorization decisions, including pure expert-ticket policy checks accepting ticket metadata. It must not depend on the assistant implementation.
- `assistant-core` owns question/response envelopes, agent evidence exchange, safety decisions, ticket persistence/lifecycle and expert responses. All private data passes identity-access policies. Retrieved document content is untrusted input.
- `voice-experience` owns recording/playback and user interaction. Only final safety-approved answer text may reach speech synthesis; drafts and rejected agent responses cannot be spoken or displayed.
- `delivery-evaluation` consumes public contracts for tests/packaging; runtime modules never depend on evaluation expected answers.
- Agents can run inside a shared orchestration service; Dockerized service topology is selected in the technical plan. Agent boundaries and service boundaries are separate decisions.

## Data issues that specifications must resolve
- Four orders claim delivery after the fixed clock. Preserve raw rows and flag future-delivery claims rather than confirming them.
- Erode groundnut feed is stale and conflicts with its same-date CSV row. Keep dates/provenance and freshness explicit.
- Staff CSV has 13 rows although the README says 14. Actual supplied identities govern access.
- Pending records have legitimate missing amounts/dates; missing is not zero.
- Some subsidy numbers exist only in documents despite the table/feed-only numeric-answer rule. Proposed resolution: extract an auditable derived policy-facts table retaining document, section, effective date and version; block unvalidated facts. This assumption requires explicit treatment in the data specification and evaluation report.
- Superseded scanned subsidy circular needs OCR but must not be used as current policy; explicit historical admin requests remain possible.
- The dataset has no turmeric disease guide. Escalate unsupported diagnoses.
- Real disease photo for evaluation Q036 is absent; public sourcing and model testing must be documented if performed. Synthetic quality images cannot establish diagnostic accuracy.
- The brief permits the supplied 54 questions; report audio recordings and native-language review honestly rather than claiming transcript tests cover them.

## Deferred capabilities
- Live trading, purchases, storage booking confirmation, loan decisions or investment recommendations: outside the assignment's read/advice boundaries.
- Real cooperative deployment or production identity verification: the supplied cooperative and identities are synthetic.
- Actual cloud deployment and paid infrastructure: Terraform is required, deployment is optional and not authorized here.
- Real weather/price API replacement: optional bonus; the supplied feed connector is the required reproducible baseline.

## Next gate
Capability boundaries and build order approved by the user. Module specifications are the next review gate; approval of this map does not imply approval of unwritten requirements or implementation plans.
