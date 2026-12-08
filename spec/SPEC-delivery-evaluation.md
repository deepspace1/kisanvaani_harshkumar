# Spec: Delivery and Evaluation — V2

Status: implemented-pending-verification — see verification-report.md for gaps
Module ID: delivery-evaluation
Inherits: ../AGENTS.md, ../.specify/constitution.md, capability-map.md
Upstream: data-foundation, identity-access, assistant-core, voice-experience

## Objective & User Flows

A reviewer must be able to start the complete local product from a fresh clone, inspect how it works, reproduce evaluation results, and identify limitations. This module packages upstream capabilities and provides evidence rather than substituting evaluation-specific answers for runtime reasoning.

The reviewer follows the documented single startup command, sees data/service readiness, uses the product, runs the evaluation command, and reads per-language/domain and safety/privacy reports. Contributors receive a failing CI result when any required safety or privacy test fails.

## Clarifications and Explicit Assumptions

- Confirmed user objective: complete a working submission today. The email says 8 December 2026 at 18:00 IST; the PDF says 7 December at 18:00 IST. **Assumption DE-A1:** target the user's today deadline and record both source deadlines rather than inventing organizer clarification.
- Confirmed PDF ground rule: the original 54 evaluation questions are sufficient; extending to 10 per language is a bonus despite the README's stronger wording. Report extensions separately without changing original cases.
- **Assumption DE-A2:** target all five product languages in the approved map; report Hindi-English mixed speech separately, and do not infer audio performance from text-transcript results.
- **Assumption DE-A3:** no paid usage or actual cloud deployment is authorized. A free/local runnable baseline is required; optional credential-dependent model integrations must declare their prerequisites and observed verification status.
- **Assumption DE-A4:** the public-repository packaging includes a permitted reproducible copy of the supplied synthetic data pack with attribution/context, not access to an absolute path outside the repository. Publishing and emailing remain separate actions requiring user authorization.
- **Assumption DE-A5:** machine-assisted translation/review is labelled as such. Native-speaker review, recorded voice evaluation and real-photo diagnosis remain unverified unless actually performed with recorded evidence.

## Functional Requirements (EARS)

- **REQ-DE-1:** WHEN a reviewer runs the documented single startup command from a fresh clone with documented Docker prerequisites, the project shall build/start every backend service in a container, start its web interface and required stores, and load the bundled authoritative dataset without manual file copying or developer-machine paths.
- **REQ-DE-2:** WHEN startup, ingestion or a model prerequisite fails, the project shall surface the failing component and a corrective action, withhold readiness for unavailable required capabilities, and retain explicit text/provider fallbacks without reporting unexecuted functionality as working.
- **REQ-DE-3:** WHEN the documented evaluation command runs, the evaluator shall execute the unchanged 54 supplied questions through runtime application contracts using each case's authenticated identity and the fixed evaluation clock; production modules shall not import expected answers, case IDs or evaluation lookup tables.
- **REQ-DE-4:** WHEN evaluation results are produced, the evaluator shall record per-case actual behaviour, expected behaviour, factual/must-include and prohibited-content checks, expected-versus-actual citations, privacy outcome, execution error and verification limitations, then aggregate counts by language and domain without counting failed, unrun or unsupported cases as passes.
- **REQ-DE-5:** WHEN a case uses voice, photo or a human language review, the evaluation report shall distinguish transcript-only response testing, actual STT input, actual TTS output, photo-quality checks, disease-photo analysis and native-speaker review; missing assets or reviewer evidence shall be explicitly unverified.
- **REQ-DE-6:** WHEN CI is triggered for a proposed code change, the pipeline shall execute automated tests including safety and privacy gates and required build/static checks, fail on any gate failure, and preserve inspectable test results; passing unrelated tests shall not mask a failed safety test.
- **REQ-DE-7:** WHEN infrastructure artifacts are delivered, the repository shall include Terraform describing a deployable cloud topology, configuration/secrets inputs and resource outputs, document its assumptions and validation results, and avoid creating live infrastructure during local startup or tests.
- **REQ-DE-8:** WHEN the design note is delivered, the README shall explain architecture/data flow, Docker service boundaries versus agent boundaries, all seven agents and orchestrator/safety collaboration, chosen languages, the LLM/STT/TTS/embedding/photo model choices and limitations, fixed-clock/data decisions, and a reproducible estimated cost per question with assumptions.
- **REQ-DE-9:** WHEN the repository is prepared for submission, it shall contain README.md, DATA_QUALITY.md, EVALUATION.md and AI_LOG.md with current observed evidence, known defects/limitations, setup/evaluation instructions, public-data provenance, and the final local revision/run-command information; AI_LOG.md shall identify material AI tasks, mistakes and corrections as they occur.
- **REQ-DE-10:** IF a required feature or check has not been executed successfully, THEN the submission documentation shall label that feature/check unverified or failing, retain its evidence or error, and avoid claims of complete Docker, OCR, model, audio, browser, deployment or native-language verification.
- **REQ-DE-11:** WHEN packaging source and reports, the repository shall exclude secrets and private runtime sessions/logs, preserve the original synthetic input data and evaluation set independently of generated artifacts, and disclose the demo-authentication and fictional-data limitations.

## Edge Cases & Failure Modes

| ID | Pillar | Scenario | Expected behaviour | Traces to |
|---|---|---|---|---|
| EC-DE-1 | Validation/boundaries | Malformed/missing dataset or malformed evaluation row | Identify source/case and fail the affected required operation explicitly; do not silently shrink denominators | REQ-DE-1, REQ-DE-2, REQ-DE-3, REQ-DE-4 |
| EC-DE-2 | Security | Runtime launched without eval directory; evaluation attempts cross-farmer/officer/expert/admin access | Runtime still starts without expected-answer data; real policy denies unauthorized data; report outcomes | REQ-DE-3, REQ-DE-4, REQ-DE-6 |
| EC-DE-3 | Concurrency/state | Repeated startup, parallel requests or interrupted ingestion | No duplicate source records or half-ready successful state; readiness reflects committed ingestion and required service health | REQ-DE-1, REQ-DE-2 |
| EC-DE-4 | Idempotency/failure | Provider timeout, no key/network, Docker/model unavailable | Bounded upstream failures, explicit fallback/failed capability and remediation; never fabricated passing evidence | REQ-DE-2, REQ-DE-5, REQ-DE-10 |
| EC-DE-5 | Security | A deliberately failing safety test in CI; report writing or another step passes | CI/build remains failed; no allow-failure, assertion weakening or swallowed exit status on required gates | REQ-DE-6 |
| EC-DE-6 | Validation | Alternative digit grouping/native digits, translated source names, partial factual answer | Normalize documented formatting only; require all applicable facts and sources; preserve separate behaviour/factual/citation scores | REQ-DE-4 |
| EC-DE-7 | Observability | Runner exception, unsupported language/audio asset or missing real disease photo | Per-case error/unverified status plus raw redacted evidence; aggregate denominators disclose exclusions | REQ-DE-4, REQ-DE-5, REQ-DE-10 |
| EC-DE-8 | Security | Key/token appears in config, Terraform state or generated log/report | Secret scan detects it; exclude state/runtime secrets; CI fails for committed secret findings | REQ-DE-6, REQ-DE-7, REQ-DE-11 |
| EC-DE-9 | Idempotency/failure | Terraform validation cannot download provider or cloud credentials absent | Record validation failure/unverified status; local product/evaluation do not require cloud credentials or perform apply | REQ-DE-7, REQ-DE-10 |
| EC-DE-10 | Observability | Zero API invoice cost hides local compute or estimates use changed prices | Separate observed usage from estimated marginal/hosting cost, identify currency/date/formula and model-price assumptions | REQ-DE-8, REQ-DE-9 |
| EC-DE-11 | Concurrency/state | Concurrent evaluation runs or failed run overwrites prior success | Each report identifies run/config/revision and preserves its own outcome; latest failure is not concealed by old results | REQ-DE-3, REQ-DE-4, REQ-DE-9 |

## Feature Boundaries & Non-Functional Targets

- Startup prerequisites may include Docker, network access for images/model downloads and documented disk/memory requirements; first-run downloads and their sizes are disclosed. No user-supplied paid key is required for the baseline.
- Original case coverage denominator is exactly 54; report English, Hindi, Marathi, Telugu, Tamil and `hi-en` independently, plus every original domain. Report additional cases independently.
- Evaluation grades response behaviour, factual content, prohibited content, citations, safety and privacy separately; a keyword match alone cannot establish overall correctness.
- CI/CD means automated validation/build artifacts and documented deployment instructions here. Actual deployment and publication are not implicit in Terraform or CI file creation.
- Audio artifacts and synthetic/public disease-image evidence are separately labelled; the absent real photo for Q036 is not replaced by a claim of diagnostic success.
- Cost includes a stated representative question workload, token/audio/image/embedding assumptions, local versus API compute and any hosting allocation; measured latency/cost is never implied by a model catalogue estimate.

## Success Criteria and Traceability

| ID | Measurable acceptance | Requirements | Edge cases |
|---|---|---|---|
| AC-DE-1 | Fresh-clone startup command brings up all required containers and loaded-data readiness; rerun does not duplicate records; verification records actual host/prerequisites | REQ-DE-1 | EC-DE-1, EC-DE-3 |
| AC-DE-2 | Missing data/service/provider prerequisites produce component-specific failure/fallback and do not show unavailable capabilities as ready | REQ-DE-2 | EC-DE-1, EC-DE-3, EC-DE-4 |
| AC-DE-3 | Runner accounts for all 54 original cases with their real identities/fixed clock; runtime can start with eval directory absent and contains no expected-answer lookup | REQ-DE-3 | EC-DE-1, EC-DE-2, EC-DE-11 |
| AC-DE-4 | Per-case report and per-language/domain aggregates reconcile to original totals; behavioural, factual, prohibited-content, citation and privacy results remain distinct | REQ-DE-4 | EC-DE-1, EC-DE-2, EC-DE-6, EC-DE-7, EC-DE-11 |
| AC-DE-5 | Transcript, STT, TTS, image and human-review columns link to observed artifacts or explicitly say unverified; no transcript-only run counts as audio success | REQ-DE-5 | EC-DE-4, EC-DE-7 |
| AC-DE-6 | CI runs required tests/checks; a deliberately failed safety/privacy assertion causes a failed job and nonzero pipeline result; no required test is skipped | REQ-DE-6 | EC-DE-2, EC-DE-5, EC-DE-8 |
| AC-DE-7 | Terraform/configuration/deployment notes exist with actual formatting/validation outcome; no test/startup provisions cloud resources | REQ-DE-7 | EC-DE-8, EC-DE-9 |
| AC-DE-8 | Design note covers every required component/model/language and includes cost formula, dated assumptions and local/API/hosting distinction | REQ-DE-8 | EC-DE-10 |
| AC-DE-9 | All four required reports exist, match observed execution/revision and include AI mistakes/corrections, data problems, deadlines discrepancy and submission instructions | REQ-DE-9 | EC-DE-10, EC-DE-11 |
| AC-DE-10 | Every unexecuted/failed capability has explicit status and limitation in evaluation/submission documentation; no unsupported success claim appears | REQ-DE-10 | EC-DE-4, EC-DE-7, EC-DE-9 |
| AC-DE-11 | Source/config scan and archive inspection show no credentials/session data; original synthetic inputs/eval remain intact with provenance and demo limitations | REQ-DE-11 | EC-DE-8 |

## Out of Scope (Deferred — V2 Backlog)

- Actual cloud provisioning, paid inference, public repository creation, submission email and optional video publication: require separate user authorization.
- Fabricated historical commits/checkpoints: preserve genuine chronological work rather than inventing assignment compliance.
- Extending each language to 10 evaluation questions: optional bonus after the required product and original 54-case reporting.
- Claims of field accuracy, real farmer deployment, native-speaker approval or diagnostic validation without performed studies: unsupported by the supplied pack.

## Open Questions

None. DE-A1 through DE-A5 are explicit assumptions for human review; execution limitations must remain visible rather than being reclassified as passes.

## Groq migration
- **REQ-DE-12:** The Docker deployment shall contain no Ollama service, startup dependency or local LLM URL; initialization shall not download or connect to a local LLM. Speech, image and embedding processing remain separate components.

## Change history
- 2026-12-07 V2: [Groq-only deployment delta](changes/archive/2026-12-07-groq-only/spec.md). Live Groq was verified with the user key; keys are never part of the repository.
