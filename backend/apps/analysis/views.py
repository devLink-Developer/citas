from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.analysis.models import AnalysisJob, PsychProfileSnapshot
from apps.analysis.serializers import AnalysisJobSerializer, PsychProfileSnapshotSerializer
from apps.analysis.tasks import analyze_interview_submission
from apps.interviews.models import InterviewSubmission


class AnalysisJobListCreateView(APIView):
    serializer_class = AnalysisJobSerializer

    @extend_schema(operation_id="analysis_jobs_list", responses=AnalysisJobSerializer(many=True))
    def get(self, request):
        jobs = AnalysisJob.objects.filter(user=request.user).order_by("-created_at")
        return Response(AnalysisJobSerializer(jobs, many=True).data)

    @extend_schema(operation_id="analysis_jobs_create", responses={202: None})
    def post(self, request):
        submission = InterviewSubmission.objects.filter(user=request.user).order_by("-created_at").first()
        if not submission:
            return Response({"detail": "No hay entrevista enviada.", "code": "missing_submission"}, status=status.HTTP_400_BAD_REQUEST)
        analyze_interview_submission.delay(str(submission.id))
        return Response({"detail": "Analisis encolado."}, status=status.HTTP_202_ACCEPTED)


class AnalysisJobDetailView(generics.RetrieveAPIView):
    serializer_class = AnalysisJobSerializer
    queryset = AnalysisJob.objects.none()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return AnalysisJob.objects.none()
        return AnalysisJob.objects.filter(user=self.request.user)


class LatestAnalysisJobView(generics.RetrieveAPIView):
    serializer_class = AnalysisJobSerializer
    queryset = AnalysisJob.objects.none()

    def get_object(self):
        return generics.get_object_or_404(AnalysisJob.objects.filter(user=self.request.user).order_by("-created_at"))


class PsychologicalProfileView(generics.RetrieveAPIView):
    serializer_class = PsychProfileSnapshotSerializer

    def get_object(self):
        return generics.get_object_or_404(PsychProfileSnapshot.objects.filter(user=self.request.user, is_active=True).order_by("-created_at"))
