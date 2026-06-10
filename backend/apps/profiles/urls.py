from django.urls import path

from apps.analysis.views import PsychologicalProfileView
from apps.compatibility.views import AttributeListView
from apps.profiles.views import PreferenceView, ProfileView

urlpatterns = [
    path("", ProfileView.as_view(), name="profile"),
    path("preferences/", PreferenceView.as_view(), name="profile-preferences"),
    path("psychological/", PsychologicalProfileView.as_view(), name="profile-psychological"),
    path("attributes/", AttributeListView.as_view(), name="profile-attributes"),
]
