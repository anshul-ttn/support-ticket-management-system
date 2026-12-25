import pytest

from ticket.models import Comment, Ticket, User
from ticket.seed_data import SEED_TICKETS, SEED_USERS, seed_demo_data


@pytest.mark.django_db
def test_seed_demo_data_creates_users_tickets_and_comments():
    result = seed_demo_data()

    assert result["users_created"] == len(SEED_USERS)
    assert result["tickets_created"] == len(SEED_TICKETS)
    assert result["comments_created"] == sum(
        len(ticket["comments"]) for ticket in SEED_TICKETS
    )
    assert User.objects.count() == len(SEED_USERS)
    assert Ticket.objects.count() == len(SEED_TICKETS)
    assert Comment.objects.count() == result["comments_created"]


@pytest.mark.django_db
def test_seed_demo_data_is_idempotent():
    first = seed_demo_data()
    second = seed_demo_data()

    assert second["users_created"] == 0
    assert second["tickets_created"] == 0
    assert second["comments_created"] == 0
    assert User.objects.count() == first["users_total"]
    assert Ticket.objects.count() == first["tickets_total"]
    assert Comment.objects.count() == first["comments_created"]
