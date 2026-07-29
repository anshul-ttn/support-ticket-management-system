# Frontend — Ticket Desk

React UI for the C1 ticket API (`backend/`).

## Prerequisites

- Node.js 18+
- Running backend at `http://127.0.0.1:8000` with CORS enabled

From the monorepo root you can also run `npm run dev` to start frontend and backend together (see root `README.md`).

## Setup

```bash
# From monorepo root — backend
source .venv/bin/activate
cd backend
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_users   # demo users/tickets/comments (also auto on runserver in DEBUG)
python manage.py runserver

# From monorepo root — frontend
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open `http://localhost:5173`.

## Environment

| Variable | Description |
| --- | --- |
| `VITE_API_BASE_URL` | Backend base URL (default `http://127.0.0.1:8000`) |

`.env` is gitignored. Never commit secrets.

Backend must allow your dev origin via `DJANGO_CORS_ALLOWED_ORIGINS` (see `backend/.env.example`).

## Features

- List, create, view, and update tickets
- Reassign tickets via assignee picker
- Status changes through valid transitions only
- Add comments on ticket detail
- Export tickets created by the current user as CSV
- API validation errors shown in a toast (message + field errors, auto-dismiss 5s)

## Scripts

| Command | Description |
| --- | --- |
| `npm run dev` | Start dev server |
| `npm run build` | Production build |
| `npm run test` | Run unit tests |
| `npm run preview` | Preview production build |

## API contract

All JSON responses use the backend envelope: `{ success, data, message, errors }`.  
See `backend/README.md` and Swagger at `/api/docs/`.
