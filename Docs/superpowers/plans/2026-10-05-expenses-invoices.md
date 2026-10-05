# Expenses and Invoices Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Status:** Implemented and verified on `feat/billing-expenses-invoices`.

**Goal:** Deliver persistent UC07 expense registration, UC04 invoice issuance and UC14 authenticated client invoice consultation through three real frontend screens and layered backend APIs.

**Architecture:** Domain/application use cases depend on a billing repository port; SQLAlchemy and encrypted local receipt storage implement infrastructure adapters. FastAPI endpoints enforce roles and derive client identity from JWT, while React pages call authenticated services and update after successful actions.

**Tech Stack:** Python 3.12+, FastAPI, SQLAlchemy 2, Alembic, pytest; React 19, Vite, Vitest, Testing Library.

**Spec:** `Docs/superpowers/specs/2026-10-05-expenses-invoices-design.md`

## Global Constraints

- Preserve the layered architecture in `src/backend/README.md`.
- Expense and invoice money values use `Decimal` / `Numeric(12,2)`; never calculate money with binary `float`.
- Only unbilled expenses are consolidated; one expense can belong to at most one invoice.
- Invoice amount is the sum of expenses only; capture case hours at issue time as informational data, not a charge.
- All billing routes require JWT and enforce Back-office or Client role server-side.
- Client invoice access is scoped by `current_user.id` through `CaseModel.client_id`; never accept client identity from browser input.
- Receipt uploads are optional, size/type validated, stored with generated keys, and encrypted at rest with AES-256-GCM.
- Receipt uploads accept only PDF, JPEG, or PNG files up to 25 MB; empty content is rejected.
- No mock or fixture data may be used by production screens or API behavior.
- Preserve existing invoice/expense data and diligence-report expense links through migration.

## Review Focus

- Negative, zero, malformed, excessive-precision or very large monetary values are rejected without rounding into a different charge.
- Client A cannot discover Client B's invoice or receipt, including through guessed IDs; test with two real persisted users/cases.
- Concurrent generation attempts cannot attach an expense to multiple invoices; prove with a uniqueness/transaction test.
- Existing invoice-attached expenses survive migration with the correct case and remain available to diligence reports.
- Receipt path traversal, unsupported content types, empty/oversized files, ciphertext tampering, and unauthorized downloads fail safely.

---

### Task 1: Billing domain, port, and use cases

**Files:**
- Modify: `src/backend/app/domain/expense.py`
- Modify: `src/backend/app/domain/invoice.py`
- Create: `src/backend/app/application/ports/billing_repository.py`
- Create: `src/backend/app/application/use_cases/register_expense.py`
- Create: `src/backend/app/application/use_cases/get_billing_preview.py`
- Create: `src/backend/app/application/use_cases/generate_invoice.py`
- Modify: `src/backend/app/application/use_cases/get_client_invoices_use_case.py`
- Test: `src/backend/tests/application/test_billing_use_cases.py`

**Interfaces:**
- Produces `BillingRepository` protocol with `list_cases() -> list[BillingCase]`, `get_case(case_id: int) -> BillingCase | None`, `list_expenses(case_id: int) -> list[Expense]`, `save_expense(expense: Expense) -> Expense`, `get_unbilled_expenses(case_id: int) -> list[Expense]`, `get_case_hours(case_id: int) -> Decimal`, `issue_invoice(case_id: int, issue_date: date) -> Invoice`, `list_client_invoices(client_id: int) -> list[Invoice]`, `get_client_invoice(invoice_id: int, client_id: int) -> Invoice | None`, and `get_expense(expense_id: int) -> Expense | None`; later tasks implement and inject these.
- `BillingCase`: `case_id: int`, `title: str`, `status: str`, `client_id: int`.
- Produces `RegisterExpenseUseCase.execute(input) -> Expense`, `GetBillingPreviewUseCase.execute(case_id) -> BillingPreview`, and `GenerateInvoiceUseCase.execute(case_id, issue_date) -> Invoice`; cases not found raise `LookupError`, invalid/empty billing data raises `ValueError`, and concurrent issuance raises `RuntimeError`.
- `BillingExpenseInput`: `case_id: int`, `description: str`, `amount: Decimal`, `expense_date: date`, `expense_type: str`.
- `BillingPreview`: `case_id: int`, `expenses: list[Expense]`, `expense_total: Decimal`, `informational_hours: Decimal`.
- `Invoice` carries `invoice_id`, `case_id`, `total_amount: Decimal`, `issue_date`, `payment_status`, `informational_hours: Decimal`, and expense items.

- [x] **Step 1: Write failing unit tests** named `test_register_expense_rejects_nonpositive_or_subcent_amount`, `test_preview_keeps_hours_out_of_total`, `test_generate_invoice_rejects_case_without_unbilled_expenses`, and `test_generate_invoice_associates_pending_expenses_once`; assert amounts `12.35 + 7.65 == 20.00`, hours snapshot `3.5`, and zero added labor charge.
- [x] **Step 2: Run** `uv run pytest tests/application/test_billing_use_cases.py -q`; confirm failures are missing domain/use-case behavior.
- [x] **Step 3: Implement** domain validation, port methods, and use cases with injected repository; use `Decimal` and two-decimal precision.
- [x] **Step 4: Run** `uv run pytest tests/application/test_billing_use_cases.py -q`; confirm all new tests pass.
- [x] **Step 5: Run** `uv run pytest tests/application/ -q`; confirm application tests pass.
- [x] **Step 6: Commit** domain, use cases, port, and tests as `feat: add expense and invoice use cases`.

### Task 2: SQL persistence, migration, and receipt storage

**Files:**
- Modify: `src/backend/app/infrastructure/database/models/expense_model.py`
- Modify: `src/backend/app/infrastructure/database/models/invoice_model.py`
- Modify: `src/backend/app/infrastructure/database/models/case_model.py`
- Modify: `src/backend/app/infrastructure/database/models/__init__.py`
- Create: `src/backend/app/infrastructure/database/repositories/billing_repository.py`
- Create: `src/backend/app/application/ports/expense_receipt_storage.py`
- Create: `src/backend/app/infrastructure/storage/local_expense_receipt_storage.py`
- Modify: `src/backend/app/infrastructure/database/repositories/diligence_report_repository.py`
- Create: `src/backend/alembic.ini`, `src/backend/alembic/env.py`, and a revision under `src/backend/alembic/versions/`
- Test: `src/backend/tests/infrastructure/test_billing_repository.py`
- Test: `src/backend/tests/infrastructure/test_local_expense_receipt_storage.py`
- Test: `src/backend/tests/infrastructure/test_billing_migration.py`

**Interfaces:**
- Implements the `BillingRepository` from Task 1 using SQLAlchemy `Session` and transaction rollback on failure; issuance locks/rechecks the unbilled rows and maps uniqueness conflicts to `RuntimeError`.
- `ExpenseReceiptStorage.save(filename, content_type, content) -> StoredReceipt`, `read(storage_key) -> bytes`, `delete(storage_key) -> None`; API deletes a saved blob if the DB transaction fails.
- `StoredReceipt`: generated storage key, sanitized filename, content type, byte size, SHA-256 checksum.

- [x] **Step 1: Write failing persistence tests** named `test_expense_is_listed_under_its_case_before_invoice`, `test_preview_sums_decimal_amounts_and_case_hours`, `test_issue_invoice_links_only_unbilled_case_expenses`, `test_issue_invoice_rolls_back_when_association_fails`, and `test_report_repository_reads_expense_case_without_invoice_join`; use two cases to prove isolation.
- [x] **Step 2: Run** `uv run pytest tests/infrastructure/test_billing_repository.py -q`; confirm expected missing-column/repository failures.
- [x] **Step 3: Write failing receipt-storage tests** named `test_receipt_roundtrip_decrypts_original_bytes`, `test_receipts_use_distinct_generated_keys`, `test_receipt_rejects_tampered_ciphertext`, `test_receipt_rejects_path_traversal_key`, `test_receipt_rejects_unsupported_or_empty_file`, and `test_receipt_rejects_file_over_25_mib`; assert plaintext bytes never appear in the stored blob.
- [x] **Step 4: Run** `uv run pytest tests/infrastructure/test_local_expense_receipt_storage.py -q`; confirm expected missing-adapter failures.
- [x] **Step 5: Implement** SQLAlchemy models/repository and encrypted AES-256-GCM local storage; use generated UUID keys and keep ciphertext separate from metadata.
- [x] **Step 6: Add Alembic setup/revision** that backfills `expenses.case_id` from existing invoice rows, makes invoice association nullable for new unbilled expenses, migrates money to `Numeric(12,2)`, adds receipt metadata and invoice hour snapshot, and safely supports the existing SQLite database.
- [x] **Step 7: Write and run `test_migration_backfills_case_preserves_invoice_and_money` and `test_migrated_schema_accepts_unbilled_expense`** against a temporary SQLite database created with the current pre-migration schema.
- [x] **Step 8: Run** all three infrastructure test files and `uv run pytest tests/infrastructure/ -q`; confirm pass.
- [x] **Step 9: Commit** persistence, migration, storage, and tests as `feat: persist case expenses and invoice consolidation`.

### Task 3: Authenticated API and API tests

**Files:**
- Create: `src/backend/app/presentation/api/v1/billing.py`
- Modify: `src/backend/app/presentation/api/v1/invoices.py`
- Create: `src/backend/app/presentation/api/v1/schemas/billing_schema.py`
- Modify: `src/backend/app/main.py`
- Test: `src/backend/tests/test_billing_api.py`
- Modify: `src/backend/tests/test_invoices.py`

**Interfaces:**
- `GET /api/v1/cases`, `GET /api/v1/expenses?case_id=`, `POST /api/v1/expenses`, `GET /api/v1/billing/cases/{case_id}/preview`, `POST /api/v1/invoices`, and `GET /api/v1/expenses/{expense_id}/receipt`.
- `GET /api/v1/invoices` and `GET /api/v1/invoices/{invoice_id}` retain their paths but derive the client ID from `get_current_user`; remove caller-controlled `client_id` query parameters.
- Back-office dependencies use `require_role(Role.BACKOFFICE_ANALYST)`; invoice read dependencies use `require_role(Role.CLIENT)`.

- [x] **Step 1: Write failing API tests** named `test_backoffice_registers_expense_and_receipt`, `test_investigator_cannot_register_expense`, `test_preview_includes_hours_without_charging_them`, `test_invoice_issuance_returns_409_when_no_unbilled_expenses`, `test_client_lists_only_own_invoices`, `test_client_cannot_read_another_clients_invoice_or_receipt`, `test_anonymous_billing_request_returns_401`, and `test_concurrent_invoice_requests_cannot_duplicate_expense`; assert 201/200/401/403/404/409 statuses and the `20.00` expense total independently of `3.5` hours.
- [x] **Step 2: Run** `uv run pytest tests/test_billing_api.py tests/test_invoices.py -q`; confirm expected 404/422/401 failures for missing routes/auth.
- [x] **Step 3: Implement** schemas, dependencies, routes, status mapping, multipart receipt handling, and authenticated invoice listing/detail; register router in `main.py`.
- [x] **Step 4: Run** targeted API tests and existing diligence-report API tests; confirm compatibility.
- [x] **Step 5: Run** `uv run pytest tests/ -q`; confirm full backend suite passes.
- [x] **Step 6: Commit** API routes, authorization, and tests as `feat: expose authenticated billing API`.

### Task 4: Three React screens and service tests

**Files:**
- Create: `src/frontend/src/services/billingApi.js`
- Create: `src/frontend/src/pages/ExpenseRegistration.jsx` and `.css`
- Create: `src/frontend/src/pages/InvoiceGeneration.jsx` and `.css`
- Create: `src/frontend/src/pages/ClientInvoices.jsx` and `.css`
- Modify: `src/frontend/src/App.jsx`
- Test: `src/frontend/src/services/billingApi.test.js`
- Test: screen tests alongside the three page components.

**Interfaces:**
- Service methods `listBillingCases(token)`, `listCaseExpenses(caseId, token)`, `registerExpense(formData, token)`, `getBillingPreview(caseId, token)`, `generateInvoice(caseId, token)`, `listClientInvoices(token)`, `getClientInvoice(invoiceId, token)`, and `downloadExpenseReceipt(expenseId, token)`; receipt download returns `Blob`, other calls return parsed JSON or throw the API detail.
- Pages attach to existing menu paths `/registrar-despesas`, `/gerar-faturas`, `/consultar-faturas`; they use `useAuth`, `authFetch`, existing role guards, and no browser-supplied client ID.

- [x] **Step 1: Write failing service tests** named `test_register_expense_sends_auth_and_multipart`, `test_invoice_preview_uses_case_id_path`, `test_client_invoice_requests_do_not_send_client_id`, and `test_service_surfaces_api_detail`; assert Bearer header, no JSON content-type override on `FormData`, and binary Blob return for receipt.
- [x] **Step 2: Run** `npm test -- --run src/services/billingApi.test.js`; confirm service methods are missing.
- [x] **Step 3: Write failing screen tests** named `test_expense_registration_refreshes_case_list_after_success`, `test_expense_form_rejects_nonpositive_amount`, `test_invoice_preview_shows_hours_separately_from_total`, `test_invoice_generation_refreshes_pending_expenses`, `test_client_invoice_page_has_empty_state`, and `test_client_can_open_invoice_detail`; assert no page reload and total excludes hours.
- [x] **Step 4: Run** focused Vitest page tests; confirm expected missing component behavior.
- [x] **Step 5: Implement** the three screens and API service, including loading/empty/error states and immediate state refresh after register/issue.
- [x] **Step 6: Run** `npm test -- --run`; confirm all frontend tests pass.
- [x] **Step 7: Run** `npm run lint` and `npm run build`; confirm clean lint and production build.
- [x] **Step 8: Commit** billing pages and frontend tests as `feat: add expense and invoice screens`.

### Task 5: Operational documentation and whole-flow verification

**Files:**
- Modify: `src/backend/README.md`
- Modify: `src/frontend/README.md`
- Modify: `Docs/Requirements/MVP.md` only if implementation changes delivery status.

**Interfaces:** Uses the HTTP contracts from Task 3 and UI workflow from Task 4; no new runtime interfaces.

- [x] **Step 1: Document** migration command, startup prerequisites, endpoint roles, receipt storage/key configuration, and a brief manual test path without sample/mocked production data.
- [x] **Step 2: Run** database migration test and an API-level workflow from expense creation through customer-only invoice read.
- [x] **Step 3: Run** `uv run pytest tests/ -q` from `src/backend`.
- [x] **Step 4: Run** `npm test -- --run`, `npm run lint`, and `npm run build` from `src/frontend`.
- [x] **Step 5: Review** the final diff against the spec, verify no production mock data, ensure `git status` contains only intended feature files, and report all command outputs.
- [x] **Step 6: Commit** operational documentation as `docs: document expense and invoice workflow`.
