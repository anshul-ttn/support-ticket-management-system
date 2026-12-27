"""DRF permissions for ticket routes."""

from rest_framework.permissions import BasePermission


class HasActorUser(BasePermission):
    def has_permission(self, request, view):
        return getattr(request, "actor", None) is not None