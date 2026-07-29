# Schema and Migrations

How the database schema is managed in the Ticket Desk backend.

## Purpose

Explains where migrations live and how to apply them.

## Database

- Engine: SQLite (default).
- File: `backend/db.sqlite3` (gitignored — created locally).
- Config: `DJANGO_DB_NAME` in `backend/.env`.

## Migrations location

```
backend/ticket/migrations/
├── 0001_initial.py
└── ...
```

Django creates migration files when models change:

```bash
cd backend
source ../.venv/bin/activate
python manage.py makemigrations
python manage.py migrate
```

## Models covered

| Model | Tables created |
| --- | --- |
| User | `ticket_user` |
| Ticket | `ticket_ticket` |
| Comment | `ticket_comment` |

Defined in `backend/ticket/models.py`.

## Fresh clone setup

```bash
cd backend
python manage.py migrate
```

This creates `db.sqlite3` with empty tables. Demo data is added by the seed script (see [`seed-data.md`](seed-data.md)).

## Rules

- Never commit `db.sqlite3` to git.
- Always run `makemigrations` after model changes.
- Run `migrate` before starting the server on a fresh clone.

## Related files

- [`data-model.md`](../data-model.md)
- [`setup-notes.md`](setup-notes.md)
- [`../../backend/ticket/models.py`](../../backend/ticket/models.py)
