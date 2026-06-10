from rest_framework import serializers

from apps.interviews.models import InterviewQuestion, InterviewResponse, InterviewSubmission


class InterviewQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewQuestion
        fields = ("code", "order", "phase", "prompt", "analyzes", "answer_type", "options", "version")


class InterviewResponseSerializer(serializers.ModelSerializer):
    question_code = serializers.CharField(source="question.code", read_only=True)
    prompt = serializers.CharField(source="question.prompt", read_only=True)

    class Meta:
        model = InterviewResponse
        fields = ("id", "question_code", "prompt", "answer_json", "answered_at")
        read_only_fields = ("id", "question_code", "prompt", "answered_at")


class UpsertInterviewResponseSerializer(serializers.Serializer):
    answer = serializers.CharField(max_length=4000)

    def validate_answer(self, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise serializers.ValidationError("La respuesta es demasiado breve.")
        return value


class InterviewSubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewSubmission
        fields = ("id", "question_version", "status", "submitted_at", "response_snapshot", "input_hash", "error")
        read_only_fields = fields
