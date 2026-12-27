import pytest
from rest_framework import status

from ticket.models import Comment, Ticket, User, UserRole

TICKETS_URL = "/api/ticket/tickets/"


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
        self, actor_client, ticket, creator
    ):
        response = actor_client.post(
            _comments_url(ticket.id),
            {
                "message": "Looking into this",
                "createdBy": creator.id,
                "userConfirmed": True,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        body = response.json()
        _assert_envelope(body, success=True)
        data = body["data"]
        assert data["message"] == "Looking into this"
        assert data["ticketId"] == ticket.id
        assert data["createdBy"]["id"] == creator.id
        assert Comment.objects.filter(id=data["id"]).exists()

    def test_create_persists_and_appears_in_list(self, actor_client, ticket, creator):
        actor_client.post(
            _comments_url(ticket.id),
            {
                "message": "First note",
                "createdBy": creator.id,
                "userConfirmed": True,
            },
            format="json",
        )

        list_response = actor_client.get(_comments_url(ticket.id))
        assert list_response.status_code == status.HTTP_200_OK
        assert len(list_response.json()["data"]) == 1

    def test_create_requires_message(self, actor_client, ticket, creator):
        response = actor_client.post(
            _comments_url(ticket.id),
            {"createdBy": creator.id, "userConfirmed": True},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_rejects_invalid_created_by(self, actor_client, ticket):
        response = actor_client.post(
            _comments_url(ticket.id),
            {"message": "Note", "createdBy": 9999, "userConfirmed": True},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_unknown_ticket_returns_404(self, actor_client, creator):
        response = actor_client.post(
            _comments_url(9999),
            {"message": "Note", "createdBy": creator.id, "userConfirmed": True},
            format="json",
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
class TestListComments:
    def test_list_returns_chronological_comments(self, actor_client, ticket, creator):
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

        response = actor_client.get(_comments_url(ticket.id))
        assert response.status_code == status.HTTP_200_OK
        messages = [item["message"] for item in response.json()["data"]]
        assert messages == ["First", "Second"]