from django.contrib import admin

from apps.analysis.models import AnalysisJob, PsychProfileSnapshot


@admin.register(AnalysisJob)
class AnalysisJobAdmin(admin.ModelAdmin):
    list_display = ("user", "status", "model", "attempt_count", "created_at", "finished_at")
    list_filter = ("status", "model", "schema_version")
    search_fields = ("user__email", "input_hash", "response_id")
    readonly_fields = ("raw_response_json", "token_usage_json", "moderation_flags_json")


@admin.register(PsychProfileSnapshot)
class PsychProfileSnapshotAdmin(admin.ModelAdmin):
    list_display = ("user", "version", "is_active", "created_at")
    list_filter = ("version", "is_active")
    search_fields = ("user__email",)
