# AI Prompts — Debugging

Prompts used when fixing bugs or unexpected behaviour.

## Purpose

Log debugging prompts and what they helped solve.

## Prompt log

### Prompt 1 — CORS / API access from Vite

**Date:** 28th July 2026

**Prompt:**
```
Frontend on localhost:5173 cannot call backend on 127.0.0.1:8000.
Explain Vite proxy vs CORS and help us pick one for this assessment.
```

**What AI did:**
Explained browser origin rules, compared proxy vs CORS, then added `django-cors-headers` and env-based allowed origins.

**What I changed:**
Chose CORS; set `DJANGO_CORS_ALLOWED_ORIGINS` and `VITE_API_BASE_URL` in local `.env` files (not committed).

---

### Prompt 2 — Fresh clone has no demo data

**Date:** 28th July 2026

**Prompt:**
```
If someone clones this repo and runs the project, will they get data already?
We need some users and some tickets + comment data. Will sqlite create itself?
```

**What AI did:**
Explained that `db.sqlite3` is gitignored; seed only created users at first; then expanded seed to tickets/comments and auto-seed on `runserver` when DEBUG=True.

**What I changed:**
Confirmed idempotent seed and that setup script also runs `seed_users`.

## Related files

- [`../debugging-notes.md`](../debugging-notes.md)
- [`../review-fixes.md`](../review-fixes.md)
