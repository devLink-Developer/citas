from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class Conversation(TimeStampedModel):
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="conversations")
    last_message_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-last_message_at", "-created_at"]


class Message(TimeStampedModel):
    class Status(models.TextChoices):
        SENT = "sent", "Enviado"
        DELIVERED = "delivered", "Entregado"
        FAILED = "failed", "Fallido"

    conversation = models.ForeignKey(Conversation, related_name="messages", on_delete=models.CASCADE)
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="sent_messages", on_delete=models.CASCADE)
    body = models.TextField(max_length=4000)
    client_message_id = models.CharField(max_length=120)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SENT)

    class Meta:
        ordering = ["created_at"]
        unique_together = ("sender", "client_message_id")
        indexes = [
            models.Index(fields=["conversation", "created_at"]),
            models.Index(fields=["sender", "client_message_id"]),
        ]
