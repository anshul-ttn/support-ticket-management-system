from ticket import operations
from ticket.models import User


def invoke_tool(*, actor: User, name: str, arguments: dict) -> dict:
    return operations.invoke_tool(actor=actor, name=name, arguments=arguments)