"""DRF serializers for the ticket app."""

from rest_framework import serializers

from ticket.models import Comment, Ticket, TicketStatus, User
from ticket.status import TicketStatusTransitionError


class UserBriefSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "name", "email", "role"]
        read_only_fields = fields


class TicketSerializer(serializers.ModelSerializer):
    assigned_to = UserBriefSerializer(read_only=True)
    created_by = UserBriefSerializer(read_only=True)

    class Meta:
        model = Ticket
        fields = [
            "id",
            "title",
            "description",
            "priority",
            "status",
            "assigned_to",
            "created_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class TicketCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ["title", "description", "priority", "assigned_to", "created_by"]

    def validate(self, attrs):
        if "status" in self.initial_data:
            raise serializers.ValidationError(
                {"status": "Status cannot be set on create."}
            )
        return attrs

    def create(self, validated_data):
        return Ticket.objects.create(**validated_data, status=TicketStatus.OPEN)


class TicketUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ["title", "description", "priority", "assigned_to"]

    def validate(self, attrs):
        if "status" in self.initial_data:
            raise serializers.ValidationError(
                {"status": "Use the status endpoint to change status."}
            )
        return attrs


class TicketStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=TicketStatus.choices)

    def update(self, instance, validated_data):
        new_status = validated_data["status"]
        try:
            instance.transition_status(new_status)
        except TicketStatusTransitionError as exc:
            raise serializers.ValidationError({"status": str(exc)}) from exc
        return instance


class CommentSerializer(serializers.ModelSerializer):
    created_by = UserBriefSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "ticket_id", "message", "created_by", "created_at"]
        read_only_fields = fields


class CommentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ["message", "created_by"]

    def validate_message(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Message cannot be blank.")
        return value

    def validate(self, attrs):
        for key in ("ticket", "ticket_id"):
            if key in self.initial_data:
                raise serializers.ValidationError(
                    {
                        "ticket": (
                            "Ticket is set from the URL and cannot be provided in the body."
                        )
                    }
                )
        return attrs

    def create(self, validated_data):
        ticket = self.context["ticket"]
        return Comment.objects.create(ticket=ticket, **validated_data)
