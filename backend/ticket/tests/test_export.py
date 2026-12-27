import csv
import io

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from ticket.export import CSV_COLUMNS, build_tickets_csv
from ticket.models import Ticket, User, UserRole

EXPORT_URL = "/api/ticket/tickets/export/"


@pytest.fixture
def user_a(db):
    return User.objects.create(
        name="User A",
        email="user.a@example.com",
        role=UserRole.AGENT,
    )


@pytest.fixture
def user_b(db):
    return User.objects.create(
        name="User B",
        email="user.b@example.com",
        role=UserRole.AGENT,
    )


@pytest.fixture
def user_a_client(user_a):
    client = APIClient()
    client.credentials(HTTP_X_ACTOR_USER_ID=str(user_a.id))
    return client


def _parse_csv(content):
    return list(csv.DictReader(io.StringIO(content)))


@pytest.mark.django_db
class TestBuildTicketsCsv:
    def test_builds_header_and_rows(self, user_a, user_b):
        ticket = Ticket.objects.create(
            title="Export me",
            description="Details",
            created_by=user_a,
            assigned_to=user_b,
        )

        content = build_tickets_csv(
            Ticket.objects.filter(created_by=user_a).select_related(
                "assigned_to", "created_by"
            )
        )
        rows = _parse_csv(content)

        assert list(rows[0].keys()) == CSV_COLUMNS
        assert rows[0]["id"] == str(ticket.id)


@pytest.mark.django_db
class TestExportTicketsApi:
    def test_export_returns_only_self_generated_tickets(
        self, user_a_client, user_a, user_b
    ):
        Ticket.objects.create(title="A ticket", created_by=user_a)
        Ticket.objects.create(title="B ticket", created_by=user_b)

        response = user_a_client.get(EXPORT_URL, {"createdBy": user_a.id})

        assert response.status_code == status.HTTP_200_OK
        rows = _parse_csv(response.content.decode("utf-8"))
        assert len(rows) == 1
        assert rows[0]["title"] == "A ticket"

    def test_export_missing_created_by_returns_400(self, user_a_client):
        response = user_a_client.get(EXPORT_URL)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_export_unknown_user_returns_404(self, user_a_client):
        response = user_a_client.get(EXPORT_URL, {"createdBy": 9999})
        assert response.status_code == status.HTTP_404_NOT_FOUND