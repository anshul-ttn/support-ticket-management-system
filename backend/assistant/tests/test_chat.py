from unittest.mock import patch

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from ticket.models import User, UserRole


@pytest.fixture
def agent(db):
    return User.objects.create(
        name="Agent",
        email="agent@example.com",
        role=UserRole.AGENT,
    )


@pytest.mark.django_db
@patch("assistant.views.run_assistant_turn")
def test_chat_returns_envelope_shape(mock_turn, agent):
    mock_turn.return_value = {
        "reply": "Hello",
        "knowledge_sources": [],
        "tools_invoked": [],
        "turn_plan": {"needs_rag": True},
        "route_source": "heuristic",
    }
    client = APIClient()
    response = client.post(
        "/api/assistant/chat/",
        {"query": "Hi", "actorUserId": agent.id},
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["success"] is True
    assert body["data"]["reply"] == "Hello"
    assert "contextUsed" in body["data"]