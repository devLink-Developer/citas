from django.contrib import admin

from apps.common.models import AuditEvent


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ("event_type", "actor", "object_type", "object_id", "created_at")
    list_filter = ("event_type", "object_type")
    search_fields = ("actor__email", "object_id")
