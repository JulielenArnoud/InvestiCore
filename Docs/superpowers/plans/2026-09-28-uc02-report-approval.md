# UC02 Report Approval Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the real backend and Head of Investigation UI for submitting, reviewing, approving, and returning diligence reports, with RF02 clearly marked as extra work outside the MVP.

**Architecture:** Add a `DiligenceReport` domain entity and application use cases, persist report/review/expense/attachment metadata through SQLAlchemy, and store immutable file bytes through a storage port with a local adapter. Expose authenticated role-checked API routes under `/api/v1`; the React page consumes those endpoints and updates pending reports immediately after review.

**Tech Stack:** Python 3.12, FastAPI, SQLAlchemy, pytest, React 19, React Router 7, Vite, Vitest and React Testing Library for UI behavior.

**Spec:** `Docs/superpowers/specs/2026-09-28-uc02-report-approval-design.md`

## Global Constraints

- RF02 remains **Should Have — Adiado** in `Docs/Requirements/MVP.md`; state in both issue descriptions and PR description that this is extra scope.
- Keep domain, application, infrastructure, presentation and frontend responsibilities in their existing layers.
- Derive investigator identity and permissions from the authenticated session; ignore client-supplied identity/role values.
- Persist report state and task state in one database transaction.
- Accept only `image/jpeg`, `image/png`, `audio/mpeg`, `audio/wav`, `audio/ogg`, `application/pdf` and `application/vnd.openxmlformats-officedocument.wordprocessingml.document`, up to 25 MB per file.
- Keep submitted attachment bytes immutable; authorize and audit downloads.
- Do not introduce sample or mock reports as application data.

## Review Focus

- Blank or whitespace-only review comments must fail without changing report/task state; cover in Task 1 and Task 4.
- An investigator cannot submit or edit a report for another investigator's task; cover in Task 2 and Task 4.
- Expense IDs from another case cannot be attached to a report; cover in Task 2 and Task 3.
- Unsupported media types, empty files, and files over 25 MB must be rejected and leave no orphan file; cover in Task 3 and Task 4.
- A report deleted or reviewed after loading the pending list must produce a recoverable 404/409 and refresh/navigate the UI; cover in Task 4 and Task 6.

---

### Task 1: Report domain and task state transitions

**Files:**
- Create: `src/backend/app/domain/diligence_report.py`
- Modify: `src/backend/app/domain/task.py`
- Test: `src/backend/tests/domain/test_diligence_report.py`
- Test: `src/backend/tests/domain/test_task_assignment.py`

**Interfaces:**
- Produces `DiligenceReportStatus` values `awaiting_approval`, `needs_revision`, `approved`; `DiligenceReport` methods for submit, request revision, resubmit and approve; and `TaskStatus` transitions for submission/revision/approval.
- Domain transitions reject approval/revision outside `awaiting_approval` and reject blank revision comments.

- [x] Write domain tests for initial submission, approval, revision request, rejection of blank comments, and invalid repeat decisions.
- [x] Run focused tests red, implement report/task transitions, and rerun domain tests green.

### Task 2: Application ports and report use cases

**Files:**
- Create: `src/backend/app/application/ports/diligence_report_repository.py`
- Create: `src/backend/app/application/ports/report_attachment_storage.py`
- Create: `src/backend/app/application/use_cases/submit_diligence_report.py`
- Create: `src/backend/app/application/use_cases/update_diligence_report.py`
- Create: `src/backend/app/application/use_cases/list_pending_reports.py`
- Create: `src/backend/app/application/use_cases/get_diligence_report.py`
- Create: `src/backend/app/application/use_cases/review_diligence_report.py`
- Test: `src/backend/tests/application/test_diligence_report_use_cases.py`

**Interfaces:**
- Repository supports save, find by id/task, list pending, and atomic review/update with task state; expense lookup validates case ownership.
- Attachment storage exposes `save(report_id, filename, content_type, content) -> StoredAttachment`, `read(storage_key) -> bytes`, and `delete(storage_key)` for rollback cleanup.
- Use cases accept authenticated user identity as an argument and never trust request body identity fields.

- [x] Write application tests, run them red, implement use cases, and rerun focused/application tests green.

### Task 3: SQLAlchemy persistence and local attachment adapter

**Files:**
- Create: `src/backend/app/infrastructure/database/models/diligence_report_model.py`
- Create: `src/backend/app/infrastructure/database/models/report_attachment_model.py`
- Create: `src/backend/app/infrastructure/database/models/report_review_model.py`
- Create: `src/backend/app/infrastructure/database/models/report_access_model.py`
- Create: `src/backend/app/infrastructure/database/repositories/diligence_report_repository.py`
- Create: `src/backend/app/infrastructure/storage/local_report_attachment_storage.py`
- Modify: `src/backend/app/main.py`
- Create: `src/backend/.gitignore`
- Test: `src/backend/tests/infrastructure/test_diligence_report_repository.py`
- Test: `src/backend/tests/infrastructure/test_local_report_attachment_storage.py`

**Interfaces:**
- SQL models persist one current report per task, attachment metadata/checksum, linked report expenses, append-only review events, and attachment download audit events.
- Repository operations use the existing SQLAlchemy session and commit task/report/review changes atomically.
- Local storage uses a configured directory, generated storage keys, and never uses the submitted filename as a path.

- [x] Write SQLite repository and safe-storage tests, run them red, implement persistence/storage, and rerun infrastructure tests green.

### Task 4: Authenticated report API

**Files:**
- Create: `src/backend/app/presentation/api/v1/reports.py`
- Create: `src/backend/app/application/dtos/diligence_report_dto.py`
- Modify: `src/backend/app/main.py`
- Test: `src/backend/tests/test_diligence_reports_api.py`

**Interfaces:**
- Implement `POST /api/v1/tasks/{task_id}/reports`, `PUT /api/v1/reports/{report_id}`, `GET /api/v1/reports/pending`, `GET /api/v1/reports/{report_id}`, approval, revision, and attachment download routes as specified.
- Return `404` when a report is gone, `409` for stale state, `403` for forbidden role/owner, and `422` for invalid comment/upload.

- [x] Write API tests, implement authenticated routes/error contracts, and run `uv run pytest`; 111 backend tests pass.

### Task 5: Frontend API client and error contracts

**Files:**
- Create: `src/frontend/src/services/reportsApi.js`
- Create: `src/frontend/src/services/reportsApi.test.js`
- Modify: `src/frontend/package.json`
- Modify: `src/frontend/vite.config.js`

**Interfaces:**
- Export authenticated methods to list pending reports, get details, approve, request revision, and download attachments.
- Translate 404 and 409 responses into stable error codes for the page to handle; use the existing auth session token.

- [x] Add Vitest/Testing Library, implement authenticated service methods, and pass service tests for endpoints, headers and errors.

### Task 6: Head of Investigation review UI

**Files:**
- Create: `src/frontend/src/pages/ReportsApproval.jsx`
- Create: `src/frontend/src/pages/ReportsApproval.css`
- Create: `src/frontend/src/pages/ReportsApproval.test.jsx`
- Modify: `src/frontend/src/App.jsx`
- Modify: `src/frontend/src/data/menuConfig.js`
- Modify: `src/frontend/src/pages/Dashboard.jsx`

**Interfaces:**
- Page consumes the Task 5 API methods and shows list, detail, attachment links, expenses, approval action, and revision modal.
- The revision confirmation stays disabled for blank/whitespace-only comments.

- [x] Implement the Head review page and protected route, with no sample report data; test approval, required revision comment, immediate removal, 404 and 409 flows.
- [x] Run `npm test`, `npm run build`, and `npm run lint`; frontend tests/build/lint pass.

### Task 7: Issue/PR scope note and final verification

**Files:**
- Update the backend and frontend issue descriptions to state `RF02: Should Have — Adiado no MVP; entrega extra`.
- Test: complete backend and frontend suites from Tasks 4 and 6.

- [ ] Update both remote issue descriptions with the note below (the current environment has no `gh` CLI or authenticated GitHub integration).
- [x] Run the complete backend suite: `uv run pytest` — 111 passed.
- [x] Run frontend tests, build and lint — 7 tests passed, build and lint pass.
- [x] Inspect worktree; restore test-mutated tracked SQLite DB and exclude environment/upload/IDE artifacts.

Suggested note to append to each issue and the PR description: **Atenção: RF02 está classificado como Should Have — Adiado no MVP.md. Esta implementação é trabalho extra, não requisito obrigatório do MVP.**
