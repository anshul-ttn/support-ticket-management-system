"""Tests for the standard API envelope and camelCase contract."""

import io
import json

import pytest
from djangorestframework_camel_case.parser import CamelCaseJSONParser
from rest_framework import serializers, status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory
from rest_framework.views import APIView

from config.exception_handler import envelope_exception_handler
from config.renderers import EnvelopeCamelCaseJSONRenderer
from config.responses import api_success


class _EchoSerializer(serializers.Serializer):
    first_name = serializers.CharField()


class _EchoView(APIView):
    def get(self, request):
        return Response({"first_name": "Ada", "created_at": "2026-01-15T12:00:00Z"})

    def post(self, request):
        serializer = _EchoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_201_CREATED)


class _MessageView(APIView):
    def get(self, request):
        return api_success(data={"ok": True}, message="All good")


def _render(response):
    response.accepted_renderer = EnvelopeCamelCaseJSONRenderer()
    response.accepted_media_type = "application/json"
    response.renderer_context = {"response": response}
    response.render()
    return json.loads(response.content)


@pytest.fixture
def factory():
    return APIRequestFactory()


class TestApiContractEnvelope:
    def test_success_get_is_enveloped_and_camel_cased(self, factory):
        response = _EchoView.as_view()(factory.get("/echo/"))

        assert response.status_code == 200
        body = _render(response)
        assert body == {
            "success": True,
            "data": {
                "firstName": "Ada",
                "createdAt": "2026-01-15T12:00:00Z",
            },
            "message": None,
            "errors": None,
        }

    def test_api_success_helper_preserves_message(self, factory):
        response = _MessageView.as_view()(factory.get("/msg/"))
        body = _render(response)

        assert body["success"] is True
        assert body["message"] == "All good"
        assert body["data"] == {"ok": True}
        assert body["errors"] is None

    def test_parser_accepts_camel_case_body(self):
        parser = CamelCaseJSONParser()
        stream = io.BytesIO(json.dumps({"firstName": "Grace"}).encode("utf-8"))
        parsed = parser.parse(stream, media_type="application/json")

        assert parsed == {"first_name": "Grace"}

    def test_post_with_snake_case_after_parse_returns_camel_case(self, factory):
        request = factory.post("/echo/", {"first_name": "Grace"}, format="json")
        response = _EchoView.as_view()(request)

        assert response.status_code == 201
        body = _render(response)
        assert body["success"] is True
        assert body["data"]["firstName"] == "Grace"
        assert body["errors"] is None

    def test_validation_error_uses_error_envelope(self, factory):
        exc = ValidationError({"first_name": ["This field is required."]})
        context = {"view": _EchoView(), "request": factory.post("/echo/")}
        response = envelope_exception_handler(exc, context)

        assert response is not None
        assert response.data["success"] is False
        assert response.data["data"] is None
        assert response.data["message"] == "Validation failed."
        assert response.data["errors"]["first_name"] == ["This field is required."]

        body = _render(response)
        assert body["success"] is False
        assert body["errors"]["firstName"] == ["This field is required."]
        assert body["message"] == "Validation failed."

    def test_not_found_uses_message_from_detail(self, factory):
        exc = NotFound(detail="Item not found.")
        context = {"view": _EchoView(), "request": factory.get("/echo/")}
        response = envelope_exception_handler(exc, context)

        assert response is not None
        body = _render(response)
        assert body["success"] is False
        assert body["data"] is None
        assert body["message"] == "Item not found."
        assert body["errors"]["detail"] == "Item not found."
