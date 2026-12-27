import pytest
from rest_framework import status
from ticket.models import Ticket, TicketPriority, TicketStatus, User, UserRole

TICKETS_URL = "/api/ticket/tickets/"


@pytest.fixture
def creator(db):
    return User.objects.create(
        name="Creator",
        email="creator@example.com",
        role=UserRole.AGENT,
    )


@pytest.fixture
def assignee(db):
    return User.objects.create(
        name="Assignee",
        email="assignee@example.com",
        role=UserRole.AGENT,
    )


@pytest.fixture
def ticket(creator):
    return Ticket.objects.create(
        title="Broken login",
        description="Users cannot sign in",
        created_by=creator,
    )


def _assert_envelope(body, *, success):
    assert set(body.keys()) == {"success", "data", "message", "errors"}
    assert body["success"] is success
    assert body["message"] is None if success else body["message"]
    assert body["errors"] is None if success else body["errors"] is not None


@pytest.mark.django_db
class TestCreateTicket:
    def test_create_ticket_returns_201_with_envelope_and_camel_case(
        self, actor_client, creator, assignee
    ):
        response = actor_client.post(
            TICKETS_URL,
            {
                "title": "New issue",
                "description": "Details here",
                "priority": "high",
                "assignedTo": assignee.id,
                "createdBy": creator.id,
                "userConfirmed": True,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        body = response.json()
        _assert_envelope(body, success=True)
        data = body["data"]
        assert data["title"] == "New issue"
        assert data["description"] == "Details here"
        assert data["priority"] == TicketPriority.HIGH
        assert data["status"] == TicketStatus.OPEN
        assert data["assignedTo"]["id"] == assignee.id
        assert data["createdBy"]["id"] == creator.id
        assert "createdAt" in data
        assert "updatedAt" in data

    def test_create_requires_title(self, actor_client, creator):
        response = actor_client.post(
            TICKETS_URL,
            {"createdBy": creator.id},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        body = response.json()
        _assert_envelope(body, success=False)
        assert "title" in body["errors"]

    def test_create_rejects_invalid_created_by(self, actor_client):
        response = actor_client.post(
            TICKETS_URL,
            {"title": "Test", "createdBy": 9999},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        body = response.json()
        _assert_envelope(body, success=False)
        assert "createdBy" in body["errors"]

    def test_create_rejects_status_field(self, actor_client, creator):
        response = actor_client.post(
            TICKETS_URL,
            {
                "title": "Test",
                "createdBy": creator.id,
                "status": TicketStatus.CLOSED,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        body = response.json()
        _assert_envelope(body, success=False)
        assert "status" in body["errors"]


@pytest.mark.django_db
class TestListTickets:
    def test_list_returns_enveloped_array(self, actor_client, ticket):
        response = actor_client.get(TICKETS_URL)

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        _assert_envelope(body, success=True)
        assert isinstance(body["data"], list)
        assert len(body["data"]) == 1
        assert body["data"][0]["id"] == ticket.id
        assert body["data"][0]["createdBy"]["email"] == "creator@example.com"


@pytest.mark.django_db
class TestRetrieveTicket:
    def test_retrieve_returns_ticket_detail(self, actor_client, ticket):
        response = actor_client.get(f"{TICKETS_URL}{ticket.id}/")

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        _assert_envelope(body, success=True)
        assert body["data"]["id"] == ticket.id
        assert body["data"]["title"] == ticket.title

    def test_retrieve_missing_ticket_returns_404(self, actor_client):
        response = actor_client.get(f"{TICKETS_URL}9999/")

        assert response.status_code == status.HTTP_404_NOT_FOUND
        body = response.json()
        _assert_envelope(body, success=False)


@pytest.mark.django_db
class TestUpdateTicket:
    def test_patch_updates_fields(self, actor_client, ticket, assignee):
        response = actor_client.patch(
            f"{TICKETS_URL}{ticket.id}/",
            {
                "title": "Updated title",
                "priority": "low",
                "assignedTo": assignee.id,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        _assert_envelope(body, success=True)
        data = body["data"]
        assert data["title"] == "Updated title"
        assert data["priority"] == TicketPriority.LOW
        assert data["assignedTo"]["id"] == assignee.id

    def test_patch_rejects_status_field(self, actor_client, ticket):
        response = actor_client.patch(
            f"{TICKETS_URL}{ticket.id}/",
            {"status": TicketStatus.IN_PROGRESS, "userConfirmed": True},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        body = response.json()
        _assert_envelope(body, success=False)
        assert "status" in body["errors"]

    def test_patch_can_clear_assignee(self, actor_client, ticket, assignee):
        ticket.assigned_to = assignee
        ticket.save()

        response = actor_client.patch(
            f"{TICKETS_URL}{ticket.id}/",
            {"assignedTo": None},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["data"]["assignedTo"] is None


@pytest.mark.django_db
class TestChangeTicketStatus:
    def test_allowed_transition(self, actor_client, ticket):
        response = actor_client.patch(
            f"{TICKETS_URL}{ticket.id}/status/",
            {"status": TicketStatus.IN_PROGRESS, "userConfirmed": True},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        _assert_envelope(body, success=True)
        assert body["data"]["status"] == TicketStatus.IN_PROGRESS

    @pytest.mark.parametrize(
        ("current", "new"),
        [
            (TicketStatus.OPEN, TicketStatus.CANCELLED),
            (TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED),
            (TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED),
            (TicketStatus.RESOLVED, TicketStatus.CLOSED),
        ],
    )
    def test_other_allowed_transitions(
        self, actor_client, creator, current, new
    ):
        ticket = Ticket.objects.create(
            title="Status flow",
            created_by=creator,
            status=current,
        )
        response = actor_client.patch(
            f"{TICKETS_URL}{ticket.id}/status/",
            {"status": new, "userConfirmed": True},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["data"]["status"] == new

    def test_disallowed_transition_returns_400(self, actor_client, ticket):
        response = actor_client.patch(
            f"{TICKETS_URL}{ticket.id}/status/",
            {"status": TicketStatus.CLOSED},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        body = response.json()
        _assert_envelope(body, success=False)
        assert "status" in body["errors"]
