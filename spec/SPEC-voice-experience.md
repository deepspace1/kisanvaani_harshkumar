# Spec: Voice and Browser Experience — V1

Status: implemented-pending-verification — see verification-report.md for gaps
Module ID: voice-experience
Inherits: ../AGENTS.md, ../.specify/constitution.md, capability-map.md
Depends on: identity-access, assistant-core

## Objective and user flows
A farmer who cannot type or read English needs to ask a question aloud, inspect its transcription, and hear the approved answer in their language. The same browser interface must expose text, evidence and handoff status when audio is unavailable. Officers and experts need only their authorized workflows.

Primary actors: farmers, district field officers, domain-authorized experts, and document/user administrators.

Happy path: sign in using the approved demo identity flow; select a language; record or type a question; review/edit a transcript; submit; read the final answer and sources; play its audio; inspect an escalation when the answer requires expert help. Photo questions follow the same approval and citation flow after an image-quality decision.

Failure paths: denied microphone, missing browser recording support, unavailable speech provider, unintelligible input, expired session, rejected image, unsafe agent output and interrupted network each produce an explicit state with an available text or retry action; none authorize bypassing the assistant safety gate.

## Clarifications and stated assumptions
- **Q:** Which folder and boundaries govern this capability? **A — user confirmed:** the supplied KisanVaani folder is authoritative; the user approved the capability map and requested parallel agents.
- **Q:** Which languages are included? **A — assignment plus approved-map scope:** English, Hindi, Marathi, Telugu and Tamil, plus Hindi-English code-mixed input. The assignment minimum is English plus three regional languages; V1 targets all four supplied regional languages to cover the evaluation set.
- **Q:** Is browser-only speech support sufficient? **A — specification assumption:** no. Working STT/TTS must be demonstrated using recorded input and generated output for claimed languages. Browser feature availability alone and transcript-only tests are not speech verification. Text fallback remains required.
- **Q:** What are submission and media limits? **A — proposed defaults for this draft:** text up to 4,000 Unicode code points; recordings up to 60 seconds and 10 MiB; images up to 10 MiB and 20 megapixels. These limits may be adjusted during approval before technical planning.
- **Q:** Must audio send automatically? **A — proposed default:** recording requires explicit start/stop; the resulting transcript is editable and requires explicit send. Audio playback requires a user action and is stoppable.
- **Q:** What counts as browser compatibility? **A — proposed acceptance target:** text, citations and authorized ticket workflows in current Chromium, Firefox and WebKit engines at phone and desktop sizes. Recording/playback use supported browser capabilities with visible fallback when permissions, codecs or provider features are unavailable. No claim of universal microphone access on every browser is made.

## Functional requirements (EARS)
- **REQ-VE-1:** WHEN an authenticated user selects English, Hindi, Marathi, Telugu or Tamil, the interface shall apply that selection to subsequent STT requests, answer-language requests, TTS requests and essential interaction labels, while retaining the original question and allowing Hindi-English mixed content.
- **REQ-VE-2:** WHEN a user starts and stops a supported microphone recording within the stated limits, the interface shall obtain a transcript through the configured STT capability, display that transcript for editing, and submit it only after explicit confirmation.
- **REQ-VE-3:** IF microphone permission, recording support, language capability or transcription fails, THEN the interface shall identify the failed capability, preserve any typed question and offer the text composer without fabricating a transcript.
- **REQ-VE-4:** WHEN a user submits a nonempty question within the text limit, the interface shall show a pending state and then display only the assistant-core final approved answer, clarification, refusal or escalation response together with its supplied citations and caveats.
- **REQ-VE-5:** WHEN a user requests playback of a final approved response, the interface shall synthesize that exact approved answer in the selected supported language and provide stop and replay controls; it shall never synthesize agent drafts, rejected content or a response belonging to a different session.
- **REQ-VE-6:** IF speech generation or playback fails or the selected voice language is unsupported, THEN the interface shall retain the approved text answer, show an explicit audio-unavailable state and offer retry without substituting an unannounced language.
- **REQ-VE-7:** WHEN a user opens an answer's source details, the interface shall show the assistant-provided document and section or table/feed and applicable date, freshness/version caveats, and authorized source information without inventing missing citations or exposing other users' records.
- **REQ-VE-8:** WHEN a user attaches a supported image within the image limit, the interface shall show a preview and the assistant-core quality/analysis outcome; if a retake is requested, it shall display the retake reason and omit diagnostic or spray advice not approved by assistant-core.
- **REQ-VE-9:** WHILE a user is authenticated, the interface shall present only role-appropriate navigation and authorized ticket/record results: farmer own conversation/tickets, officer district scope, expert authorized escalations, and admin document/user management without general farmer-record views.
- **REQ-VE-10:** WHEN assistant-core confirms a persisted escalation, the interface shall display its reference, status and stated next step; it shall display an expert response only after the server authorizes access and approves the response for delivery.
- **REQ-VE-11:** IF a user retries, double-submits, changes language, cancels, logs out or changes identity while an operation is pending, THEN the interface shall prevent duplicate visible messages/tickets for one logical submission and prevent late results or audio from appearing in the wrong conversation, language or session.
- **REQ-VE-12:** The interface shall support all required text and ticket actions without horizontal page scrolling at viewport widths of 320, 390 and 1,440 CSS pixels, keyboard-only operation, visible focus, accessible names for controls, status announcements, and controls at least 44 by 44 CSS pixels for the primary microphone, send and playback actions.
- **REQ-VE-13:** IF an interaction is invalid, fails authorization, exceeds a limit or does not complete, THEN the interface shall show an actionable error without raw server traces, private record content, credentials or tokens, and shall expose a non-sensitive request reference when available.
- **REQ-VE-14:** The interface shall display a visible fictional-data/demo notice and the fixed dataset time, and shall report speech/model capability as available, unavailable or unverified without representing transcript tests or synthetic-photo tests as verified speech or disease-diagnosis accuracy.

## Edge cases and failure modes

| ID | Pillar | Scenario | Expected behavior | Traces to |
|---|---|---|---|---|
| EC-VE-1 | Data validation and boundaries | Blank/whitespace question, over-limit Unicode text, unsupported language or zero-length audio | Reject before submission with a labeled error; preserve draft; permit valid regional-script and mixed-script questions | REQ-VE-1, REQ-VE-2, REQ-VE-4, REQ-VE-13; AC-VE-1, AC-VE-2, AC-VE-4, AC-VE-13 |
| EC-VE-2 | Data validation and boundaries | Over-limit image/audio, spoofed file type, corrupt image or dark/blurry supplied image | Reject invalid media or display server retake decision; do not invent image conclusions | REQ-VE-2, REQ-VE-8, REQ-VE-13; AC-VE-2, AC-VE-8, AC-VE-13 |
| EC-VE-3 | Security and least privilege | HTML/script-like answer/source text, unauthorized source URL, forged role or direct expert/admin navigation | Render inert text and authorized source references only; server denial remains authoritative; no private information from hidden screens | REQ-VE-4, REQ-VE-7, REQ-VE-9; AC-VE-4, AC-VE-7, AC-VE-9 |
| EC-VE-4 | Security and least privilege | Rejected agent output reaches client or playback action targets another session's response | No display or audio of rejected content; playback must reference current authorized approved content | REQ-VE-4, REQ-VE-5, REQ-VE-9; AC-VE-4, AC-VE-5, AC-VE-9 |
| EC-VE-5 | Concurrency and state | Rapid send taps, response after language switch, logout during recording/TTS or identity switch during pending chat | One logical visible submission; stop recording/audio and discard stale results; no old private content remains after logout | REQ-VE-1, REQ-VE-5, REQ-VE-9, REQ-VE-11; AC-VE-1, AC-VE-5, AC-VE-9, AC-VE-11 |
| EC-VE-6 | Idempotency and failure | Lost chat response followed by retry after escalation was created | Retry same logical request using assistant-core replay semantics; show existing authorized ticket rather than duplicate or falsely confirmed ticket | REQ-VE-10, REQ-VE-11; AC-VE-10, AC-VE-11 |
| EC-VE-7 | Idempotency and failure | Microphone denied, no recorder, unsupported speech language, provider/network timeout or playback rejection | Visible capability-specific failure; typed text or approved answer stays usable; retry is explicit and cannot produce substituted-language audio | REQ-VE-2, REQ-VE-3, REQ-VE-5, REQ-VE-6; AC-VE-2, AC-VE-3, AC-VE-5, AC-VE-6 |
| EC-VE-8 | Observability | Server error includes trace/PII; diagnostic event triggered by audio failure | User sees sanitized message and optional opaque request reference; diagnostics omit raw audio, transcript, names, phone numbers, tokens and private answers | REQ-VE-13; AC-VE-13 |
| EC-VE-9 | Observability | No actual audio test or native-speaker review has occurred | Capability/report labels remain unverified; no diagnostic-accuracy claim follows from synthetic quality fixtures | REQ-VE-14; AC-VE-14 |
| EC-VE-10 | Data validation and boundaries | Regional-script long answer, keyboard-only source panel, enlarged text at phone width | No page-level horizontal overflow; controls remain operable, labeled and focused; source/next-step content remains reachable | REQ-VE-7, REQ-VE-10, REQ-VE-12; AC-VE-7, AC-VE-10, AC-VE-12 |

## Feature boundaries and non-functional targets
- Proposed interaction feedback target: a send/record/play action visibly changes state within 250 ms in local browser verification. Transcription and model response duration are measured separately; no fabricated provider-latency guarantee.
- Proposed pending-operation timeout: stop waiting and show retry/text recovery within 45 seconds for a question request, with cancellation available before that limit. Individual provider timeouts may be shorter; audio transcription is timed separately and must return a result or explicit failure within 45 seconds after upload completes.
- Speech and images require a browser capability and provider availability check. Text remains the minimum browser path, including when no microphone permission is granted.
- Answer text is approved by assistant-core; the UI must not translate, paraphrase or add numeric values after approval. Visible timestamps and dataset notices are interface metadata, distinct from numeric advice.
- Recording is opt-in per action. Raw audio is not retained in browser persistent storage or diagnostics. Private conversations are not placed in shared caches.
- Accessibility acceptance includes semantic controls, labels independent of icons/colors, keyboard focus restoration after dialogs, and reduced-motion preference for optional animation.
- This module owns presentation and speech interaction. It does not authorize private records, decide crop diagnosis, resolve source conflicts, persist escalations independently or choose safety thresholds.

## Success criteria
- **AC-VE-1:** For each of the five languages and one Hindi-English input, language selection, essential labels and downstream language requests match the selected language; original question script is preserved. Unsupported selection is rejected. Verifies REQ-VE-1 and EC-VE-1/5.
- **AC-VE-2:** A recorded, intelligible market or order question in each claimed speech language produces a nonempty editable transcript and is not sent before confirmation; 60-second/10-MiB and empty-media boundaries are exercised. Record audio evidence separately from mocked/provider-contract tests. Verifies REQ-VE-2 and EC-VE-1/2/7.
- **AC-VE-3:** Permission denial, unavailable recorder and STT failure each expose text entry and a specific failure state without invented transcript or lost draft. Verifies REQ-VE-3 and EC-VE-7.
- **AC-VE-4:** Valid text produces one pending state and one approved outcome; blank/oversized submissions fail validation. Injected draft/rejected responses never render and markup-like answer content executes no script. Verifies REQ-VE-4 and EC-VE-1/3/4.
- **AC-VE-5:** In each claimed speech language, a recorded playback artifact corresponds to the exact approved text; stop/replay work, and draft/rejected/other-session content cannot be synthesized. Verifies REQ-VE-5 and EC-VE-4/5/7.
- **AC-VE-6:** Missing voice capability, synthesis timeout and denied playback each preserve text and offer retry; none silently changes language. Verifies REQ-VE-6 and EC-VE-7.
- **AC-VE-7:** Table/feed answers show source and date; document answers show document and section; stale/version caveats remain visible; unauthorized source access leaks no records. Verifies REQ-VE-7 and EC-VE-3/10.
- **AC-VE-8:** Supported image shows preview; the supplied dark and blurry fixtures produce retake presentation; malformed, spoofed and oversized files do not yield diagnosis or spray content. Verifies REQ-VE-8 and EC-VE-2.
- **AC-VE-9:** Farmer, officer, expert and admin sessions expose only their server-authorized navigation/results; direct unauthorized routes and logout expose no cached private response. Verifies REQ-VE-9 and EC-VE-3/4/5.
- **AC-VE-10:** A confirmed escalation displays the persisted reference/status/next step; failed persistence is not represented as a ticket; expert replies appear only after server authorization and final approval. Verifies REQ-VE-10 and EC-VE-6/10.
- **AC-VE-11:** Double tap, lost response/retry, language switch and logout/identity change during pending chat/recording/playback each preserve one logical message/ticket and suppress stale private results/audio. Verifies REQ-VE-11 and EC-VE-5/6.
- **AC-VE-12:** At 320, 390 and 1,440 CSS pixels in the browser targets, login, text chat, source inspection and authorized ticket actions complete without page overflow; keyboard-only use, named primary controls, 44-pixel targets and status announcements are checked. Regional text and enlarged text remain reachable. Verifies REQ-VE-12 and EC-VE-10.
- **AC-VE-13:** Validation, authorization, timeout and server failures show a recovery action and no raw trace/PII/token; captured diagnostics exclude raw audio, transcript, names, phone numbers and private answers. Verifies REQ-VE-13 and EC-VE-1/2/8.
- **AC-VE-14:** UI and verification evidence identify fictional data/fixed dataset time, available versus unavailable capabilities, actual audio checks, and unverified native-language review or disease accuracy without substituting transcript/synthetic-image success. Verifies REQ-VE-14 and EC-VE-9.

## Out of scope (deferred — V2 backlog)
- Native mobile apps, telephony/IVR, WhatsApp and offline speech models installed on a farmer's phone: browser submission is the assignment scope.
- Continuous listening, background recording, automatic sending of speech and automatic audio playback: explicit user controls are the V1 default.
- Production identity proofing and administrative privilege decisions in the UI: identity-access owns authorization; supplied identities are demo identities.
- Human native-language review claims without an actual reviewer, and crop-diagnosis accuracy claims based on the synthetic leaf fixture: evidence must be obtained before making those claims.

## Open questions
None. Defaults above remain proposed requirements pending human approval; model/provider and implementation choices belong to the technical planning phase.
