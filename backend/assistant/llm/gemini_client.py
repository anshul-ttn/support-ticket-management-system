"""Google Gemini client for generation, routing, tools, and embeddings."""

from __future__ import annotations

import json
import logging
import time
from typing import Any

from django.conf import settings

logger = logging.getLogger(__name__)


class GeminiNotConfiguredError(RuntimeError):
    pass


def _client():
    if not settings.GEMINI_API_KEY:
        raise GeminiNotConfiguredError("GEMINI_API_KEY is not set.")
    from google import genai

    return genai.Client(api_key=settings.GEMINI_API_KEY)


def embed_texts(texts: list[str], *, retries: int = 3) -> list[list[float]]:
    if not texts:
        return []
    client = _client()
    model = settings.GEMINI_EMBEDDING_MODEL
    vectors: list[list[float]] = []
    batch_size = settings.RAG_EMBED_BATCH_SIZE
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        for attempt in range(retries):
            try:
                response = client.models.embed_content(
                    model=model,
                    contents=batch,
                )
                embeddings = response.embeddings
                if embeddings is None:
                    raise RuntimeError("Empty embeddings response")
                for emb in embeddings:
                    values = getattr(emb, "values", None) or emb
                    if hasattr(values, "values"):
                        vectors.append(list(values.values))
                    else:
                        vectors.append(list(values))
                break
            except Exception as exc:
                logger.warning("embed batch failed attempt %s: %s", attempt + 1, exc)
                if attempt + 1 >= retries:
                    raise
                time.sleep(2**attempt)
    return vectors


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]


def generate_text(
    *,
    system_instruction: str,
    user_text: str,
    temperature: float = 0.2,
) -> str:
    client = _client()
    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=user_text,
        config={
            "system_instruction": system_instruction,
            "temperature": temperature,
        },
    )
    return (response.text or "").strip()


def generate_with_tools(
    *,
    system_instruction: str,
    contents: list[dict[str, Any]],
    tool_declarations: list[dict],
    temperature: float = 0.2,
) -> dict[str, Any]:
    """Return {text: str|None, function_calls: list[{name, args}]}."""
    from google.genai import types

    client = _client()
    tools = [
        types.Tool(
            function_declarations=[
                types.FunctionDeclaration(
                    name=d["name"],
                    description=d.get("description", ""),
                    parameters=d.get("parameters"),
                )
                for d in tool_declarations
            ]
        )
    ]
    gemini_contents = []
    for item in contents:
        role = item.get("role", "user")
        if role == "tool":
            gemini_contents.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_function_response(
                            name=item["name"],
                            response={"result": item.get("result", {})},
                        )
                    ],
                )
            )
        else:
            gemini_contents.append(
                types.Content(
                    role=role if role in ("user", "model") else "user",
                    parts=[types.Part.from_text(text=item["text"])],
                )
            )

    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=gemini_contents,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            tools=tools,
            temperature=temperature,
        ),
    )

    text_parts = []
    function_calls = []
    if response.candidates:
        for part in response.candidates[0].content.parts or []:
            if part.text:
                text_parts.append(part.text)
            fc = part.function_call
            if fc:
                args = dict(fc.args) if fc.args else {}
                function_calls.append({"name": fc.name, "args": args})

    return {
        "text": "\n".join(text_parts).strip() or None,
        "function_calls": function_calls,
    }


def classify_turn(*, query: str, history_summary: str = "") -> dict[str, Any]:
    """Structured routing decision."""
    prompt = f"""Classify the user message for a support assistant.
History summary: {history_summary or "(none)"}
User message: {query}

Respond with JSON only:
{{"needs_rag": bool, "needs_tools": bool, "needs_clarification": bool, "clarification_question": string or null}}
Use needs_rag for policies, SLA, how-to, FAQ. Use needs_tools for live ticket status, search, create, comment, status change.
"""
    raw = generate_text(system_instruction="You output JSON only.", user_text=prompt)
    try:
        start = raw.find("{")
        end = raw.rfind("}") + 1
        return json.loads(raw[start:end])
    except (json.JSONDecodeError, ValueError):
        return _heuristic_route(query)


def _heuristic_route(query: str) -> dict[str, Any]:
    q = query.lower()
    needs_tools = any(
        w in q
        for w in (
            "ticket",
            "tck-",
            "#",
            "status",
            "create",
            "comment",
            "search",
            "my tickets",
        )
    )
    needs_rag = not needs_tools or any(
        w in q for w in ("sla", "policy", "resolved", "closed", "role", "password")
    )
    return {
        "needs_rag": needs_rag,
        "needs_tools": needs_tools,
        "needs_clarification": False,
        "clarification_question": None,
    }