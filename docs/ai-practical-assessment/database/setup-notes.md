# Database Setup Notes

How to set up the database on a fresh machine.

## Purpose

Step-by-step notes for anyone cloning the repo.

## What happens on a fresh clone

| Step | What it does |
| --- | --- |
| `migrate` | Creates `backend/db.sqlite3` with empty tables |
| `seed_users` | Fills demo users, tickets, comments |
| `runserver` (DEBUG) | Auto-seeds if not already done |

`db.sqlite3` is **not** in git. Each machine creates its own.

## First-time setup (recommended)

From monorepo root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
npm run setup
```

This runs: pip install, copy `.env` files, migrate, seed.

## Manual setup

```bash
source .venv/bin/activate
pip install -r backend/requirements.txt
cp backend/.env.example backend/.env
cd backend
python manage.py migrate
python manage.py seed_users
```

## Environment variables (database)

| Variable | Default | Notes |
| --- | --- | --- |
| `DJANGO_DB_NAME` | `db.sqlite3` | Relative to `backend/` or absolute path |
| `DJANGO_DEBUG` | `True` | Enables auto-seed on runserver |

## Common issues

| Problem | Fix |
| --- | --- |
| `db.sqlite3` missing | Run `python manage.py migrate` |
| No demo data | Run `python manage.py seed_users` or start server with DEBUG=True |
| Permission error on db file | Check file permissions in `backend/` |
| Old schema after model change | Run `makemigrations` then `migrate` |

## Do not commit

- `backend/db.sqlite3`
- `backend/.env`
- Any file with real secrets

## Related files

- [`schema-or-migrations.md`](schema-or-migrations.md)
- [`seed-data.md`](seed-data.md)
- [`../../README.md`](../../README.md)
