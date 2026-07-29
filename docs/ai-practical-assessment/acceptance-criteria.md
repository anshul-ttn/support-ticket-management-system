# Acceptance Criteria

Checklist to confirm the Ticket Desk assessment is complete.

## Purpose

Each item is a "done when" test. Verified against the built app and test suites.

## Ticket CRUD

- [x] User can create a ticket from the UI (`/tickets/new`).
- [x] New ticket appears in the ticket list (`/`).
- [x] User can open a ticket detail page (`/tickets/:id`).
- [x] User can update title, description, and priority on the detail page.
- [x] User can reassign a ticket via the assignee picker.

## Status transitions

- [x] Only valid next statuses appear as options in the UI.
- [x] Changing status via the API/UI works for valid transitions.
- [x] Invalid transition (e.g. `open` → `closed`) is rejected by the backend.
- [x] Error toast shows `message` and field error for invalid status change.

Example rejected error:

```json
{
  "success": false,
  "message": "Validation failed.",
  "errors": {
    "status": "Cannot transition ticket status from 'open' to 'closed'."
  }
}
```

## Comments

- [x] User can view existing comments on a ticket.
- [x] User can add a new comment.
- [x] New comment appears without a full page reload.

## Export

- [x] User can export tickets they created as CSV.
- [x] CSV includes ticket details (title, status, priority, etc.).
- [x] Export only includes tickets created by the current user.

## Data and setup

- [x] Data persists after backend restart.
- [x] Fresh clone + `npm run setup` + `npm run dev` gives demo users, tickets, and comments.
- [x] `db.sqlite3` is not committed to git.
- [x] No `.env` files or secrets are committed.

## API contract

- [x] All endpoints return the standard envelope (`success`, `data`, `message`, `errors`).
- [x] JSON keys are camelCase on the wire.
- [x] Swagger docs are available at `http://127.0.0.1:8000/api/docs/`.

## Tests

- [x] `npm run test:backend` passes.
- [x] `npm run test:frontend` passes.
- [x] Status transition integration tests pass.

## Related files

- [`requirements-analysis.md`](requirements-analysis.md)
- [`test-strategy.md`](test-strategy.md)
- [`test-results.md`](test-results.md)
