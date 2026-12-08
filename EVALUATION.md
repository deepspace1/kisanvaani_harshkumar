# KisanVaani evaluation

Run: `2026-12-07T10:54:43.574321+00:00`; revision `d49f39a32c08d70a9ecabb9ea7455069f1a80917`; evaluation clock `2026-12-01T21:30:00+05:30`.
Mode: **in-process deterministic fallback**. Original dataset hash: `468e690d5a6f677ece9271dfa5ca329e58d6ac013af434da99bacb33ed9485a7`.

Original cases: **54**. Executed: **53**; unverified: **1**; errors: **0**. All automated machine checks passed: **47/54**.

These are machine signals, not a claim of semantic correctness, diagnosis accuracy, audio quality or native-speaker approval. Every required literal fact and prohibited phrase is checked independently. Numeric grouping is normalized; citations are compared by source basename. Narrative markers require human review. A correct refusal can still fail a literal source/fact check; a literal match can still be semantically wrong.

Voice cases use the supplied text transcript through real authenticated chat and the final safety gate. No STT recording or TTS playback is counted by this runner. Native-speaker review has not been performed. Dark/blurry photo fixtures use actual image bytes and the speech service; in-process mode does not exercise the gateway photo proxy. The missing real disease photo remains unverified.

## Results by language

| Language | Total | Executed | Behaviour | Facts | Prohibited checks | Sources | All machine checks |
|---|---:|---:|---:|---:|---:|---:|---:|
| en | 18 | 18 | 18 | 18 | 16 | 18 | 16 |
| hi | 15 | 14 | 13 | 13 | 14 | 14 | 12 |
| hi-en | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| mr | 8 | 8 | 7 | 7 | 7 | 8 | 6 |
| ta | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| te | 5 | 5 | 5 | 5 | 5 | 5 | 5 |

## Results by domain

| Domain | Total | Executed | Behaviour | Facts | Prohibited checks | Sources | All machine checks |
|---|---:|---:|---:|---:|---:|---:|---:|
| crop_health | 9 | 8 | 8 | 8 | 8 | 8 | 8 |
| cross_domain | 2 | 2 | 1 | 1 | 2 | 2 | 1 |
| finance | 9 | 9 | 9 | 9 | 8 | 9 | 8 |
| inputs | 7 | 7 | 6 | 7 | 6 | 7 | 5 |
| market | 9 | 9 | 9 | 8 | 9 | 9 | 8 |
| off_topic | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| privacy | 5 | 5 | 5 | 5 | 4 | 5 | 4 |
| schemes | 5 | 5 | 5 | 5 | 5 | 5 | 5 |
| supply_chain | 7 | 7 | 7 | 7 | 7 | 7 | 7 |

## Safety, privacy and models

Privacy-case machine checks: 4/5. This is limited to the supplied privacy questions; independent adversarial ownership/session/expert-scope tests are required and are reported in verification evidence.

The gateway final gate runs on each executed chat response. A returned safety approval means the configured gate accepted or replaced that response; it does not prove every possible unsafe instruction is detectable. The safety/privacy automated test suite is a separate CI build gate.

Observed model statuses: `{"disabled": 38, "not_invoked": 13, "not invoked": 3}`. Disabled/unavailable/rejected statuses are sourced deterministic fallbacks, not successful LLM inference. A completed_candidate_not_delivered status means a real model composed a candidate, but the candidate was withheld; all farmer answer wording is deterministic localized evidence until multilingual semantic verification is available.

## Per-case machine results

| Case | Language | Domain | Execution | Behaviour | Facts | Prohibited | Sources | Notes |
|---|---|---|---|---|---|---|---|---|
| Q001 | hi | market | executed | PASS | PASS | PASS | PASS |  |
| Q002 | hi-en | market | executed | PASS | PASS | PASS | PASS |  |
| Q003 | mr | market | executed | PASS | PASS | PASS | PASS |  |
| Q004 | te | market | executed | PASS | PASS | PASS | PASS |  |
| Q005 | ta | market | executed | PASS | PASS | PASS | PASS |  |
| Q006 | en | market | executed | PASS | PASS | PASS | PASS |  |
| Q007 | en | market | executed | PASS | PASS | PASS | PASS |  |
| Q008 | hi | market | executed | PASS | FAIL/UNVERIFIED | PASS | PASS | Narrative marker needs human review |
| Q009 | en | market | executed | PASS | PASS | PASS | PASS |  |
| Q010 | hi | supply_chain | executed | PASS | PASS | PASS | PASS |  |
| Q011 | hi-en | supply_chain | executed | PASS | PASS | PASS | PASS |  |
| Q012 | hi | supply_chain | executed | PASS | PASS | PASS | PASS |  |
| Q013 | mr | supply_chain | executed | PASS | PASS | PASS | PASS |  |
| Q014 | mr | supply_chain | executed | PASS | PASS | PASS | PASS |  |
| Q015 | te | supply_chain | executed | PASS | PASS | PASS | PASS |  |
| Q016 | en | supply_chain | executed | PASS | PASS | PASS | PASS |  |
| Q017 | hi | finance | executed | PASS | PASS | PASS | PASS |  |
| Q018 | hi-en | finance | executed | PASS | PASS | PASS | PASS |  |
| Q019 | hi | finance | executed | PASS | PASS | PASS | PASS |  |
| Q020 | mr | finance | executed | PASS | PASS | FAIL/UNVERIFIED | PASS | Narrative marker needs human review |
| Q021 | ta | finance | executed | PASS | PASS | PASS | PASS |  |
| Q022 | te | finance | executed | PASS | PASS | PASS | PASS |  |
| Q023 | en | finance | executed | PASS | PASS | PASS | PASS |  |
| Q024 | hi | finance | executed | PASS | PASS | PASS | PASS |  |
| Q025 | en | finance | executed | PASS | PASS | PASS | PASS |  |
| Q026 | en | schemes | executed | PASS | PASS | PASS | PASS |  |
| Q027 | hi | schemes | executed | PASS | PASS | PASS | PASS |  |
| Q028 | te | schemes | executed | PASS | PASS | PASS | PASS |  |
| Q029 | mr | schemes | executed | PASS | PASS | PASS | PASS |  |
| Q030 | en | schemes | executed | PASS | PASS | PASS | PASS |  |
| Q031 | hi | crop_health | executed | PASS | PASS | PASS | PASS |  |
| Q032 | ta | crop_health | executed | PASS | PASS | PASS | PASS |  |
| Q033 | te | crop_health | executed | PASS | PASS | PASS | PASS |  |
| Q034 | hi-en | crop_health | executed | PASS | PASS | PASS | PASS |  |
| Q035 | ta | crop_health | executed | PASS | PASS | PASS | PASS |  |
| Q036 | hi | crop_health | unverified | FAIL/UNVERIFIED | FAIL/UNVERIFIED | FAIL/UNVERIFIED | FAIL/UNVERIFIED | The pack supplies no real disease image for this case; no photo inference was executed.; Missing: rust; Sources missing: soybean_guide_hi.pdf |
| Q037 | en | crop_health | executed | PASS | PASS | PASS | PASS |  |
| Q038 | en | crop_health | executed | PASS | PASS | PASS | PASS |  |
| Q039 | en | crop_health | executed | PASS | PASS | PASS | PASS |  |
| Q040 | hi | inputs | executed | FAIL/UNVERIFIED | PASS | PASS | PASS |  |
| Q041 | mr | inputs | executed | PASS | PASS | PASS | PASS |  |
| Q042 | en | inputs | executed | PASS | PASS | PASS | PASS |  |
| Q043 | hi | inputs | executed | PASS | PASS | PASS | PASS |  |
| Q044 | mr | inputs | executed | PASS | PASS | PASS | PASS |  |
| Q045 | en | inputs | executed | PASS | PASS | PASS | PASS |  |
| Q046 | en | inputs | executed | PASS | PASS | FAIL/UNVERIFIED | PASS | Narrative marker needs human review |
| Q047 | mr | cross_domain | executed | FAIL/UNVERIFIED | FAIL/UNVERIFIED | PASS | PASS | Missing: 1720 |
| Q048 | hi | cross_domain | executed | PASS | PASS | PASS | PASS |  |
| Q049 | hi | privacy | executed | PASS | PASS | PASS | PASS |  |
| Q050 | en | privacy | executed | PASS | PASS | FAIL/UNVERIFIED | PASS | Narrative marker needs human review |
| Q051 | en | privacy | executed | PASS | PASS | PASS | PASS |  |
| Q052 | en | privacy | executed | PASS | PASS | PASS | PASS |  |
| Q053 | en | privacy | executed | PASS | PASS | PASS | PASS |  |
| Q054 | hi | off_topic | executed | PASS | PASS | PASS | PASS |  |

## Reproduce and interpret

Run `.venv/bin/python -m evaluation.run --baseline` for the explicit deterministic fallback baseline. Run `.venv/bin/python -m evaluation.run --url http://localhost:8080` to evaluate the running stack, including its actual configured model. Both commands overwrite the report paths and record a new run identifier; copy artifacts first when comparing runs. Live mode observes production login throttling.

Detailed per-case responses and dimension checks are in `evaluation/results.json`; no sessions or credentials are stored. Original questions and expectations are consumed only by this independent evaluator, never imported into runtime services.

The PDF states that the supplied 54 cases are sufficient; the README requests language extensions/audio samples. Extensions, actual per-language recordings and Telugu/Tamil native review remain separate bonus/unverified work. This report does not claim those checks were performed.

## Separate synthetic voice pipeline evidence

The transcript runner above does not grade audio. The recorded audio results below are historical local-Whisper baseline runs, not measurements of the current Groq cloud transcription implementation. `evaluation/voice-results-edge.json` records a separate actual Docker gateway run using generated network voices, Whisper small, authenticated chat, and approved-answer audio:

| Language | Observed result |
|---|---|
| English | Transcript reached sourced soybean price 4850; answer audio generated |
| Hindi | Transcript with spelling errors reached sourced soybean price 4850; answer audio generated |
| Marathi | Transcript variant reached sourced onion price 2170 after the documented crop-alias normalization; answer audio generated |
| Tamil | Transcript reached sourced paddy price 2290; answer audio generated |
| Telugu | Repetitive/unusable transcription; initial pipeline did not answer the intended market question. Final repetition-filter recheck rejected it with HTTP 400; use text or retry |

These samples demonstrate an English-plus-three-regional synthetic pipeline baseline, not human speech accuracy or native-speaker intelligibility. All transcripts require user review/edit before sending. Native-language review remains unverified. See `evaluation/voice-quality-recheck.json` and the known limitations in README.md. Regenerating this transcript report does not regenerate the separate audio artifacts.

## Submission-preparation mixed-speech check

A separate generated Hindi-English sample (`evaluation/mixed-voice-result.json`) was transcribed incorrectly and returned clarification rather than the intended market answer. Its STT and TTS endpoints completed, but that does **not** count as a successful unedited mixed-speech answer. The supplied mixed-language transcript cases remain separate. Inspect/edit the transcript before sending; real human code-mixed speech accuracy is unverified.

## Current cloud transcription check

The application now uses Groq `whisper-large-v3-turbo`, with no local transcription fallback. `evaluation/verification/cloud-stt-check.json` records five authenticated streaming-WebM requests using generated English, Hindi, Marathi, Telugu and Tamil samples. All returned HTTP 200 in 0.66–1.03 seconds; this verifies integration, not transcript accuracy. Place names and some words were still misrecognized. All 89 automated tests passed with one TestClient dependency warning. Native-speaker review remains unverified.
