from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.common.models import TimeStampedModel


class DatingProfile(TimeStampedModel):
    class Visibility(models.TextChoices):
        DRAFT = "draft", "Borrador"
        VISIBLE = "visible", "Visible"
        PAUSED = "paused", "Pausado"
        BLOCKED = "blocked", "Bloqueado"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, related_name="dating_profile", on_delete=models.CASCADE)
    display_name = models.CharField(max_length=80)
    birth_date = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=40, blank=True)
    orientation = models.CharField(max_length=40, blank=True)
    bio = models.TextField(blank=True)
    city = models.CharField(max_length=120, blank=True)
    country = models.CharField(max_length=120, blank=True, default="Argentina")
    approximate_latitude = models.DecimalField(max_digits=8, decimal_places=5, null=True, blank=True)
    approximate_longitude = models.DecimalField(max_digits=8, decimal_places=5, null=True, blank=True)
    visibility_status = models.CharField(max_length=20, choices=Visibility.choices, default=Visibility.DRAFT)
    sensitive_attributes_consent = models.BooleanField(default=False)
    profile_visible_to_matches = models.BooleanField(default=True)

    class Meta:
        indexes = [
            models.Index(fields=["visibility_status", "city", "country"]),
            models.Index(fields=["birth_date"]),
        ]

    def __str__(self) -> str:
        return self.display_name


class MatchPreference(TimeStampedModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, related_name="match_preference", on_delete=models.CASCADE)
    min_age = models.PositiveSmallIntegerField(default=25)
    max_age = models.PositiveSmallIntegerField(default=45)
    max_distance_km = models.PositiveSmallIntegerField(default=50)
    genders = models.JSONField(default=list, blank=True)
    orientations = models.JSONField(default=list, blank=True)
    dealbreakers = models.JSONField(default=list, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(min_age__gte=18), name="match_pref_min_age_18"),
            models.CheckConstraint(condition=Q(max_age__gte=18), name="match_pref_max_age_18"),
            models.CheckConstraint(condition=Q(min_age__lte=models.F("max_age")), name="match_pref_age_range_valid"),
        ]

    def __str__(self) -> str:
        return f"Preferencias de {self.user_id}"
