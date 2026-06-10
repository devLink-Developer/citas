from datetime import date

from rest_framework import serializers

from apps.profiles.models import DatingProfile, MatchPreference


class DatingProfileSerializer(serializers.ModelSerializer):
    age = serializers.SerializerMethodField()

    class Meta:
        model = DatingProfile
        fields = (
            "id",
            "display_name",
            "birth_date",
            "age",
            "gender",
            "orientation",
            "bio",
            "city",
            "country",
            "approximate_latitude",
            "approximate_longitude",
            "visibility_status",
            "sensitive_attributes_consent",
            "profile_visible_to_matches",
        )
        read_only_fields = ("id", "age")

    def get_age(self, obj) -> int | None:
        if not obj.birth_date:
            return None
        today = date.today()
        return today.year - obj.birth_date.year - ((today.month, today.day) < (obj.birth_date.month, obj.birth_date.day))

    def validate_birth_date(self, value):
        if not value:
            return value
        today = date.today()
        age = today.year - value.year - ((today.month, today.day) < (value.month, value.day))
        if age < 18:
            raise serializers.ValidationError("Debes tener al menos 18 anos.")
        return value


class MatchPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = MatchPreference
        fields = ("id", "min_age", "max_age", "max_distance_km", "genders", "orientations", "dealbreakers")
        read_only_fields = ("id",)
