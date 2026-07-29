# Test Strategy

How the Ticket Desk is tested on backend and frontend.

## Purpose

Describes what is tested, where tests live, and how to run them.

## Backend tests (pytest)

**Location:** `backend/ticket/tests/` and `backend/config/tests/`

| File | What it covers |
| --- | --- |
| `test_views.py` | Endpoint status codes, response envelope, CRUD |
| `test_status.py` | Status transition validation (valid and invalid) |
| `test_comments.py` | List and create comments |
| `test_export.py` | CSV export for a user's tickets |
| `test_users.py` | User list endpoint |
| `test_models.py` | Model constraints and helpers |
| `test_seed.py` | Demo data seeding is idempotent |
| `config/tests/test_api_contract.py` | Envelope shape and camelCase keys |

### Run backend tests

```bash
# From monorepo root
npm run test:backend

# Or directly
cd backend
source ../.venv/bin/activate
pytest
pytest ticket/tests/test_status.py   # single file
python manage.py check               # Django system check
```

### What backend tests assert

- Correct HTTP status codes (200, 201, 400, 404).
- Response envelope shape (`success`, `data`, `message`, `errors`).
- camelCase keys in JSON responses.
- Status machine rejects invalid transitions.
- Seed command is safe to run multiple times.

## Frontend tests (Vitest)

**Location:** `frontend/src/utils/`

| File | What it covers |
| --- | --- |
| `parseApiError.test.js` | Error envelope parsing into message + field lines |
| `statusTransitions.test.js` | Allowed next statuses for each current status |

### Run frontend tests

```bash
# From monorepo root
npm run test:frontend

# Or directly
cd frontend
npm test
```

### What frontend tests assert

- API error objects are parsed into display-friendly text.
- Status transition helper returns correct allowed next statuses.
- Invalid transitions are not in the allowed list.

## What is not tested (yet)

- End-to-end browser tests (Playwright / Cypress).
- Visual regression tests.
- Load / performance tests.

## Test data

Backend tests use Django's test database (created and destroyed per run). Demo seed data is not required for tests.

## Related files

- [`acceptance-criteria.md`](acceptance-criteria.md)
- [`test-results.md`](test-results.md)
- [`tests/README.md`](tests/README.md)
- [`../../backend/AGENTS.md`](../../backend/AGENTS.md) (testing conventions)
