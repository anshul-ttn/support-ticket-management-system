# Cursor Workflow

How Cursor was used for this assessment.

## Purpose

Documents Cursor-specific features and conventions used during development.

## Features used

| Feature | How it was used |
| --- | --- |
| **Agent chat** | Main way to ask for code, plans, and fixes |
| **Plan mode** | Used before big tasks (frontend build, docs pack) to agree on approach |
| **AGENTS.md** | Project conventions file at `backend/AGENTS.md` — Cursor reads it for backend work |
| **Custom command** | `/new-django-app <name>` scaffolds a new Django app (see below) |
| **Multi-file edits** | Agent created/edited multiple files in one turn |

## Project conventions file

`backend/AGENTS.md` tells Cursor:

- Stack versions (Python 3.12, Django 5.2, DRF 3.16)
- Virtualenv location (monorepo root `.venv/`)
- API envelope pattern (camelCase JSON)
- `@extend_schema` required on every endpoint
- pytest test layout under `<app>/tests/`
- No secrets in committed files

## Custom slash command

**File:** `backend/.cursor/commands/new-django-app.md`

**Usage:** In Agent chat, type:
```
/new-django-app catalog
```

**What it does:**
1. Validates app name (snake_case)
2. Runs `startapp` via the monorepo venv
3. Adds app to `INSTALLED_APPS`
4. Creates `urls.py` and `serializers.py` stubs
5. Mounts routes at `/api/<app_name>/`
6. Runs `manage.py check`

## Typical workflow

```text
1. Describe what to build (or switch to Plan mode for big tasks)
2. AI explores the codebase and proposes a plan
3. Confirm or adjust the plan
4. AI implements across multiple files
5. Run tests (pytest / vitest)
6. If tests fail, paste error into chat for debugging
7. Update docs / CHANGELOG as needed
```

## Tips that worked well

- Ask AI to read `AGENTS.md` before backend changes.
- Use Plan mode when there are multiple valid approaches (CORS vs proxy, styling choices).
- Run tests after each major change and share failures in chat.
- Keep prompts specific: mention file paths, error messages, and expected behaviour.

## Related files

- [`../../backend/AGENTS.md`](../../backend/AGENTS.md)
- [`../../backend/.cursor/commands/new-django-app.md`](../../backend/.cursor/commands/new-django-app.md)
- [`../tool-workflow.md`](../tool-workflow.md)
- [`../ai-prompts/`](../ai-prompts/)
