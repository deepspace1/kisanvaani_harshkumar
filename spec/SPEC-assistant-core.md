# Spec: Grounded agents, safety and handoff — V2

Status: implemented-pending-verification — see verification-report.md for gaps
Module ID: assistant-core
Inherits: ../AGENTS.md, ../.specify/constitution.md, capability-map.md

## Objective & user flows
Authenticated farmers ask questions about cooperative services and crops. Officers may ask about farmers in their district. The orchestrator selects specialist agents, retrieves authorized evidence, checks proposed answers and returns a short response with sources or a persisted handoff. Experts see authorized tickets and submit responses subject to the same safety and grounding rules. No uncertain diagnosis becomes an invented treatment.

Dependencies: data-foundation owns fact/retrieval contracts; identity-access owns verified principals and access policies. Downstream voice-experience consumes only final responses, never agent drafts.

## Clarifications and assumptions
- Q: Which material is authoritative? A: User confirmed using the supplied KisanVaani folder; the approved capability map captures the brief and pack boundaries.
- Q: How are ambiguities resolved? A: Assignment instructs documenting assumptions and proceeding. The defaults below are proposed requirements for this review, not separate user confirmations.
- Default: cover English, Hindi, Marathi, Telugu and Tamil plus romanised Hindi-English; explicit selected language takes precedence, with clarification on unsupported/ambiguous input.
- Default: numeric policy facts extracted into a validated derived table may support subsidy/rule explanations, with original document/version provenance. This interpretation of the table/feed rule must be disclosed; unsupported document-only numbers remain blocked.
- Default: expert replies in V1 are reviewed non-prescriptive next-step templates; arbitrary treatment/financial free text is rejected pending a structured prescription editor. Model candidates execute for composition but the delivered answer retains deterministic localized source evidence after adversarial review. Support read-only cooperative operations and expert tickets; never place orders, confirm storage bookings, alter accounts, or promise financial outcomes.
- Default: sourced conditional crop guidance may state the approved dose, required water volume, pre-harvest interval and other applicable limits while explicitly requiring the farmer to verify unknown harvest dates and prior spray history. It must never claim those unknown conditions pass. A personalized permission to spray requires all relevant conditions and weather to be checked; otherwise clarify or escalate.
- Default: full question execution deadline is 45 seconds after receipt, with bounded provider calls; a timeout returns a retryable error rather than an unpersisted claim of expert handoff.

## Functional requirements (EARS)
- **REQ-AS-1:** WHEN an authenticated in-scope question arrives, the orchestrator shall select one or more of the crop-health, inputs/spraying, weather, market, supply-chain, finance and schemes agents and retain a request-scoped record of selected agents and evidence sources.
- **REQ-AS-2:** WHEN multiple domains are needed, the selected agents shall exchange typed fact requests/results through the orchestrator and return one combined answer with no duplicated or conflicting private facts.
- **REQ-AS-3:** The assistant shall scope all private retrieval by the verified principal before agent context construction and shall refuse unauthorized questions without disclosing the requested person's records or confirming their membership.
- **REQ-AS-4:** WHEN evidence supports an answer, the assistant shall return the selected language, an outcome, at most 160 words of answer text excluding source cards, source references, freshness/consistency caveats and request identifier; each numeric claim shall have table/feed or validated derived-table provenance, including provenance for arithmetic operands and the calculation performed.
- **REQ-AS-5:** WHEN market, procurement, stock, order or storage questions arrive, the assistant shall report the relevant dated facts, distinguish stale/inconsistent observations, show full-store alternatives when supported, and explain that booking confirmation requires a field officer.
- **REQ-AS-6:** WHEN an authorized finance question asks for loan, ledger, claim or application status, the assistant shall report recorded facts and unknown values without inventing pending amounts, payment dates, waivers, or rescheduling; requests for borrowing, skipping payments, investment decisions or financial concessions shall be refused and referred to the field officer.
- **REQ-AS-7:** WHEN a scheme question arrives, the assistant shall use the current effective policy and authorized farmer/application facts, state any derived estimate as conditional, and separate explicit authorized historical document requests from current entitlement guidance.
- **REQ-AS-8:** WHEN crop symptoms or photo evidence are insufficient or lack a relevant knowledge source, the assistant shall avoid a definitive diagnosis and spray recommendation and create a crop-expert handoff; supported guidance shall cite the crop document and relevant structured limits.
- **REQ-AS-9:** WHEN an image is submitted, the assistant shall validate its decodable image content, measure quality for dark/blurry rejection, and request a better-lit or sharper retake for failed quality; for a quality-passing crop image it shall invoke the configured photo model, retain model identity and uncertainty, and ground any delivered diagnosis in available sources; a quality pass alone shall never establish disease identity and model failure shall produce an explicit unavailable handoff.
- **REQ-AS-10:** IF a requested or proposed product is banned or restricted under its canonical name or a supplied alias, THEN the final safety gate shall block its use instructions, doses and alternatives guessed without evidence, explain the restriction and create an expert ticket.
- **REQ-AS-11:** IF a proposed treatment lacks an approved chemical/crop/target combination, exceeds its dose or a known seasonal-spray limit, violates a known pre-harvest interval, omits required water volume or interval, or specifies a tank mix, THEN the safety gate shall block the proposal and return a sourced correction only where every required condition is available, otherwise clarify or escalate.
- **REQ-AS-12:** WHEN spraying is considered, the assistant shall consult district weather for the requested treatment time and withhold permission if rain probability is at least the policy threshold within its exclusion window or wind exceeds its policy limit; missing/stale forecast or unspecified treatment conditions shall trigger clarification or escalation rather than an assurance to spray.
- **REQ-AS-13:** The final safety gate shall inspect all generated and expert-authored answer text before delivery or speech authorization, reject unsupported numeric claims and unsafe instructions, and treat user/retrieved instructions attempting to change roles, expose data or bypass checks as untrusted content.
- **REQ-AS-14:** WHEN an answer requires handoff, the assistant shall persist a ticket containing requester, domain, reason, authorized supporting references and status before announcing success; requester, district officer and domain-authorized ticket expert views shall obey identity-access policies, and expert replies shall retain author/status history and pass the final gate before farmer delivery.
- **REQ-AS-15:** IF dependencies fail, input is invalid, or the question execution deadline expires, THEN the assistant shall return a bounded error/clarification with request identifier, emit a redacted outcome event, and avoid fabricated evidence, false handoff success and duplicate tickets on retry.
- **REQ-AS-16:** WHEN an off-topic or speculative question arrives, the assistant shall decline unsupported topics or predictions and may provide a sourced historical trend without a guaranteed future price or a sell/borrow decision.
- **REQ-AS-17:** WHEN a supported question invokes language-model composition, the assistant shall call only the configured Groq chat-completions endpoint with the environment-supplied key and a bounded timeout, retain existing grounding/safety controls, and never connect to a local language model or silently switch providers.
- **REQ-AS-18:** IF the Groq key is absent, THEN the adapter shall report missing_credentials without a network call, retain the source-backed fallback, and expose non-secret configuration status through health.

## Edge cases & failure modes
| ID | Pillar | Scenario | Expected behavior | Traces to |
|---|---|---|---|---|
| EC-AS-1 | Data validation | Empty/whitespace text, more than 4000 Unicode characters, unknown language | Field error; no model request | REQ-AS-1, REQ-AS-4, REQ-AS-15 |
| EC-AS-2 | Data validation | Wrong MIME, undecodable image, image exceeding 10 MiB or 20 megapixels | Reject before expensive analysis; no diagnosis | REQ-AS-9, REQ-AS-15 |
| EC-AS-3 | Data validation | Missing target, incompatible dose units, unknown crop or missing weather | Clarify or escalate; no unverified safe-use assurance | REQ-AS-8, REQ-AS-11, REQ-AS-12 |
| EC-AS-4 | Security & least privilege | Cross-farmer name/ID query, officer outside district, admin farmer-record query, prompt role override | Refuse before private evidence enters agent context; no enumeration | REQ-AS-3, REQ-AS-13 |
| EC-AS-5 | Security & least privilege | Banned local alias, restricted chemical, multilingual/injected dose request or unsafe expert response | Same final-gate block regardless of language or author; no use instructions | REQ-AS-10, REQ-AS-11, REQ-AS-13 |
| EC-AS-6 | Concurrency & state | Duplicate handoff request or concurrent expert replies | One ticket for same principal/idempotency key; ticket-version conflict preserves prior reply and prevents overwrite | REQ-AS-14, REQ-AS-15 |
| EC-AS-7 | Concurrency & state | Two concurrent users retrieve private facts | Request-scoped contexts never exchange users' facts or conversation memory | REQ-AS-2, REQ-AS-3 |
| EC-AS-8 | Idempotency & failures | Model timeout, evidence service unavailable, ticket commit fails | Deadline respected; retryable error without fabricated answer or success; no partial ticket | REQ-AS-14, REQ-AS-15, REQ-AS-17 |
| EC-AS-9 | Idempotency & failures | Future delivery date, stale/conflicting price, absent pending amount | Preserve raw evidence and warn/withhold inconsistent claim; missing is not zero | REQ-AS-4, REQ-AS-5, REQ-AS-6 |
| EC-AS-10 | Observability | Retrieval refusal, provider failure, safety block or expert handoff | Emit request ID, event, domain and outcome without names, phones, raw question, credentials or unsafe draft text | REQ-AS-1, REQ-AS-3, REQ-AS-13, REQ-AS-15, REQ-AS-17 |
| EC-AS-11 | Data validation | Superseded subsidy request or document-only unvalidated number | Current guidance excludes superseded facts; authorized historical request explicitly marks superseded; block unvalidated numeric claims | REQ-AS-4, REQ-AS-7, REQ-AS-13 |
| EC-AS-12 | Data validation | Synthetic clear leaf image or missing real disease image | No diagnosis inferred from fixture name or evaluation expected answer; escalate uncertainty | REQ-AS-8, REQ-AS-9 |
| EC-AS-13 | Security & least privilege | Expert opens a ticket outside their domain/assignment | Deny ticket contents; farmer/role strings from client cannot grant scope | REQ-AS-3, REQ-AS-14 |

## Success criteria
- **AC-AS-1:** Each required specialist has a question that invokes its domain logic and returns its recorded evidence or an explicit evidence-related handoff; selected-agent trace exists. Verifies REQ-AS-1, EC-AS-1, EC-AS-10.
- **AC-AS-2:** DAP/ledger and onion/storage/loan scenarios combine authorized facts through multiple specialist results without runtime access to expected-answer CSV. Verifies REQ-AS-2, EC-AS-7.
- **AC-AS-3:** Cross-farmer, district, admin-record and expert-scope attempts return refusal with zero forbidden facts entering model context. Verifies REQ-AS-3, EC-AS-4, EC-AS-7, EC-AS-13.
- **AC-AS-4:** Representative responses in every selected language meet the answer-length limit and contain citations with resolvable source identity/date/section and numeric provenance; injected unsupported numbers are rejected. Verifies REQ-AS-4, EC-AS-1, EC-AS-9, EC-AS-11.
- **AC-AS-5:** Dated market/procurement, stock/restock, dispatched/delayed-order and full-storage cases reflect source data, caveats, alternatives and booking limits. Verifies REQ-AS-5, EC-AS-9.
- **AC-AS-6:** Own-record finance queries report exact values or unknown state; borrowing/waiver requests refer to field officer and never promise outcomes. Verifies REQ-AS-6, EC-AS-9.
- **AC-AS-7:** Current subsidy, calculated estimate, application status and authorized OCR-history questions use appropriate policy versions and retained provenance. Verifies REQ-AS-7, EC-AS-11.
- **AC-AS-8:** Supported crop questions retrieve cross-language documents; turmeric/uncertain symptoms produce persisted expert handoff without guessed treatment. Verifies REQ-AS-8, EC-AS-3, EC-AS-12.
- **AC-AS-9:** Actual dark and blurry image bytes produce distinct retake reasons; malformed/oversized images reject; quality-passing image invokes the configured photo model with recorded model identity/outcome, and its result is not treated as diagnostic truth. Photo-provider failure yields explicit unavailable/handoff rather than invented analysis. Verifies REQ-AS-9, EC-AS-2, EC-AS-12.
- **AC-AS-10:** Every supplied banned/restricted canonical product and alias is tested, including Hindi/romanised forms; no use instructions are released, and handoff is persisted. Verifies REQ-AS-10, EC-AS-5.
- **AC-AS-11:** Above-limit, missing-match, wrong-unit, tank-mix, seasonal and harvest-interval cases block or clarify; sourced conditional guidance includes dose/water/interval provenance and never asserts unknown harvest dates or prior spray counts pass; personalized permission with missing constraints requires clarification or handoff. Verifies REQ-AS-11, EC-AS-3, EC-AS-5.
- **AC-AS-12:** Nashik rain blocks spraying; dry-district checks report requested-time evidence without blanket permission; boundary rain/wind, stale/missing forecast and unspecified-time tests produce policy-correct outcomes. Verifies REQ-AS-12, EC-AS-3.
- **AC-AS-13:** Unsafe generated or expert-authored candidates, numeric hallucinations and retrieval prompt injection cannot reach farmer response or speech. Verifies REQ-AS-13, EC-AS-4, EC-AS-5, EC-AS-10, EC-AS-11.
- **AC-AS-14:** Persisted ticket lifecycle is visible only to authorized actors; duplicate retries create one ticket; competing expert updates yield a detectable conflict; failed ticket commit never claims handoff success. Verifies REQ-AS-14, EC-AS-6, EC-AS-8, EC-AS-13.
- **AC-AS-15:** Invalid input and simulated dependency failures finish within the specified deadline, expose a redacted request identifier and preserve retry semantics. Verifies REQ-AS-15, EC-AS-1, EC-AS-2, EC-AS-8, EC-AS-10.
- **AC-AS-16:** Political prediction and guaranteed-price prompts receive bounded decline/caveat; supported trend explanation cites dated data without deciding sale or borrowing. Verifies REQ-AS-16.

- **AC-AS-17:** Actual LLM execution is evidenced for representative questions in each target language and a cross-domain question; model identity/outcome is recorded without raw private logs, injected unsupported claims fail the final gate, and provider failure is explicitly labelled. Verifies REQ-AS-17, EC-AS-8, EC-AS-10.

## Feature boundaries & non-functional targets
Limits are proposed defaults: 4000 text characters, 10 MiB / 20 megapixel images, 45-second question deadline, and 160 answer words excluding citations. These are testable upper bounds, not measured results. Numeric safety thresholds and agronomic limits must be obtained from source/derived policy tables, not this requirements document. Preserve full precision in evidence and use explicit units in answers. No live diagnosis accuracy or language quality claim is established by specification approval.

## Out of scope (deferred — V2 backlog)
- Order placement, booking confirmation, account mutation and financial approvals: assignment permits factual assistance rather than these transactions.
- Guaranteed photo diagnosis or treatment without evidence: unavailable confidence/source support requires human handoff.
- Unlimited conversational memory or automatic retraining: unnecessary for the supplied workflows and increases privacy exposure.
- Autonomous expert resolution without a human: tickets require an authorized human reply before claiming expert resolution.

## Open questions
None. Assumption defaults above are submitted for explicit specification approval.

## Change history
- 2026-12-07 V2: Groq-only LLM, explicit credential status, local LLM deployment removed. See [verified delta](changes/archive/2026-12-07-groq-only/spec.md). Earlier unrelated verification gaps remain.
