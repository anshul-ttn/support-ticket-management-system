#!/usr/bin/env bash
# First-time monorepo setup (deps + env files + migrate).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ ! -x "$ROOT/.venv/bin/python" ]]; then
  echo "Create the venv first:"
  echo "  python3.12 -m venv .venv && source .venv/bin/activate"
  exit 1
fi

echo "Installing frontend deps…"
npm install --prefix frontend

echo "Installing backend deps…"
"$ROOT/.venv/bin/pip" install -r backend/requirements.txt

if [[ ! -f backend/.env ]]; then
  cp backend/.env.example backend/.env
  echo "Created backend/.env from .env.example"
fi

if [[ ! -f frontend/.env ]]; then
  cp frontend/.env.example frontend/.env
  echo "Created frontend/.env from .env.example"
fi

echo "Running migrations…"
"$ROOT/.venv/bin/python" backend/manage.py migrate

echo "Seeding demo users, tickets, and comments…"
"$ROOT/.venv/bin/python" backend/manage.py seed_users

echo
echo "Setup complete. Demo data is also re-seeded automatically when you start the backend (DEBUG + runserver)."
echo
echo "Then start both apps:"
echo "  npm run dev"
