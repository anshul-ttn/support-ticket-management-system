# C1 — Ticket System

Monorepo for the C1 support ticket assessment.

Assessment documentation: [`docs/ai-practical-assessment/`](docs/ai-practical-assessment/)

```text
/
├── frontend/    # React + Vite UI
├── backend/     # Django REST API
├── .venv/       # Python virtualenv (local; not committed)
└── package.json # root scripts to run both apps
```

## Prerequisites

- Node.js 18+
- Python 3.12+

## First-time setup

```bash
# Python env (monorepo root)
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

# Backend env
cp backend/.env.example backend/.env

# Frontend deps + env
npm install --prefix frontend
cp frontend/.env.example frontend/.env

# DB + demo users / tickets / comments
cd backend && python manage.py migrate && python manage.py seed_users && cd ..
```

Or from the root after creating `.venv`:

```bash
npm run setup
```

Demo data (users, tickets, comments) is also seeded automatically when you start the backend with `runserver` while `DJANGO_DEBUG=True`. Re-running seed is safe (idempotent).

## Run both (recommended)

```bash
source .venv/bin/activate   # once per shell
npm run dev
```

This starts:

| App | URL |
| --- | --- |
| Frontend (Vite) | http://localhost:5173 |
| Backend (Django) | http://127.0.0.1:8000 |
| API docs (Swagger) | http://127.0.0.1:8000/api/docs/ |

## Run separately

```bash
npm run dev:frontend
npm run dev:backend
```

## Tests

```bash
npm run test:frontend
npm run test:backend
```

## Packages

| Path | Stack | Docs |
| --- | --- | --- |
| [`frontend/`](frontend/) | React 18, Vite, React Router | [README](frontend/README.md) |
| [`backend/`](backend/) | Django 5.2, DRF, SQLite | [README](backend/README.md) |

Each package keeps its own `.env` (gitignored). Never commit secrets.
