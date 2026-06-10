from django.contrib import admin

from apps.profiles.models import DatingProfile, MatchPreference


@admin.register(DatingProfile)
class DatingProfileAdmin(admin.ModelAdmin):
    list_display = ("display_name", "user", "city", "country", "visibility_status")
    list_filter = ("visibility_status", "country", "city")
    search_fields = ("display_name", "user__email", "city")


@admin.register(MatchPreference)
class MatchPreferenceAdmin(admin.ModelAdmin):
    list_display = ("user", "min_age", "max_age", "max_distance_km")
    search_fields = ("user__email",)
