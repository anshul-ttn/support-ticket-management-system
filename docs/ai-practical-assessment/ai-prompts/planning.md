# AI Prompts — Planning

Prompts used during the planning phase of the assessment.

## Purpose

Log what was asked of AI to plan and what decisions came out of it.

## Prompt log

### Prompt 1 — Frontend feature plan

**Date:** 28th July 2026

**Prompt:**
```
in c1-frontend we have to create the frontend services in reactjs such that it
integrate all APIs developed in c1-backend. It has following features in UI:
A user can create a ticket via the UI.
A user can view all tickets from the database.
A user can open a ticket detail view.
A user can update ticket fields and reassign.
A user can add comments.
Status changes only through valid transitions; invalid ones are rejected.
Data remains available after restart.
Backend validation prevents invalid records.
No secrets committed to the repo.
User can export all self-generated tickets with details as csv.
State-machine integration tests pass.

If any error come in API then show both message and errors in the UI.
```

**What AI did:**
Explored the backend APIs, drafted an implementation plan, and asked clarifying questions (user identity, CORS vs proxy, styling).

**What I changed:**
Confirmed CORS + `VITE_API_BASE_URL`, user picker from API, standard routes, plain CSS Modules with a warm workshop look, and light frontend unit tests.

---

### Prompt 2 — Monorepo approach

**Date:** 28th July 2026

**Prompt:**
```
currently we have c1-frontend separate and c1-backend as separate repo and both
running separately. what if we want to run both in single repo and still both
run properly? explain all possible ways and which one should I choose and why?
```

**What AI did:**
Compared monorepo options (simple folders, workspaces, Docker Compose) and recommended a simple monorepo with root scripts.

**What I changed:**
Chose the simple monorepo: rename to `frontend/` and `backend/`, add root `package.json` and setup/dev scripts.

## Related files

- [`../implementation-plan.md`](../implementation-plan.md)
- [`../requirements-analysis.md`](../requirements-analysis.md)
- [`../tool-workflow.md`](../tool-workflow.md)
