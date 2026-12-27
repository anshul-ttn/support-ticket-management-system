# AI Practical Assessment — Documentation Pack

This folder holds all written work for the C1 Ticket Desk assessment. The real code lives in `frontend/` and `backend/` at the monorepo root. These docs describe what was built, how it works, and how AI tools were used.

## Folder map

```text
docs/ai-practical-assessment/
├── README.md                  ← you are here
├── candidate-info.md          ← candidate details
├── tool-workflow.md           ← how you worked with AI tools
├── requirements-analysis.md   ← what the app must do
├── acceptance-criteria.md     ← how to know it is done
├── implementation-plan.md     ← build phases
├── design-notes.md            ← key design choices
├── api-contract.md            ← REST API shape
├── data-model.md              ← database entities
├── ui-flow.md                 ← screens and routes
├── test-strategy.md           ← how we test
├── test-results.md            ← run results (fill after running tests)
├── debugging-notes.md         ← issues and fixes
├── code-review-notes.md       ← review checklist
├── review-fixes.md            ← changes after review
├── pr-description.md          ← draft pull request text
├── reflection.md              ← your honest self-review
├── final-ai-usage-summary.md  ← summary of AI usage
├── src/README.md              ← pointer to real source code
├── tests/README.md            ← pointer to real tests
├── database/                  ← schema, seed, setup notes
├── ai-prompts/                ← prompt logs per phase
└── tool-specific/cursor-workflow/  ← Cursor-specific notes
```

## How to write these docs

Follow these rules when editing any file in this pack:

1. **Simple language** — short sentences; everyday words. Explain jargon once if you must use it.
2. **One idea per section** — use a clear heading, then a few bullets or a short paragraph.
3. **Facts over fluff** — describe what the app actually does today (Ticket Desk: tickets, comments, status transitions, CSV export).
4. **Point to code, don't paste walls of code** — link paths like `backend/ticket/models.py` or `frontend/src/pages/TicketList.jsx`.
5. **Candidate details** — name is **Anshul Raj Bhangre**; assessment date is **28th July 2026**.
6. **Consistent structure** — each file starts with: purpose (1–2 lines) → main content → "Related files" links.
7. **No secrets** — never paste `.env` values, keys, or local database contents.

## Status

Personal sections, AI prompt logs, reflection, and test results are filled from the assessment work on 28th July 2026.

## Quick start (run the app)

From the monorepo root:

```bash
source .venv/bin/activate
npm run setup    # first time
npm run dev      # frontend + backend
```

See the root [`README.md`](../../README.md) for full setup steps.

## Related files

- Root monorepo (setup, frontend, backend, Aria): [`../../README.md`](../../README.md)
- Frontend section: [`../../README.md#frontend`](../../README.md#frontend)
- Backend section: [`../../README.md#backend`](../../README.md#backend)
- Aria section: [`../../README.md#aria-assistant`](../../README.md#aria-assistant)
