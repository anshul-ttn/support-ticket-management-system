# Final AI Usage Summary

Summary of how AI tools (Cursor) were used in this assessment.

## Purpose

Honest account of AI involvement for reviewers.

## Overview

| Field | Value |
| --- | --- |
| Tool | Cursor |
| Candidate | Anshul Raj Bhangre |
| Assessment date | 28th July 2026 |

## How AI was used

| Phase | AI role | My role |
| --- | --- | --- |
| Planning | Drafted plans and asked clarifying questions | Locked product choices (CORS, CSS, routes) |
| Backend | Scaffolded Django/DRF, ticket API, tests | Reviewed contract, conventions, seed behaviour |
| Frontend | Built pages, client, toast, styling | Confirmed UX and integration with APIs |
| Testing | Wrote pytest and Vitest suites | Ran tests and verified pass/fail |
| Debugging | Explained CORS and empty-clone data issues | Chose fixes (CORS + auto-seed) |
| Documentation | Generated technical docs and templates | Provided name/date and approved structure |

## Percentage estimate (rough)

| Task | AI-generated | Me (edited/verified) |
| --- | --- | --- |
| Backend code | ~70% | ~30% |
| Frontend code | ~75% | ~25% |
| Tests | ~80% | ~20% |
| Docs | ~85% | ~15% |

Percentages are estimates. All AI output was reviewed before keeping it in the repo.

## What AI did well

- Scaffolded Django project structure and ticket domain quickly
- Generated status transition tests and API envelope checks
- Built API client with envelope parsing and error toast wiring
- Produced a consistent monorepo layout and root run scripts

## What I had to fix or override

- Moved virtualenv to monorepo root (not inside `backend/`)
- Chose CORS over Vite proxy after comparing both
- Expanded seed beyond users to include tickets and comments
- Filled personal/AI assessment docs with real chat-based content

## Prompts used

See the [`ai-prompts/`](ai-prompts/) folder for per-phase prompt logs.

## Honest assessment

Cursor sped up boilerplate and kept the stack consistent with `AGENTS.md`. I still made the product decisions (CORS, styling, monorepo layout, seed behaviour) and verified behaviour by running the app and tests. AI output was treated as a draft: I checked endpoints, status rules, and error handling before accepting changes.

## Related files

- [`tool-workflow.md`](tool-workflow.md)
- [`reflection.md`](reflection.md)
- [`ai-prompts/`](ai-prompts/)
