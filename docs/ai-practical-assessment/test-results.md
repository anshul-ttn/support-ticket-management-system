# Test Results

Record of test runs for the Ticket Desk assessment.

## Purpose

Shows that test suites pass on the candidate machine.

## How to run

```bash
# From monorepo root
npm run test:backend
npm run test:frontend
cd backend && ../.venv/bin/python manage.py check
```

## Results

| Suite | Command | Date | Result |
| --- | --- | --- | --- |
| Backend | `npm run test:backend` | 28th July 2026 | PASS (67 tests) |
| Frontend | `npm run test:frontend` | 28th July 2026 | PASS (9 tests) |
| Django check | `python manage.py check` | 28th July 2026 | PASS |

## Backend test files run

- `ticket/tests/test_views.py`
- `ticket/tests/test_status.py`
- `ticket/tests/test_comments.py`
- `ticket/tests/test_export.py`
- `ticket/tests/test_users.py`
- `ticket/tests/test_models.py`
- `ticket/tests/test_seed.py`
- `config/tests/test_api_contract.py`

## Frontend test files run

- `src/utils/parseApiError.test.js`
- `src/utils/statusTransitions.test.js`

## Test output

### Backend (`pytest`)

```
67 passed in 0.63s
```

### Frontend (`vitest run`)

```
✓ src/utils/parseApiError.test.js (4 tests)
✓ src/utils/statusTransitions.test.js (5 tests)
```

### Django check

```
System check identified no issues (0 silenced).
```

## Related files

- [`test-strategy.md`](test-strategy.md)
- [`acceptance-criteria.md`](acceptance-criteria.md)
