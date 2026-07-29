# Tests

The real test files are **not** in this folder. They live inside `frontend/` and `backend/`.

## Purpose

Pointer to where tests actually live and how to run them.

## Backend tests (pytest)

**Path:** [`../../backend/ticket/tests/`](../../backend/ticket/tests/)

| File | Covers |
| --- | --- |
| `test_views.py` | Endpoint CRUD, response envelope |
| `test_status.py` | Status transition validation |
| `test_comments.py` | Comment list and create |
| `test_export.py` | CSV export |
| `test_users.py` | User list endpoint |
| `test_models.py` | Model constraints |
| `test_seed.py` | Demo data seeding |

Also: [`../../backend/config/tests/test_api_contract.py`](../../backend/config/tests/test_api_contract.py)

### Run

```bash
npm run test:backend
# or: cd backend && pytest
```

## Frontend tests (Vitest)

**Path:** [`../../frontend/src/utils/`](../../frontend/src/utils/)

| File | Covers |
| --- | --- |
| `parseApiError.test.js` | API error envelope parsing |
| `statusTransitions.test.js` | Allowed next statuses |

### Run

```bash
npm run test:frontend
# or: cd frontend && npm test
```

## Related files

- [`../test-strategy.md`](../test-strategy.md)
- [`../test-results.md`](../test-results.md)
- [`../acceptance-criteria.md`](../acceptance-criteria.md)
