# Design Notes

Key technical and UX decisions for the Ticket Desk.

## Purpose

Records why things were built this way, not just what was built.

## API response envelope

All JSON API responses use one shape:

```json
{
  "success": true,
  "data": { },
  "message": null,
  "errors": null
}
```

**Why:** One predictable format for the frontend to parse. Success and error handling share the same structure.

**Where:** `backend/config/renderers.py`, `backend/config/exception_handler.py`

## camelCase on the wire

- JSON keys sent to the browser use camelCase (`createdAt`, `assignedTo`).
- Python code uses snake_case (`created_at`, `assigned_to`).
- Conversion is automatic via `djangorestframework-camel-case`.

**Why:** JavaScript/React convention on the frontend; Python convention on the backend.

## CORS + absolute API URL

- Backend allows `http://localhost:5173` via `DJANGO_CORS_ALLOWED_ORIGINS`.
- Frontend calls `VITE_API_BASE_URL` (default `http://127.0.0.1:8000`).

**Why:** Browser blocks cross-origin requests without CORS. Absolute URLs work in dev and are easy to change per environment.

**Alternative considered:** Vite proxy (frontend-only, no backend change). CORS was chosen for closer-to-production setup.

## User switcher (no real auth)

- Demo users loaded from `GET /api/ticket/users/`.
- Current user stored in React context + `localStorage`.
- No login screen; user picks who they are from a header dropdown.

**Why:** Assessment focuses on ticket workflow, not authentication. Switcher lets you test create/comment/export as different users.

## Status state machine

Tickets move through statuses in a fixed order:

```text
open        → in_progress | cancelled
in_progress → resolved | cancelled
resolved    → closed
closed      → (terminal)
cancelled   → (terminal)
```

**Why:** Prevents invalid jumps (e.g. open → closed). Backend validates; frontend only shows allowed next statuses.

**Where:** `backend/ticket/status.py`, `frontend/src/utils/statusTransitions.js`

## Error toast

- API errors show a toast with the `message` summary.
- Field errors from `errors` object are listed below the message.
- Toast auto-dismisses after 5 seconds.

**Why:** User sees both the human summary and specific field problems without leaving the page.

**Where:** `frontend/src/components/ErrorToast.jsx`, `frontend/src/utils/parseApiError.js`

## Frontend styling

- Plain CSS Modules + design tokens (`tokens.css`).
- Warm workshop palette (paper, charcoal, olive).
- No component library (no Tailwind, no MUI).

**Why:** Full control over look; avoids generic "AI UI" appearance.

## Monorepo layout

```text
/
├── frontend/    # React UI
├── backend/     # Django API
├── .venv/       # shared Python env
├── docs/        # assessment docs
└── package.json # root scripts
```

**Why:** One repo, one clone, one `npm run dev` to start everything.

## Related files

- [`api-contract.md`](api-contract.md)
- [`data-model.md`](data-model.md)
- [`ui-flow.md`](ui-flow.md)
- [`backend/AGENTS.md`](../../backend/AGENTS.md)
