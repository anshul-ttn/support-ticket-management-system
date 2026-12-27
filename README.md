# Ticket Desk

Support ticket web app for the **C1/C2 practical assessment** monorepo: a **React + Vite** UI and a **Django REST** API, plus **Aria**, an in-app copilot that answers policy and how-to questions from a markdown knowledge base (**RAG**) and reads or updates **live tickets** through the same authorization rules as the REST API.

Written assessment deliverables: [`docs/ai-practical-assessment/`](docs/ai-practical-assessment/)

**Diagrams and screenshots** (use Markdown preview on GitHub/Cursor to render Mermaid and images): [Architecture overview](#architecture-overview) · [Aria UI samples](#aria-ui-samples)

## Table of contents

- [Prerequisites](#prerequisites)
- [Quick start](#quick-start)
- [Setup](#setup)
- [Run and URLs](#run-and-urls)
- [Monorepo scripts](#monorepo-scripts)
- [Architecture overview](#architecture-overview)
- [Aria UI samples](#aria-ui-samples)
- [Frontend](#frontend)
- [Backend](#backend)
- [API contract](#api-contract)
- [Aria (assistant)](#aria-assistant)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [Documentation map](#documentation-map)
- [Packages](#packages)

## Prerequisites

- Node.js 18+
- Python 3.12+
- Virtualenv at monorepo root: `.venv` (not inside `backend/`)
- **For Aria:** Google Gemini API key in `backend/.env` (never commit)

```text
/
├── .venv/       # virtualenv (monorepo root)
├── frontend/    # React (Vite)
├── backend/     # Django REST + assistant
└── package.json
```

## Quick start

From monorepo root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
npm run setup
npm run dev
```

Open http://localhost:5173 (UI) and http://127.0.0.1:8000/api/docs/ (API).

## Setup

### Monorepo — tickets (Path A)

```bash
python3.12 -m venv .venv
source .venv/bin/activate
npm run setup
```

`npm run setup` installs frontend and backend dependencies, copies `.env` templates, runs migrations, and seeds demo users, tickets, and comments. It does **not** run RAG ingest.

Manual equivalent:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cp backend/.env.example backend/.env
npm install --prefix frontend
cp frontend/.env.example frontend/.env
cd backend && python manage.py migrate && python manage.py seed_users && cd ..
```

Demo data is also re-seeded when the backend starts with `runserver` and `DJANGO_DEBUG=True`. Re-running seed is safe (idempotent).

### Frontend only

Backend must already run at `VITE_API_BASE_URL` with CORS enabled.

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open http://localhost:5173.

### Backend only

```bash
cd backend
source ../.venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env — at least set DJANGO_SECRET_KEY for non-toy use
python manage.py migrate
python manage.py seed_users
python manage.py runserver
```

Server defaults to http://127.0.0.1:8000/.

From the monorepo root you can also use `npm run dev:backend` or `npm run dev` (both apps).

### Enable Aria (Path B)

After Path A (`migrate`, `seed_users`), enable the assistant:

```bash
source .venv/bin/activate
cd backend
# Set GEMINI_API_KEY in .env (see backend/.env.example)
python manage.py migrate                    # ConversationSession tables (assistant app)
python manage.py ingest_rag_knowledge_base  # Gemini embeddings → Chroma (re-run after KB changes)
python manage.py runserver
```

Optional MCP stdio server for external clients (Cursor, Claude Desktop, etc.):

```bash
python manage.py run_ticket_mcp_server   # each tool call requires actor_user_id
```

Knowledge base location and design (**static KB vs live database**): [`data/support_assistant_rag_knowledge_base/README.md`](data/support_assistant_rag_knowledge_base/README.md).

`backend/.chroma/` (vector store) is created during ingest and is gitignored.

## Run and URLs

**Both apps (recommended):**

```bash
source .venv/bin/activate   # once per shell
npm run dev
```

| App | URL |
| --- | --- |
| Frontend (Vite) | http://localhost:5173 |
| Backend (Django) | http://127.0.0.1:8000 |
| Swagger | http://127.0.0.1:8000/api/docs/ |
| ReDoc | http://127.0.0.1:8000/api/redoc/ |
| OpenAPI schema | http://127.0.0.1:8000/api/schema/ |

**Separately:**

```bash
npm run dev:frontend
npm run dev:backend   # uses .venv/bin/python — no manual activate required
```

## Monorepo scripts

Root `package.json`:

| Command | Description |
| --- | --- |
| `npm run setup` | First-time deps, `.env` copies, migrate, seed |
| `npm run dev` | Frontend + backend together |
| `npm run dev:frontend` | Vite only |
| `npm run dev:backend` | Django `runserver` |
| `npm run build:frontend` | Production frontend build |
| `npm run test` | Frontend + backend tests |
| `npm run test:frontend` | Frontend unit tests |
| `npm run test:backend` | `pytest` in `backend/` |

## Architecture overview

High-level shapes of the monorepo, ticket status workflow, and Aria (RAG + tools). Implementation detail: [`backend/assistant/agent/graph.py`](backend/assistant/agent/graph.py).

### Monorepo (ticket UI + API)

```mermaid
flowchart LR
  subgraph browser [Browser]
    UI[TicketDesk_Vite]
    Panel[AssistantPanel]
  end
  subgraph django [Backend_Django]
    TicketAPI["/api/ticket/"]
    ChatAPI["/api/assistant/chat/"]
    Graph[LangGraph]
  end
  DB[(SQLite)]
  Chroma[(Chroma_RAG)]
  Gemini[Google_Gemini]
  UI --> TicketAPI
  Panel --> ChatAPI
  TicketAPI --> DB
  ChatAPI --> Graph
  Graph --> Gemini
  Graph --> Chroma
  Graph --> DB
```

### Ticket status flow

```mermaid
stateDiagram-v2
  direction LR
  open --> in_progress
  open --> cancelled
  in_progress --> resolved
  in_progress --> cancelled
  resolved --> closed
  closed --> [*]
  cancelled --> [*]
```

### Aria end-to-end (RAG + live tickets)

```mermaid
flowchart LR
  subgraph ui [Frontend]
    Panel[AssistantPanel]
  end
  subgraph api [Django]
    Chat[POST_assistant_chat]
    Mem[memory_store_sessions]
    Graph[LangGraph_run_assistant_turn]
  end
  subgraph knowledge [Knowledge]
    Chroma[ChromaDB]
    KB[Markdown_KB]
  end
  subgraph live [Live_data]
    Ops[ticket_operations]
    DB[(SQLite_tickets)]
  end
  subgraph llm [Google_Gemini]
    Gemini[chat_and_tools]
    Embed[embeddings]
  end
  Panel --> Chat
  Chat --> Mem
  Chat --> Graph
  Graph --> Gemini
  Graph --> Chroma
  KB --> Embed --> Chroma
  Graph --> Ops --> DB
```

### LangGraph routing (one chat turn)

```mermaid
flowchart TD
  start[User_message] --> understand[understand]
  understand --> needsClarify{needs_clarification?}
  needsClarify -->|yes| clarify[clarify]
  needsClarify -->|no| needsRag{needs_rag?}
  needsRag -->|yes| retrieve[retrieve_rag]
  needsRag -->|no| needsTools{needs_tools?}
  retrieve --> needsTools
  needsTools -->|yes| tools[run_tools]
  needsTools -->|no| compose[compose]
  tools --> reply[Assistant_reply]
  compose --> reply
  clarify --> reply
```

| Node | Purpose |
| --- | --- |
| `understand` | Classify: `needs_rag`, `needs_tools`, `needs_clarification` (Gemini or heuristic) |
| `retrieve_rag` | Chroma → `rag_context` and citation filenames |
| `run_tools` | Gemini tools → `ticket/operations.py` |
| `clarify` | Ask when intent is ambiguous |
| `compose` | Answer from RAG only (no live tools) |

If both RAG and tools are needed: `understand` → `retrieve_rag` → `run_tools`. RAG-only ends at `compose`; tool-only skips retrieval.

## Aria UI samples

Example flows with `npm run dev` and the assistant panel (`http://localhost:5173`). Each row maps to `contextUsed.route` in the chat API response.

| Scenario | User intent | Typical `contextUsed.route` | Backend behavior |
| --- | --- | --- | --- |
| Greeting | Open chat | `compose` | Welcome text; no ticket tools |
| Priority / SLA | Policy question (impact, urgency) | `rag` | Retrieve KB → cite sources (e.g. `02_priority_and_sla.md`) |
| Ticket lookup | Live ticket facts by id | `tools` | `get_ticket_details` + actor authz |
| Status update | Change workflow state | `tools` | `update_ticket_status` + `user_confirmed` + status rules |
| Create ticket | New request after confirmation | `tools` | `create_ticket` → `confirmation_required`, then success |

### Greeting

![Aria greeting](docs/ai-practical-assessment/images/aria-greeting.png)

Opening the panel starts or resumes a session. The first turn is usually composed without invoking ticket tools.

### Priority and SLA (RAG)

![Aria priority and SLA guidance](docs/ai-practical-assessment/images/aria-priority-sla-rag.png)

Question: *“My issue is affecting all users. What priority should I select?”* The graph retrieves SLA policy chunks; the reply cites knowledge base sources (for example `02_priority_and_sla.md`) rather than guessing from the live ticket table.

### Ticket lookup (tools)

![Aria ticket lookup](docs/ai-practical-assessment/images/aria-ticket-lookup.png)

Question: *“tell me info of ticket 12”* — `run_tools` calls `get_ticket_details`. Fields reflect **current database state**, not embedded vectors. If the actor cannot see the ticket, the tool reports not found (same as REST 404 semantics).

### Status update (tools)

![Aria status update](docs/ai-practical-assessment/images/aria-ticket-status-update.png)

Updating status (e.g. ticket #1 to `resolved`) goes through `update_ticket_status` with explicit user confirmation and validates transitions in `ticket/status.py`.

### Create ticket (confirmation flow)

![Aria create ticket](docs/ai-practical-assessment/images/aria-ticket-create.png)

The assistant proposes fields, then waits for approval. After *“yes create ticket”*, `user_confirmed: true` allows `create_ticket` to persist a new row (e.g. Ticket #13) with title, description, priority, and `open` status.

More scenarios: [demo-scenarios.md](docs/ai-practical-assessment/demo-scenarios.md).

## Frontend

React 18 + Vite UI for the ticket API and **Aria** support chat.

### Stack

| Piece | Choice |
| --- | --- |
| UI | React 18 |
| Routing | React Router |
| Styling | CSS modules |
| Bundler | Vite |

### Source layout

```text
frontend/src/
├── api/client.js          # Envelope-aware API + postAssistantChat
├── components/            # Layout, AssistantPanel, UserSwitcher, …
├── pages/                 # TicketList, TicketCreate, TicketDetail
├── context/               # CurrentUserContext (demo actor)
└── config/branding.js     # Ticket Desk, Aria names and tagline
```

### Features

**Tickets**

- List, create, view, and update tickets (title, description, priority).
- Reassign tickets via assignee picker.
- Status changes through valid transitions only (see [Status transitions](#status-transitions)).
- Add comments on ticket detail.
- Export tickets created by the current user as CSV.
- API validation errors in a toast (message + field errors, auto-dismiss ~5s).

**Demo identity**

[`UserSwitcher`](frontend/src/components/UserSwitcher.jsx) picks the acting user (no real authentication). The API client sends `X-Actor-User-Id` on ticket requests. The assistant sends `actorUserId`, optional `sessionId` for conversation continuity, and optional `ticketId` when you are on a ticket detail page.

**Aria UI**

[`AssistantPanel`](frontend/src/components/AssistantPanel.jsx) is a slide-over chat wired to `postAssistantChat` in [`frontend/src/api/client.js`](frontend/src/api/client.js). Product and assistant names plus tagline (`Your Ticket Desk copilot`) come from [`frontend/src/config/branding.js`](frontend/src/config/branding.js). The backend must have `GEMINI_API_KEY` set and the knowledge base ingested — see [Aria (assistant)](#aria-assistant).

### Environment

| Variable | Description |
| --- | --- |
| `VITE_API_BASE_URL` | Backend base URL (default `http://127.0.0.1:8000`) |

Copy `frontend/.env.example` to `frontend/.env` (gitignored). Backend must allow the Vite origin in `DJANGO_CORS_ALLOWED_ORIGINS` (`backend/.env.example`).

### Scripts

| Command | Description |
| --- | --- |
| `npm run dev` | Start dev server |
| `npm run build` | Production build |
| `npm run test` | Run unit tests |
| `npm run preview` | Preview production build |

## Backend

Django REST API for tickets, comments, status transitions, CSV export, and the **Aria** assistant (RAG + live ticket tools).

### Stack

| Piece | Choice |
| --- | --- |
| Python | 3.12 |
| Django | 5.2.x |
| Django REST Framework | 3.16.x |
| Database | SQLite (`db.sqlite3` by default) |
| Assistant | LangGraph, Google Gemini, ChromaDB |
| API docs | drf-spectacular (Swagger / ReDoc) |

### Project layout

```text
backend/
├── AGENTS.md
├── CHANGELOG.md
├── .env.example
├── manage.py
├── requirements.txt
├── config/                 # Django project (settings, urls, envelope helpers)
├── assistant/              # Aria: LangGraph, RAG, MCP, conversation memory
│   ├── agent/graph.py
│   ├── llm/
│   ├── rag/
│   ├── memory/
│   ├── tools/
│   └── mcp/
└── ticket/                 # domain models, REST views, shared operations
    ├── operations.py       # reads/mutations for REST, assistant tools, MCP
    ├── tool_definitions.py
    ├── authz.py
    └── tests/
```

Contributor conventions (apps, OpenAPI `@extend_schema`, testing layout): [`backend/AGENTS.md`](backend/AGENTS.md). Notable changes: [`backend/CHANGELOG.md`](backend/CHANGELOG.md).

### Environment variables

Copy `backend/.env.example` to `backend/.env` (gitignored). Settings load via `python-dotenv`. Do not commit secrets or real API keys.

**Django**

| Variable | Description |
| --- | --- |
| `DJANGO_SECRET_KEY` | Django secret key |
| `DJANGO_DEBUG` | `True` / `False` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hosts |
| `DJANGO_DB_NAME` | SQLite path |
| `DJANGO_CORS_ALLOWED_ORIGINS` | e.g. `http://localhost:5173` |

**Aria / RAG** (in addition to Django keys)

| Variable | Description |
| --- | --- |
| `GEMINI_API_KEY` | Required for chat, routing, and RAG embeddings |
| `GEMINI_MODEL` | Chat and tool-calling model (default `gemini-3.8-flash`) |
| `GEMINI_EMBEDDING_MODEL` | Embeddings (default `gemini-embedding-001`) |
| `RAG_KB_PATH` | Markdown KB (default `../data/support_assistant_rag_knowledge_base`) |
| `CHROMA_PERSIST_DIR` | Chroma directory (default `.chroma`) |
| `RAG_EMBED_BATCH_SIZE` | Ingest batch size |
| `RAG_MIN_SIMILARITY` | Minimum similarity for retrieval |
| `RAG_TOP_K` | Max chunks per query |
| `ASSISTANT_LLM_ROUTING` | `true` = Gemini routing; `false` = heuristic |
| `ASSISTANT_MAX_TOOL_ROUNDS` | Max tool loops per chat turn |

### REST API

Base path: `/api/ticket/`. Ticket list/detail mutations require header **`X-Actor-User-Id`** (same id as the UI user switcher).

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/ticket/users/` | List users (create/assign pickers) |
| `GET` | `/api/ticket/tickets/` | List tickets |
| `POST` | `/api/ticket/tickets/` | Create ticket |
| `GET` | `/api/ticket/tickets/{id}/` | Get ticket |
| `PATCH` | `/api/ticket/tickets/{id}/` | Update fields |
| `PATCH` | `/api/ticket/tickets/{id}/status/` | Change status (validated) |
| `GET` | `/api/ticket/tickets/{id}/comments/` | List comments |
| `POST` | `/api/ticket/tickets/{id}/comments/` | Add comment |
| `GET` | `/api/ticket/tickets/export/?createdBy={userId}` | CSV export for creator |

### Status transitions

```text
open        → in_progress | cancelled
in_progress → resolved | cancelled
resolved    → closed
closed      → (terminal)
cancelled   → (terminal)
```

### Interactive API docs

Dump OpenAPI schema to a file (from `backend/`, venv active):

```bash
python manage.py spectacular --file schema.yml
```

## API contract

JSON APIs use a standard envelope with **camelCase** keys on the wire. Request bodies accept camelCase; Python/serializers use snake_case.

Success:

```json
{
  "success": true,
  "data": {},
  "message": null,
  "errors": null
}
```

Error:

```json
{
  "success": false,
  "data": null,
  "message": "Human-readable summary",
  "errors": { "fieldName": ["…"] }
}
```

- **Ticket endpoints:** tables in [Backend](#rest-api) above and Swagger at `/api/docs/`.
- **Assistant chat:** [api-contract.md#assistant-chat](docs/ai-practical-assessment/api-contract.md#assistant-chat).

## Aria (assistant)

**Aria** is the Ticket Desk copilot (C2 assessment). It answers policy and how-to questions from a **synthetic markdown knowledge base** (RAG), and reads or updates **live tickets** only through authorized tools backed by the same rules as the REST API.

The React UI ([`AssistantPanel`](frontend/src/components/AssistantPanel.jsx)) calls `POST /api/assistant/chat/` with `actorUserId` (demo user switcher), optional `sessionId` for conversation continuity, and optional `ticketId` on ticket detail (context for the agent). Ticket REST endpoints use the `X-Actor-User-Id` header with the same user id.

- **Diagrams:** [Architecture overview](#architecture-overview) (monorepo, status flow, Aria pipeline, LangGraph routing)
- **Screenshots:** [Aria UI samples](#aria-ui-samples)
- Wire contract: [Assistant chat](docs/ai-practical-assessment/api-contract.md#assistant-chat)
- Evaluation scenarios (Q1–12): [demo-scenarios.md](docs/ai-practical-assessment/demo-scenarios.md)

### Assistant API

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/assistant/chat/` | Single turn: user query → assistant reply + metadata |

Swagger tag: **assistant**. Success `data` includes:

- `reply` — assistant message text for the UI.
- `contextUsed` — `sessionId`, optional `ticketId`, `knowledgeSources`, `toolsInvoked`, `route` (e.g. `rag`, `tools`, `rag+tools`), `routeSource` (`llm` or `heuristic`).

Errors: validation **400**, unknown actor **404**, Gemini not configured **503** (see OpenAPI on `/api/docs/`).

Example request body (camelCase):

```json
{
  "query": "What priority if all users are affected?",
  "actorUserId": 1,
  "sessionId": "optional-uuid",
  "ticketId": 12
}
```

**Security and trust boundaries:**

- System prompts include an injection guard (`assistant/prompts.py`); assessment boundaries are in KB doc `08_assistant_boundaries.md`.
- Ticket visibility follows `ticket/authz.py` (agents see owned/assigned tickets; managers/admins see all; unauthorized ids behave as not found).
- Creates and consequential updates require **`user_confirmed: true`** on tools after the model shows a summary; until then `ticket/operations.py` returns `confirmation_required` (see create-ticket demo below).

**Tools (shared surfaces):**

| Surface | Entry |
| --- | --- |
| In-app chat | `ticket/tool_definitions.py` → Gemini function declarations |
| MCP stdio | `python manage.py run_ticket_mcp_server` → `assistant/mcp/server.py` (adds `actor_user_id` to each tool schema) |

Tool names: `get_ticket_details`, `search_tickets`, `create_ticket`, `add_ticket_comment`, `update_ticket_status`.

**`assistant/` layout:**

```text
assistant/
├── agent/graph.py           # LangGraph orchestration
├── llm/gemini_client.py     # chat, routing, tool rounds
├── rag/                     # load, chunk, embed, Chroma, retrieve
├── memory/store.py          # sessions, history, summarization
├── tools/dispatcher.py      # delegates to ticket.operations
├── mcp/server.py
├── prompts.py
└── management/commands/
    ├── ingest_rag_knowledge_base.py
    └── run_ticket_mcp_server.py
```

### Assistant testing

```bash
cd backend
source ../.venv/bin/activate
pytest assistant/tests ticket/tests -q
```

## Testing

```bash
npm run test
npm run test:frontend
npm run test:backend
```

From `backend/` (venv active):

```bash
pytest
pytest ticket/tests/
pytest assistant/tests/
python manage.py check
```

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `Couldn't import Django` / `No module named 'django'` | `source .venv/bin/activate` at repo root before `manage.py`, or `npm run dev:backend` |
| CORS errors from Vite | Set `DJANGO_CORS_ALLOWED_ORIGINS` in `backend/.env` |
| “Assistant unavailable (GEMINI_API_KEY not configured)” | Set `GEMINI_API_KEY` in `backend/.env` and restart |
| Assistant HTTP 503 | Same as above — Gemini not configured |
| Weak or empty SLA / policy answers | Run `ingest_rag_knowledge_base`; check `RAG_MIN_SIMILARITY` / `RAG_TOP_K` |
| Ticket “not found” in chat but visible in UI | Wrong `actorUserId` or ticket hidden by role rules |
| Create/update in chat does nothing | Previous tool result was `confirmation_required`; user must confirm in chat |

## Documentation map

| Topic | Document |
| --- | --- |
| Run the app (this guide) | `README.md` |
| Assessment write-up | [docs/ai-practical-assessment/README.md](docs/ai-practical-assessment/README.md) |
| UI routes / screens | [ui-flow.md](docs/ai-practical-assessment/ui-flow.md) |
| Backend contributor conventions | [backend/AGENTS.md](backend/AGENTS.md) |

## Packages

| Path | Role |
| --- | --- |
| [`frontend/`](frontend/) | React + Vite UI |
| [`backend/`](backend/) | Django REST API + Aria |

Each package keeps its own `.env` (gitignored). Never commit secrets.