# Data Model

Database entities and relationships for the Ticket Desk.

## Purpose

Describes what is stored in SQLite and how entities relate to each other.

## Entity diagram

```mermaid
erDiagram
    User ||--o{ Ticket : creates
    User ||--o{ Ticket : assigned_to
    User ||--o{ Comment : writes
    Ticket ||--o{ Comment : has

    User {
        int id PK
        string name
        string email UK
        string role
    }

    Ticket {
        int id PK
        string title
        text description
        string priority
        string status
        int assigned_to_id FK
        int created_by_id FK
        datetime created_at
        datetime updated_at
    }

    Comment {
        int id PK
        int ticket_id FK
        text message
        int created_by_id FK
        datetime created_at
    }
```

## User

| Field | Type | Notes |
| --- | --- | --- |
| `id` | integer | Primary key |
| `name` | string (255) | Display name |
| `email` | string | Unique |
| `role` | enum | `agent`, `admin`, `manager` |

**Where:** `backend/ticket/models.py` — `User`, `UserRole`

## Ticket

| Field | Type | Notes |
| --- | --- | --- |
| `id` | integer | Primary key |
| `title` | string (255) | Required |
| `description` | text | Optional |
| `priority` | enum | `low`, `medium`, `high` (default: medium) |
| `status` | enum | `open`, `in_progress`, `resolved`, `closed`, `cancelled` (default: open) |
| `assigned_to` | FK → User | Nullable (unassigned allowed) |
| `created_by` | FK → User | Required; protected on delete |
| `created_at` | datetime | Auto-set on create |
| `updated_at` | datetime | Auto-updated |

**Where:** `backend/ticket/models.py` — `Ticket`, `TicketPriority`, `TicketStatus`

## Comment

| Field | Type | Notes |
| --- | --- | --- |
| `id` | integer | Primary key |
| `ticket` | FK → Ticket | Cascade delete |
| `message` | text | Required |
| `created_by` | FK → User | Required; protected on delete |
| `created_at` | datetime | Auto-set on create |

**Where:** `backend/ticket/models.py` — `Comment`

## Enums

### UserRole

| Value | Label |
| --- | --- |
| `agent` | Agent |
| `admin` | Admin |
| `manager` | Manager |

### TicketPriority

| Value | Label |
| --- | --- |
| `low` | Low |
| `medium` | Medium |
| `high` | High |

### TicketStatus

| Value | Label |
| --- | --- |
| `open` | Open |
| `in_progress` | In Progress |
| `resolved` | Resolved |
| `closed` | Closed |
| `cancelled` | Cancelled |

## Status transitions

Handled by `Ticket.transition_status()` which calls `validate_status_transition()` in `backend/ticket/status.py`.

## Migrations

Django migrations live in `backend/ticket/migrations/`. See [`database/schema-or-migrations.md`](database/schema-or-migrations.md).

## Related files

- [`api-contract.md`](api-contract.md)
- [`database/seed-data.md`](database/seed-data.md)
- [`../../backend/ticket/models.py`](../../backend/ticket/models.py)
