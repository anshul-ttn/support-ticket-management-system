# PR Description

Draft pull request text for the Ticket Desk assessment.

## Purpose

Copy this into a GitHub PR when submitting the work.

---

## Summary

- Built a full-stack support ticket system (Ticket Desk) with Django REST API and React UI.
- Supports ticket CRUD, status transitions, comments, user reassignment, and CSV export.
- Monorepo with `frontend/`, `backend/`, and assessment docs in `docs/ai-practical-assessment/`.

## What changed

### Backend
- Django 5.2 + DRF 3.16 REST API under `/api/ticket/`
- Models: User, Ticket, Comment with status state machine
- Standard JSON envelope with camelCase keys
- OpenAPI docs via drf-spectacular
- Demo data seeding (users, tickets, comments)
- pytest test suite

### Frontend
- React 18 + Vite + React Router
- Pages: ticket list, create, detail
- User switcher, error toast, status picker, CSV export
- Vitest unit tests for error parsing and status helpers

### Monorepo
- Root `package.json` with `npm run dev`, `setup`, `test` scripts
- `scripts/setup.sh` and `scripts/dev.sh`

### Docs
- Full assessment docs pack at `docs/ai-practical-assessment/`

## Test plan

- [x] `npm run test:backend` passes
- [x] `npm run test:frontend` passes
- [x] `npm run dev` starts both apps
- [x] Create, view, update, reassign tickets work in UI
- [x] Invalid status transition shows error toast
- [x] Comments can be added and viewed
- [x] CSV export downloads for current user
- [x] Fresh clone + setup gives demo data

---

## Related files

- [`acceptance-criteria.md`](acceptance-criteria.md)
- [`test-results.md`](test-results.md)
