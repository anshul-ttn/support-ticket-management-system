from __future__ import annotations

from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    actor_id: int
    query: str
    ticket_id_hint: int | None
    history: list[dict]
    turn_plan: dict[str, Any]
    rag_context: str
    knowledge_sources: list[dict]
    tool_results: list[dict]
    tools_invoked: list[dict]
    pending_clarification: str | None
    reply: str
    route_source: str