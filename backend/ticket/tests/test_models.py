import pytest
from django.db import IntegrityError

from ticket.models import Comment, Ticket, TicketPriority, TicketStatus, User, UserRole


@pytest.fixture
def user(db):
    return User.objects.create(
        name="Test User",
        email="test.user@example.com",
        role=UserRole.AGENT,
    )


@pytest.fixture
def assignee(db):
    return User.objects.create(
        name="Assignee",
        email="assignee@example.com",
        role=UserRole.AGENT,
    )


@pytest.fixture
def ticket(user):
    return Ticket.objects.create(
        title="Test ticket",
        description="Something broke",
        created_by=user,
    )


@pytest.mark.django_db
class TestUser:
    def test_str_returns_name(self, user):
        assert str(user) == "Test User"

    def test_email_must_be_unique(self, user):
        with pytest.raises(IntegrityError):
            User.objects.create(
                name="Duplicate",
                email=user.email,
                role=UserRole.ADMIN,
            )

    def test_role_choices(self, user):
        assert user.role == UserRole.AGENT


@pytest.mark.django_db
class TestTicket:
    def test_defaults(self, ticket):
        assert ticket.status == TicketStatus.OPEN
        assert ticket.priority == TicketPriority.MEDIUM
        assert ticket.assigned_to is None

    def test_assigned_to_optional(self, ticket, assignee):
        ticket.assigned_to = assignee
        ticket.save()
        ticket.refresh_from_db()
        assert ticket.assigned_to == assignee

    def test_created_by_required(self):
        with pytest.raises(IntegrityError):
            Ticket.objects.create(title="No creator")


@pytest.mark.django_db
class TestComment:
    def test_cascade_delete_with_ticket(self, ticket, user):
        comment = Comment.objects.create(
            ticket=ticket,
            message="Looking into this",
            created_by=user,
        )
        comment_id = comment.id
        ticket.delete()
        assert not Comment.objects.filter(id=comment_id).exists()

    def test_created_by_protect(self, ticket, user):
        Comment.objects.create(
            ticket=ticket,
            message="Note",
            created_by=user,
        )
        with pytest.raises(IntegrityError):
            user.delete()
