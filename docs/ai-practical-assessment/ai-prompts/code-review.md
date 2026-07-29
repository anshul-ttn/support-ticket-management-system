# AI Prompts — Code Review

Prompts used to review code quality and find issues.

## Purpose

Log review prompts and what improvements they suggested.

## Prompt log

### Prompt 1 — Backend conventions and API completeness

**Date:** 28th July 2026

**Prompt:**
```
Review the ticket API against AGENTS.md: envelope + camelCase, @extend_schema on
every endpoint, pytest coverage for new behaviour, no secrets in repo.
```

**What AI did:**
Checked OpenAPI decorations, envelope tests, gitignore for `.env` and SQLite, and CORS allowing only explicit origins.

**What I changed:**
Kept conventions in `AGENTS.md`; fixed gaps as they appeared (seed coverage, docs updates).

---

### Prompt 2 — Frontend error handling review

**Date:** 28th July 2026

**Prompt:**
```
When API returns Validation failed with an errors object, the UI must show both
message and field errors. Review parseApiError and ErrorToast.
```

**What AI did:**
Verified toast shows summary + field lines and auto-dismisses; confirmed unit tests cover parsing.

**What I changed:**
Accepted the toast UX as the standard for API validation failures.

## Related files

- [`../code-review-notes.md`](../code-review-notes.md)
- [`../review-fixes.md`](../review-fixes.md)
