from django.db.models import Q
from django.http import HttpResponse
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view
from drf_spectacular.types import OpenApiTypes
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from ticket import authz
from ticket.authentication import ActorUserAuthentication
from ticket.export import build_tickets_csv
from ticket.models import Comment, Ticket, User
from ticket.permissions import HasActorUser
from ticket.serializers import (
    CommentCreateSerializer,
    CommentSerializer,
    TicketCreateSerializer,
    TicketSerializer,
    TicketStatusSerializer,
    TicketUpdateSerializer,
    UserBriefSerializer,
)


@extend_schema_view(
    list=extend_schema(
        tags=["ticket"],
        summary="List users",
        responses={200: UserBriefSerializer(many=True)},
    ),
)
class UserViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """List seeded users for ticket create/assign UI pickers."""

    queryset = User.objects.all()
    serializer_class = UserBriefSerializer
    permission_classes = [AllowAny]
    authentication_classes = []
    http_method_names = ["get", "head", "options"]


@extend_schema_view(
    list=extend_schema(
        tags=["ticket"],
        summary="List tickets",
        parameters=[
            OpenApiParameter(
                name="X-Actor-User-Id",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.HEADER,
                required=True,
            ),
            OpenApiParameter(
                name="search",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
            ),
        ],
        responses={200: TicketSerializer(many=True)},
    ),
    retrieve=extend_schema(
        tags=["ticket"],
        summary="Get ticket",
        responses={
            200: TicketSerializer,
            404: OpenApiResponse(description="Ticket not found."),
        },
    ),
    create=extend_schema(
        tags=["ticket"],
        summary="Create ticket",
        request=TicketCreateSerializer,
        responses={
            201: TicketSerializer,
            400: OpenApiResponse(description="Validation error."),
        },
    ),
    partial_update=extend_schema(
        tags=["ticket"],
        summary="Update ticket fields",
        request=TicketUpdateSerializer,
        responses={
            200: TicketSerializer,
            400: OpenApiResponse(description="Validation error."),
            404: OpenApiResponse(description="Ticket not found."),
        },
    ),
)
class TicketViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = TicketSerializer
    authentication_classes = [ActorUserAuthentication]
    permission_classes = [HasActorUser]
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_queryset(self):
        actor = self.request.actor
        qs = authz.tickets_visible_to(actor).select_related(
            "assigned_to", "created_by"
        )
        search = self.request.query_params.get("search")
        if search:
            qs = qs.filter(
                Q(title__icontains=search) | Q(description__icontains=search)
            )
        return qs.order_by("-created_at")

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx["actor"] = getattr(self.request, "actor", None)
        return ctx

    def get_serializer_class(self):
        if self.action == "create":
            return TicketCreateSerializer
        if self.action in ("partial_update", "update"):
            return TicketUpdateSerializer
        if self.action == "status":
            return TicketStatusSerializer
        return TicketSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ticket = serializer.save()
        return Response(
            TicketSerializer(ticket).data,
            status=status.HTTP_201_CREATED,
        )

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        authz.assert_can_patch_fields(request.actor, instance)
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        ticket = serializer.save()
        return Response(TicketSerializer(ticket).data)

    @extend_schema(
        tags=["ticket"],
        summary="Change ticket status",
        request=TicketStatusSerializer,
        responses={
            200: TicketSerializer,
            400: OpenApiResponse(description="Invalid status transition."),
            404: OpenApiResponse(description="Ticket not found."),
        },
    )
    @action(detail=True, methods=["patch"], url_path="status")
    def status(self, request, pk=None):
        ticket = self.get_object()
        serializer = self.get_serializer(ticket, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        ticket = serializer.save()
        return Response(TicketSerializer(ticket).data)

    @extend_schema(
        methods=["GET"],
        tags=["ticket"],
        summary="List ticket comments",
        responses={
            200: CommentSerializer(many=True),
            404: OpenApiResponse(description="Ticket not found."),
        },
    )
    @extend_schema(
        methods=["POST"],
        tags=["ticket"],
        summary="Add comment to ticket",
        request=CommentCreateSerializer,
        responses={
            201: CommentSerializer,
            400: OpenApiResponse(description="Validation error."),
            404: OpenApiResponse(description="Ticket not found."),
        },
    )
    @action(detail=True, methods=["get", "post"], url_path="comments")
    def comments(self, request, pk=None):
        ticket = self.get_object()
        if request.method == "GET":
            comments = Comment.objects.filter(ticket=ticket).select_related(
                "created_by"
            )
            serializer = CommentSerializer(comments, many=True)
            return Response(serializer.data)

        serializer = CommentCreateSerializer(
            data=request.data,
            context={"ticket": ticket, "actor": request.actor},
        )
        serializer.is_valid(raise_exception=True)
        comment = serializer.save()
        return Response(
            CommentSerializer(comment).data,
            status=status.HTTP_201_CREATED,
        )

    @extend_schema(
        tags=["ticket"],
        summary="Export self-generated tickets as CSV",
        parameters=[
            OpenApiParameter(
                name="createdBy",
                required=True,
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
            )
        ],
        responses={
            200: OpenApiResponse(description="CSV file"),
            400: OpenApiResponse(description="Missing or invalid createdBy"),
            404: OpenApiResponse(description="User not found"),
        },
    )
    @action(detail=False, methods=["get"], url_path="export")
    def export(self, request):
        user_id = self._get_created_by_param(request)
        if not User.objects.filter(pk=user_id).exists():
            raise NotFound(detail="User not found.")
        authz.assert_export_actor(request.actor, user_id)

        tickets = (
            Ticket.objects.filter(created_by_id=user_id)
            .select_related("assigned_to", "created_by")
            .order_by("-created_at")
        )
        csv_content = build_tickets_csv(tickets)
        response = HttpResponse(csv_content, content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = (
            f'attachment; filename="tickets-created-by-{user_id}.csv"'
        )
        return response

    def _get_created_by_param(self, request):
        value = request.query_params.get("createdBy") or request.query_params.get(
            "created_by"
        )
        if value is None or value == "":
            raise ValidationError({"createdBy": ["This field is required."]})
        try:
            return int(value)
        except (TypeError, ValueError) as exc:
            raise ValidationError(
                {"createdBy": ["A valid integer is required."]}
            ) from exc