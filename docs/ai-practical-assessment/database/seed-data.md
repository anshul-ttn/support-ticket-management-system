# Seed Data

Demo users, tickets, and comments for local development.

## Purpose

Describes what sample data exists and how it gets loaded.

## What gets seeded

| Data | Count | Details |
| --- | --- | --- |
| Users | 4 | Alex Agent, Sam Agent, Pat Admin, Morgan Manager |
| Tickets | 4 | Titles start with `[Demo]` |
| Comments | 4+ | Spread across demo tickets |

## Seed users

| Name | Email | Role |
| --- | --- | --- |
| Alex Agent | alex.agent@example.com | agent |
| Sam Agent | sam.agent@example.com | agent |
| Pat Admin | pat.admin@example.com | admin |
| Morgan Manager | morgan.manager@example.com | manager |

## How seeding works

1. **Shared logic** — `backend/ticket/seed_data.py` holds all seed data and the `seed_all()` function.
2. **Management command** — `python manage.py seed_users` calls `seed_all()`.
3. **Auto on startup** — when `DEBUG=True`, `TicketConfig.ready()` runs seed after migrations on `runserver`.
4. **Setup script** — `scripts/setup.sh` runs seed during first-time setup.

## Idempotent

Running seed multiple times does not create duplicates. It uses `get_or_create` with stable keys (email for users, title for tickets).

## Manual seed

```bash
cd backend
source ../.venv/bin/activate
python manage.py seed_users
```

## Tests

`backend/ticket/tests/test_seed.py` verifies:

- Seed creates expected counts.
- Running seed twice does not duplicate data.

## Related files

- [`schema-or-migrations.md`](schema-or-migrations.md)
- [`setup-notes.md`](setup-notes.md)
- [`../../backend/ticket/seed_data.py`](../../backend/ticket/seed_data.py)
