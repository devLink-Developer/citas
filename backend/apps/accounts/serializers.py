from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.accounts.models import User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    accepted_terms = serializers.BooleanField(write_only=True)
    accepted_ai_processing = serializers.BooleanField(write_only=True)

    class Meta:
        model = User
        fields = ("id", "email", "password", "accepted_terms", "accepted_ai_processing")
        read_only_fields = ("id",)

    def validate(self, attrs):
        if not attrs.get("accepted_terms"):
            raise serializers.ValidationError({"accepted_terms": "Debes aceptar los terminos."})
        if not attrs.get("accepted_ai_processing"):
            raise serializers.ValidationError({"accepted_ai_processing": "Debes aceptar el procesamiento con IA."})
        return attrs

    def create(self, validated_data):
        accepted_terms = validated_data.pop("accepted_terms")
        accepted_ai = validated_data.pop("accepted_ai_processing")
        now = timezone.now()
        user = User.objects.create_user(
            **validated_data,
            accepted_terms_at=now if accepted_terms else None,
            accepted_ai_processing_at=now if accepted_ai else None,
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    has_completed_onboarding = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "is_email_verified",
            "accepted_terms_at",
            "accepted_ai_processing_at",
            "has_completed_onboarding",
        )
        read_only_fields = ("id", "email", "is_email_verified", "accepted_terms_at", "accepted_ai_processing_at")

    def get_has_completed_onboarding(self, obj) -> bool:
        return obj.interview_submissions.filter(status="completed").exists()


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = User.EMAIL_FIELD

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(required=False)
