import pytest

from ticket.models import Ticket, TicketStatus, User, UserRole
from ticket.status import (
    ALLOWED_STATUS_TRANSITIONS,
    TicketStatusTransitionError,
    validate_status_transition,
)


@pytest.mark.django_db
class TestValidateStatusTransition:
    @pytest.mark.parametrize(
        ("current", "new"),
        [
            (TicketStatus.OPEN, TicketStatus.IN_PROGRESS),
            (TicketStatus.OPEN, TicketStatus.CANCELLED),
            (TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED),
            (TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED),
            (TicketStatus.RESOLVED, TicketStatus.CLOSED),
        ],
    )
    def test_allowed_transitions(self, current, new):
        validate_status_transition(current, new)

    @pytest.mark.parametrize(
        ("current", "new"),
        [
            (TicketStatus.OPEN, TicketStatus.CLOSED),
            (TicketStatus.OPEN, TicketStatus.RESOLVED),
            (TicketStatus.IN_PROGRESS, TicketStatus.OPEN),
            (TicketStatus.RESOLVED, TicketStatus.CANCELLED),
            (TicketStatus.CLOSED, TicketStatus.OPEN),
            (TicketStatus.CANCELLED, TicketStatus.IN_PROGRESS),
        ],
    )
    def test_disallowed_transitions(self, current, new):
        with pytest.raises(TicketStatusTransitionError):
            validate_status_transition(current, new)

    def test_same_status_is_noop(self):
        validate_status_transition(TicketStatus.OPEN, TicketStatus.OPEN)

    def test_terminal_states_have_no_outgoing_transitions(self):
        assert ALLOWED_STATUS_TRANSITIONS[TicketStatus.CLOSED] == set()
        assert ALLOWED_STATUS_TRANSITIONS[TicketStatus.CANCELLED] == set()


@pytest.mark.django_db
class TestTicketTransitionStatus:
    @pytest.fixture
    def ticket(self):
        user = User.objects.create(
            name="Agent",
            email="agent@example.com",
            role=UserRole.AGENT,
        )
        return Ticket.objects.create(title="Status test", created_by=user)

    def test_transition_status_updates_ticket(self, ticket):
        ticket.transition_status(TicketStatus.IN_PROGRESS)
        ticket.refresh_from_db()
        assert ticket.status == TicketStatus.IN_PROGRESS

    def test_transition_status_rejects_invalid_move(self, ticket):
        with pytest.raises(TicketStatusTransitionError):
            ticket.transition_status(TicketStatus.CLOSED)
