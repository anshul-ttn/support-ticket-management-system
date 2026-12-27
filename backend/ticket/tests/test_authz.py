import pytest
from rest_framework import status

from ticket.models import Ticket, User, UserRole

TICKETS_URL = "/api/ticket/tickets/"


@pytest.mark.django_db
def test_agent_cannot_see_other_agents_ticket(api_client, creator):
    other = User.objects.create(
        name="Other",
        email="other@example.com",
        role=UserRole.AGENT,
    )
    ticket = Ticket.objects.create(title="Private", created_by=other)

    api_client.credentials(HTTP_X_ACTOR_USER_ID=str(creator.id))
    response = api_client.get(f"{TICKETS_URL}{ticket.id}/")
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_manager_sees_all_tickets(manager_client, creator):
    ticket = Ticket.objects.create(title="Any", created_by=creator)
    response = manager_client.get(f"{TICKETS_URL}{ticket.id}/")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["data"]["id"] == ticket.id