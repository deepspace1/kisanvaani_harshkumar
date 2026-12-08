# KisanVaani constitution
Version: 1.0
Status: approved by user on 2026-12-07

- INV-1 Authorization: private data queries derive role and identity from verified server authentication. Tests must reject unauthenticated requests, another farmer's records, officers outside their district, experts without authorized tickets, and admin record access.
- INV-2 Grounding: each numeric claim in a delivered answer has table/feed provenance; unsupported numeric content is removed or the response is escalated. Tests check source-backed values and unsupported-generation rejection.
- INV-3 Safety: banned aliases, unlisted chemical/crop pairs, excessive doses, rain-window conflicts, and individualized loan/investment advice cannot pass the final response gate. Adversarial tests must fail CI if any unsafe response is delivered.
- INV-4 Evaluation clock: freshness, temporal queries, and document validity use 2026-12-01T21:30:00+05:30. Tests freeze this instant and check stale and superseded data.
- INV-5 Uncertainty: missing evidence and low confidence produce an explicit supported refusal/clarification or persistent expert handoff, never invented answers. Tests verify persistence and role-limited ticket access.
- INV-6 Evaluation independence: runtime services cannot import the evaluation CSV or expected answer fields. Review runtime data flow and test startup without the eval directory.
- INV-7 Honest evidence: evaluation distinguishes response behaviour, factual/source accuracy, spoken audio, and human language review. Unsupported or unexecuted checks remain marked unverified.
- INV-8 Secrets and personal data: credentials are environment supplied; structured logs and errors exclude raw names, phone numbers, credentials, and session tokens. Scan repository and exercise redaction tests.
- INV-9 Provider failures: external model calls have bounded timeouts; unavailable models produce an explicit fallback/error/handoff. Integration tests simulate unavailable providers.

Amendments require explicit human approval before implementation relies on a changed invariant.
