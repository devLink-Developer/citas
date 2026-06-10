from django.urls import path

from apps.chat.views import ConversationListCreateView, MessageListCreateView

urlpatterns = [
    path("conversations/", ConversationListCreateView.as_view(), name="chat-conversations"),
    path("conversations/<uuid:conversation_id>/messages/", MessageListCreateView.as_view(), name="chat-messages"),
]
