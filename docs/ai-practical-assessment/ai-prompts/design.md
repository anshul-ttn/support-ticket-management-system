# AI Prompts — Design

Prompts used for design decisions (API shape, UI, architecture).

## Purpose

Log design-related prompts and the choices they led to.

## Prompt log

### Prompt 1 — API access and identity

**Date:** 28th July 2026

**Prompt:**
```
I have developed the API for users now recheck the c1-backend you will get it.
Explain more about Vite proxy details so that we can decide what to use.
Ask me questions such that we can conclude what to use.
```

**What AI did:**
Confirmed `GET /api/ticket/users/`, explained Vite proxy vs CORS, and proposed locked choices for identity and routing.

**What I changed:**
Chose CORS on Django + absolute `VITE_API_BASE_URL` (closer to production than a Vite-only proxy).

---

### Prompt 2 — UI stack and styling

**Date:** 28th July 2026

**Prompt:**
```
Explain UI stack options (plain CSS vs Tailwind) so we can decide for this
assessment. Prefer a clear, non-generic look.
```

**What AI did:**
Compared plain CSS Modules vs Tailwind, proposed a warm workshop palette (paper / charcoal / olive), and planned pages for list / create / detail.

**What I changed:**
Locked plain CSS Modules, Fraunces + Source Sans 3 fonts, and no component library.

## Related files

- [`../design-notes.md`](../design-notes.md)
- [`../ui-flow.md`](../ui-flow.md)
- [`../api-contract.md`](../api-contract.md)
