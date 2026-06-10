from django.contrib import admin

from apps.compatibility.models import CompatibilityAttribute, MatchAction, MatchConfig, MatchSuggestion, UserAttributeScore


@admin.register(CompatibilityAttribute)
class CompatibilityAttributeAdmin(admin.ModelAdmin):
    list_display = ("code", "category", "label", "is_sensitive")
    list_filter = ("category", "is_sensitive")
    search_fields = ("code", "label")


@admin.register(UserAttributeScore)
class UserAttributeScoreAdmin(admin.ModelAdmin):
    list_display = ("user", "attribute", "score", "confidence", "version")
    list_filter = ("attribute__category", "version")
    search_fields = ("user__email", "attribute__code")


@admin.register(MatchConfig)
class MatchConfigAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active", "min_score", "created_at")
    list_filter = ("is_active",)


@admin.register(MatchSuggestion)
class MatchSuggestionAdmin(admin.ModelAdmin):
    list_display = ("user", "candidate", "score", "config", "generated_at", "expires_at")
    search_fields = ("user__email", "candidate__email")


@admin.register(MatchAction)
class MatchActionAdmin(admin.ModelAdmin):
    list_display = ("actor", "target", "action", "created_at")
    list_filter = ("action",)
    search_fields = ("actor__email", "target__email")
