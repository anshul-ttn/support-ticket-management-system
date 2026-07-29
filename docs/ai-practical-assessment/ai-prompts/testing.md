# AI Prompts — Testing

Prompts used while writing and running tests.

## Purpose

Log test-related prompts and what coverage they added.

## Prompt log

### Prompt 1 — Backend status and API tests

**Date:** 28th July 2026

**Prompt:**
```
Add pytest coverage for ticket status transitions (valid and invalid), views,
comments, export, users, and the API envelope contract. Follow AGENTS.md —
tests under ticket/tests/ with multiple modules.
```

**What AI did:**
Created `test_status.py`, `test_views.py`, `test_comments.py`, `test_export.py`, `test_users.py`, `test_models.py`, and `config/tests/test_api_contract.py`.

**What I changed:**
Ran the suite and confirmed invalid transitions return the envelope with field errors.

---

### Prompt 2 — Frontend unit tests

**Date:** 28th July 2026

**Prompt:**
```
Add light frontend unit tests for error envelope parsing and status transition
helpers (Vitest).
```

**What AI did:**
Created `parseApiError.test.js` and `statusTransitions.test.js`.

**What I changed:**
Kept scope to helpers only (no full page E2E in this assessment).

## Related files

- [`../test-strategy.md`](../test-strategy.md)
- [`../test-results.md`](../test-results.md)
- [`../tests/README.md`](../tests/README.md)
