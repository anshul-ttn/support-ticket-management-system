import pytest
from rest_framework import status
from rest_framework.test import APIClient

from ticket.models import Comment, Ticket, User, UserRole

TICKETS_URL = "/api/ticket/tickets/"


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def creator(db):
    return User.objects.create(
        name="Creator",
        email="creator@example.com",
        role=UserRole.AGENT,
    )


@pytest.fixture
def ticket(creator):
    return Ticket.objects.create(
        title="Broken login",
        description="Users cannot sign in",
        created_by=creator,
    )


def _comments_url(ticket_id):
    return f"{TICKETS_URL}{ticket_id}/comments/"


def _assert_envelope(body, *, success):
    assert set(body.keys()) == {"success", "data", "message", "errors"}
    assert body["success"] is success
    assert body["message"] is None if success else body["message"]
    assert body["errors"] is None if success else body["errors"] is not None


@pytest.mark.django_db
class TestCreateComment:
    def test_create_comment_returns_201_with_envelope_and_camel_case(
        self, api_client, ticket, creator
    ):
        response = api_client.post(
            _comments_url(ticket.id),
            {"message": "Looking into this", "createdBy": creator.id},
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        body = response.json()
        _assert_envelope(body, success=True)
        data = body["data"]
        assert data["message"] == "Looking into this"
        assert data["ticketId"] == ticket.id
        assert data["createdBy"]["id"] == creator.id
        assert data["createdBy"]["email"] == "creator@example.com"
        assert "createdAt" in data
        assert Comment.objects.filter(id=data["id"]).exists()

    def test_create_persists_and_appears_in_list(self, api_client, ticket, creator):
        create_response = api_client.post(
            _comments_url(ticket.id),
            {"message": "First note", "createdBy": creator.id},
            format="json",
        )
        comment_id = create_response.json()["data"]["id"]

        list_response = api_client.get(_comments_url(ticket.id))
        assert list_response.status_code == status.HTTP_200_OK
        comments = list_response.json()["data"]
        assert len(comments) == 1
        assert comments[0]["id"] == comment_id
        assert comments[0]["message"] == "First note"

    def test_create_requires_message(self, api_client, ticket, creator):
        response = api_client.post(
            _comments_url(ticket.id),
            {"createdBy": creator.id},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        body = response.json()
        _assert_envelope(body, success=False)
        assert "message" in body["errors"]

    def test_create_rejects_blank_message(self, api_client, ticket, creator):
        response = api_client.post(
            _comments_url(ticket.id),
            {"message": "   ", "createdBy": creator.id},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        body = response.json()
        _assert_envelope(body, success=False)
        assert "message" in body["errors"]

    def test_create_rejects_invalid_created_by(self, api_client, ticket):
        response = api_client.post(
            _comments_url(ticket.id),
            {"message": "Note", "createdBy": 9999},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        body = response.json()
        _assert_envelope(body, success=False)
        assert "createdBy" in body["errors"]

    def test_create_rejects_ticket_in_body(self, api_client, ticket, creator):
        response = api_client.post(
            _comments_url(ticket.id),
            {
                "message": "Note",
                "createdBy": creator.id,
                "ticketId": 9999,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        body = response.json()
        _assert_envelope(body, success=False)
        assert "ticket" in body["errors"]

    def test_create_unknown_ticket_returns_404(self, api_client, creator):
        response = api_client.post(
            _comments_url(9999),
            {"message": "Note", "createdBy": creator.id},
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        body = response.json()
        _assert_envelope(body, success=False)


@pytest.mark.django_db
class TestListComments:
    def test_list_returns_chronological_comments(self, api_client, ticket, creator):
        Comment.objects.create(
            ticket=ticket,
            message="First",
            created_by=creator,
        )
        Comment.objects.create(
            ticket=ticket,
            message="Second",
            created_by=creator,
        )

        response = api_client.get(_comments_url(ticket.id))

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        _assert_envelope(body, success=True)
        messages = [item["message"] for item in body["data"]]
        assert messages == ["First", "Second"]

    def test_list_unknown_ticket_returns_404(self, api_client):
        response = api_client.get(_comments_url(9999))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        body = response.json()
        _assert_envelope(body, success=False)
