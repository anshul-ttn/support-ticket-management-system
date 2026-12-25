import logging
import os
import sys

from django.apps import AppConfig

logger = logging.getLogger(__name__)


class TicketConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "ticket"

    def ready(self):
        """Auto-seed demo data when starting the local runserver (DEBUG only)."""
        from django.conf import settings

        if not settings.DEBUG:
            return
        if "runserver" not in sys.argv and "runserver_plus" not in sys.argv:
            return
        # Autoreloader parent must not seed; child has RUN_MAIN=true.
        # With --noreload there is no child, so seed in this process.
        use_reloader = "--noreload" not in sys.argv
        if use_reloader and os.environ.get("RUN_MAIN") != "true":
            return

        try:
            from django.db import connection
            from django.db.utils import OperationalError

            tables = connection.introspection.table_names()
            if "ticket_user" not in tables:
                return

            from ticket.seed_data import seed_demo_data

            result = seed_demo_data()
            logger.info(
                "Demo seed: %s users, %s tickets, %s comments created",
                result["users_created"],
                result["tickets_created"],
                result["comments_created"],
            )
        except OperationalError:
            # DB not ready yet (e.g. migrate has not run).
            return
