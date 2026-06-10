from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class InterviewQuestion(TimeStampedModel):
    code = models.CharField(max_length=10, unique=True)
    order = models.PositiveSmallIntegerField(unique=True)
    phase = models.CharField(max_length=40)
    prompt = models.TextField()
    analyzes = models.JSONField(default=list, blank=True)
    answer_type = models.CharField(max_length=20, default="text")
    options = models.JSONField(default=list, blank=True)
    version = models.CharField(max_length=40, default="compat_25_v1")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order"]

    def __str__(self) -> str:
        return f"{self.code}: {self.prompt[:40]}"


class InterviewResponse(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="interview_responses", on_delete=models.CASCADE)
    question = models.ForeignKey(InterviewQuestion, related_name="responses", on_delete=models.PROTECT)
    answer_json = models.JSONField(default=dict)
    answered_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "question")
        indexes = [models.Index(fields=["user", "question"])]

    def __str__(self) -> str:
        return f"{self.user_id} {self.question.code}"


class InterviewSubmission(TimeStampedModel):
    class Status(models.TextChoices):
        SUBMITTED = "submitted", "Enviada"
        PROCESSING = "processing", "Procesando"
        COMPLETED = "completed", "Completada"
        FAILED = "failed", "Fallida"
        BLOCKED = "blocked", "Bloqueada"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="interview_submissions", on_delete=models.CASCADE)
    question_version = models.CharField(max_length=40)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SUBMITTED)
    submitted_at = models.DateTimeField(auto_now_add=True)
    response_snapshot = models.JSONField(default=list)
    input_hash = models.CharField(max_length=64, blank=True)
    error = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "status", "created_at"]),
            models.Index(fields=["input_hash"]),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} {self.status}"
