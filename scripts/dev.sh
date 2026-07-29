#!/usr/bin/env bash
# Start frontend (Vite) and backend (Django) together.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ ! -x "$ROOT/.venv/bin/python" ]]; then
  echo "Missing .venv at monorepo root. Create it with:"
  echo "  python3.12 -m venv .venv && source .venv/bin/activate && pip install -r backend/requirements.txt"
  exit 1
fi

if [[ ! -d "$ROOT/frontend/node_modules" ]]; then
  echo "Missing frontend/node_modules. Run: npm install --prefix frontend"
  exit 1
fi

cleanup() {
  trap - EXIT INT TERM
  jobs -p | xargs -r kill 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "Starting backend → http://127.0.0.1:8000"
(cd "$ROOT/backend" && "$ROOT/.venv/bin/python" manage.py runserver) &

echo "Starting frontend → http://localhost:5173"
(cd "$ROOT/frontend" && npm run dev) &

wait
