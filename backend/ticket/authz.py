"""Ticket visibility and permission checks for the acting user."""

from django.db.models import Q, QuerySet
from rest_framework.exceptions import NotFound, PermissionDenied

from ticket.models import Ticket, User, UserRole


def is_elevated(actor: User) -> bool:
    return actor.role in (UserRole.MANAGER, UserRole.ADMIN)


def tickets_visible_to(actor: User) -> QuerySet[Ticket]:
    if is_elevated(actor):
        return Ticket.objects.all()
    return Ticket.objects.filter(
        Q(created_by=actor) | Q(assigned_to=actor)
    ).distinct()


def get_visible_ticket(actor: User, ticket_id: int) -> Ticket:
    try:
        ticket = Ticket.objects.select_related("assigned_to", "created_by").get(
            pk=ticket_id
        )
    except Ticket.DoesNotExist as exc:
        raise NotFound(detail="Ticket not found.") from exc
    if not tickets_visible_to(actor).filter(pk=ticket_id).exists():
        raise NotFound(detail="Ticket not found.")
    return ticket


def assert_can_view(actor: User, ticket: Ticket) -> None:
    if not tickets_visible_to(actor).filter(pk=ticket.pk).exists():
        raise NotFound(detail="Ticket not found.")


def assert_can_comment(actor: User, ticket: Ticket) -> None:
    assert_can_view(actor, ticket)


def assert_can_update_status(actor: User, ticket: Ticket) -> None:
    assert_can_view(actor, ticket)


def assert_can_patch_fields(actor: User, ticket: Ticket) -> None:
    if is_elevated(actor):
        return
    if ticket.created_by_id == actor.id or ticket.assigned_to_id == actor.id:
        return
    raise PermissionDenied(detail="You do not have permission to update this ticket.")


def assert_export_actor(actor: User, created_by_id: int) -> None:
    if actor.id != created_by_id:
        raise PermissionDenied(
            detail="Export is only allowed for tickets you created."
        )