from django.contrib import admin

from assistant.models import ConversationMessage, ConversationSession


@admin.register(ConversationSession)
class ConversationSessionAdmin(admin.ModelAdmin):
    list_display = ("id", "actor_user", "updated_at")
    raw_id_fields = ("actor_user",)


@admin.register(ConversationMessage)
class ConversationMessageAdmin(admin.ModelAdmin):
    list_display = ("session", "role", "created_at")
    raw_id_fields = ("session",)