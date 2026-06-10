from django.urls import path

from apps.compatibility.views import AttributeListView, CompatibilityDetailView, MatchActionView, SuggestionListView, SuggestionRefreshView
from apps.profiles.views import PreferenceView

urlpatterns = [
    path("preferences/", PreferenceView.as_view(), name="match-preferences"),
    path("attributes/", AttributeListView.as_view(), name="match-attributes"),
    path("suggestions/", SuggestionListView.as_view(), name="match-suggestions"),
    path("suggestions/refresh/", SuggestionRefreshView.as_view(), name="match-suggestions-refresh"),
    path("actions/", MatchActionView.as_view(), name="match-actions"),
    path("<uuid:user_id>/compatibility/", CompatibilityDetailView.as_view(), name="match-compatibility"),
]
