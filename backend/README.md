# Backend

Django REST API for a support ticket system and an embedded support assistant (**Aria**): create and manage tickets, comments, status transitions, CSV export, and conversational help with RAG plus live ticket tools.

## Stack

| Piece | Choice |
| --- | --- |
| Python | 3.12 |
| Django | 5.2.x |
| Django REST Framework | 3.16.x |
| Database | SQLite (`db.sqlite3` by default) |
| API docs | drf-spectacular (Swagger / ReDoc) |

## Prerequisites

- Python 3.12+
- A virtualenv at the **monorepo root** (sibling of this package): `../.venv`

```text
/
├── .venv/       # virtualenv (monorepo root)
├── frontend/    # React (Vite)
└── backend/     # this package
```

## Setup

```bash
# from backend/
source ../.venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# edit .env — at least set DJANGO_SECRET_KEY for non-toy use

python manage.py migrate
python manage.py seed_users   # demo users, tickets, comments (also runs on runserver in DEBUG)
python manage.py runserver
```

From the monorepo root you can also run `npm run dev:backend` or `npm run dev` (both apps). See the root `README.md`.

Server defaults to [http://127.0.0.1:8000/](http://127.0.0.1:8000/).

### Environment variables

Copy [`.env.example`](.env.example) to `.env` (gitignored). Settings are loaded via `python-dotenv`.

| Variable | Description |
| --- | --- |
| `DJANGO_SECRET_KEY` | Django secret key |
| `DJANGO_DEBUG` | `True` / `False` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hosts |
| `DJANGO_DB_NAME` | SQLite path (relative to project root or absolute) |
| `DJANGO_CORS_ALLOWED_ORIGINS` | Comma-separated browser origins (e.g. Vite `http://localhost:5173`) |

Do not commit `.env` or real secrets.

## API overview

Base path: `/api/ticket/`

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/ticket/users/` | List users (for create/assign pickers) |
| `GET` | `/api/ticket/tickets/` | List tickets |
| `POST` | `/api/ticket/tickets/` | Create ticket |
| `GET` | `/api/ticket/tickets/{id}/` | Get ticket |
| `PATCH` | `/api/ticket/tickets/{id}/` | Update ticket fields |
| `PATCH` | `/api/ticket/tickets/{id}/status/` | Change status (validated transitions) |
| `GET` | `/api/ticket/tickets/{id}/comments/` | List comments |
| `POST` | `/api/ticket/tickets/{id}/comments/` | Add comment |
| `GET` | `/api/ticket/tickets/export/?createdBy={userId}` | Export that user's tickets as CSV |

### Status transitions

```text
open        → in_progress | cancelled
in_progress → resolved | cancelled
resolved    → closed
closed      → (terminal)
cancelled   → (terminal)
```

### Interactive docs

| URL | Description |
| --- | --- |
| [/api/docs/](http://127.0.0.1:8000/api/docs/) | Swagger UI |
| [/api/redoc/](http://127.0.0.1:8000/api/redoc/) | ReDoc |
| [/api/schema/](http://127.0.0.1:8000/api/schema/) | Raw OpenAPI schema |

Dump schema to a file:

```bash
python manage.py spectacular --file schema.yml
```

## Response contract

JSON APIs use a standard envelope with **camelCase** keys on the wire.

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

Request bodies accept camelCase; Python/serializers use snake_case.

## Support assistant (Aria)

**Aria** is the Ticket Desk copilot (C2 assessment). It answers policy and how-to questions from a **synthetic markdown knowledge base** (RAG), and reads or updates **live tickets** only through authorized tools backed by the same rules as the REST API.

The React UI (`AssistantPanel` in `frontend/`) calls this backend at `POST /api/assistant/chat/` with `actorUserId` (demo user switcher), optional `sessionId` for conversation continuity, and optional `ticketId` when the user is on a ticket detail page (context hint for the agent). Ticket REST endpoints still use the `X-Actor-User-Id` header with the same user id.

Full wire contract: [Assistant chat](../docs/ai-practical-assessment/api-contract.md#assistant-chat). Evaluation scenarios (Q1–12): [demo-scenarios.md](../docs/ai-practical-assessment/demo-scenarios.md).

### Setup

After the usual [Setup](#setup) (`migrate`, `seed_users`), enable the assistant:

```bash
# from backend/ — GEMINI_API_KEY must be set in .env
python manage.py migrate                    # ConversationSession tables (assistant app)
python manage.py ingest_rag_knowledge_base   # Gemini embeddings → Chroma (re-run after KB changes)
python manage.py runserver
```

Optional MCP stdio server for external clients (Cursor, Claude Desktop, etc.):

```bash
python manage.py run_ticket_mcp_server   # each tool call requires actor_user_id
```

Knowledge base location and design (**static KB vs live database**) are documented in [`data/support_assistant_rag_knowledge_base/README.md`](../data/support_assistant_rag_knowledge_base/README.md).

#### Assistant environment variables

See [`.env.example`](.env.example). In addition to Django keys:

| Variable | Description |
| --- | --- |
| `GEMINI_API_KEY` | Required for chat, routing, and RAG embeddings |
| `GEMINI_MODEL` | Chat and tool-calling model (default `gemini-3.8-flash`) |
| `GEMINI_EMBEDDING_MODEL` | Embedding model (default `gemini-embedding-001`) |
| `RAG_KB_PATH` | Path to markdown KB (default `../data/support_assistant_rag_knowledge_base`) |
| `CHROMA_PERSIST_DIR` | Local Chroma data directory (default `.chroma`, gitignored) |
| `RAG_EMBED_BATCH_SIZE` | Ingest batch size for embeddings |
| `RAG_MIN_SIMILARITY` | Minimum similarity for retrieved chunks |
| `RAG_TOP_K` | Max chunks per query |
| `ASSISTANT_LLM_ROUTING` | `true` = Gemini classifies each turn; `false` = heuristic routing |
| `ASSISTANT_MAX_TOOL_ROUNDS` | Cap on Gemini ↔ tool loops per chat turn |

Do not commit `.env` or real API keys.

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

### Architecture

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

Each chat turn runs a **LangGraph** workflow (`assistant/agent/graph.py`):

| Node | Purpose |
| --- | --- |
| `understand` | Classify the turn: `needs_rag`, `needs_tools`, `needs_clarification` (Gemini or heuristic) |
| `retrieve_rag` | Query Chroma → `rag_context` and `knowledge_sources` (source filenames for citations) |
| `run_tools` | Gemini function-calling loop → `assistant/tools/dispatcher.py` → `ticket/operations.py` |
| `clarify` | Return a clarification question when intent is ambiguous |
| `compose` | Generate an answer from RAG context only (no live tools) |

**Routing:** If both RAG and tools are needed, the graph runs `understand` → `retrieve_rag` → `run_tools` so policy context is available before ticket mutations. RAG-only turns end at `compose`; tool-only turns skip retrieval.

**Security and trust boundaries:**

- System prompts include an injection guard (`assistant/prompts.py`); assessment boundaries are in KB doc `08_assistant_boundaries.md`.
- Ticket visibility follows `ticket/authz.py` (agents see owned/assigned tickets; managers/admins see all; unauthorized ids behave as not found).
- Creates and consequential updates require **`user_confirmed: true`** on tools after the model shows a summary; until then `ticket/operations.py` returns `confirmation_required` (see create-ticket demo below).

**Tools (shared surfaces):**

| Surface | Entry |
| --- | --- |
| In-app chat | `ticket/tool_definitions.py` → Gemini function declarations |
| MCP stdio | `python manage.py run_ticket_mcp_server` → `assistant/mcp/server.py` (adds `actor_user_id` to each tool schema) |

Tool names include `get_ticket_details`, `search_tickets`, `create_ticket`, `add_ticket_comment`, and `update_ticket_status`.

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

### Demo flows (UI examples)

The screenshots below match common flows in the running app (`npm run dev` + assistant panel). Each maps to graph routing and response metadata.

| Scenario | User intent | Typical `contextUsed.route` | Backend behavior |
| --- | --- | --- | --- |
| Greeting | Open chat | `compose` | Welcome text; no ticket tools |
| Priority / SLA | Policy question (impact, urgency) | `rag` | Retrieve KB → cite sources (e.g. `02_priority_and_sla.md`) |
| Ticket lookup | Live ticket facts by id | `tools` | `get_ticket_details` + actor authz |
| Status update | Change workflow state | `tools` | `update_ticket_status` + `user_confirmed` + status rules |
| Create ticket | New request after confirmation | `tools` | `create_ticket` → `confirmation_required`, then success |

#### Greeting

![Aria greeting](../docs/ai-practical-assessment/images/aria-greeting.png)

Opening the panel starts or resumes a session. The first turn is usually composed without invoking ticket tools.

#### Priority and SLA (RAG)

![Aria priority and SLA guidance](../docs/ai-practical-assessment/images/aria-priority-sla-rag.png)

Question: *“My issue is affecting all users. What priority should I select?”* The graph retrieves SLA policy chunks; the reply cites knowledge base sources (for example `02_priority_and_sla.md`) rather than guessing from the live ticket table.

#### Ticket lookup (tools)

![Aria ticket lookup](../docs/ai-practical-assessment/images/aria-ticket-lookup.png)

Question: *“tell me info of ticket 12”* — `run_tools` calls `get_ticket_details`. Fields reflect **current database state**, not embedded vectors. If the actor cannot see the ticket, the tool reports not found (same as REST 404 semantics).

#### Status update (tools)

![Aria status update](../docs/ai-practical-assessment/images/aria-ticket-status-update.png)

Updating status (e.g. ticket #1 to `resolved`) goes through `update_ticket_status` with explicit user confirmation and validates transitions in `ticket/status.py`.

#### Create ticket (confirmation flow)

![Aria create ticket](../docs/ai-practical-assessment/images/aria-ticket-create.png)

The assistant proposes fields, then waits for approval. After *“yes create ticket”*, `user_confirmed: true` allows `create_ticket` to persist a new row (e.g. Ticket #13) with title, description, priority, and `open` status.

### Assistant testing and troubleshooting

```bash
pytest assistant/tests ticket/tests -q
```

| Symptom | Likely cause |
| --- | --- |
| “Assistant unavailable (GEMINI_API_KEY not configured)” | Set `GEMINI_API_KEY` in `.env` and restart |
| Weak or empty SLA / policy answers | Run `ingest_rag_knowledge_base`; check `RAG_MIN_SIMILARITY` / `RAG_TOP_K` |
| Ticket “not found” in chat but visible in UI | Wrong `actorUserId` or ticket hidden by role rules |
| Create/update does nothing | Previous tool result was `confirmation_required`; user must confirm in chat |

## Testing

```bash
source ../.venv/bin/activate
pytest
# or scoped:
pytest ticket/tests/
pytest assistant/tests/
python manage.py check
```

Ticket list/detail mutations require header `X-Actor-User-Id` (same id as the UI user switcher).

## Project layout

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

Contributor conventions (apps, OpenAPI `@extend_schema`, testing layout) live in [`AGENTS.md`](AGENTS.md). Notable changes are tracked in [`CHANGELOG.md`](CHANGELOG.md).
