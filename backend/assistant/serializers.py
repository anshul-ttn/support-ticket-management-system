from rest_framework import serializers


class ChatMessageSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=["user", "assistant", "system"])
    content = serializers.CharField()


class AssistantChatRequestSerializer(serializers.Serializer):
    query = serializers.CharField()
    actor_user_id = serializers.IntegerField()
    session_id = serializers.UUIDField(required=False, allow_null=True)
    ticket_id = serializers.IntegerField(required=False, allow_null=True)
    messages = ChatMessageSerializer(many=True, required=False)


class ContextUsedSerializer(serializers.Serializer):
    session_id = serializers.UUIDField(allow_null=True)
    ticket_id = serializers.IntegerField(allow_null=True, required=False)
    knowledge_sources = serializers.ListField(child=serializers.DictField(), required=False)
    tools_invoked = serializers.ListField(child=serializers.DictField(), required=False)
    route = serializers.CharField(required=False, allow_null=True)
    route_source = serializers.CharField(required=False, allow_null=True)


class AssistantChatResponseSerializer(serializers.Serializer):
    reply = serializers.CharField()
    context_used = ContextUsedSerializer()