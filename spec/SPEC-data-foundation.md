# Spec: Data Foundation — V1

Status: implemented-pending-verification — see verification-report.md for gaps
Module ID: data-foundation
Inherits: ../AGENTS.md, ../.specify/constitution.md, capability-map.md

## Objective & User Flows

- **Problem:** The supplied cooperative records, mock feeds and multilingual documents must become retrievable evidence without hiding inconsistent dates, obsolete policies or missing values. Downstream agents need attributable facts rather than invented numbers.
- **Primary actors:** Startup/import operator; authenticated domain-agent evidence consumer; authorized document-history consumer.
- **Happy path:** Import the preserved assignment pack; validate records and document metadata; extract text and OCR the scanned circular; publish one complete evidence revision; retrieve scoped structured facts or semantically related current document passages; return provenance and freshness to downstream consumers.
- **Failure paths:** Invalid records are quarantined or explicitly flagged; failed imports do not replace an existing complete revision; absent or inaccessible evidence returns an explicit unavailable result, never fabricated facts.

## Clarifications

- **User confirmation:** The user requested use of the supplied skills and assignment folder, parallel agents, a working submission, and free models or user-supplied free-tier credentials. Project memory and capability boundaries were approved before this draft, as communicated by the coordinating agent.
- **Assignment default:** All temporal interpretation uses `2026-12-01T21:30:00+05:30`; all cooperative data is synthetic; originals are preserved. Actual source rows govern identities, not prose row-count estimates.
- **Documented assumption, not user confirmation:** Numeric policy facts absent from supplied tables may enter a derived policy-facts table only after extraction validation against the source document, with document/section/version/effective-date provenance. Derived values must retain operands and calculation lineage. This resolves the conflict between PDF-only subsidy numbers and the table/feed-only answer-number rule; the assumption must appear in the design and evaluation reports and is subject to this spec's approval.
- **Documented assumption:** Where inconsistent records cannot support an as-of statement, retain the original and expose the inconsistency rather than guessing a corrected historical status.
- **Documented assumption:** The price feed has no supplied TTL. Record-level freshness is evaluated against the fixed date: an earlier trading-date record cannot be labelled today's price. Preserve table/feed disagreement even when another source is current.
- **Assignment precedence:** The brief permits the supplied 54 evaluation questions. Evaluation expected fields must never become runtime data or retrieval material.

## Functional Requirements (EARS)

- **REQ-DF-1:** WHEN the supplied pack is imported, the data foundation shall load all 17 structured CSV tables into relational records, preserve source field meanings and original values, and publish per-file row counts, content identifiers and validation outcomes without modifying the original materials.
- **REQ-DF-2:** IF a required identifier, date, numeric value, reference or uniqueness constraint is invalid, THEN the data foundation shall prevent that invalid fact from being presented as validated evidence and report its file, row locator and reason; legitimate absent values shall remain absent rather than becoming zero.
- **REQ-DF-3:** The data foundation shall evaluate relative dates, feed freshness, document effective dates and future-event validation against the fixed assignment instant and return the applicable as-of time with temporal evidence.
- **REQ-DF-4:** WHEN a mock weather or price feed is read, the data foundation shall return its source, fetch time, record date, declared expiry when present, freshness classification and detected disagreement with matching structured records, through the same evidence contract used for a replacement feed connector.
- **REQ-DF-5:** WHEN knowledge documents are imported, the data foundation shall extract the 12 manifest-listed PDF, DOCX and Markdown documents, perform actual OCR on the image-only 2025 circular, preserve Unicode text and passage locations, and compare extracted metadata with the manifest before marking a revision usable.
- **REQ-DF-6:** WHEN an authorized consumer requests current knowledge, the data foundation shall retrieve semantically related passages from a vector database across English, Hindi, Marathi, Telugu and Tamil queries, including queries whose language differs from the source, and exclude superseded or not-yet-effective revisions from current-policy evidence.
- **REQ-DF-7:** WHEN an authorized document-history consumer explicitly requests a historical revision, the data foundation shall return the requested revision with its effective date, supersession status and replacement identifier; historical retrieval shall not alter current-revision selection.
- **REQ-DF-8:** WHEN a numeric policy fact is extracted from a document, the data foundation shall withhold it from validated structured evidence until its value, unit, applicability, document, section, revision and effective date have been validated; any derived amount shall carry its expression and source-backed operands.
- **REQ-DF-9:** The data foundation shall expose evidence with a stable fact or passage identifier, source file, row or passage locator, source revision, as-of or effective date where applicable, validation/freshness state and access classification; private structured retrieval shall require authorization scope supplied by identity-access before returning rows.
- **REQ-DF-10:** WHEN an import is repeated or concurrent with another import, the data foundation shall publish at most one complete active revision for each source-content set, avoid duplicate relational records and vector passages, and keep readers on a complete revision throughout publication.
- **REQ-DF-11:** IF extraction, OCR, embedding generation, feed parsing or evidence storage fails, THEN the data foundation shall return a bounded explicit failure, retain the last complete active revision when available, mark the failed component unavailable and emit a redacted diagnostic event; it shall not silently substitute keyword retrieval while claiming semantic retrieval succeeded.
- **REQ-DF-12:** The data foundation shall keep evaluation questions and expected outcomes outside runtime ingestion and retrieval, and produce a reproducible data-quality report enumerating detected problems, affected source locators, handling decisions and unresolved limitations.

## Edge Cases & Failure Modes

| ID | Pillar | Scenario | Expected behavior | Traces to |
|---|---|---|---|---|
| EC-DF-1 | Data validation & boundaries | Pending subsidy/claim values or absent delivery dates; zero stock; Unicode aliases | Preserve null versus zero; retain non-Latin text and aliases without destructive transliteration | REQ-DF-1, REQ-DF-2; AC-DF-1, AC-DF-2 |
| EC-DF-2 | Data validation & boundaries | Delivered dates after fixed clock in O00012, O00046, O00061, O00065 | Retain raw rows; flag future-delivery inconsistency and prevent a confirmed-already-delivered evidence claim | REQ-DF-2, REQ-DF-3; AC-DF-2, AC-DF-3 |
| EC-DF-3 | Data validation & boundaries | Erode groundnut feed dated Nov 24 conflicts with matching CSV row | Expose stale feed date and disagreement; never silently relabel as current or overwrite the CSV | REQ-DF-4; AC-DF-4 |
| EC-DF-4 | Security & least privilege | Missing scope; cross-farmer query; officer outside district; unassigned expert; admin querying private records | Return no private evidence; rely on verified authorization policy, never a caller-supplied farmer identifier alone | REQ-DF-9; AC-DF-9 |
| EC-DF-5 | Security & least privilege | Manifest traversal path, instruction-bearing document, or query injection | Reject files outside the declared pack; treat document text as evidence rather than executable instructions; query cannot change access scope | REQ-DF-5, REQ-DF-9; AC-DF-5, AC-DF-9 |
| EC-DF-6 | Concurrency & state | Two imports of the same pack; readers active during publication | No duplicate facts/passages and no partially published source revision visible to readers | REQ-DF-10; AC-DF-10 |
| EC-DF-7 | Concurrency & state | Import marks 2025 circular superseded while historical query executes | Current search still selects 2026; history remains explicitly labelled 2025 and superseded | REQ-DF-6, REQ-DF-7, REQ-DF-10; AC-DF-6, AC-DF-7, AC-DF-10 |
| EC-DF-8 | Idempotency & failure | OCR/embedding/storage failure halfway through import or provider timeout | Fail component explicitly within declared bound; retain prior complete revision; retry cannot duplicate records | REQ-DF-10, REQ-DF-11; AC-DF-10, AC-DF-11 |
| EC-DF-9 | Idempotency & failure | Metadata disagreement, unreadable scan, or ambiguous subsidy number | Report mismatch/unavailability; withhold unvalidated policy fact; do not infer missing numeric content | REQ-DF-5, REQ-DF-8, REQ-DF-11; AC-DF-5, AC-DF-8, AC-DF-11 |
| EC-DF-10 | Observability | Import fails on private row or provider credentials are rejected | Diagnostic identifies source locator, component, correlation identifier and outcome without raw names, phones, credentials or tokens | REQ-DF-11, REQ-DF-12; AC-DF-11, AC-DF-12 |
| EC-DF-11 | Data validation & boundaries | Weather is exactly at expiry; host clock differs from assignment clock | At or after expiry classify stale; results are unchanged by host wall time | REQ-DF-3, REQ-DF-4; AC-DF-3, AC-DF-4 |
| EC-DF-12 | Security & least privilege | Evaluation directory is absent or contains answer instructions | Runtime startup/retrieval remains independent and ingests no evaluation content | REQ-DF-12; AC-DF-12 |

## Feature Boundaries & Non-Functional Targets

- Source-pack scale is the supplied 17 tables, 12 documents and nine feed files. Every import outcome must account for every discovered input file in these categories.
- Interactive evidence requests shall complete or return explicit unavailable status within 30 seconds; external calls shall have a configured timeout no greater than 30 seconds. Batch extraction/OCR may take longer but shall have a declared per-document deadline no greater than 180 seconds and visible component status.
- Retrieval requests shall accept at most 2,000 Unicode characters and return at most ten passages; malformed or oversized requests shall return a validation error without executing retrieval.
- Currency and policy calculations shall preserve decimal values without binary rounding changing displayed whole-rupee source values.
- This module owns evidence validation, provenance, freshness, document selection and policy-fact lineage. It does not grant identities, compose advice, diagnose photos or decide chemical safety. Identity-access owns authorization policy; assistant-core must enforce the final numeric grounding and safety checks.
- Private records shall never enter the shared document vector collection. Documents are untrusted content, including passages containing apparent instructions.

## Success Criteria

- **AC-DF-1 (REQ-DF-1):** Import accounts for all 17 tables and source counts, including 40 farmers, 13 staff, 364 price rows and 239 ledger rows; original file hashes remain unchanged; every imported row resolves to its source locator.
- **AC-DF-2 (REQ-DF-2):** Tests reject malformed identifiers, invalid numeric/date fields, broken references and duplicate keys; preserve legitimate missing subsidy/claim amounts as null and stock zero as zero; detect all four known future-delivery rows without claiming a fabricated replacement status.
- **AC-DF-3 (REQ-DF-3):** Tests run under at least two host wall-clock dates and produce identical assignment-relative tomorrow (`2026-12-02`), document validity and freshness outcomes using the fixed instant.
- **AC-DF-4 (REQ-DF-4):** All eight weather files are fresh at the fixed instant and stale at their expiry; Erode groundnut remains dated `2026-11-24` with a stale classification and disagreement against its same-date CSV; source and record dates survive retrieval unchanged.
- **AC-DF-5 (REQ-DF-5):** Extraction inventories all 12 documents, records nonempty passages and locators, and derives recognizable 2025 circular content from image pixels through OCR rather than injected transcription. Tests report altered manifest/effective metadata, reject traversal, and retain Hindi/Marathi text without replacement-glyph corruption.
- **AC-DF-6 (REQ-DF-6):** A separate retrieval test set, excluded from runtime input, verifies top-five results contain the relevant guide for English, Hindi, Marathi, Telugu and Tamil questions, including Tamil-to-Hindi soybean and Telugu-to-English cotton queries. Current drip-policy retrieval returns the 2026 revision and zero 2025 passages. Vector entries and semantic retrieval execution are inspectable evidence.
- **AC-DF-7 (REQ-DF-7):** An authorized explicit 2025-history request retrieves OCR-derived content labelled superseded with replacement `KB-SCH-DRIP-2026`; an unauthorized request is denied by the owning access policy, and the next current-policy query still excludes 2025.
- **AC-DF-8 (REQ-DF-8):** Validated derived policy rows reproduce current 55%/45% rates and Rs 60,000 per-acre cap from the 2026 circular and historical 45%/Rs 55,000 values from the OCR circular with correct applicability/revisions. A three-acre eligible calculation yields Rs 99,000 with operand lineage. Unvalidated, ambiguous and wrong-version facts cannot be returned as validated numeric evidence.
- **AC-DF-9 (REQ-DF-9):** Every structured/retrieved evidence item contains required provenance/classification fields; isolation tests return zero private rows without valid scope or for disallowed farmer/officer/expert/admin contexts; shared vectors contain no farmer-private rows; oversized/injection requests do not change scope.
- **AC-DF-10 (REQ-DF-10):** Importing twice, including two concurrent attempts, leaves unchanged unique row/passage counts and one complete active source revision. A read during an interrupted import sees the previous complete revision or explicit unavailable state, never partial new data.
- **AC-DF-11 (REQ-DF-11):** Injected OCR, embedding, parse, storage and timeout failures meet declared deadlines, mark affected capability unavailable, preserve prior complete data, and emit correlation/component/outcome diagnostics without private names, phones, secrets or stack traces in user-facing results. Failed vector retrieval is never reported as successful semantic search.
- **AC-DF-12 (REQ-DF-12):** Startup and representative retrieval execute with evaluation files removed; ingestion inventories exclude evaluation questions/expected fields. DATA_QUALITY.md records known future deliveries, stale/conflicting groundnut feed, actual staff count, legitimate nulls, policy-fact derivation assumption and document revision handling, distinguishing observed checks from unexecuted checks.
- **AC-DF-13 (EC-DF-1–EC-DF-12):** Each listed edge case maps to an executed validation/integration test or documented extraction verification, with outcome and evidence retained for verify-spec; any unexecuted item prevents a verified claim for this module.

## Out of Scope (Deferred — V2 Backlog)

- Live weather/market providers: supplied mock connectors are the reproducible baseline.
- Arbitrary user-uploaded knowledge or remote URL ingestion: not needed for the fixed assignment pack.
- Automatically trusting new OCR-derived policy changes: numeric policy extraction requires validation before use.
- Cleaning originals in place or inventing missing records: prevents loss of audit evidence.
- Farmer advice, role assignment, expert-ticket lifecycle and response safety decisions: owned by dependent modules.

## Open Questions

None. Assumption defaults above are explicit proposals awaiting this specification's approval, not claims of prior user confirmation.
