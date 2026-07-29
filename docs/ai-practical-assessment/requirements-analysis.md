# Requirements Analysis

What the Ticket Desk app must do, based on the assessment brief and what was built.

## Purpose

Break down the product requirements into clear features the backend and frontend must support.

## Functional requirements

### Tickets

- A user can **create** a ticket (title, description, priority, assignee).
- A user can **view all tickets** from the database.
- A user can **open a ticket detail** view with full fields.
- A user can **update ticket fields** (title, description, priority).
- A user can **reassign** a ticket to another user.

### Status

- Status changes only through **valid transitions** (state machine).
- Invalid transitions are **rejected** by the backend with a clear error message.

### Comments

- A user can **add comments** on a ticket.
- Comments show who wrote them and when.

### Export

- A user can **export all tickets they created** as a CSV file with details.

### Users

- The UI loads users from the API for create/assign pickers.
- A **user switcher** lets the demo user act as different people (no real auth).

### Data persistence

- Data remains available after server restart (SQLite database).
- Fresh clones get demo users, tickets, and comments via seed scripts.

### Security

- No secrets committed to the repo (`.env` is gitignored).

### Error handling

- API errors use a standard envelope with `message` and `errors`.
- The UI shows both the summary message and field-level errors in a toast.

## Non-functional requirements

| Area | Requirement |
| --- | --- |
| API format | JSON envelope with camelCase keys on the wire |
| API docs | OpenAPI / Swagger available at `/api/docs/` |
| CORS | Backend allows the Vite dev origin |
| Tests | Backend integration tests for API behaviour; frontend unit tests for helpers |
| Setup | One-command dev start from monorepo root (`npm run dev`) |

## Out of scope (for this assessment)

- Real user authentication / login
- Role-based permissions on API endpoints
- Production deployment
- Email notifications

## Related files

- [`acceptance-criteria.md`](acceptance-criteria.md)
- [`implementation-plan.md`](implementation-plan.md)
- [`api-contract.md`](api-contract.md)
- [`ui-flow.md`](ui-flow.md)
