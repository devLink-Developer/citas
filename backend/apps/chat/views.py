from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.chat.models import Conversation, Message
from apps.chat.serializers import ConversationSerializer, MessageSerializer, SendMessageSerializer, StartConversationSerializer


class ConversationListCreateView(APIView):
    serializer_class = ConversationSerializer

    def get(self, request):
        conversations = Conversation.objects.filter(participants=request.user).prefetch_related("participants", "messages")
        return Response(ConversationSerializer(conversations, many=True).data)

    def post(self, request):
        serializer = StartConversationSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        conversation = serializer.save()
        return Response(ConversationSerializer(conversation).data)


class MessageListCreateView(APIView):
    serializer_class = MessageSerializer

    def get_conversation(self, request, conversation_id):
        return generics.get_object_or_404(Conversation.objects.filter(participants=request.user), id=conversation_id)

    def get(self, request, conversation_id):
        conversation = self.get_conversation(request, conversation_id)
        messages = Message.objects.filter(conversation=conversation).order_by("created_at")
        return Response(MessageSerializer(messages, many=True).data)

    def post(self, request, conversation_id):
        conversation = self.get_conversation(request, conversation_id)
        serializer = SendMessageSerializer(data=request.data, context={"request": request, "conversation": conversation})
        serializer.is_valid(raise_exception=True)
        message = serializer.save()
        return Response(MessageSerializer(message).data)
