# Changelog

All notable changes to `backend/` are recorded in this file.

Format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Dates use ISO 8601 (`YYYY-MM-DD`).

## [Unreleased]

### Added

- CORS via **django-cors-headers**, origins from `DJANGO_CORS_ALLOWED_ORIGINS` (default Vite: `http://localhost:5173`, `http://127.0.0.1:5173`).
- Project `README.md` with setup, API overview, response contract, and docs links.
- `.env` / `.env.example` for local Django settings (`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_DB_NAME`, `DJANGO_CORS_ALLOWED_ORIGINS`) loaded via **python-dotenv**.
- `ticket` domain models: `User`, `Ticket`, `Comment` with priority/role/status enums and FK relationships.
- Ticket API endpoints: create, list, retrieve, field update, and status transition at `/api/ticket/tickets/`.
- Ticket comment endpoints: create and list at `/api/ticket/tickets/{id}/comments/`.
- Ticket CSV export endpoint at `/api/ticket/tickets/export/?createdBy={userId}`.
- Users list endpoint at `/api/ticket/users/` for create/assign pickers.
- Ticket status transition helper in `ticket/status.py` (`ALLOWED_STATUS_TRANSITIONS`, `validate_status_transition`).
- `seed_users` management command for idempotent demo users, tickets, and comments (`ticket/seed_data.py`).
- Auto-seed demo data on `runserver` when `DEBUG=True` (via `TicketConfig.ready`).
- Model and status transition tests in `ticket/tests/`.
- `ticket` Django app scaffolded and mounted at `/api/ticket/`.
- Project conventions in `AGENTS.md` (stack, layout, Django/DRF, testing, API docs, API contract).
- OpenAPI / Swagger via **drf-spectacular** (`0.30.0`):
  - Schema: `/api/schema/`
  - Swagger UI: `/api/docs/`
  - ReDoc: `/api/redoc/`
- Standard **API response contract**: envelope (`success`, `data`, `message`, `errors`) with **camelCase** on the wire.
  - Renderer: `config.renderers.EnvelopeCamelCaseJSONRenderer`
  - Exception handler: `config.exception_handler.envelope_exception_handler`
  - Helper: `config.responses.api_success`
  - Request bodies accept camelCase via `djangorestframework-camel-case` parsers.
- Pytest setup (`pytest.ini`, `pytest`, `pytest-django`) and contract tests in `config/tests/`.
- Cursor command `/new-django-app` for scaffolding feature apps.

### Changed

- `AGENTS.md`: require `@extend_schema` / `@extend_schema_view` on every DRF API endpoint (existing and new).
- `REST_FRAMEWORK` defaults wired for Spectacular schema, camelCase parsers/renderer, and envelope exception handling.
- `SPECTACULAR_SETTINGS` post-processing hook for camelCase field names in the OpenAPI schema.
