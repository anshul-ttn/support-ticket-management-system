"""API response renderers: envelope + camelCase JSON."""

from djangorestframework_camel_case.render import CamelCaseJSONRenderer

ENVELOPE_KEYS = frozenset({"success", "data", "message", "errors"})


def is_enveloped(data) -> bool:
    return isinstance(data, dict) and ENVELOPE_KEYS.issubset(data.keys())


class EnvelopeCamelCaseJSONRenderer(CamelCaseJSONRenderer):
    """Wrap successful payloads in the standard envelope, then camelCase keys."""

    def render(self, data, accepted_media_type=None, renderer_context=None):
        renderer_context = renderer_context or {}
        response = renderer_context.get("response")

        if response is not None and response.status_code == 204:
            return super().render(None, accepted_media_type, renderer_context)

        if not is_enveloped(data):
            data = {
                "success": True,
                "data": data,
                "message": None,
                "errors": None,
            }

        return super().render(data, accepted_media_type, renderer_context)
