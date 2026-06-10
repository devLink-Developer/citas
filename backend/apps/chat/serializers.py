from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field

from apps.chat.models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ("id", "conversation", "sender", "body", "client_message_id", "status", "created_at")
        read_only_fields = ("id", "conversation", "sender", "status", "created_at")


class ConversationSerializer(serializers.ModelSerializer):
    last_message = serializers.SerializerMethodField()
    participant_ids = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ("id", "participant_ids", "last_message", "last_message_at", "created_at")

    @extend_schema_field(MessageSerializer)
    def get_last_message(self, obj):
        message = obj.messages.order_by("-created_at").first()
        return MessageSerializer(message).data if message else None

    @extend_schema_field(serializers.ListField(child=serializers.CharField()))
    def get_participant_ids(self, obj):
        return [str(item) for item in obj.participants.values_list("id", flat=True)]


class StartConversationSerializer(serializers.Serializer):
    target_user_id = serializers.UUIDField()

    def validate_target_user_id(self, value):
        if value == self.context["request"].user.id:
            raise serializers.ValidationError("No puedes iniciar una conversacion contigo mismo.")
        if not get_user_model().objects.filter(id=value, is_active=True).exists():
            raise serializers.ValidationError("Usuario no encontrado.")
        return value

    def create(self, validated_data):
        user = self.context["request"].user
        target = get_user_model().objects.get(id=validated_data["target_user_id"])
        existing = Conversation.objects.filter(participants=user).filter(participants=target).first()
        if existing:
            return existing
        conversation = Conversation.objects.create(last_message_at=timezone.now())
        conversation.participants.add(user, target)
        return conversation


class SendMessageSerializer(serializers.Serializer):
    body = serializers.CharField(max_length=4000)
    client_message_id = serializers.CharField(max_length=120)

    def create(self, validated_data):
        conversation = self.context["conversation"]
        sender = self.context["request"].user
        message, _ = Message.objects.get_or_create(
            sender=sender,
            client_message_id=validated_data["client_message_id"],
            defaults={**validated_data, "conversation": conversation},
        )
        conversation.last_message_at = message.created_at
        conversation.save(update_fields=["last_message_at", "updated_at"])
        return message
