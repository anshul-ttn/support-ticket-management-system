# Tool Workflow

How AI-assisted development was used for this assessment.

## Overview

Work followed a simple loop:

1. **Plan** — describe what to build and ask questions before coding.
2. **Implement** — build backend APIs, then frontend UI, then wire them together.
3. **Test** — run pytest and Vitest; fix failures.
4. **Document** — update READMEs and this docs pack.

## Phases

| Phase | What happened | Docs |
| --- | --- | --- |
| Backend setup | Django + DRF project scaffolded | [`ai-prompts/planning.md`](ai-prompts/planning.md) |
| Ticket API | Models, views, status machine, export | [`ai-prompts/implementation.md`](ai-prompts/implementation.md) |
| Frontend UI | React pages, API client, error handling | [`ai-prompts/design.md`](ai-prompts/design.md) |
| Monorepo | Renamed folders, root scripts | [`ai-prompts/implementation.md`](ai-prompts/implementation.md) |
| Demo data | Seed users, tickets, comments on startup | [`database/seed-data.md`](database/seed-data.md) |
| Testing | Backend integration tests + frontend unit tests | [`ai-prompts/testing.md`](ai-prompts/testing.md) |

## Cursor-specific workflow

See [`tool-specific/cursor-workflow/README.md`](tool-specific/cursor-workflow/README.md) for details on Plan mode, `AGENTS.md`, and custom commands.

## What I did vs what AI did

| Task | Me | AI |
| --- | --- | --- |
| Requirements decisions | Chose CORS, styling, routes, monorepo shape | Listed options and trade-offs |
| Backend code | Reviewed envelope, status rules, seed behaviour | Scaffolded Django, models, views, tests |
| Frontend code | Confirmed UX (toast, user switcher, pages) | Built React app, API client, CSS Modules |
| Tests | Ran suites and checked failures | Wrote pytest and Vitest coverage |
| Review / fixes | Prioritised seed/demo-data and docs gaps | Suggested fixes and applied patches |

## Related files

- [`ai-prompts/`](ai-prompts/)
- [`final-ai-usage-summary.md`](final-ai-usage-summary.md)
- [`tool-specific/cursor-workflow/README.md`](tool-specific/cursor-workflow/README.md)
