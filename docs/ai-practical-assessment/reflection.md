# Reflection

Honest self-review of the Ticket Desk assessment.

## Purpose

Reflect on what went well, what was hard, and what would be done differently.

## What went well

- Clear API envelope (`success`, `data`, `message`, `errors`) made frontend error handling predictable.
- Status state machine with backend validation and matching UI options reduced invalid transitions.
- Monorepo scripts (`npm run setup` / `npm run dev`) made local setup simple.
- Demo seed (users, tickets, comments) helps a fresh clone look useful immediately.

## What was challenging

- Choosing between Vite proxy and CORS, and documenting the trade-off clearly.
- Making sure API errors show both summary `message` and field `errors` in the UI.
- Ensuring seed data is idempotent and runs safely on `runserver` without duplicating rows.

## What I would do differently

- Add end-to-end browser tests (Playwright) for the main user journeys.
- Introduce real authentication instead of a demo user switcher.
- Add pagination and filters on the ticket list for larger datasets.

## What I learned

- How to keep Django serializers snake_case while exposing camelCase JSON on the wire.
- Using React context + localStorage for a simple “acting as” user without full auth.
- Using Cursor Plan mode to lock decisions before large implementation turns.

## AI tool impact

| Area | Without AI (estimate) | With AI (actual) | Notes |
| --- | --- | --- | --- |
| Backend | ~12 hours | ~4 hours | Scaffold + API + tests accelerated |
| Frontend | ~10 hours | ~4 hours | Pages and client generated, then reviewed |
| Tests | ~4 hours | ~1.5 hours | Strong pytest/Vitest coverage drafted by AI |
| Docs | ~6 hours | ~2 hours | Docs pack generated from codebase + chats |

## Confidence level

| Area | Confidence (1–5) | Why |
| --- | --- | --- |
| Backend API | 4 | Covered by pytest and Swagger; status rules explicit |
| Frontend UI | 4 | Main flows work; no E2E suite yet |
| Tests | 4 | 67 backend + 9 frontend unit tests passing |
| Overall | 4 | Assessment goals met; auth and E2E left for later |

## Related files

- [`final-ai-usage-summary.md`](final-ai-usage-summary.md)
- [`candidate-info.md`](candidate-info.md)
