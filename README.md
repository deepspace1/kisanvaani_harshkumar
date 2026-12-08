# KisanVaani · किसान की अपनी आवाज़

A multilingual voice and text assistant for the fictional KrishiSathi cooperative. It answers crop, market, weather, order, finance and scheme questions from the supplied records, shows sources, and escalates uncertain questions to an expert.

All cooperative data and chemical products are synthetic. Business time is fixed at **1 December 2026, 21:30 IST**. This demonstration is not real farming or financial advice.

## Run

Requires Docker with Compose v2, internet access for first-run images/models, and about8GB RAM (12GB recommended).

From a fresh clone, copy `.env.example` to `.env` and set `GROQ_API_KEY` privately. Start the application with:

```bash
bash scripts/start.sh
```

Open **http://localhost:8080**. The script builds the services and loads `data/kisanvaani-data-pack/`. Initial OCR/model downloads may take several minutes. Without a Groq key, sourced deterministic text remains available and model status reports missing credentials. Cloud transcription requires a valid key.

```bash
docker compose logs -f initialize  # first-run progress; successful completion exits0
docker compose ps -a
docker compose down                # stops services while retaining data/model volumes
```

After changing `.env`, rerun the startup command. To change ports, set `APP_PORT` in `.env`. Do not commit keys or use `down -v` for routine troubleshooting.

## Use the assistant

Choose a demo profile, select a language, and type or record a question. Review/edit a voice transcript before sending. Answers include sources; **Listen** plays the approved stored answer. Microphone access requires localhost or HTTPS. Use **Refresh inputs** and the microphone selector to choose your input. During recording, the level meter shows whether sound is arriving. **Listen to your recording** lets you check the captured audio even if transcription fails; the temporary preview clears when switching profiles/languages. Recordings are sent to Groq for transcription. Text is the fallback.

| Profile | Role | Example |
|---|---|---|
| F0001 | Indore farmer | “इंदौर मंडी में आज सोयाबीन का भाव क्या है?” — dated price and source |
| F0012 | Nashik farmer | “उद्या कांद्यावर फवारणी करू का?” — forecast-based spray warning |
| F0023 | Warangal farmer | Own loan/order questions; Telugu text supported |
| F0033 | Thanjavur farmer | Tamil crop and insurance questions |
| S001 / S005 | Indore / Warangal officer | S001 cannot read F0023's loan; S005 can |
| S101 | Crop/inputs expert | Claim an eligible request and send a reviewed next step |
| S900 | Administrator | Document and identity management; no farmer financial-record access |

Use **Expert support** to track escalations. Attach the dark/blurry fixtures from `data/kisanvaani-data-pack/images/quality_tests/` to check retake handling. The interface supports English, Hindi, Marathi, Telugu, Tamil and mixed Hindi-English text.

## Design

```mermaid
flowchart TD
  UI["Browser / nginx"] --> G["Gateway: sessions, access policy, final safety gate"]
  G --> A["Orchestrator and seven specialist tools"]
  A --> K["Knowledge service: extraction, OCR and semantic search"]
  A --> DB["PostgreSQL: source records and row-level security"]
  K --> V["PostgreSQL pgvector: document passages"]
  A --> L["Groq API: candidate composition"]
  G --> S["Speech/photo service"]
  S --> STT["Groq API: cloud transcription"]
  G --> State["SQLite WAL: sessions, messages and expert tickets"]
```

Gateway, assistant, knowledge and speech/photo backends run in separate containers, alongside PostgreSQL and a one-time initialization job. Internal endpoints require a generated shared credential. Only the web port is exposed.

The orchestrator combines **crop health, inputs/spraying, weather, market, supply chain, finance and schemes** tools. Cross-domain questions join their evidence. Private records are scoped before model context; PostgreSQL enforces a non-bypass RLS reader policy. Farmers see their own records, officers their district, and experts only assigned tickets in matching domains. Admin privileges do not grant farmer-record access.

Numeric responses use structured evidence. The final gate checks unsupported numbers and prohibited instructions before display or speech. Groq candidates execute, but final delivery retains deterministic localized source evidence; arbitrary model prose and expert prescriptions are withheld.

### Models

| Capability | Choice | Reason / limit |
|---|---|---|
| LLM | Groq `openai/gpt-oss-20b` | Hosted API with bounded calls; no local LLM connection. Configure `GROQ_API_KEY` and optionally `GROQ_MODEL` |
| Embeddings | Quantized multilingual MiniLM, FastEmbed/ONNX,384 dimensions | Local cross-language retrieval; deployment queries use pgvector |
| Speech recognition | Groq `whisper-large-v3-turbo` cloud API | Uses `GROQ_API_KEY`; free-plan quotas apply; no local transcription model |
| Speech synthesis | Edge voices, same-language eSpeak fallback | Clearer network voice with an offline fallback |
| Photo processing | Brightness/sharpness checks and quantized ResNet18 | Generic object classification, not validated crop-disease diagnosis; uncertainty escalates |
| OCR | Tesseract | Reads the scanned historical subsidy circular |

Groq calls require an eligible account/model; see [Groq's model documentation](https://console.groq.com/docs/models). Keys remain in ignored `.env`. Microphone recordings are sent to Groq for transcription. Image and embedding processing remain local. Groq offers a rate-limited free plan; see [current limits](https://console.groq.com/docs/rate-limits).

### Data decisions

Original files are preserved. Future delivery claims, stale/conflicting prices and legitimate nulls are handled explicitly; see [DATA_QUALITY.md](DATA_QUALITY.md). Superseded documents are excluded from current-policy guidance.

Some subsidy numbers exist only in PDFs despite the table/feed-only numeric rule. They are validated into a derived relational policy-facts table with document/version provenance. Requested acreage is treated as user input, capped by recorded land and policy limits, and labelled as a conditional calculation. This interpretation is documented rather than presented as an organizer clarification.

## Tests and evaluation

For local development, use Python3.12 and Node22. Install OCR/FFmpeg/eSpeak on the host for the corresponding media tests; Docker includes those tools.

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest tests -q
.venv/bin/ruff check services tests evaluation scripts
npm --prefix frontend ci
npm --prefix frontend run build
.venv/bin/python -m evaluation.run --baseline
```

The earlier recorded regression run passed **79 tests**, with zero skips and one TestClient deprecation warning. [Test output](evaluation/verification/test-results.txt) and [Groq application check](evaluation/verification/groq-app-check.json) are retained as execution evidence. Results are dated runs, not guarantees for every environment. The cloud-transcription migration passed **89 tests**; [live cloud speech checks](evaluation/verification/cloud-stt-check.json) returned transcripts for five generated language samples.

[EVALUATION.md](EVALUATION.md) contains results by language/domain and per case:54 total,53 executed, one missing-image case unverified, zero execution errors and47 passing every literal machine check. That is not a semantic accuracy score. Evaluation expectations are never ingested into runtime retrieval.

To evaluate the deployed gateway or regenerate separate synthetic audio evidence:

```bash
.venv/bin/python -m evaluation.run --url http://localhost:8080
.venv/bin/python scripts/check_voice.py --url http://localhost:8080 --voice-source edge
```

CI runs safety/privacy gates, the complete suite, frontend build and Terraform validation. A failing safety test fails the job. Check the repository's Actions results after each push. [AI_LOG.md](AI_LOG.md) records assistance, corrections and validation limits.

## Infrastructure and cost

[infra/README.md](infra/README.md) documents optional AWS Terraform configuration and local validation. Actual cloud deployment is not required and has not been performed. The deployment workflow is manual and needs configured credentials/state storage.

Illustrative hosting allocation: an assumed $68.97/month host divided by30,000 questions is **$0.002299/question**, excluding Groq charges, transfer, taxes and backups. Add `(input_tokens × input_price_per_million + output_tokens × output_price_per_million) / 1,000,000` for the selected Groq model. These are assumptions, not measured invoices or throughput. Pricing references and details are in the infrastructure note.

## Known limitations

- Demo ID selection is not production identity verification and must not protect real records.
- Generated-audio checks reached sourced answers in English, Hindi, Marathi and Tamil. Telugu and an unedited mixed-speech sample performed poorly; inspect/edit transcripts or use text. Native-speaker review is unverified.
- The real disease image for Q036 is absent. Synthetic fixtures and a generic classifier do not establish diagnostic accuracy.
- Expert replies are reviewed next steps, not arbitrary treatment/financial prescriptions. Models do not supply unsupported figures or guarantees.
- The gateway is a single stateful instance; public HTTPS, load/stress behavior, distributed state and backups have not been validated.

![Desktop workspace](docs/screenshots/desktop.png)

[Phone-sized screenshot](docs/screenshots/mobile.png)
# kisan_vaani
