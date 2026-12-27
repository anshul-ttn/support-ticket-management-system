# AGENTS.md

Project conventions for AI agents and developers working in `backend/`.
Add new conventions to this file as the project evolves. Prefer updating this file over scattering guidance elsewhere.

## Stack

| Piece | Version / choice |
| --- | --- |
| Python | 3.12 |
| Django | 5.2.x |
| Django REST Framework | 3.16.x |
| Database | SQLite (default; `db.sqlite3`) until changed |

Pin versions in `requirements.txt`. Do not upgrade major/minor frameworks unless asked.

## Environment

- Virtualenv lives at the **monorepo root**: `../.venv` (sibling of `backend/`).
- Never create `.venv` inside `backend/`.
- Activate / run from monorepo root:

```bash
source ../.venv/bin/activate   # from backend/
# or
source .venv/bin/activate      # from monorepo root
cd backend
python manage.py runserver
```

- Install deps: `../.venv/bin/pip install -r requirements.txt`
- Config via **`.env`** (gitignored). Share **`.env.example`** only — copy it locally:

```bash
cp .env.example .env
# edit .env with local values
```

- `config/settings.py` loads `.env` with **python-dotenv**. Keys are documented in `.env.example` (`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_DB_NAME`, `DJANGO_CORS_ALLOWED_ORIGINS`).
- CORS uses **django-cors-headers**: allow only explicit origins from `DJANGO_CORS_ALLOWED_ORIGINS` (do not enable `CORS_ALLOW_ALL_ORIGINS` without a security review).
- Never commit `.env` or real secrets; keep placeholders in `.env.example`.

## Layout

```
backend/
├── AGENTS.md          # this file — project conventions
├── .env.example       # shared env template (copy to `.env`)
├── manage.py
├── requirements.txt
├── .gitignore
├── config/            # Django project package (settings, urls, wsgi, asgi)
└── <app>/             # feature apps (create as needed)
    └── tests/         # pytest package (multiple test_*.py modules)
```

- Project package name is `config` — do not rename without an explicit request.
- Put domain logic in Django apps, not in `config/` beyond settings/urls wiring.
- Register new apps in `config/settings.py` → `INSTALLED_APPS`.
- Wire HTTP routes via app `urls.py` and include them from `config/urls.py`.
- Put API tests under `<app>/tests/` (see **Testing & checks**); avoid a single root `tests.py` for non-trivial apps.

## Creating a new app

Use the Cursor command **`/new-django-app <app_name>`** (defined in `.cursor/commands/new-django-app.md`).

That command must:

1. Run `../.venv/bin/python manage.py startapp <app_name>` from `backend/`.
2. Add `"<app_name>"` to `INSTALLED_APPS` (local apps after `rest_framework`).
3. Ensure the app has `urls.py` (`app_name`, empty `urlpatterns`) and `serializers.py`.
4. Include routes in `config/urls.py` as `path("api/<app_name>/", include("<app_name>.urls"))`.
5. Run `../.venv/bin/python manage.py check`.

App names: snake_case Python identifiers only. Do not scaffold models/views beyond stubs unless asked.

## Django & DRF

- Prefer DRF for APIs: serializers, viewsets/APIViews, routers.
- Keep `rest_framework` in `INSTALLED_APPS`.
- Follow existing Django patterns in this repo (settings style, URL includes, app structure).
- Do not introduce alternate API frameworks (FastAPI, Flask, etc.).
- Do not add new third-party packages unless necessary; if added, pin in `requirements.txt` and note why.

## API documentation

- OpenAPI schema and docs use **drf-spectacular** (`drf_spectacular` in `INSTALLED_APPS`).
- Endpoints:
  - `/api/schema/` — raw OpenAPI schema (JSON/YAML)
  - `/api/docs/` — Swagger UI
  - `/api/redoc/` — ReDoc UI
- New API routes included under `api/...` are auto-discovered in the schema when registered with DRF views/viewsets.
- Dump schema locally: `python manage.py spectacular --file schema.yml`

### `extend_schema` (required on every API)

Every DRF endpoint — existing and new — **must** declare OpenAPI metadata with drf-spectacular’s `@extend_schema` (or `@extend_schema_view` for viewsets). Do not ship an API view without it.

**Rules**

- **APIView / `@api_view` / function views:** decorate the view (or each HTTP method handler) with `@extend_schema(...)`.
- **ViewSets:** use `@extend_schema_view(...)` on the class for standard actions (`list`, `retrieve`, `create`, `update`, `partial_update`, `destroy`), and `@extend_schema(...)` on custom `@action` methods.
- Always set at least: `summary`, `tags`, and `responses` for success (and notable error) status codes.
- Prefer explicit `request=` / `responses=` serializers (or `inline_serializer` / `OpenApiResponse`) so Swagger matches the wire contract (envelope + camelCase via existing Spectacular hooks).
- Keep tags stable and app-oriented (e.g. `ticket`, `auth`) so docs stay grouped.
- When adding or changing an endpoint, update its `extend_schema` in the same change; treat missing schema decoration as incomplete API work.

**Minimal examples**

```python
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiResponse
from rest_framework import viewsets
from rest_framework.views import APIView

@extend_schema(tags=["ticket"], summary="Create ticket")
class TicketCreateView(APIView):
    ...

@extend_schema_view(
    list=extend_schema(tags=["ticket"], summary="List tickets"),
    retrieve=extend_schema(tags=["ticket"], summary="Get ticket"),
    create=extend_schema(tags=["ticket"], summary="Create ticket"),
)
class TicketViewSet(viewsets.ModelViewSet):
    ...
```

## API contract

All JSON API responses use a **standard envelope** with **camelCase** keys on the wire.

### Envelope shape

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

- `data` — payload (object, array, or scalar) on success; `null` on error.
- `message` — optional success note, or error summary.
- `errors` — structured error map (field errors / `detail`); `null` on success.

### Naming

- **Wire (JSON):** camelCase (`firstName`, `createdAt`, `nonFieldErrors`).
- **Python / serializers / models:** snake_case (`first_name`, `created_at`).
- Conversion is automatic via `djangorestframework-camel-case` parsers/renderers.
- Request bodies must accept camelCase; parsers underscoreize before serializers run.

### Implementation

- Renderer: `config.renderers.EnvelopeCamelCaseJSONRenderer` (wraps success payloads, then camelCases).
- Exception handler: `config.exception_handler.envelope_exception_handler` (error envelope).
- Optional helper: `config.responses.api_success` when a custom `message` is needed; otherwise return `Response(serializer.data)` and let the renderer wrap.
- Do not invent alternate response shapes per endpoint.
- Assert envelope + camelCase keys in view tests.

## Code style

- Match existing naming, formatting, and folder structure.
- Prefer small, reviewable changes; avoid unrelated refactors.
- No secrets in code, settings committed to git, tests, or docs. Use env vars for sensitive values when secrets are introduced.
- Do not use `eval`, unsafe deserialization, disabled TLS, or permissive CORS without an explicit security review request.

## Database

- Default engine is SQLite via `django.db.backends.sqlite3`.
- Run migrations after model changes: `python manage.py makemigrations` then `python manage.py migrate`.
- Do not switch database backends unless asked.

## Testing & checks

- Use **pytest** (with Django/DRF test helpers as needed) for all API tests.
- Whenever API behaviour is **added or updated**, write or update pytest coverage in that app’s `tests/` package.
- Prefer a `tests/` **folder** (not a single `tests.py`) with an `__init__.py` and **multiple test modules** split by concern as needed, for example:
  - `tests/test_views.py` — endpoint status codes, auth, permissions, response shape
  - `tests/test_serializers.py` — validation and serialization
  - `tests/test_models.py` — model constraints and helpers
  - Additional `tests/test_<feature>.py` files when a feature warrants its own module
- Do not leave new or changed API behaviour without tests in the owning app.
- Before finishing: `python manage.py check` should pass; run `pytest` (or `pytest <app>/tests/`) for the touched app.
- If tests were not run, say so and suggest the command.

## Git & hygiene

- Respect `.gitignore` (`db.sqlite3`, `__pycache__`, `.env`, etc.).
- Do not commit the virtualenv, SQLite DB, or secrets.
- Commit only when explicitly asked.

## Assistant (C2)

- Python deps include `google-genai`, `langgraph`, `chromadb`, `mcp`, `langchain-core`, `langchain-text-splitters` (no local embedding stack).
- Set `GEMINI_API_KEY`, `GEMINI_MODEL` (default `gemini-3.8-flash`), `GEMINI_EMBEDDING_MODEL` (default `gemini-embedding-001`) in `.env`.
- Ingest KB: `python manage.py ingest_rag_knowledge_base` (reads monorepo `data/support_assistant_rag_knowledge_base/`).
- MCP: `python manage.py run_ticket_mcp_server` (stdio; each tool requires `actor_user_id`).
- Chroma data lives under `backend/.chroma/` (gitignored).

## Extending conventions

When introducing a lasting pattern (auth, app layout, API versioning, env config, CI, etc.), document it here in a short, actionable section so future work stays consistent.

## Changelog

- Record notable project changes in [`CHANGELOG.md`](CHANGELOG.md) under `[Unreleased]` as you work (Added / Changed / Fixed / Removed).
- Prefer concise, user-facing bullets over implementation noise.
