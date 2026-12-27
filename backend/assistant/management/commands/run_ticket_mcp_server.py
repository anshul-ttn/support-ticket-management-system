import asyncio

from django.core.management.base import BaseCommand

from assistant.mcp.server import run_stdio_server


class Command(BaseCommand):
    help = "Run MCP stdio server for ticket tools (Cursor / external clients)."

    def handle(self, *args, **options):
        asyncio.run(run_stdio_server())