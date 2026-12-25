from ticket.models import TicketStatus


class TicketStatusTransitionError(ValueError):
    """Raised when a ticket status transition is not allowed."""


ALLOWED_STATUS_TRANSITIONS = {
    TicketStatus.OPEN: {TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED},
    TicketStatus.IN_PROGRESS: {TicketStatus.RESOLVED, TicketStatus.CANCELLED},
    TicketStatus.RESOLVED: {TicketStatus.CLOSED},
    TicketStatus.CLOSED: set(),
    TicketStatus.CANCELLED: set(),
}


def validate_status_transition(current: str, new: str) -> None:
    if current == new:
        return

    allowed = ALLOWED_STATUS_TRANSITIONS.get(current, set())
    if new not in allowed:
        raise TicketStatusTransitionError(
            f"Cannot transition ticket status from '{current}' to '{new}'."
        )
