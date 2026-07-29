# Review Fixes

Changes made after code review.

## Purpose

Tracks what was fixed based on review feedback (self-review or AI-assisted review).

## Fixes

| # | Issue | Fix | Files changed | Date |
| --- | --- | --- | --- | --- |
| 1 | Seed only created users, not tickets/comments | Expanded shared seed with tickets and comments | `backend/ticket/seed_data.py`, `seed_users` command | 28th July 2026 |
| 2 | Fresh clone had empty useful data | Auto-seed on `runserver` when DEBUG=True; setup runs seed | `backend/ticket/apps.py`, `scripts/setup.sh` | 28th July 2026 |
| 3 | Assessment docs pack missing | Added `docs/ai-practical-assessment/` and linked from root README | `docs/ai-practical-assessment/*`, `README.md` | 28th July 2026 |
| 4 | Cross-origin API calls from Vite failed | Added CORS with explicit allowed origins | `backend/config/settings.py`, `requirements.txt` | 28th July 2026 |

## Remaining items (if any)

- [ ] Optional later: E2E browser tests and real authentication (out of current assessment scope)

## Related files

- [`code-review-notes.md`](code-review-notes.md)
- [`debugging-notes.md`](debugging-notes.md)
