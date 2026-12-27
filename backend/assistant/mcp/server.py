"""MCP stdio server exposing ticket tools (official Python MCP SDK)."""

from __future__ import annotations

import json

import mcp.types as types
from mcp.server import Server
from mcp.server.stdio import stdio_server

from ticket import operations
from ticket.models import User
from ticket.tool_definitions import GEMINI_TOOL_DECLARATIONS


def _tool_schema(decl: dict) -> types.Tool:
    schema = dict(decl.get("parameters") or {"type": "object", "properties": {}})
    props = dict(schema.get("properties") or {})
    props["actor_user_id"] = {
        "type": "integer",
        "description": "Acting user id (required).",
    }
    schema["properties"] = props
    required = list(schema.get("required") or [])
    if "actor_user_id" not in required:
        required.insert(0, "actor_user_id")
    schema["required"] = required
    return types.Tool(
        name=decl["name"],
        description=decl.get("description", ""),
        inputSchema=schema,
    )


async def _list_tools(ctx, params):
    return types.ListToolsResult(
        tools=[_tool_schema(d) for d in GEMINI_TOOL_DECLARATIONS]
    )


async def _call_tool(ctx, params):
    arguments = dict(params.arguments or {})
    actor_id = arguments.pop("actor_user_id", None)
    if actor_id is None:
        payload = {"status": "error", "message": "actor_user_id is required"}
        return types.CallToolResult(
            content=[types.TextContent(type="text", text=json.dumps(payload))]
        )
    try:
        actor = User.objects.get(pk=int(actor_id))
    except (User.DoesNotExist, TypeError, ValueError):
        payload = {"status": "error", "message": "Unknown actor_user_id"}
        return types.CallToolResult(
            content=[types.TextContent(type="text", text=json.dumps(payload))]
        )
    result = operations.invoke_tool(
        actor=actor, name=params.name, arguments=arguments
    )
    return types.CallToolResult(
        content=[
            types.TextContent(type="text", text=json.dumps(result, default=str))
        ]
    )


server = Server(
    "ticket-desk-tools",
    on_list_tools=_list_tools,
    on_call_tool=_call_tool,
)


async def run_stdio_server():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )