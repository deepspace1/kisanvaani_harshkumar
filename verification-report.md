# Verification report

**Local build and regression checks pass. Full specification verification still has gaps.** This report separates executed checks from work that has not been validated.

## Current configuration

The language-model provider is **Groq, openai/gpt-oss-20b**. A live authenticated completion and a source-backed application chat succeeded. The Docker application has no Ollama service, URL, startup dependency or local LLM fallback. Speech, image processing and embeddings remain local backend components.

API credentials are supplied through ignored `.env`, not source control. The provider health field reports configuration without revealing the key. Groq output remains subject to the existing candidate-withholding and grounding policy described in README.md.

## Executed checks

| Check | Result / evidence |
|---|---|
| Full Python suite | **79 passed, zero skipped**, exit0; one pre-existing TestClient deprecation warning. `tasks/groq-tests.txt` |
| Ruff lint and format | Passed; format check reported27 files already formatted |
| Frontend production build | Passed; current output in `tasks/submission-ui-build.txt` |
| Credential/private-state/execution-sink check | Zero findings under the configured focused scan; not a comprehensive security proof |
| Docker initialization and health | Initialization exited0; application services ran; public health returned HTTP200 |
| Groq integration | Direct completion and application chat succeeded; evidence in `spec/changes/archive/2026-12-07-groq-only/` |
| Document extraction and OCR | Native text extraction and actual Tesseract OCR of the scanned circular executed |
| Semantic retrieval | Actual multilingual ONNX retrieval and PostgreSQL pgvector queries executed, including Tamil-to-Hindi soybean retrieval |
| PostgreSQL privacy | Forced RLS, non-bypass reader, farmer/district scopes, default denial and failed-query cleanup checked against PostgreSQL. Reproducible helper: `tests/test_data.py::assert_postgres_rls` |
| Browser | Real Chromium checks covered login, Hindi chat, citations, playback request,320/390px layouts without page overflow, and admin identity disable/re-enable |
| Photo handling | Supplied dark/blurry fixtures requested retakes. A clear synthetic fixture executed ONNX inference and persisted an expert escalation; `evaluation/photo-verification.json` |
| Synthetic voice | English, Hindi, Marathi and Tamil samples reached source-backed market answers and generated answer audio. Telugu recognition was poor; repetitive output is rejected. `evaluation/voice-results-edge.json` and `evaluation/voice-quality-recheck.json` |
| Terraform | Local formatting and validation passed; `tasks/terraform-validation.txt` and the current submission validation output |
| Optional deployment backend generation | Generated multiline backend HCL was checked after correcting its shell formatting; no cloud resources were created |

The original44 data-pack files were also compared by content hash against the supplied originals. Source files were preserved rather than cleaned in place.

## Evaluation interpretation

The original dataset contains54 cases. The recorded deterministic transcript run executed53, left one without its required real image unverified, and reported zero execution errors. **47/54 passed every literal machine check**. This is not a semantic accuracy score.

EVALUATION.md provides the language/domain breakdown and per-case results. Remaining nonpasses include narrative review markers, conservative outcome differences, the missing real image and a historical-price benchmark discrepancy. Expected answers were not imported into production retrieval or hardcoded to obtain passes.

Reports are dated execution artifacts. Some record earlier working-source revision hashes/provider baselines. If the owner creates a new Git history, those hashes do not become commits in that new repository. Regenerate reports from the final source if a new run is needed; do not manually relabel failures or revise run provenance.

## Remaining verification gaps

- **Telugu speech quality:** the interface and text path support Telugu; the measured speech sample did not produce a usable question. The synthetic English-plus-three-regional baseline was demonstrated with Hindi, Marathi and Tamil. Native human speech accuracy is not established by these samples.
- **Mixed-speech recognition:** a generated Hindi-English sample misrecognized the crop and returned clarification. Successful transcript tests do not establish unedited mixed-speech accuracy; see `evaluation/mixed-voice-result.json`.
- **Native-language review:** Telugu/Tamil wording and speech intelligibility have not been checked by native speakers.
- **Real-photo evaluation:** Q036 lacks a supplied real disease image. ResNet18 is a generic object classifier, not a validated crop-disease model; uncertain interpretation escalates.
- **Complete specification coverage:** the original traceability plan accounts for184 requirement/acceptance/edge-case identifiers, but not every criterion has exhaustive executed proof. The project is not labelled fully VERIFIED.
- **Hosted CI:** workflow files and local checks exist; GitHub Actions must run after publication. A local passing suite is not a hosted CI result.
- **Production/deployment:** no cloud apply, public HTTPS deployment, load/stress guarantee, distributed state, backup verification or production identity proofing is claimed. Demo ID selection intentionally allows impersonation and must not protect real records.
- **Historical checkpoints:** the local build does not establish compliance with earlier repository/commit deadlines. Do not fabricate dates or historical checkpoints.

## Scope of the safety design

The final gate checks supported numbers and prohibited instructions. Review found and corrected cross-sentence refusal bypasses, unsafe expert free-text and generated treatment additions. Delivered responses now retain deterministic localized evidence, and expert replies are reviewed next-step options. These are deliberate restrictions, not a proof that arbitrary natural-language advice can always be made safe.

Ticket/message/replay writes commit atomically; failure/rollback/retry and latest-history pagination have regression coverage. See the tests and AI_LOG.md for corrections and limitations.

## Reproduce

Use the setup, test, evaluation and provider instructions in README.md. SUBMISSION_AUDIT.md maps the organizer's instructions to deliverables. SUBMISSION.md and WEBSITE_GUIDE.md cover publication and manual use.
