"""Helpers for returning the standard API success envelope explicitly."""

from rest_framework.response import Response


def api_success(data=None, message=None, status=200, **kwargs):
    """Return a Response already shaped as the success envelope.

    Prefer returning plain ``Response(serializer.data)`` when no custom
    ``message`` is needed — the renderer wraps it automatically.
    """
    return Response(
        {
            "success": True,
            "data": data,
            "message": message,
            "errors": None,
        },
        status=status,
        **kwargs,
    )
