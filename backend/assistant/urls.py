from django.urls import path

from assistant.views import AssistantChatView

app_name = "assistant"

urlpatterns = [
    path("chat/", AssistantChatView.as_view(), name="chat"),
]