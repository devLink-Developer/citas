from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.common.models import TimeStampedModel


class CompatibilityAttribute(TimeStampedModel):
    code = models.CharField(max_length=80, unique=True)
    category = models.CharField(max_length=40)
    label = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    min_value = models.IntegerField(default=0)
    max_value = models.IntegerField(default=100)
    is_sensitive = models.BooleanField(default=False)

    class Meta:
        ordering = ["category", "code"]
        indexes = [models.Index(fields=["category", "code"])]

    def __str__(self) -> str:
        return self.code


class UserAttributeScore(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="attribute_scores", on_delete=models.CASCADE)
    attribute = models.ForeignKey(CompatibilityAttribute, related_name="user_scores", on_delete=models.PROTECT)
    score = models.PositiveSmallIntegerField()
    confidence = models.FloatField(default=0)
    source_job = models.ForeignKey("analysis.AnalysisJob", related_name="attribute_scores", null=True, blank=True, on_delete=models.SET_NULL)
    version = models.CharField(max_length=40, default="compat_profile_v1")
    evidence_question_ids = models.JSONField(default=list, blank=True)
    rationale_es = models.TextField(blank=True)

    class Meta:
        unique_together = ("user", "attribute", "version")
        indexes = [
            models.Index(fields=["user", "version"]),
            models.Index(fields=["attribute", "version"]),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(score__gte=0) & Q(score__lte=100), name="attribute_score_range"),
            models.CheckConstraint(condition=Q(confidence__gte=0) & Q(confidence__lte=1), name="attribute_confidence_range"),
        ]


class MatchConfig(TimeStampedModel):
    name = models.CharField(max_length=120)
    is_active = models.BooleanField(default=False)
    filters_json = models.JSONField(default=dict)
    ranking_weights_json = models.JSONField(default=dict)
    min_score = models.PositiveSmallIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["is_active"], condition=Q(is_active=True), name="single_active_match_config"),
        ]

    def __str__(self) -> str:
        return self.name


class MatchSuggestion(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="match_suggestions", on_delete=models.CASCADE)
    candidate = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="suggested_to", on_delete=models.CASCADE)
    score = models.FloatField()
    score_breakdown_json = models.JSONField(default=dict)
    config = models.ForeignKey(MatchConfig, related_name="suggestions", on_delete=models.PROTECT)
    generated_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("user", "candidate", "config")
        indexes = [
            models.Index(fields=["user", "-score", "expires_at"]),
            models.Index(fields=["candidate"]),
        ]
        constraints = [
            models.CheckConstraint(condition=~Q(user=models.F("candidate")), name="no_self_match_suggestion"),
        ]


class MatchAction(TimeStampedModel):
    class Action(models.TextChoices):
        LIKE = "like", "Like"
        SKIP = "skip", "Skip"
        BLOCK = "block", "Block"
        REPORT = "report", "Report"

    actor = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="match_actions", on_delete=models.CASCADE)
    target = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="targeted_match_actions", on_delete=models.CASCADE)
    action = models.CharField(max_length=20, choices=Action.choices)
    reason = models.TextField(blank=True)

    class Meta:
        unique_together = ("actor", "target")
        indexes = [
            models.Index(fields=["actor", "action"]),
            models.Index(fields=["target", "action"]),
        ]
        constraints = [
            models.CheckConstraint(condition=~Q(actor=models.F("target")), name="no_self_match_action"),
        ]
