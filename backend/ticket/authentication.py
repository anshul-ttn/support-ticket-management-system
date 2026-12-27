"""Resolve demo actor identity from X-Actor-User-Id header."""

from django.utils.translation import gettext_lazy as _
from rest_framework import authentication, exceptions

from ticket.models import User


class ActorUser:
    """Lightweight principal attached to request.actor."""

    def __init__(self, user: User):
        self.user = user

    @property
    def is_authenticated(self):
        return True

    @property
    def pk(self):
        return self.user.pk


class ActorUserAuthentication(authentication.BaseAuthentication):
    """
    Tickets require X-Actor-User-Id. Assistant chat uses actorUserId in JSON.
    Endpoints can set authentication_classes = [] to skip.
    """

    www_authenticate_header = "X-Actor-User-Id"

    def authenticate(self, request):
        if getattr(request, "actor", None):
            return (ActorUser(request.actor), None)

        raw = request.META.get("HTTP_X_ACTOR_USER_ID")
        if not raw:
            raise exceptions.AuthenticationFailed(
                _("Missing X-Actor-User-Id header.")
            )
        try:
            user_id = int(raw)
        except (TypeError, ValueError) as exc:
            raise exceptions.AuthenticationFailed(
                _("Invalid X-Actor-User-Id header.")
            ) from exc
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist as exc:
            raise exceptions.AuthenticationFailed(
                _("Unknown actor user id.")
            ) from exc
        request.actor = user
        return (ActorUser(user), None)