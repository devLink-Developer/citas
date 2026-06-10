from rest_framework import generics

from apps.profiles.models import DatingProfile, MatchPreference
from apps.profiles.serializers import DatingProfileSerializer, MatchPreferenceSerializer


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = DatingProfileSerializer

    def get_object(self):
        profile, _ = DatingProfile.objects.get_or_create(
            user=self.request.user,
            defaults={"display_name": self.request.user.email.split("@")[0]},
        )
        return profile


class PreferenceView(generics.RetrieveUpdateAPIView):
    serializer_class = MatchPreferenceSerializer

    def get_object(self):
        preferences, _ = MatchPreference.objects.get_or_create(user=self.request.user)
        return preferences
