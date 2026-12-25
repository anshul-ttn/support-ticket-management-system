"""Idempotent demo data for local development."""

from ticket.models import (
    Comment,
    Ticket,
    TicketPriority,
    TicketStatus,
    User,
    UserRole,
)

SEED_USERS = [
    {"name": "Alex Agent", "email": "alex.agent@example.com", "role": UserRole.AGENT},
    {"name": "Sam Agent", "email": "sam.agent@example.com", "role": UserRole.AGENT},
    {"name": "Pat Admin", "email": "pat.admin@example.com", "role": UserRole.ADMIN},
    {"name": "Morgan Manager", "email": "morgan.manager@example.com", "role": UserRole.MANAGER},
]

# Titles are stable keys for get_or_create (do not rename casually).
SEED_TICKETS = [
    {
        "title": "[Demo] Cannot reset password",
        "description": "Customer reports the reset-password link returns 404.",
        "priority": TicketPriority.HIGH,
        "status": TicketStatus.OPEN,
        "created_by_email": "alex.agent@example.com",
        "assigned_to_email": "sam.agent@example.com",
        "comments": [
            {
                "message": "Reproduced on staging. Checking auth service routes.",
                "created_by_email": "sam.agent@example.com",
            },
            {
                "message": "Likely missing rewrite after the last deploy.",
                "created_by_email": "alex.agent@example.com",
            },
        ],
    },
    {
        "title": "[Demo] Billing invoice mismatch",
        "description": "Invoice total does not match the order summary in the portal.",
        "priority": TicketPriority.MEDIUM,
        "status": TicketStatus.IN_PROGRESS,
        "created_by_email": "morgan.manager@example.com",
        "assigned_to_email": "alex.agent@example.com",
        "comments": [
            {
                "message": "Pulled the ledger export; tax line looks off by $12.",
                "created_by_email": "alex.agent@example.com",
            },
        ],
    },
    {
        "title": "[Demo] Feature request: dark mode",
        "description": "Agent desk would be easier on eyes during night shifts.",
        "priority": TicketPriority.LOW,
        "status": TicketStatus.OPEN,
        "created_by_email": "pat.admin@example.com",
        "assigned_to_email": None,
        "comments": [],
    },
    {
        "title": "[Demo] Email bounce on outbound notices",
        "description": "Support notice emails bounced for two customers yesterday.",
        "priority": TicketPriority.MEDIUM,
        "status": TicketStatus.RESOLVED,
        "created_by_email": "sam.agent@example.com",
        "assigned_to_email": "alex.agent@example.com",
        "comments": [
            {
                "message": "SPF record was missing after DNS cutover. Fixed and verified.",
                "created_by_email": "alex.agent@example.com",
            },
        ],
    },
]


def seed_demo_data():
    """
    Create sample users, tickets, and comments if missing.

    Safe to call repeatedly: users keyed by email, tickets by title,
    comments only when the ticket has none yet.
    """
    users_created = 0
    users_by_email = {}
    for user_data in SEED_USERS:
        user, created = User.objects.get_or_create(
            email=user_data["email"],
            defaults={
                "name": user_data["name"],
                "role": user_data["role"],
            },
        )
        users_by_email[user.email] = user
        if created:
            users_created += 1

    tickets_created = 0
    comments_created = 0
    for ticket_data in SEED_TICKETS:
        assigned_email = ticket_data["assigned_to_email"]
        ticket, created = Ticket.objects.get_or_create(
            title=ticket_data["title"],
            defaults={
                "description": ticket_data["description"],
                "priority": ticket_data["priority"],
                "status": ticket_data["status"],
                "created_by": users_by_email[ticket_data["created_by_email"]],
                "assigned_to": (
                    users_by_email[assigned_email] if assigned_email else None
                ),
            },
        )
        if created:
            tickets_created += 1

        if ticket_data["comments"] and not ticket.comments.exists():
            for comment_data in ticket_data["comments"]:
                Comment.objects.create(
                    ticket=ticket,
                    message=comment_data["message"],
                    created_by=users_by_email[comment_data["created_by_email"]],
                )
                comments_created += 1

    return {
        "users_created": users_created,
        "users_total": len(SEED_USERS),
        "tickets_created": tickets_created,
        "tickets_total": len(SEED_TICKETS),
        "comments_created": comments_created,
    }
