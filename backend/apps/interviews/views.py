from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.analysis.tasks import analyze_interview_submission
from apps.interviews.models import InterviewQuestion, InterviewResponse, InterviewSubmission
from apps.interviews.serializers import (
    InterviewQuestionSerializer,
    InterviewResponseSerializer,
    InterviewSubmissionSerializer,
    UpsertInterviewResponseSerializer,
)
from apps.interviews.services import IncompleteInterviewError, submit_interview


class QuestionListView(generics.ListAPIView):
    serializer_class = InterviewQuestionSerializer
    pagination_class = None

    def get_queryset(self):
        return InterviewQuestion.objects.filter(is_active=True).order_by("order")


class ResponseListView(generics.ListAPIView):
    serializer_class = InterviewResponseSerializer
    pagination_class = None
    queryset = InterviewResponse.objects.none()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return InterviewResponse.objects.none()
        return InterviewResponse.objects.select_related("question").filter(user=self.request.user).order_by("question__order")


class ResponseUpsertView(APIView):
    serializer_class = UpsertInterviewResponseSerializer

    def put(self, request, question_code: str):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        question = generics.get_object_or_404(InterviewQuestion, code=question_code, is_active=True)
        response, _ = InterviewResponse.objects.update_or_create(
            user=request.user,
            question=question,
            defaults={"answer_json": {"answer": serializer.validated_data["answer"]}},
        )
        return Response(InterviewResponseSerializer(response).data)


class SubmissionCreateView(APIView):
    serializer_class = InterviewSubmissionSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "analysis"

    def post(self, request):
        try:
            submission = submit_interview(request.user)
        except IncompleteInterviewError as exc:
            return Response({"detail": str(exc), "code": "incomplete_interview"}, status=status.HTTP_400_BAD_REQUEST)
        analyze_interview_submission.delay(str(submission.id))
        return Response(InterviewSubmissionSerializer(submission).data, status=status.HTTP_201_CREATED)


class LatestSubmissionView(generics.RetrieveAPIView):
    serializer_class = InterviewSubmissionSerializer

    def get_object(self):
        return generics.get_object_or_404(InterviewSubmission.objects.filter(user=self.request.user).order_by("-created_at"))
