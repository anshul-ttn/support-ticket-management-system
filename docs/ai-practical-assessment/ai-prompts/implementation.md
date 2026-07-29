# AI Prompts — Implementation

Prompts used while writing backend and frontend code.

## Purpose

Log implementation prompts and what code they produced.

## Prompt log

### Prompt 1 — Backend scaffold

**Date:** 28th July 2026

**Prompt:**
```
create a django project in c1-backend
using python3.12, Django 5.2, Django REST Framework 3.16, and default database for now
```

**What AI did:**
Created a Python 3.12 venv, installed Django 5.2 + DRF 3.16, scaffolded the `config` project, and wrote `requirements.txt`.

**What I changed:**
Moved the virtualenv to the monorepo root (sibling of `backend/`) instead of inside the backend folder.

---

### Prompt 2 — Ticket API

**Date:** 28th July 2026

**Prompt:**
```
Build the ticket API: users, tickets, comments, status transitions with a state
machine, CSV export, standard response envelope with camelCase, and OpenAPI docs.
Follow AGENTS.md conventions.
```

**What AI did:**
Built models, views, serializers, status validation, envelope renderer, export endpoint, Swagger `@extend_schema`, and pytest coverage.

**What I changed:**
Reviewed envelope shape and status transition rules; kept SQLite for the assessment; added users list endpoint for the UI.

---

### Prompt 3 — Frontend UI

**Date:** 28th July 2026

**Prompt:**
```
Scaffold Vite + React ticket app in the frontend. Wire all backend APIs via CORS
+ VITE_API_BASE_URL. Features: list, create, detail, reassign, comments, status
transitions, CSV export, error toast for message + field errors.
```

**What AI did:**
Created pages, API client, CurrentUser context, ErrorToast, status helpers, CSS Modules, and Vitest unit tests.

**What I changed:**
Confirmed routes (`/`, `/tickets/new`, `/tickets/:id`) and error toast behaviour (show message + errors, auto-dismiss).

---

### Prompt 4 — Monorepo

**Date:** 28th July 2026

**Prompt:**
```
Set up a simple monorepo: rename c1-frontend → frontend and c1-backend → backend,
then fix path references and add root tooling so both still run cleanly.
```

**What AI did:**
Renamed folders, updated docs/config refs, added root `README.md`, `.gitignore`, `package.json`, and `scripts/setup.sh` + `scripts/dev.sh`.

**What I changed:**
Verified `npm run dev` starts both apps; kept separate `.env` files per package.

## Related files

- [`../implementation-plan.md`](../implementation-plan.md)
- [`../src/README.md`](../src/README.md)
