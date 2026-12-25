import csv
import io

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from ticket.export import CSV_COLUMNS, build_tickets_csv
from ticket.models import Ticket, User, UserRole

EXPORT_URL = "/api/ticket/tickets/export/"


@pytest.fixture
def api_client():
    return APIClient()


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


def _parse_csv(content):
    return list(csv.DictReader(io.StringIO(content)))


def _assert_envelope(body, *, success):
    assert set(body.keys()) == {"success", "data", "message", "errors"}
    assert body["success"] is success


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
        assert rows[0]["title"] == "Export me"
        assert rows[0]["assignedToId"] == str(user_b.id)
        assert rows[0]["createdByEmail"] == "user.a@example.com"

    def test_empty_queryset_returns_header_only(self):
        content = build_tickets_csv(Ticket.objects.none())
        rows = _parse_csv(content)
        assert rows == []


@pytest.mark.django_db
class TestExportTicketsApi:
    def test_export_returns_only_self_generated_tickets(
        self, api_client, user_a, user_b
    ):
        Ticket.objects.create(title="A ticket", created_by=user_a)
        Ticket.objects.create(title="B ticket", created_by=user_b)

        response = api_client.get(EXPORT_URL, {"createdBy": user_a.id})

        assert response.status_code == status.HTTP_200_OK
        assert "text/csv" in response["Content-Type"]
        assert (
            response["Content-Disposition"]
            == f'attachment; filename="tickets-created-by-{user_a.id}.csv"'
        )
        rows = _parse_csv(response.content.decode("utf-8"))
        assert len(rows) == 1
        assert rows[0]["title"] == "A ticket"

    def test_export_missing_created_by_returns_400(self, api_client):
        response = api_client.get(EXPORT_URL)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        body = response.json()
        _assert_envelope(body, success=False)
        assert "createdBy" in body["errors"]

    def test_export_invalid_created_by_returns_400(self, api_client):
        response = api_client.get(EXPORT_URL, {"createdBy": "abc"})

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        body = response.json()
        _assert_envelope(body, success=False)
        assert "createdBy" in body["errors"]

    def test_export_unknown_user_returns_404(self, api_client):
        response = api_client.get(EXPORT_URL, {"createdBy": 9999})

        assert response.status_code == status.HTTP_404_NOT_FOUND
        body = response.json()
        _assert_envelope(body, success=False)
        assert body["message"] == "User not found."

    def test_export_user_with_no_tickets_returns_header_only(self, api_client, user_a):
        response = api_client.get(EXPORT_URL, {"createdBy": user_a.id})

        assert response.status_code == status.HTTP_200_OK
        rows = _parse_csv(response.content.decode("utf-8"))
        assert rows == []

    def test_export_accepts_created_by_snake_case(self, api_client, user_a):
        Ticket.objects.create(title="Snake case", created_by=user_a)

        response = api_client.get(EXPORT_URL, {"created_by": user_a.id})

        assert response.status_code == status.HTTP_200_OK
        rows = _parse_csv(response.content.decode("utf-8"))
        assert len(rows) == 1
        assert rows[0]["title"] == "Snake case"
