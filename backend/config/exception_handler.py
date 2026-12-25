"""DRF exception handler that returns the standard API error envelope."""

from rest_framework.views import exception_handler


def _extract_message(data) -> str:
    if isinstance(data, dict):
        detail = data.get("detail")
        if isinstance(detail, str):
            return detail
        if isinstance(detail, list) and detail:
            return str(detail[0])
        return "Validation failed."
    if isinstance(data, list) and data:
        return str(data[0])
    if isinstance(data, str):
        return data
    return "Request failed."


def envelope_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    response.data = {
        "success": False,
        "data": None,
        "message": _extract_message(response.data),
        "errors": response.data,
    }
    return response
