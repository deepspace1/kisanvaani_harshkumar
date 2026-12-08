# Submission audit

The required submission structure is present. This is a working, tested prototype; it is **not a claim that every requirement or language scenario is fully verified**. The organizer explicitly states that a finished product is not expected and asks for explained decisions and honest reports.

## Required deliverables

| Instruction | Current status | What to do before sending |
|---|---|---|
| Public repository named `kisanvaani-[your-name]` | Not published by this build | Create it and push your chosen history |
| Final commit hash | Must come from your final public commit | Run `git rev-parse HEAD` after the final commit/push |
| One setup/run command with bundled data | Present: `bash scripts/start.sh` | Test from the published clone; configure a private Groq key for live LLM calls |
| README: setup, evaluation and design note | Present | Read it and explain the design in your own words |
| DATA_QUALITY.md | Present | Understand the detected data issues and policy-fact assumption |
| EVALUATION.md | Present | Report 47/54 literal machine checks accurately; explain remaining cases |
| AI_LOG.md | Present and required | Keep it; the assignment permits AI and explicitly requires disclosure |
| Docker backend and one-command startup | Implemented and run locally | Check initialization exits 0 and health returns 200 |
| CI/CD with safety failure blocking build | Workflows present; local checks passed | Push and wait for GitHub Actions to finish; hosted execution is not yet claimed |
| Terraform and cost estimate | Present; local Terraform validation passed | Deployment is optional; do not run apply merely to submit |
| Optional five-minute demo | Not recorded by this build | Record it if useful; include phone-sized and desktop-sized screens |

## Functional evidence and limits

| Area | Evidence / limitation |
|---|---|
| Languages and voice | Interface/text supports English, Hindi, Marathi, Telugu, Tamil and mixed Hindi-English. Generated-audio flows reached sourced answers in English, Hindi, Marathi and Tamil. Telugu speech quality remains a limitation; text fallback is available |
| Mixed speech | Mixed-language transcript cases pass their recorded machine checks. A separate generated mixed-speech sample misrecognized the crop and requested clarification; raw mixed-speech recognition is not verified. Check/edit the transcript and record a real example before claiming it works reliably |
| Sources and numbers | Responses use structured evidence and source cards; document-only policy numbers are validated into derived relational facts. This interpretation is documented |
| Login and privacy | Demo ID login, server sessions, farmer ownership, district policies, assigned expert tickets and PostgreSQL RLS are implemented. Demo ID login is not production identity proof |
| Safety and escalation | Rule checks, expert tickets and reviewed expert next steps are implemented. Arbitrary expert prescriptions and model prose are deliberately withheld |
| Multi-agent design | Orchestrator plus seven specialist tool functions and a final gate are implemented. Explain the deterministic tools/Groq-candidate tradeoff instead of calling it unrestricted autonomous reasoning |
| Knowledge | Actual extraction, scanned-PDF OCR, document versions and multilingual semantic retrieval were exercised |
| Photos | Real image-quality checks and a generic ONNX classifier run. Disease diagnosis is not validated; uncertain questions escalate. The evaluation's real-rust image is absent |
| Evaluation | 54 total; 53 executed; one unverified; zero execution errors; 47 passing all literal machine checks. Some remaining markers need semantic review |
| Native-language review | Telugu/Tamil native-speaker review has not been performed |
| Earlier deadlines/history | This build does not establish compliance with earlier repository/checkpoint deadlines. A fresh history cannot recreate work on earlier dates |

## Deadline and final route

The supplied email says **Tuesday 8 December 2026, 6:00 PM IST**; the PDF brief says **Monday 7 December 2026, 6:00 PM IST**. They conflict. Submit as early as possible today rather than assuming the later deadline resolves the conflict.

Reply to the original Hiyaku Systems email, with the public repository URL, final commit hash and setup command. See SUBMISSION.md and SUBMISSION_EMAIL.txt. Do not include `.env` or API keys.
