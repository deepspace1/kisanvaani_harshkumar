# AI assistance log

AI coding assistance was used for this project, as permitted by the assignment. The log records the main implementation tasks, checks and corrections. It does not claim that the code was written without assistance or that unperformed reviews occurred.

| Task | Assistance used | Validation / correction |
|---|---|---|
| Requirements and design | Codex assisted with the supplied spec-driven workflow, capability boundaries, requirements and task plans | Requirements were checked against the assignment email, brief, data README and evaluation cases |
| Data ingestion | Generated relational import, provenance and validation code | Preserved originals; detected future delivery dates, stale/conflicting prices, null-value semantics and the staff-count discrepancy |
| Knowledge retrieval | Generated document extraction, OCR and multilingual vector retrieval | Actual Tesseract and ONNX/pgvector retrieval ran; unsupported initial embedding choice was replaced with supported quantized multilingual MiniLM |
| Access control | Generated sessions, farmer/district/expert policies and PostgreSQL RLS | Isolation and failed-query cleanup were exercised; database RLS was added after review showed application filtering alone was insufficient |
| Domain tools | Generated the orchestrator, seven specialist functions and localized source-backed responses | Compared outputs against the supplied data, tested cross-domain questions, and changed missing-commodity questions to clarification instead of guessing |
| Safety | Generated and adversarially reviewed response checks | Fixed cross-sentence negation bypasses; unrestricted expert replies were replaced with reviewed next-step options; unverified model prose is withheld |
| Persistence | Generated messages, tickets and idempotency handling | Ticket/message/replay writes were made atomic after partial-write review; latest-history pagination was corrected |
| Speech and photos | Generated audio/media endpoints, image-quality checks and model integration | Fixed PyAV compatibility through decoded PCM; upgraded Whisper after poor small-model samples; capped decoding and rejected repetitive transcripts. ResNet is explicitly non-diagnostic |
| Browser interface | Generated the React interface, role screens, citations and speech controls | Actual desktop/mobile/admin checks exposed and corrected Host-header and Docker DNS proxy issues |
| Groq migration | Replaced the local LLM connection with Groq | Selected an account-available model; replaced a rejected urllib transport with HTTPX; authenticated live completion and application chat succeeded. No key is included in source |
| Deployment and reports | Assisted with Docker, CI/CD, Terraform, evaluation and documentation | Local tests/build/format/validation ran. Hosted CI and cloud deployment are not claimed |

## Evidence and limits

- The latest provider regression run passed **79 tests**, with zero skips and one TestClient dependency warning. Test output is retained in `evaluation/verification/test-results.txt`.
- The original evaluation contains 54 cases: 53 executed, one lacked a real disease image, and 47 passed every literal machine check. This is not an accuracy claim.
- Separate generated-audio checks reached source-backed answers in English, Hindi, Marathi and Tamil. Telugu recognition was poor; repetitive output is rejected. Generated audio is not human-recorded/native-speaker validation.
- Native-speaker review, real-photo disease accuracy, hosted CI execution and cloud deployment remain unverified unless separately documented.
- The earliest main-agent auth/safety test attempt was blocked by dependency installation; no observed-red claim is made for that attempt. Later regression failures and fixes were observed.
- The submission-preparation review corrected the optional deployment workflow's generated backend HCL and clarified setup/Git/demo instructions.

The final evaluation questions were not imported into runtime retrieval, failures were not relabelled as passes, and historical commits/review results were not fabricated.
- Submission preparation keeps the required AI disclosure and measured limitations. A clean source export is provided for owner-controlled commits; no Git history was deleted/backdated and no commits were created for that request.

- An additional generated Hindi-English audio sample misrecognized the crop and produced clarification. It is recorded as a limitation, not a passing mixed-speech answer; typed mixed-language evaluation remains separate.

- Speech debugging reproduced rejection of streaming WebM recordings with no container duration. The service now measures decoded PCM duration with bounded decoding. A regression test failed before the fix and passed after; the running authenticated API successfully transcribed the same streaming sample. This does not establish microphone or native-speaker accuracy.

- At the owner's request, replaced local Faster-Whisper with Groq cloud `whisper-large-v3-turbo`, removed its dependency and startup download, and preserved bounded audio decoding. The server uses the existing private Groq key. All 89 automated tests passed; live authenticated streaming-WebM samples returned transcripts in English, Hindi, Marathi, Telugu and Tamil in 0.66–1.03 seconds. These generated samples do not establish native-speaker accuracy. Evidence: `evaluation/verification/cloud-stt-check.json`. No commit or push was performed.

- Reproduced the submitted transcript's `soyabean` clarification bug. Added explicit soybean spelling/plural aliases without fuzzy matching. Regression tests failed for the missing aliases before the change; all 27 domain/safety tests passed afterward, including a negative substring case.

- A live restart exposed an idle PostgreSQL source-read transaction blocking RLS schema initialization. Confirmed the old read left `INTRANS`; public reads now commit/rollback while holding the store lock, and the real PostgreSQL check returns `IDLE`. All 94 automated tests passed; the running authenticated API answered the reported `soyabean` question successfully.

- Reproduced a cloud STT prompt-echo bug: three seconds of digital silence returned the English glossary prompt `DAP KCC`. Removed all glossary prompting and added a conservative near-silence energy check before cloud inference. New tests failed before the fix and passed afterward. All 23 API/speech tests passed; live streaming-WebM silence now returns HTTP 400 while the normal English speech sample still returns a cloud transcript. This does not prove real microphone capture or universal speech accuracy.

- Added microphone selection, input-level monitoring and temporary recording playback to diagnose real capture failures; gateway now preserves allowlisted silence/format errors. All 24 API/speech tests passed. An isolated Chromium test with a controlled audio input verified actual MediaRecorder capture, nonzero meter, cloud transcription, editable draft, preview playback control and no browser errors; phone width had no horizontal overflow. The user's physical microphone capture remains unverified.

- Updated the chat layout to a viewport-contained shell with a dedicated scroll region, a toolbar outside that region and an anchored composer. Microphone settings open above the composer. Browser checks passed at 1440×900, 1280×720, 390×844, 360×640 and 844×390: no page overflow, stable toolbar/composer while scrolling, usable new-conversation and microphone controls, and no browser errors. Source details remain available inside mobile messages.
