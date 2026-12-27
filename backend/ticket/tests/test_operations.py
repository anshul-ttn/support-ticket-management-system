import pytest

from ticket import operations
from ticket.models import Ticket, User, UserRole


@pytest.mark.django_db
def test_create_requires_confirmation(creator):
    result = operations.create_ticket(
        actor=creator,
        title="New issue",
        user_confirmed=False,
    )
    assert result["status"] == operations.CONFIRMATION_STATUS
    assert "similar_tickets" in result
    assert Ticket.objects.filter(title="New issue").count() == 0


@pytest.mark.django_db
def test_create_commits_when_confirmed(creator):
    result = operations.create_ticket(
        actor=creator,
        title="Confirmed issue",
        user_confirmed=True,
    )
    assert result["status"] == operations.SUCCESS_STATUS
    assert Ticket.objects.filter(title="Confirmed issue").exists()


@pytest.mark.django_db
def test_get_visible_ticket_hides_foreign(creator):
    other = User.objects.create(
        name="Other",
        email="o@example.com",
        role=UserRole.AGENT,
    )
    ticket = Ticket.objects.create(title="Hidden", created_by=other)
    result = operations.get_ticket_details(actor=creator, ticket_id=ticket.id)
    assert result["status"] == operations.ERROR_STATUS