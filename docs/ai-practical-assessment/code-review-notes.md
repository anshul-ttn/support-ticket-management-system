# Code Review Notes

Checklist and notes from reviewing the Ticket Desk code.

## Purpose

Structured review of code quality, security, and correctness before submission.

## Review checklist

### Correctness

- [x] All API endpoints match [`api-contract.md`](api-contract.md).
- [x] Status transitions follow the state machine.
- [x] Error responses use the standard envelope.
- [x] Frontend shows API errors correctly.

### Security

- [x] No secrets in committed files.
- [x] `.env` files are gitignored.
- [x] CORS allows only explicit origins (not `*`).
- [x] No `eval` or unsafe deserialization.

### Code quality

- [x] Backend follows `AGENTS.md` conventions.
- [x] Every API endpoint has `@extend_schema`.
- [x] Tests exist for changed behaviour.
- [x] No unrelated refactors mixed in.

### Documentation

- [x] READMEs are up to date.
- [x] This docs pack is complete.
- [x] Name and date are filled in personal sections.

## Reviewer notes

| Area | Rating (1–5) | Notes |
| --- | --- | --- |
| Backend API | 4 | Envelope + status machine solid; no real auth yet |
| Frontend UI | 4 | Clear flows; toast UX good; no E2E tests |
| Tests | 4 | Strong backend coverage; light FE unit tests |
| Docs | 4 | Assessment pack covers requirements through AI usage |
| Error handling | 5 | Envelope + toast show message and field errors |

## Issues found

| # | Severity | File | Issue | Status |
| --- | --- | --- | --- | --- |
| 1 | MED | `backend/ticket/seed_data.py` | Seed only created users at first | FIXED |
| 2 | LOW | root docs | Assessment pack missing initially | FIXED |

## Related files

- [`review-fixes.md`](review-fixes.md)
- [`ai-prompts/code-review.md`](ai-prompts/code-review.md)
