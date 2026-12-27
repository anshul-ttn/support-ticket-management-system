# API Contract

REST API shape for the Ticket Desk backend.

## Purpose

Documents every endpoint, request/response format, and error shape.

## Base URL

```
http://127.0.0.1:8000/api/ticket/
```

Interactive docs: `http://127.0.0.1:8000/api/docs/`

Assistant base: `http://127.0.0.1:8000/api/assistant/`

## Actor identity (demo authorization)

Ticket endpoints under `/api/ticket/tickets/` require:

```http
X-Actor-User-Id: <integer user id>
```

Agents see tickets they created or are assigned to; managers and admins see all tickets. Hidden tickets return **404**.

Mutations (`POST` / `PATCH` on create, comments, status) require `userConfirmed: true` in the JSON body.

`GET /api/ticket/users/` stays open for the user switcher.

## Assistant chat

`POST /api/assistant/chat/`

```json
{
  "query": "string",
  "actorUserId": 1,
  "sessionId": "uuid optional",
  "ticketId": 1
}
```

Response `data` includes `reply` and `contextUsed` (`sessionId`, `knowledgeSources`, `toolsInvoked`, `route`, `routeSource`).

## Response envelope

All endpoints return this wrapper. Keys are **camelCase** on the wire.

### Success

```json
{
  "success": true,
  "data": { },
  "message": null,
  "errors": null
}
```

### Error

```json
{
  "success": false,
  "data": null,
  "message": "Validation failed.",
  "errors": {
    "status": "Cannot transition ticket status from 'open' to 'closed'."
  }
}
```

- `data` — payload on success; `null` on error.
- `message` — human-readable summary (optional on success, required on error).
- `errors` — field-level error map; `null` on success.

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/ticket/users/` | List users (for pickers) |
| `GET` | `/api/ticket/tickets/` | List all tickets |
| `POST` | `/api/ticket/tickets/` | Create a ticket |
| `GET` | `/api/ticket/tickets/{id}/` | Get one ticket |
| `PATCH` | `/api/ticket/tickets/{id}/` | Update ticket fields |
| `PATCH` | `/api/ticket/tickets/{id}/status/` | Change status (validated) |
| `GET` | `/api/ticket/tickets/{id}/comments/` | List comments |
| `POST` | `/api/ticket/tickets/{id}/comments/` | Add a comment |
| `GET` | `/api/ticket/tickets/export/?createdBy={userId}` | Export user's tickets as CSV |

## Example: create ticket

**Request** `POST /api/ticket/tickets/`

```json
{
  "title": "Cannot log in",
  "description": "User sees 500 on login page.",
  "priority": "high",
  "assignedTo": 2,
  "createdBy": 1
}
```

**Response** `201`

```json
{
  "success": true,
  "data": {
    "id": 5,
    "title": "Cannot log in",
    "description": "User sees 500 on login page.",
    "priority": "high",
    "status": "open",
    "assignedTo": { "id": 2, "name": "Sam Agent" },
    "createdBy": { "id": 1, "name": "Alex Agent" },
    "createdAt": "2026-07-29T10:00:00Z",
    "updatedAt": "2026-07-29T10:00:00Z"
  },
  "message": null,
  "errors": null
}
```

## Example: change status

**Request** `PATCH /api/ticket/tickets/1/status/`

```json
{
  "status": "in_progress"
}
```

**Response** `200` — updated ticket in `data`.

**Error** `400` — invalid transition:

```json
{
  "success": false,
  "data": null,
  "message": "Validation failed.",
  "errors": {
    "status": "Cannot transition ticket status from 'open' to 'closed'."
  }
}
```

## Status transitions

```text
open        → in_progress | cancelled
in_progress → resolved | cancelled
resolved    → closed
closed      → (terminal)
cancelled   → (terminal)
```

## CSV export

`GET /api/ticket/tickets/export/?createdBy=1`

Returns a CSV file (not JSON envelope) with columns for ticket fields.

## Related files

- [`data-model.md`](data-model.md)
- [`design-notes.md`](design-notes.md)
- [`../../README.md#backend`](../../README.md#backend)
- [`../../README.md#aria-assistant`](../../README.md#aria-assistant)
- [`../../backend/ticket/views.py`](../../backend/ticket/views.py)
