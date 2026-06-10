from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field

from apps.compatibility.models import CompatibilityAttribute, MatchAction, MatchSuggestion, UserAttributeScore
from apps.profiles.serializers import DatingProfileSerializer


class CompatibilityAttributeSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompatibilityAttribute
        fields = ("code", "category", "label", "description", "min_value", "max_value", "is_sensitive")


class UserAttributeScoreSerializer(serializers.ModelSerializer):
    attribute = CompatibilityAttributeSerializer()

    class Meta:
        model = UserAttributeScore
        fields = ("attribute", "score", "confidence", "version", "evidence_question_ids", "rationale_es")


class MatchSuggestionSerializer(serializers.ModelSerializer):
    candidate_profile = serializers.SerializerMethodField()

    class Meta:
        model = MatchSuggestion
        fields = ("id", "candidate", "candidate_profile", "score", "score_breakdown_json", "generated_at", "expires_at")

    @extend_schema_field(DatingProfileSerializer)
    def get_candidate_profile(self, obj):
        profile = getattr(obj.candidate, "dating_profile", None)
        return DatingProfileSerializer(profile).data if profile else None


class MatchActionSerializer(serializers.ModelSerializer):
    target_user_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = MatchAction
        fields = ("id", "target_user_id", "action", "reason", "created_at")
        read_only_fields = ("id", "created_at")

    def create(self, validated_data):
        target_user_id = validated_data.pop("target_user_id")
        if target_user_id == self.context["request"].user.id:
            raise serializers.ValidationError({"target_user_id": "No puedes realizar acciones sobre tu propio perfil."})
        action, _ = MatchAction.objects.update_or_create(
            actor=self.context["request"].user,
            target_id=target_user_id,
            defaults=validated_data,
        )
        return action
