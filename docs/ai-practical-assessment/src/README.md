# Source Code

The real source code for this assessment is **not** in this folder. It lives in the monorepo packages below.

## Purpose

Pointer to where frontend and backend code actually lives.

## Frontend (React UI)

**Path:** [`../../frontend/`](../../frontend/)

| Area | Location |
| --- | --- |
| Entry point | `frontend/src/main.jsx`, `frontend/src/App.jsx` |
| Pages | `frontend/src/pages/` (TicketList, TicketCreate, TicketDetail) |
| Components | `frontend/src/components/` (Layout, ErrorToast, UserSwitcher, StatusBadge) |
| API client | `frontend/src/api/client.js` |
| Context | `frontend/src/context/CurrentUserContext.jsx` |
| Utils | `frontend/src/utils/` (parseApiError, statusTransitions) |
| Styles | `frontend/src/styles/tokens.css` + CSS Modules |

## Backend (Django REST API)

**Path:** [`../../backend/`](../../backend/)

| Area | Location |
| --- | --- |
| Django project | `backend/config/` (settings, urls, envelope helpers) |
| Ticket app | `backend/ticket/` (models, views, serializers, status, export) |
| Seed data | `backend/ticket/seed_data.py` |
| Management commands | `backend/ticket/management/commands/seed_users.py` |
| Conventions | `backend/AGENTS.md` |

## Monorepo scripts

| Script | Location |
| --- | --- |
| Setup | `scripts/setup.sh` |
| Dev (both apps) | `scripts/dev.sh` |
| Root npm scripts | `package.json` |

## Related files

- [`../api-contract.md`](../api-contract.md)
- [`../data-model.md`](../data-model.md)
- [`../ui-flow.md`](../ui-flow.md)
