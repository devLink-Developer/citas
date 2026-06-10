from django.contrib.auth import get_user_model
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.compatibility.models import MatchSuggestion, UserAttributeScore
from apps.compatibility.scoring import compatibility_breakdown, generate_suggestions_for_user
from apps.compatibility.serializers import MatchActionSerializer, MatchSuggestionSerializer, UserAttributeScoreSerializer


class AttributeListView(generics.ListAPIView):
    serializer_class = UserAttributeScoreSerializer
    pagination_class = None
    queryset = UserAttributeScore.objects.none()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return UserAttributeScore.objects.none()
        return UserAttributeScore.objects.select_related("attribute").filter(user=self.request.user, version="compat_profile_v1")


class SuggestionListView(generics.ListAPIView):
    serializer_class = MatchSuggestionSerializer
    queryset = MatchSuggestion.objects.none()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return MatchSuggestion.objects.none()
        return MatchSuggestion.objects.select_related("candidate", "candidate__dating_profile").filter(user=self.request.user).order_by("-score")


class SuggestionRefreshView(APIView):
    serializer_class = MatchSuggestionSerializer

    def post(self, request):
        suggestions = generate_suggestions_for_user(request.user)
        return Response(MatchSuggestionSerializer(suggestions, many=True).data)


class MatchActionView(generics.CreateAPIView):
    serializer_class = MatchActionSerializer


class CompatibilityDetailView(APIView):
    serializer_class = MatchSuggestionSerializer

    def get(self, request, user_id: str):
        candidate = generics.get_object_or_404(get_user_model(), id=user_id, is_active=True)
        return Response(compatibility_breakdown(request.user, candidate), status=status.HTTP_200_OK)
