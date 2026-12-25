import pytest
from rest_framework import status
from rest_framework.test import APIClient

from ticket.models import User, UserRole

USERS_URL = "/api/ticket/users/"


@pytest.fixture
def api_client():
    return APIClient()


def _assert_envelope(body, *, success):
    assert set(body.keys()) == {"success", "data", "message", "errors"}
    assert body["success"] is success
    assert body["message"] is None if success else body["message"]
    assert body["errors"] is None if success else body["errors"] is not None


@pytest.mark.django_db
class TestListUsers:
    def test_list_returns_all_users_with_envelope_and_camel_case(self, api_client):
        User.objects.create(
            name="Alex Agent",
            email="alex@example.com",
            role=UserRole.AGENT,
        )
        User.objects.create(
            name="Pat Admin",
            email="pat@example.com",
            role=UserRole.ADMIN,
        )

        response = api_client.get(USERS_URL)

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        _assert_envelope(body, success=True)
        assert isinstance(body["data"], list)
        assert len(body["data"]) == 2

        names = {user["name"] for user in body["data"]}
        assert names == {"Alex Agent", "Pat Admin"}

        first = body["data"][0]
        assert set(first.keys()) == {"id", "name", "email", "role"}
        assert "email" in first

    def test_list_ordered_by_name(self, api_client):
        User.objects.create(name="Zoe", email="zoe@example.com", role=UserRole.AGENT)
        User.objects.create(name="Amy", email="amy@example.com", role=UserRole.AGENT)

        response = api_client.get(USERS_URL)

        names = [user["name"] for user in response.json()["data"]]
        assert names == ["Amy", "Zoe"]

    def test_list_empty(self, api_client):
        response = api_client.get(USERS_URL)

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        _assert_envelope(body, success=True)
        assert body["data"] == []
