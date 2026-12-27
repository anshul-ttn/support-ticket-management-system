import json

import pytest

from ticket import operations
from ticket.models import Ticket, User, UserRole


@pytest.mark.django_db
def test_invoke_tool_get_details(agent_fixture):
    agent, ticket = agent_fixture
    result = operations.invoke_tool(
        actor=agent,
        name="get_ticket_details",
        arguments={"ticket_id": ticket.id},
    )
    assert result["status"] == "success"
    assert result["data"]["id"] == ticket.id


@pytest.fixture
def agent_fixture(db):
    agent = User.objects.create(
        name="A",
        email="a@example.com",
        role=UserRole.AGENT,
    )
    ticket = Ticket.objects.create(title="T1", created_by=agent)
    return agent, ticket


@pytest.mark.django_db
def test_mcp_call_requires_actor_user_id():
    import asyncio

    import mcp.types as types
    from assistant.mcp.server import _call_tool

    async def run():
        params = types.CallToolRequestParams(
            name="get_ticket_details",
            arguments={"ticket_id": 1},
        )
        result = await _call_tool(None, params)
        payload = json.loads(result.content[0].text)
        assert payload["status"] == "error"

    asyncio.run(run())