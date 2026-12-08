# Implementation tasks
Status: implementation artifacts delivered; exhaustive verification has documented gaps. T008 remains open for the larger five-language speech target; four-language minimum synthetic flow is demonstrated.
Python commands use project/.venv/bin/python after bootstrap. Planned parallel file ownership only, no skipped dependencies or false verification claims.

- [x] T001 [US1] Bootstrap runtime and source pack
  - Spec Slice: owning module identifiers from plan traceability matrix.
  - Plan Slice: plan.md contracts, file inventory and safeguards.
  - Acceptance: specified behavior and real edge-case checks pass; record evidence.
  - Verify: `.venv/bin/python -m compileall services`
  - Files: requirements.txt,requirements-dev.txt,.gitignore,.env.example,tests/conftest.py

- [x] T002 [US1] Relational evidence and privacy policies
  - Spec Slice: owning module identifiers from plan traceability matrix.
  - Plan Slice: plan.md contracts, file inventory and safeguards.
  - Acceptance: specified behavior and real edge-case checks pass; record evidence.
  - Verify: `.venv/bin/python -m pytest tests/test_data.py -q`
  - Files: services/data.py,tests/test_data.py

- [x] T003 [US1] Extraction OCR vectors and knowledge service
  - Spec Slice: owning module identifiers from plan traceability matrix.
  - Plan Slice: plan.md contracts, file inventory and safeguards.
  - Acceptance: specified behavior and real edge-case checks pass; record evidence.
  - Verify: `.venv/bin/python -m pytest tests/test_knowledge.py -q`
  - Files: services/knowledge.py,services/knowledge_api.py,tests/test_knowledge.py

- [x] T004 [US1] Seven grounded domain agents
  - Spec Slice: owning module identifiers from plan traceability matrix.
  - Plan Slice: plan.md contracts, file inventory and safeguards.
  - Acceptance: specified behavior and real edge-case checks pass; record evidence.
  - Verify: `.venv/bin/python -m pytest tests/test_domain.py -q`
  - Files: services/domain.py,services/phrases.py,tests/test_domain.py

- [x] T005 [US1] Bounded model adapters
  - Spec Slice: owning module identifiers from plan traceability matrix.
  - Plan Slice: plan.md contracts, file inventory and safeguards.
  - Acceptance: specified behavior and real edge-case checks pass; record evidence.
  - Verify: `.venv/bin/python -m pytest tests/test_providers.py -q`
  - Files: services/providers.py,tests/test_providers.py

- [x] T006 [US1] Safety gate and sessions
  - Spec Slice: owning module identifiers from plan traceability matrix.
  - Plan Slice: plan.md contracts, file inventory and safeguards.
  - Acceptance: specified behavior and real edge-case checks pass; record evidence.
  - Verify: `.venv/bin/python -m pytest tests/test_safety.py tests/test_auth.py -q`
  - Files: services/safety.py,services/auth.py,services/security.py,tests/test_safety.py,tests/test_auth.py

- [x] T007 [US1] Gateway persistence and expert workflow
  - Spec Slice: owning module identifiers from plan traceability matrix.
  - Plan Slice: plan.md contracts, file inventory and safeguards.
  - Acceptance: specified behavior and real edge-case checks pass; record evidence.
  - Verify: `.venv/bin/python -m pytest tests/test_api.py -q`
  - Files: services/gateway.py,services/assistant_api.py,tests/test_api.py

- [ ] T008 [US1] Speech and photo service
  - Spec Slice: owning module identifiers from plan traceability matrix.
  - Plan Slice: plan.md contracts, file inventory and safeguards.
  - Acceptance: specified behavior and real edge-case checks pass; record evidence.
  - Verify: `.venv/bin/python -m pytest tests/test_speech.py -q`
  - Files: services/speech.py,tests/test_speech.py

- [x] T009 [US1] Browser shell and interactions
  - Spec Slice: owning module identifiers from plan traceability matrix.
  - Plan Slice: plan.md contracts, file inventory and safeguards.
  - Acceptance: specified behavior and real edge-case checks pass; record evidence.
  - Verify: `npm --prefix frontend run build`
  - Files: frontend/package.json,frontend/index.html,frontend/src/main.jsx,frontend/vite.config.js,frontend/package-lock.json

- [x] T010 [US1] Responsive design and browser integration
  - Spec Slice: owning module identifiers from plan traceability matrix.
  - Plan Slice: plan.md contracts, file inventory and safeguards.
  - Acceptance: specified behavior and real edge-case checks pass; record evidence.
  - Verify: `npm --prefix frontend run build`
  - Files: frontend/src/style.css,frontend/Dockerfile,frontend/nginx.conf

- [x] T011 [US1] Container integration and setup
  - Spec Slice: owning module identifiers from plan traceability matrix.
  - Plan Slice: plan.md contracts, file inventory and safeguards.
  - Acceptance: specified behavior and real edge-case checks pass; record evidence.
  - Verify: `.venv/bin/python -m pytest tests/test_deployment.py -q`
  - Files: Dockerfile,compose.yaml,scripts/start.sh,services/initialize.py,tests/test_deployment.py

- [x] T012 [US1] Independent evaluation and report generation
  - Spec Slice: owning module identifiers from plan traceability matrix.
  - Plan Slice: plan.md contracts, file inventory and safeguards.
  - Acceptance: specified behavior and real edge-case checks pass; record evidence.
  - Verify: `.venv/bin/python -m pytest tests/test_evaluation.py -q`
  - Files: evaluation/run.py,tests/test_evaluation.py,EVALUATION.md,DATA_QUALITY.md

- [x] T013 [US1] CI and cloud artifacts
  - Spec Slice: owning module identifiers from plan traceability matrix.
  - Plan Slice: plan.md contracts, file inventory and safeguards.
  - Acceptance: specified behavior and real edge-case checks pass; record evidence.
  - Verify: `terraform -chdir=infra fmt -check`
  - Files:  .github/workflows/ci.yml,infra/main.tf,infra/variables.tf,infra/outputs.tf,infra/README.md

- [x] T014 [US1] Documentation and final evidence
  - Spec Slice: owning module identifiers from plan traceability matrix.
  - Plan Slice: plan.md contracts, file inventory and safeguards.
  - Acceptance: specified behavior and real edge-case checks pass; record evidence.
  - Verify: `.venv/bin/python -m pytest tests -q`
  - Files: README.md,AI_LOG.md,verification-report.md,AGENTS.md,tasks/evidence.md

T014 documentation acceptance: report observed outcomes and unresolved gaps; it does not imply a VERIFIED verdict. Additional cross-cutting delivered artifacts: requirements.lock, pyproject.toml, .dockerignore, scripts/check_repo.py, scripts/check_voice.py, SUBMISSION.md, recorded evidence, and the optional reviewed deployment workflow. These are documented authorized refinements in plan.md.
