from django.core.management.base import BaseCommand

from ticket.seed_data import seed_demo_data


class Command(BaseCommand):
    help = "Seed sample users, tickets, and comments for local development."

    def handle(self, *args, **options):
        result = seed_demo_data()
        self.stdout.write(
            self.style.SUCCESS(
                "Seed complete: "
                f"{result['users_created']}/{result['users_total']} users created, "
                f"{result['tickets_created']}/{result['tickets_total']} tickets created, "
                f"{result['comments_created']} comments created."
            )
        )
