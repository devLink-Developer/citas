from rest_framework import serializers

from apps.analysis.models import AnalysisJob, PsychProfileSnapshot


class AnalysisJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalysisJob
        fields = (
            "id",
            "submission",
            "status",
            "input_hash",
            "prompt_version",
            "schema_version",
            "model",
            "fallback_model",
            "response_id",
            "token_usage_json",
            "moderation_flags_json",
            "validation_status",
            "attempt_count",
            "started_at",
            "finished_at",
            "error",
            "created_at",
        )
        read_only_fields = fields


class PsychProfileSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = PsychProfileSnapshot
        fields = (
            "id",
            "version",
            "summary_es",
            "matching_notes_es",
            "traits_json",
            "category_scores_json",
            "risk_flags_json",
            "is_active",
            "created_at",
        )
        read_only_fields = fields
