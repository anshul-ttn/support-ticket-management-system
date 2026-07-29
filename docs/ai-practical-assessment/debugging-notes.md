# Debugging Notes

Issues encountered during development and how they were fixed.

## Purpose

Log problems, root causes, and solutions.

## Issues

### CORS blocked API calls from frontend

- **Date:** 28th July 2026
- **Symptom:** Browser blocked calls from `http://localhost:5173` to `http://127.0.0.1:8000/api/...`.
- **Cause:** Backend did not allow the Vite origin.
- **Fix:** Added `django-cors-headers` and `DJANGO_CORS_ALLOWED_ORIGINS` in env config. Frontend uses `VITE_API_BASE_URL`.
- **Files changed:** `backend/config/settings.py`, `backend/requirements.txt`, `backend/.env.example`, `frontend/.env.example`

### Invalid status transition not shown clearly

- **Date:** 28th July 2026
- **Symptom:** Invalid status change failed, but the UI needed both summary and field detail.
- **Cause:** Errors live in the envelope `message` plus `errors` map; UI must parse both.
- **Fix:** `parseApiError` extracts message and field lines; `ErrorToast` displays them and auto-dismisses after 5s.
- **Files changed:** `frontend/src/utils/parseApiError.js`, `frontend/src/components/ErrorToast.jsx`

### Fresh clone had no tickets or comments

- **Date:** 28th July 2026
- **Symptom:** After clone + migrate, only empty tables (or users only); no demo tickets/comments.
- **Cause:** `db.sqlite3` is gitignored; early seed only created users.
- **Fix:** Expanded `seed_data.py` with tickets and comments; auto-run seed on `runserver` when `DEBUG=True`; setup script also seeds.
- **Files changed:** `backend/ticket/seed_data.py`, `backend/ticket/apps.py`, `backend/ticket/management/commands/seed_users.py`, `scripts/setup.sh`

## Related files

- [`ai-prompts/debugging.md`](ai-prompts/debugging.md)
- [`review-fixes.md`](review-fixes.md)
