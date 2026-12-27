import pytest
from rest_framework.test import APIClient

ACTOR_HEADER = "HTTP_X_ACTOR_USER_ID"


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def creator(db):
    from ticket.models import User, UserRole

    return User.objects.create(
        name="Creator",
        email="creator@example.com",
        role=UserRole.AGENT,
    )


@pytest.fixture
def manager(db):
    from ticket.models import User, UserRole

    return User.objects.create(
        name="Manager",
        email="manager@example.com",
        role=UserRole.MANAGER,
    )


def auth_client(api_client, user):
    api_client.credentials(**{ACTOR_HEADER.replace("HTTP_", "").replace("_", "-"): str(user.id)})
    return api_client


@pytest.fixture
def actor_client(api_client, creator):
    """Ticket requests as creator (agent)."""
    api_client.credentials(HTTP_X_ACTOR_USER_ID=str(creator.id))
    return api_client


@pytest.fixture
def manager_client(api_client, manager):
    api_client.credentials(HTTP_X_ACTOR_USER_ID=str(manager.id))
    return api_client