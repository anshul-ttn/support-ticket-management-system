from __future__ import annotations

from typing import Literal

from django.conf import settings
from langgraph.graph import END, StateGraph

from assistant.agent.state import AgentState
from assistant.llm import gemini_client
from assistant.llm.gemini_client import GeminiNotConfiguredError
from assistant.prompts import INJECTION_GUARD, SYSTEM_INSTRUCTION
from assistant.rag.retrieval import retrieve_knowledge_context
from assistant.tools.dispatcher import invoke_tool
from ticket.models import User
from ticket.tool_definitions import GEMINI_TOOL_DECLARATIONS


def _understand(state: AgentState) -> AgentState:
    summary = ""
    for item in state.get("history", []):
        if item.get("role") == "system" and item.get("content", "").startswith("Summary:"):
            summary = item["content"]
    if settings.ASSISTANT_LLM_ROUTING:
        try:
            plan = gemini_client.classify_turn(
                query=state["query"], history_summary=summary
            )
            state["route_source"] = "llm"
        except GeminiNotConfiguredError:
            plan = gemini_client._heuristic_route(state["query"])
            state["route_source"] = "heuristic"
    else:
        plan = gemini_client._heuristic_route(state["query"])
        state["route_source"] = "heuristic"
    state["turn_plan"] = plan
    return state


def _route_after_understand(
    state: AgentState,
) -> Literal["clarify", "retrieve_rag", "run_tools", "compose"]:
    plan = state.get("turn_plan") or {}
    if plan.get("needs_clarification"):
        return "clarify"
    if plan.get("needs_rag") and plan.get("needs_tools"):
        return "retrieve_rag"
    if plan.get("needs_tools"):
        return "run_tools"
    if plan.get("needs_rag"):
        return "retrieve_rag"
    return "compose"


def _after_rag(state: AgentState) -> Literal["run_tools", "compose"]:
    plan = state.get("turn_plan") or {}
    if plan.get("needs_tools"):
        return "run_tools"
    return "compose"


def _retrieve_rag(state: AgentState) -> AgentState:
    context, sources = retrieve_knowledge_context(state["query"])
    state["rag_context"] = context
    state["knowledge_sources"] = sources
    return state


def _clarify(state: AgentState) -> AgentState:
    plan = state.get("turn_plan") or {}
    q = plan.get("clarification_question") or "Could you clarify what you need?"
    state["pending_clarification"] = q
    state["reply"] = q
    return state


def _run_tools(state: AgentState) -> AgentState:
    actor = User.objects.get(pk=state["actor_id"])
    system = f"{SYSTEM_INSTRUCTION}\n\n{INJECTION_GUARD}"
    kb = state.get("rag_context") or ""
    hint = ""
    if state.get("ticket_id_hint"):
        hint = f"User is viewing ticket id {state['ticket_id_hint']} (verify with tools)."

    history_text = "\n".join(
        f"{m['role']}: {m['content']}" for m in state.get("history", [])[-8:]
    )
    user_block = f"""Conversation:
{history_text}

Knowledge base:
{kb or "(none retrieved)"}

{hint}

User: {state['query']}"""

    contents = [{"role": "user", "text": user_block}]
    tool_results = state.setdefault("tool_results", [])
    tools_invoked = state.setdefault("tools_invoked", [])
    max_rounds = settings.ASSISTANT_MAX_TOOL_ROUNDS

    for _ in range(max_rounds):
        try:
            out = gemini_client.generate_with_tools(
                system_instruction=system,
                contents=contents,
                tool_declarations=GEMINI_TOOL_DECLARATIONS,
            )
        except GeminiNotConfiguredError:
            state["reply"] = "Assistant is unavailable (GEMINI_API_KEY not configured)."
            return state

        if out.get("text") and not out.get("function_calls"):
            state["reply"] = out["text"]
            return state

        calls = out.get("function_calls") or []
        if not calls:
            state["reply"] = out.get("text") or "I could not complete that request."
            return state

        for call in calls:
            result = invoke_tool(
                actor=actor, name=call["name"], arguments=call.get("args", {})
            )
            tool_results.append({"name": call["name"], "result": result})
            tools_invoked.append(
                {
                    "name": call["name"],
                    "success": result.get("status") == "success",
                }
            )
            contents.append(
                {
                    "role": "tool",
                    "name": call["name"],
                    "result": result,
                }
            )

    state["reply"] = "I reached the tool step limit. Please try a simpler request."
    return state


def _compose(state: AgentState) -> AgentState:
    if state.get("reply"):
        return state
    kb = state.get("rag_context") or ""
    history_text = "\n".join(
        f"{m['role']}: {m['content']}" for m in state.get("history", [])[-8:]
    )
    user_block = f"""Conversation:
{history_text}

Knowledge base:
{kb or "(no relevant passages — say if the KB does not cover this)"}

User: {state['query']}"""
    try:
        state["reply"] = gemini_client.generate_text(
            system_instruction=f"{SYSTEM_INSTRUCTION}\n\n{INJECTION_GUARD}",
            user_text=user_block,
        )
    except GeminiNotConfiguredError:
        state["reply"] = "Assistant is unavailable (GEMINI_API_KEY not configured)."
    return state


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("understand", _understand)
    graph.add_node("retrieve_rag", _retrieve_rag)
    graph.add_node("run_tools", _run_tools)
    graph.add_node("clarify", _clarify)
    graph.add_node("compose", _compose)

    graph.set_entry_point("understand")
    graph.add_conditional_edges("understand", _route_after_understand)
    graph.add_conditional_edges("retrieve_rag", _after_rag)
    graph.add_edge("run_tools", END)
    graph.add_edge("clarify", END)
    graph.add_edge("compose", END)
    return graph.compile()


def run_assistant_turn(
    *,
    actor: User,
    query: str,
    history: list[dict],
    ticket_id_hint: int | None = None,
) -> AgentState:
    app = build_graph()
    initial: AgentState = {
        "actor_id": actor.id,
        "query": query,
        "history": history,
        "ticket_id_hint": ticket_id_hint,
        "tool_results": [],
        "tools_invoked": [],
        "knowledge_sources": [],
        "rag_context": "",
    }
    return app.invoke(initial)