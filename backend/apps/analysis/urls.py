from django.urls import path

from apps.analysis.views import AnalysisJobDetailView, AnalysisJobListCreateView, LatestAnalysisJobView, PsychologicalProfileView

urlpatterns = [
    path("jobs/", AnalysisJobListCreateView.as_view(), name="analysis-jobs"),
    path("jobs/latest/", LatestAnalysisJobView.as_view(), name="analysis-job-latest"),
    path("jobs/<uuid:pk>/", AnalysisJobDetailView.as_view(), name="analysis-job-detail"),
    path("profile/", PsychologicalProfileView.as_view(), name="analysis-psych-profile"),
]
