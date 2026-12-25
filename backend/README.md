# Backend

Django REST API for a support ticket system: create and manage tickets, comments, status transitions, and CSV export.

## Stack

| Piece | Choice |
| --- | --- |
| Python | 3.12 |
| Django | 5.2.x |
| Django REST Framework | 3.16.x |
| Database | SQLite (`db.sqlite3` by default) |
| API docs | drf-spectacular (Swagger / ReDoc) |

## Prerequisites

- Python 3.12+
- A virtualenv at the **monorepo root** (sibling of this package): `../.venv`

```text
/
├── .venv/       # virtualenv (monorepo root)
├── frontend/    # React (Vite)
└── backend/     # this package
```

## Setup

```bash
# from backend/
source ../.venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# edit .env — at least set DJANGO_SECRET_KEY for non-toy use

python manage.py migrate
python manage.py seed_users   # demo users, tickets, comments (also runs on runserver in DEBUG)
python manage.py runserver
```

From the monorepo root you can also run `npm run dev:backend` or `npm run dev` (both apps). See the root `README.md`.

Server defaults to [http://127.0.0.1:8000/](http://127.0.0.1:8000/).

### Environment variables

Copy [`.env.example`](.env.example) to `.env` (gitignored). Settings are loaded via `python-dotenv`.

| Variable | Description |
| --- | --- |
| `DJANGO_SECRET_KEY` | Django secret key |
| `DJANGO_DEBUG` | `True` / `False` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hosts |
| `DJANGO_DB_NAME` | SQLite path (relative to project root or absolute) |
| `DJANGO_CORS_ALLOWED_ORIGINS` | Comma-separated browser origins (e.g. Vite `http://localhost:5173`) |

Do not commit `.env` or real secrets.

## API overview

Base path: `/api/ticket/`

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/ticket/users/` | List users (for create/assign pickers) |
| `GET` | `/api/ticket/tickets/` | List tickets |
| `POST` | `/api/ticket/tickets/` | Create ticket |
| `GET` | `/api/ticket/tickets/{id}/` | Get ticket |
| `PATCH` | `/api/ticket/tickets/{id}/` | Update ticket fields |
| `PATCH` | `/api/ticket/tickets/{id}/status/` | Change status (validated transitions) |
| `GET` | `/api/ticket/tickets/{id}/comments/` | List comments |
| `POST` | `/api/ticket/tickets/{id}/comments/` | Add comment |
| `GET` | `/api/ticket/tickets/export/?createdBy={userId}` | Export that user's tickets as CSV |

### Status transitions

```text
open        → in_progress | cancelled
in_progress → resolved | cancelled
resolved    → closed
closed      → (terminal)
cancelled   → (terminal)
```

### Interactive docs

| URL | Description |
| --- | --- |
| [/api/docs/](http://127.0.0.1:8000/api/docs/) | Swagger UI |
| [/api/redoc/](http://127.0.0.1:8000/api/redoc/) | ReDoc |
| [/api/schema/](http://127.0.0.1:8000/api/schema/) | Raw OpenAPI schema |

Dump schema to a file:

```bash
python manage.py spectacular --file schema.yml
```

## Response contract

JSON APIs use a standard envelope with **camelCase** keys on the wire.

Success:

```json
{
  "success": true,
  "data": {},
  "message": null,
  "errors": null
}
```

Error:

```json
{
  "success": false,
  "data": null,
  "message": "Human-readable summary",
  "errors": { "fieldName": ["…"] }
}
```

Request bodies accept camelCase; Python/serializers use snake_case.

## Testing

```bash
source ../.venv/bin/activate
pytest
# or scoped:
pytest ticket/tests/
python manage.py check
```

## Project layout

```text
backend/
├── AGENTS.md           # conventions for contributors / AI agents
├── CHANGELOG.md
├── .env.example
├── manage.py
├── requirements.txt
├── config/             # Django project (settings, urls, envelope helpers)
└── ticket/             # ticket domain app + tests/
```

Contributor conventions (apps, OpenAPI `@extend_schema`, testing layout) live in [`AGENTS.md`](AGENTS.md). Notable changes are tracked in [`CHANGELOG.md`](CHANGELOG.md).
