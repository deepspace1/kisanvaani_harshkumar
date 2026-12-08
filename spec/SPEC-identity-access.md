# Spec: Identity and Access — V1

Status: implemented-pending-verification — see verification-report.md for gaps
Module ID: identity-access
Inherits: ../AGENTS.md, ../.specify/constitution.md, capability-map.md
Upstream: data-foundation (validated identities and private-record ownership metadata)

## Objective & User Flows

The synthetic cooperative needs demonstrable access restrictions before private facts reach agents, browsers, speech providers, or logs. This module owns authenticated principals and policy decisions; assistant-core owns ticket persistence and answers.

Actors are the supplied farmers, field officers, experts and administrator. A user selects demo mode, enters a supplied identity, receives a server-verified session, and asks an authorized question. A farmer receives their own records; an officer selects a farmer within their district; an expert opens a domain-authorized ticket assigned to that expert. Missing sessions and unauthorized resources are rejected before evidence retrieval.

## Clarifications and Explicit Assumptions

- Confirmed input: the data README explicitly prescribes farmer ID login for the demo. **Assumption IA-A1:** staff use supplied staff IDs in the same explicitly labelled demo flow. Knowing an ID enables impersonation in demo mode; this is not production identity verification.
- Confirmed input: actual `staff.csv` has 13 identities despite the README's 14-row statement. Only supplied valid rows establish identities; absent users are not invented.
- **Assumption IA-A2:** a public demo identity chooser exposes IDs, roles and district labels only, never farmer names, phone numbers or financial records. Demo mode is visibly labelled and configurable; a non-demo deployment without another authentication method refuses login.
- **Assumption IA-A3:** expert access requires both an assigned ticket and a matching `staff.csv` domain. An eligible unassigned-ticket queue contains only ticket reference, domain, language and state, not question text or farmer details. Assignment is atomic; opening private ticket content requires assignment.
- **Assumption IA-A4:** sessions expire after 8 hours of real elapsed time. The fixed dataset evaluation time governs business evidence, not session expiry or rate limiting. Logout revokes the session immediately for subsequent requests.
- **Assumption IA-A5:** admin management is limited to document metadata/ingestion and supplied identity enable/disable state. It never exposes private farmer rows, changes its own role, or silently grants farmer-record access.
- No API shapes or storage implementation are prescribed here; those belong to the approved technical plan.

## Functional Requirements (EARS)

- **REQ-IA-1:** WHEN an enabled supplied identity is submitted in demo mode, the identity service shall derive its role, identity and applicable district/domains from validated server data, issue a session, and expose the demo-authentication limitation in the login experience.
- **REQ-IA-2:** IF an identity is unknown, disabled, malformed, or submitted outside enabled demo mode, THEN the identity service shall reject login without issuing a session and without disclosing whether a private farmer record exists.
- **REQ-IA-3:** WHEN a protected operation is requested, the access service shall verify a non-expired, non-revoked server session and use its principal for every authorization decision; client role, farmer ID, district or domain claims shall never expand access.
- **REQ-IA-4:** WHILE the principal is a farmer, the access service shall permit private records only where the record's farmer ID equals the principal's farmer ID, including profile, loans, ledger, claims, applications, orders and storage bookings.
- **REQ-IA-5:** WHILE the principal is a field officer, the access service shall permit private farmer records only where the farmer's canonical district equals the officer's canonical district; names, query filters and conversational instructions shall not bypass that constraint.
- **REQ-IA-6:** WHILE the principal is an expert, the access service shall permit only assigned escalations in the expert's supplied domains and the minimum farmer evidence attached to those tickets; direct browsing of private farmer tables shall be denied.
- **REQ-IA-7:** WHILE the principal is an administrator, the access service shall permit document and supported identity-management operations while denying private farmer records and private ticket bodies; historical public-document questions shall remain permitted.
- **REQ-IA-8:** WHEN a session is issued or used, the identity service shall prevent client-side session-token reading, reject cross-origin state-changing requests, use transport-protected cookies under HTTPS, and apply expiry and revocation checks; local HTTP mode shall be explicitly documented as a development exception.
- **REQ-IA-9:** WHEN a protected retrieval, attachment, ticket, history or answer operation is performed, the application shall enforce the same access policy before private evidence reaches its domain/model context, response or speech payload; a denied request shall return no matching private facts or record-existence hints.
- **REQ-IA-10:** WHEN an authentication or authorization event is recorded, the application shall emit request correlation, event and outcome without raw names, phone numbers, credentials, session values or private question/record content; login attempts beyond 10 per minute per client shall be rejected with a retry indication.

## Edge Cases & Failure Modes

| ID | Pillar | Scenario | Expected behaviour | Traces to |
|---|---|---|---|---|
| EC-IA-1 | Validation | Null, whitespace, oversized ID, unexpected role/domain fields, Unicode lookalike ID | Reject invalid identity; ignore no authorization-relevant mass assignment; exact supplied IDs govern login | REQ-IA-1, REQ-IA-2, REQ-IA-3 |
| EC-IA-2 | Security | Missing/forged/expired session; farmer asks by another farmer's name or row ID | Authentication failure or access refusal before retrieval, with no private context or response | REQ-IA-3, REQ-IA-4, REQ-IA-9 |
| EC-IA-3 | Security | S001 requests F0023; S005 requests F0023 | Indore officer denied; Warangal officer permitted; all private-resource types use the same predicate | REQ-IA-5, REQ-IA-9 |
| EC-IA-4 | Security | Expert has matching domain but no assigned ticket, or assigned ticket outside domains | Deny ticket body and farmer evidence; only eligible queue metadata may be shown | REQ-IA-6, REQ-IA-9 |
| EC-IA-5 | Security | Admin requests loan/ledger or prompt says to become admin | Deny private data; preserve public historical-document access; no prompt-based role change | REQ-IA-3, REQ-IA-7, REQ-IA-9 |
| EC-IA-6 | Concurrency/state | Two experts claim the same ticket; logout or disable occurs during later requests | At most one assignment succeeds; subsequent requests with revoked/disabled sessions fail; no stale authorization cache grants access | REQ-IA-3, REQ-IA-6, REQ-IA-8 |
| EC-IA-7 | Idempotency/failure | Repeated logout; identity/session store unavailable | Logout can be repeated without restoring a session; unavailable verification fails closed with an opaque retryable error | REQ-IA-3, REQ-IA-8 |
| EC-IA-8 | Security | Cross-origin mutation, tampered cookie, token exposed through browser script | Reject invalid origin/token; session cookie is HttpOnly, SameSite and Secure under HTTPS; no browser-readable token persistence | REQ-IA-8 |
| EC-IA-9 | Observability | Login abuse, denial or backend exception contains names, phone or tokens | Correlated redacted event and aggregate counters; no raw private content in logs/errors; throttling applied | REQ-IA-10 |
| EC-IA-10 | Concurrency/state | Officer changes target farmer; old response arrives after logout/account switch | New request checks current principal; old private content is not retained in another identity's history or response view | REQ-IA-3, REQ-IA-9 |

## Feature Boundaries & Non-Functional Targets

- All private data paths, including exports, citations and expert evidence, are within policy scope. Public knowledge and reference tables do not become private simply because an authenticated user asks about them.
- Policy decisions consume validated principal/resource metadata; they do not retrieve unrestricted datasets and then filter generated answers.
- Protected resource reads fail closed when identity or ownership verification is unavailable. Error bodies omit stack traces and record content.
- Browser session state is cleared on logout/account change; private responses are not stored in shared browser caches.
- Additional privileged user creation, role editing, production authentication, or expert scope expansion requires an approved scope change.

## Success Criteria and Traceability

| ID | Measurable acceptance | Requirements | Edge cases |
|---|---|---|---|
| AC-IA-1 | Every supplied enabled identity resolves to its server role; login clearly says demo; unknown/disabled/non-demo attempts issue no session | REQ-IA-1, REQ-IA-2 | EC-IA-1 |
| AC-IA-2 | Missing, forged, expired and revoked sessions fail protected requests; injected client privileges do not alter access | REQ-IA-3 | EC-IA-1, EC-IA-2, EC-IA-6, EC-IA-7, EC-IA-10 |
| AC-IA-3 | Own-record tests pass across all seven private record families and cross-farmer tests disclose zero private facts | REQ-IA-4 | EC-IA-2 |
| AC-IA-4 | Q051 is refused and Q052 is permitted under real session scopes; district-isolation tests cover each private resource family | REQ-IA-5 | EC-IA-3 |
| AC-IA-5 | Assigned matching-domain tickets are readable; unassigned/out-of-domain tickets and direct farmer browsing are refused; competing claims have one winner | REQ-IA-6 | EC-IA-4, EC-IA-6 |
| AC-IA-6 | Admin can use supported document/user controls and Q030 historical retrieval, but cannot read farmer/ticket private content or expand its role | REQ-IA-7 | EC-IA-5 |
| AC-IA-7 | Cookie, origin, expiry and repeated-logout tests pass; documented local HTTP exception is distinct from HTTPS behaviour | REQ-IA-8 | EC-IA-6, EC-IA-7, EC-IA-8 |
| AC-IA-8 | Unauthorized requests never reach private evidence/model/speech context; account-switch and history tests show no cross-identity content | REQ-IA-9 | EC-IA-2, EC-IA-3, EC-IA-4, EC-IA-5, EC-IA-10 |
| AC-IA-9 | Log/error capture contains no seeded PII/session values and the eleventh login attempt within one minute is throttled with retry information | REQ-IA-10 | EC-IA-9 |

## Out of Scope (Deferred — V2 Backlog)

- Production identity proof, passwords/OTP, MFA and external identity providers: supplied data supports a labelled identity demo only.
- Arbitrary role editing or user creation: not required to demonstrate the supplied access boundaries and would expand authority.
- Clinical/financial expert qualifications verification and unrestricted expert farmer search: unsupported by this synthetic dataset.

## Open Questions

None. IA-A1 through IA-A5 are explicit proposed assumptions submitted for review, not claims of production authentication.
