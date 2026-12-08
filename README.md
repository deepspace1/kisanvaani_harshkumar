# KisanVaani · किसान की अपनी आवाज़

A multilingual voice-and-text workspace for the **fictional KrishiSathi cooperative**. It answers from the supplied records, shows its sources, and routes uncertain or unsafe questions to an authorized expert. The interface supports English, Hindi, Marathi, Telugu, Tamil and mixed Hindi-English, on phones and desktops.

All names, products, prices, rates and doses are synthetic assignment data. They are not real farming or financial advice. Business time is fixed at **1 December 2026, 21:30 IST**. Authentication is an explicitly labelled demo using supplied IDs, not production identity verification.

## Start from a fresh clone

Prerequisites: Docker Engine/Desktop with Compose v2, a running Docker daemon, network access for initial images/models, and a browser. Allow **8 GB RAM minimum, preferably 12 GB**, several GB of disk space, and several minutes for the first model downloads. Inference is on the server CPU; the phone needs only a browser.

From the repository root, run this one command:

```bash
bash scripts/start.sh
```

Open **[http://localhost:8080](http://localhost:8080)**. A Groq API key is required for language-model calls; no local LLM is used. Add `GROQ_API_KEY=your-key` to `.env` (copy `.env.example` first if needed). Without a key the app remains available with source-backed deterministic text and reports `missing_credentials`. No cloud infrastructure account is needed. The script creates a protected ignored `.env`, generates a local database password, builds the services and loads the bundled original data. An initialization container performs OCR and warms the embedding, speech and image models before dependent services start. Download speed affects first startup.

```bash
docker compose logs -f initialize   # watch initial model/data loading
docker compose ps -a               # initialize should exit 0; services should be running
docker compose logs --tail=50 gateway assistant speech knowledge
docker compose down                # stop while preserving data/model volumes
```

If initialization fails, inspect its log, restore network access and rerun the startup command. Do not delete model/database volumes merely to retry. If port 8080 is occupied, set `APP_PORT=8081` in `.env` and rerun. Microphone capture needs localhost or HTTPS and browser permission. Remote HTTP remains usable through text entry; use a localhost SSH tunnel or an HTTPS proxy for remote microphones.

The source pack is included at `data/kisanvaani-data-pack/`; no path outside the clone is needed. Originals are preserved. Evaluation answers are never ingested by runtime retrieval.

For a guided walkthrough, see [WEBSITE_GUIDE.md](WEBSITE_GUIDE.md). For the exact Git/email steps, see [SUBMISSION.md](SUBMISSION.md) and [submission audit](SUBMISSION_AUDIT.md). If you change `.env` after startup, rerun `bash scripts/start.sh` to reload the container environment.

## Try the product

Choose a demo profile. The chooser exposes synthetic IDs, roles and districts rather than names/phone numbers.

| Identity | Role | Example |
|---|---|---|
| F0001 | Indore farmer | “इंदौर मंडी में आज सोयाबीन का भाव क्या है?” or “मेरा DAP का ऑर्डर कब आएगा?” |
| F0012 | Nashik farmer | “उद्या कांद्यावर फवारणी करू का?” |
| F0023 | Warangal farmer | “నా రుణం వాయిదా ఎప్పుడు కట్టాలి?” |
| F0033 | Thanjavur farmer | “என் பயிர் காப்பீட்டு பணம் வந்ததா?” |
| S001 | Indore officer | F0023's loan is refused because Warangal is outside the district |
| S005 | Warangal officer | F0023's loan is available within the district |
| S101 | Crop/inputs expert | Claim an eligible ticket, then send a reviewed next step |
| S900 | Administrator | Inspect/reindex documents and enable/disable demo identities; farmer records remain unavailable |

Select a language, type a question or record speech, review/edit the transcript, then send. An answer shows dated source cards and participating agents. Listen plays only a stored, authorized, final-approved answer. Attach a crop photo to run actual image-quality checks; unclear/uncertain disease questions go to experts. Follow a persisted request in **Expert support**. Experts must claim a matching-domain ticket before seeing its private contents.

Administration uses document/version cards and identity controls. The historical 2025 subsidy circular remains available to authorized historical requests but is excluded from current-policy guidance.

## Design note

```mermaid
flowchart TD
  W["React browser / nginx"] --> G["Gateway: verified demo sessions, authorization, final gate, tickets"]
  G --> A["Assistant: orchestrator + specialist agents"]
  A --> K["Knowledge: extraction, OCR, semantic retrieval"]
  A --> P["PostgreSQL source records + RLS"]
  K --> V["PostgreSQL pgvector passages"]
  A --> L["Groq API: candidate composition"]
  G --> S["Speech/photo: Whisper, eSpeak, ONNX vision"]
  G --> R["SQLite WAL: sessions, messages, atomic replay, ticket events"]
  I["Initialization: validated pack + model warmup"] --> P
  I --> V
```

Backend services are separate containers: gateway, assistant, knowledge and speech/photo, plus PostgreSQL and an initialization job. Agent boundaries are independent of service boundaries. The shared Python source library gives typed tools one validation policy; internal HTTP endpoints require a generated shared secret and are not published as host ports. The gateway's single worker keeps SQLite WAL state on a persisted volume; this is not a horizontally distributed state design.

The **orchestrator** routes to seven specialist functions. **Market** reads dated mandi/feed and procurement facts. **Supply chain** checks depots, stock, orders and storage without claiming to place orders/bookings. **Finance** reads scoped loans, ledger and insurance, refusing borrowing/waiver decisions. **Schemes** uses effective policy facts and scoped applications. **Crop health** retrieves supporting crop documents and escalates unsupported diagnoses. **Inputs/spraying** validates approved product/crop/target limits. **Weather** provides the district forecast and spray exclusion checks. Cross-domain questions combine these typed results, such as DAP/ledger and onion/storage/loan facts.

Every numeric answer value is authorized by structured evidence, including calculation operands. A final independent gate rejects unsupported numbers and prohibited instructions before display or speech. The input glossary and chemical aliases include local scripts and romanised names. Private retrieval is scoped before model context, with forced PostgreSQL RLS using a non-bypass reader role and transaction-local allowed farmer IDs. Farmer, officer, assigned expert and admin scopes differ; admins cannot browse farmer records.

### Models and tradeoffs

| Capability | Choice | Why / limitation |
|---|---|---|
| LLM | Groq API, configurable `GROQ_MODEL` (default `openai/gpt-oss-20b`) | Uses the environment-supplied `GROQ_API_KEY` with a bounded timeout. There is no local language-model connection or provider fallback. After adversarial review, delivered answers retain deterministic localized source evidence; unverified model prose is withheld. The model is not trusted to invent advice or values. |
| Embeddings | Quantized `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, FastEmbed/ONNX, 384 dimensions | Local multilingual semantic search; actual cross-language retrieval was checked. Deployment queries use pgvector. SQLite/NumPy exists for local unit tests, not as the deployed vector database. |
| STT | Faster-Whisper, configured through `WHISPER_MODEL` | Default Whisper small CPU int8 multilingual recognition with a public glossary prompt. Transcript quality is checked separately from text responses; the user edits before sending. See recorded voice evidence and its limits below. |
| TTS | Edge network voices with local eSpeak NG fallback | No key needed; online voices preserve the selected language and an explicit provider header discloses local fallback. eSpeak is robotic; native-speaker intelligibility has not been reviewed. Only authorized stored final responses can be synthesized through the public API. |
| Photo | Actual brightness/sharpness analysis plus quantized ResNet-18 ONNX | The object classifier is **not a validated crop-disease model**. It runs on quality-passing photos, but uncertain disease interpretation is escalated. Passing synthetic quality images does not establish diagnostic accuracy. |
| OCR | Tesseract, scanned 2025 circular | Real OCR from pixels, with document/version provenance; the superseded scan cannot become current subsidy guidance. |

Configure `.env` with `LLM_PROVIDER=groq`, `GROQ_API_KEY` and optionally `GROQ_MODEL`. The adapter calls only Groq chat completions. Missing credentials, API failures and rejected output are reported explicitly; they never start or connect to a local LLM. The current Groq integration was verified with a live key and `openai/gpt-oss-20b`; a fresh clone requires your own key. Account/model availability, pricing and free-tier quotas must be checked with [Groq](https://console.groq.com/docs/models). Never commit `.env`. Candidates retain the existing safety/withholding policy. `TTS_PROVIDER=edge` selects the default clearer network voice; if unavailable, local eSpeak uses the same selected language and discloses its fallback in response headers. Set `TTS_PROVIDER=espeak` for wholly local synthesis.

The application no longer deploys or downloads Ollama. Existing unused model volumes are preserved during migration rather than deleted. Local embeddings, speech and photo processing remain separate from this language-model change.

### Data decisions and assumptions

See [DATA_QUALITY.md](DATA_QUALITY.md) for observed row-level problems and treatment. Four future-dated delivered orders are flagged rather than confirmed; the stale Erode feed retains its date/conflict; null awards/payments remain unknown rather than zero. Actual staff rows govern access.

The pack requires every answer number to come from a table/feed, but subsidy rates/caps exist only in PDFs. We resolve this explicitly by validating extracted numeric policies into a relational `derived_policy_facts` table with original document, section, version and effective-date provenance. Arithmetic retains policy and recorded-land operands. A requested area is explicitly user input, capped by the recorded land and policy area limit; the result is a conditional typed calculation, not a model-invented fact. This interpretation is disclosed, not presented as an organizer clarification.

The briefing PDF permits the original 54 evaluation questions; its statement takes precedence over the README's requested extension. Email and PDF deadlines conflict; development targeted the user's today deadline. Genuine local history starts on 7 December; earlier checkpoints/history are not fabricated.

## Evaluation and verification

For development/evaluation outside containers, use Python 3.12 and Node 22:

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest tests -q
.venv/bin/ruff check services tests evaluation
npm --prefix frontend ci
npm --prefix frontend run build
.venv/bin/python -m evaluation.run --baseline
```

OCR, FFmpeg and eSpeak NG must be installed on the host for the corresponding local tests; Docker already includes them. The semantic integration test downloads/caches the actual embedding model. Python runtime direct dependencies are pinned in `requirements.lock`; frontend resolution is in `frontend/package-lock.json`.

Run against the complete deployed gateway with:

```bash
.venv/bin/python -m evaluation.run --url http://localhost:8080 \
  --output evaluation/live-results.json --report evaluation/LIVE_EVALUATION.md
```

Reports keep all 54 cases in the denominator and separate behaviour, facts, prohibited content and citations. **Machine checks are not an accuracy claim.** Narrative markers needing human review are not counted as passes. The missing real disease photo for Q036 remains unverified. The Q047 benchmark expects a particular historical price that differs from the full-month starting observation; the system does not hardcode the expected answer to pass.

See [EVALUATION.md](EVALUATION.md), [verification-report.md](verification-report.md) and [AI_LOG.md](AI_LOG.md). Transcript evaluation does not establish STT/TTS success. Synthetic voice pipeline checks are separate:

```bash
.venv/bin/python scripts/check_voice.py --url http://localhost:8080 --voice-source edge
```

This generates explicit synthetic input audio, checks transcription, sends the result through authenticated chat and requests approved-answer audio. `evaluation/voice-results-edge.json` and audio artifacts record what actually happened. They are not human recordings or native-language review.

CI runs required safety/privacy assertions, the full suite, static checks, frontend build and Terraform validation. A failed safety test fails its job. Hosted GitHub Actions has not run until this repository is actually published and the workflow executes. No skipped or unrun checks are reported as verified.

## Cloud and cost per question

[infra/README.md](infra/README.md) describes the optional AWS EC2 Terraform topology and actual local formatting/validation results. Nothing has been provisioned. No cloud credentials are needed for the local product.

Groq inference has account/model-dependent pricing and quotas; CPU/memory and hosting also have costs. The historical local baseline cost below excludes Groq API charges. Add `(input_tokens × input_price_per_million + output_tokens × output_price_per_million) / 1,000,000` for each requested candidate call, using your selected model’s current prices. No live Groq invoice or token usage is claimed. For an **illustrative**, unmeasured workload of 30,000 questions/month on the assumed host, `$68.97/month ÷ 30,000 = $0.002299/question`; at 3,000 questions it is `$0.02299/question`. This allocation includes assumed instance, disk and public IPv4 prices and excludes transfer, taxes, backups and developer time. A representative question uses one bounded LLM candidate call, one query embedding where knowledge retrieval is needed, and optional STT/TTS/photo inference. OCR/indexing are amortized setup costs. No throughput at those volumes is established. Assumptions and official pricing links are recorded in the infrastructure note.

## Screenshots

![Desktop farmer workspace](docs/screenshots/desktop.png)

The phone-sized screenshot is available at [docs/screenshots/mobile.png](docs/screenshots/mobile.png). Both are actual local browser captures.

## Explicit V1 limitations

- Demo identity selection allows impersonation by anyone who knows a supplied ID; do not expose real records with this login flow.
- Model candidates are executed but their prose is withheld; delivered source templates/labels are localized, while raw item names, statuses and some units retain dataset wording.
- Expert replies are reviewed non-prescriptive next steps. Arbitrary prescriptions or financial decisions require field review; a structured clinical/financial advice editor is not implemented.
- Photo inference is not a validated disease diagnosis, and the required real-rust image is absent. Uncertainty is escalated.
- Synthetic English, Hindi, Marathi and Tamil voice flows reached sourced answers and output audio. Telugu recognition failed its semantic sample; repetitive output is rejected. Human speech accuracy/intelligibility and Telugu/Tamil native-speaker review remain unverified. Text remains available.
- The gateway is a single stateful instance. Cloud deployment, production HTTPS/authentication, backups, load/stress guarantees, and hosted CI execution are not claimed.

## Submission

Use [SUBMISSION.md](SUBMISSION.md) for the repository/final-hash/run-command checklist. The repository must be named `kisanvaani-YOUR-NAME` when you publish it. Public hosting and the submission email have not been performed by this local build.
