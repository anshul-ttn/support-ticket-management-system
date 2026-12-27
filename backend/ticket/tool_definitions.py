"""Shared tool schemas for Gemini function calling and MCP."""

GEMINI_TOOL_DECLARATIONS = [
    {
        "name": "get_ticket_details",
        "description": "Get live ticket details including status and comments.",
        "parameters": {
            "type": "object",
            "properties": {
                "ticket_id": {"type": "integer", "description": "Ticket primary key."},
            },
            "required": ["ticket_id"],
        },
    },
    {
        "name": "search_tickets",
        "description": "Search tickets visible to the actor by title or description.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search text."},
                "limit": {
                    "type": "integer",
                    "description": "Max results (default 20).",
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "create_ticket",
        "description": "Create a new ticket. Requires user_confirmed after showing summary.",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "description": {"type": "string"},
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high"],
                },
                "user_confirmed": {
                    "type": "boolean",
                    "description": "True only after explicit user approval.",
                },
            },
            "required": ["title", "user_confirmed"],
        },
    },
    {
        "name": "add_ticket_comment",
        "description": "Add a public comment to a ticket.",
        "parameters": {
            "type": "object",
            "properties": {
                "ticket_id": {"type": "integer"},
                "comment": {"type": "string"},
                "user_confirmed": {"type": "boolean"},
            },
            "required": ["ticket_id", "comment", "user_confirmed"],
        },
    },
    {
        "name": "update_ticket_status",
        "description": "Change ticket status following workflow rules.",
        "parameters": {
            "type": "object",
            "properties": {
                "ticket_id": {"type": "integer"},
                "status": {
                    "type": "string",
                    "enum": [
                        "open",
                        "in_progress",
                        "resolved",
                        "closed",
                        "cancelled",
                    ],
                },
                "user_confirmed": {"type": "boolean"},
            },
            "required": ["ticket_id", "status", "user_confirmed"],
        },
    },
]

MCP_TOOL_NAMES = [d["name"] for d in GEMINI_TOOL_DECLARATIONS]