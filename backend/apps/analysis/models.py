from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class AnalysisJob(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pendiente"
        RUNNING = "running", "Procesando"
        COMPLETED = "completed", "Completado"
        FAILED = "failed", "Fallido"
        FAILED_VALIDATION = "failed_validation", "Validacion fallida"
        BLOCKED = "blocked", "Bloqueado"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="analysis_jobs", on_delete=models.CASCADE)
    submission = models.OneToOneField("interviews.InterviewSubmission", related_name="analysis_job", on_delete=models.CASCADE)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.PENDING)
    input_hash = models.CharField(max_length=64)
    prompt_version = models.CharField(max_length=40, default="profile_prompt_v1")
    schema_version = models.CharField(max_length=40, default="compat_profile_v1")
    model = models.CharField(max_length=80, blank=True)
    fallback_model = models.CharField(max_length=80, blank=True)
    response_id = models.CharField(max_length=120, blank=True)
    raw_response_json = models.JSONField(default=dict, blank=True)
    token_usage_json = models.JSONField(default=dict, blank=True)
    moderation_flags_json = models.JSONField(default=dict, blank=True)
    validation_status = models.CharField(max_length=40, blank=True)
    attempt_count = models.PositiveSmallIntegerField(default=0)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    error = models.TextField(blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["user", "status", "created_at"]),
            models.Index(fields=["input_hash", "prompt_version", "schema_version"]),
        ]


class PsychProfileSnapshot(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="psych_profile_snapshots", on_delete=models.CASCADE)
    analysis_job = models.OneToOneField(AnalysisJob, related_name="profile_snapshot", on_delete=models.CASCADE)
    version = models.CharField(max_length=40, default="compat_profile_v1")
    summary_es = models.TextField(blank=True)
    matching_notes_es = models.JSONField(default=list, blank=True)
    traits_json = models.JSONField(default=dict, blank=True)
    category_scores_json = models.JSONField(default=dict, blank=True)
    risk_flags_json = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "is_active", "created_at"])]
