"""Ticket mutations and reads shared by REST, assistant tools, and MCP."""

from __future__ import annotations

from django.db.models import Q
from rest_framework.exceptions import NotFound

from ticket import authz
from ticket.models import Comment, Ticket, TicketPriority, TicketStatus, User
from ticket.serializers import (
    CommentSerializer,
    TicketCreateSerializer,
    TicketSerializer,
)
from ticket.status import TicketStatusTransitionError

CONFIRMATION_STATUS = "confirmation_required"
SUCCESS_STATUS = "success"
ERROR_STATUS = "error"


def _ticket_payload(ticket: Ticket) -> dict:
    return TicketSerializer(ticket).data


def _similar_tickets(actor: User, title: str, limit: int = 5) -> list[dict]:
    qs = authz.tickets_visible_to(actor)
    words = [w for w in title.split() if len(w) > 2][:5]
    if not words:
        return []
    q = Q()
    for word in words:
        q |= Q(title__icontains=word) | Q(description__icontains=word)
    matches = qs.filter(q).select_related("assigned_to", "created_by")[:limit]
    return [_ticket_payload(t) for t in matches]


def get_ticket_details(*, actor: User, ticket_id: int) -> dict:
    try:
        ticket = authz.get_visible_ticket(actor, ticket_id)
    except NotFound:
        return {"status": ERROR_STATUS, "message": "Ticket not found."}
    comments = Comment.objects.filter(ticket=ticket).select_related("created_by")
    data = _ticket_payload(ticket)
    data["comments"] = CommentSerializer(comments, many=True).data
    return {"status": SUCCESS_STATUS, "data": data}


def search_tickets(*, actor: User, query: str, limit: int = 20) -> dict:
    query = (query or "").strip()
    if not query:
        return {"status": SUCCESS_STATUS, "data": []}
    limit = max(1, min(limit, 50))
    qs = authz.tickets_visible_to(actor).select_related("assigned_to", "created_by")
    qs = qs.filter(
        Q(title__icontains=query) | Q(description__icontains=query)
    ).order_by("-created_at")[:limit]
    return {
        "status": SUCCESS_STATUS,
        "data": [_ticket_payload(t) for t in qs],
    }


def create_ticket(
    *,
    actor: User,
    title: str,
    user_confirmed: bool,
    description: str = "",
    priority: str = TicketPriority.MEDIUM,
) -> dict:
    title = (title or "").strip()
    if not title:
        return {"status": ERROR_STATUS, "message": "Title is required."}

    similar = _similar_tickets(actor, title)
    if not user_confirmed:
        return {
            "status": CONFIRMATION_STATUS,
            "summary": f"Create ticket titled '{title}'?",
            "proposed_action": {
                "tool": "create_ticket",
                "title": title,
                "description": description,
                "priority": priority,
            },
            "similar_tickets": similar,
        }

    serializer = TicketCreateSerializer(
        data={
            "title": title,
            "description": description,
            "priority": priority,
            "created_by": actor.id,
        }
    )
    if not serializer.is_valid():
        return {"status": ERROR_STATUS, "errors": serializer.errors}
    ticket = serializer.save()
    return {"status": SUCCESS_STATUS, "data": _ticket_payload(ticket)}


def add_ticket_comment(
    *,
    actor: User,
    ticket_id: int,
    comment: str,
    user_confirmed: bool,
) -> dict:
    comment = (comment or "").strip()
    if not comment:
        return {"status": ERROR_STATUS, "message": "Comment cannot be blank."}
    try:
        ticket = authz.get_visible_ticket(actor, ticket_id)
    except Exception as exc:
        return {"status": ERROR_STATUS, "message": str(exc)}

    if not user_confirmed:
        return {
            "status": CONFIRMATION_STATUS,
            "summary": f"Add comment to ticket #{ticket_id}?",
            "proposed_action": {
                "tool": "add_ticket_comment",
                "ticket_id": ticket_id,
                "comment": comment,
            },
        }

    authz.assert_can_comment(actor, ticket)
    obj = Comment.objects.create(
        ticket=ticket, message=comment, created_by=actor
    )
    return {
        "status": SUCCESS_STATUS,
        "data": CommentSerializer(obj).data,
    }


def update_ticket_status(
    *,
    actor: User,
    ticket_id: int,
    status: str,
    user_confirmed: bool,
) -> dict:
    try:
        ticket = authz.get_visible_ticket(actor, ticket_id)
    except Exception as exc:
        return {"status": ERROR_STATUS, "message": str(exc)}

    if not user_confirmed:
        return {
            "status": CONFIRMATION_STATUS,
            "summary": f"Change ticket #{ticket_id} status to '{status}'?",
            "proposed_action": {
                "tool": "update_ticket_status",
                "ticket_id": ticket_id,
                "status": status,
            },
        }

    authz.assert_can_update_status(actor, ticket)
    try:
        ticket.transition_status(status)
    except TicketStatusTransitionError as exc:
        return {"status": ERROR_STATUS, "message": str(exc)}
    ticket.refresh_from_db()
    return {"status": SUCCESS_STATUS, "data": _ticket_payload(ticket)}


def invoke_tool(*, actor: User, name: str, arguments: dict) -> dict:
    arguments = dict(arguments or {})
    if name == "get_ticket_details":
        return get_ticket_details(
            actor=actor, ticket_id=int(arguments["ticket_id"])
        )
    if name == "search_tickets":
        return search_tickets(
            actor=actor,
            query=arguments.get("query", ""),
            limit=int(arguments.get("limit", 20)),
        )
    if name == "create_ticket":
        return create_ticket(
            actor=actor,
            title=arguments.get("title", ""),
            description=arguments.get("description", ""),
            priority=arguments.get("priority", TicketPriority.MEDIUM),
            user_confirmed=bool(arguments.get("user_confirmed")),
        )
    if name == "add_ticket_comment":
        return add_ticket_comment(
            actor=actor,
            ticket_id=int(arguments["ticket_id"]),
            comment=arguments.get("comment", ""),
            user_confirmed=bool(arguments.get("user_confirmed")),
        )
    if name == "update_ticket_status":
        return update_ticket_status(
            actor=actor,
            ticket_id=int(arguments["ticket_id"]),
            status=arguments.get("status", ""),
            user_confirmed=bool(arguments.get("user_confirmed")),
        )
    return {"status": ERROR_STATUS, "message": f"Unknown tool: {name}"}