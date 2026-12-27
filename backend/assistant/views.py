from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from assistant.agent.graph import run_assistant_turn
from assistant.memory import store as memory_store
from assistant.serializers import (
    AssistantChatRequestSerializer,
    AssistantChatResponseSerializer,
)
from ticket.models import User


class AssistantChatView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["assistant"],
        summary="Support assistant chat",
        request=AssistantChatRequestSerializer,
        responses={
            200: AssistantChatResponseSerializer,
            400: OpenApiResponse(description="Validation error."),
            404: OpenApiResponse(description="Unknown actor or session."),
            503: OpenApiResponse(description="Gemini not configured."),
        },
    )
    def post(self, request):
        serializer = AssistantChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            actor = User.objects.get(pk=data["actor_user_id"])
        except User.DoesNotExist:
            return Response(
                {"detail": "Unknown actor user."},
                status=status.HTTP_404_NOT_FOUND,
            )

        session_id = data.get("session_id")
        try:
            session = memory_store.get_or_create_session(
                actor=actor,
                session_id=str(session_id) if session_id else None,
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        history = memory_store.load_history(session)
        if data.get("messages"):
            history.extend(data["messages"])

        result = run_assistant_turn(
            actor=actor,
            query=data["query"],
            history=history,
            ticket_id_hint=data.get("ticket_id"),
        )

        reply = result.get("reply") or "I could not generate a response."
        metadata = {
            "tools_invoked": result.get("tools_invoked", []),
            "knowledge_sources": result.get("knowledge_sources", []),
            "route_source": result.get("route_source"),
        }
        memory_store.append_turn(
            session,
            user_text=data["query"],
            assistant_text=reply,
            metadata=metadata,
        )
        memory_store.maybe_summarize(session)

        plan = result.get("turn_plan") or {}
        route = []
        if plan.get("needs_rag"):
            route.append("rag")
        if plan.get("needs_tools"):
            route.append("tools")
        if plan.get("needs_clarification"):
            route.append("clarify")

        payload = {
            "reply": reply,
            "context_used": {
                "session_id": session.id,
                "ticket_id": data.get("ticket_id"),
                "knowledge_sources": result.get("knowledge_sources", []),
                "tools_invoked": result.get("tools_invoked", []),
                "route": "+".join(route) if route else "compose",
                "route_source": result.get("route_source"),
            },
        }
        return Response(payload)