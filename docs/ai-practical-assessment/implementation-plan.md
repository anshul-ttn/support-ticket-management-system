# Implementation Plan

High-level build phases that match how the Ticket Desk was developed.

## Purpose

Shows the order of work from empty repo to working monorepo.

## Phase 1 — Backend foundation

**Goal:** Django REST API project ready for feature work.

- Create Django 5.2 + DRF 3.16 project (`config/` package).
- Python 3.12 virtualenv at monorepo root (`.venv/`).
- Add `AGENTS.md` with project conventions.
- Add Cursor command `/new-django-app` for scaffolding apps.

**Done when:** `python manage.py check` passes.

## Phase 2 — Ticket API

**Goal:** Full REST API for tickets, users, comments, status, and export.

- Create `ticket` app with models: User, Ticket, Comment.
- Implement status state machine (`ticket/status.py`).
- Add envelope response wrapper (camelCase JSON).
- Add OpenAPI docs with `@extend_schema` on every endpoint.
- Write pytest tests for views, status, comments, export, users.

**Done when:** All backend tests pass; Swagger shows all endpoints.

## Phase 3 — Frontend UI

**Goal:** React app that calls every backend endpoint.

- Scaffold Vite + React + React Router in `frontend/`.
- Add API client with envelope parsing and error handling.
- Build pages: ticket list, create, detail.
- Add user switcher (loads from `GET /api/ticket/users/`).
- Add status transition UI, comment form, CSV export button.
- Enable CORS on Django; use `VITE_API_BASE_URL` for API calls.
- Add Vitest unit tests for error parsing and status helpers.

**Done when:** All UI features work against a running backend.

## Phase 4 — Monorepo

**Goal:** Single repo with easy dev workflow.

- Rename `c1-frontend` → `frontend`, `c1-backend` → `backend`.
- Add root `package.json` with `npm run dev`, `setup`, `test` scripts.
- Add `scripts/setup.sh` and `scripts/dev.sh`.
- Update all path references in docs and configs.

**Done when:** `npm run dev` starts both apps from the root.

## Phase 5 — Demo data

**Goal:** Fresh clones get useful sample data automatically.

- Expand seed to include tickets and comments (`ticket/seed_data.py`).
- Auto-run seed on `runserver` when `DEBUG=True`.
- Add seed tests (`ticket/tests/test_seed.py`).
- Update setup script and READMEs.

**Done when:** Clone + setup + dev gives 4 users, 4 tickets, and comments.

## Phase 6 — Documentation

**Goal:** Assessment docs pack complete.

- Create `docs/ai-practical-assessment/` with all required `.md` files.
- Fill technical docs from real code; use placeholders for personal content.

**Done when:** All files in this docs pack exist and are accurate.

## Related files

- [`requirements-analysis.md`](requirements-analysis.md)
- [`design-notes.md`](design-notes.md)
- [`../../README.md`](../../README.md)
