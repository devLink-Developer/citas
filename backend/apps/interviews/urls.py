from django.urls import path

from apps.interviews.views import LatestSubmissionView, QuestionListView, ResponseListView, ResponseUpsertView, SubmissionCreateView

urlpatterns = [
    path("questions/", QuestionListView.as_view(), name="interview-questions"),
    path("responses/", ResponseListView.as_view(), name="interview-responses"),
    path("responses/<str:question_code>/", ResponseUpsertView.as_view(), name="interview-response-upsert"),
    path("submissions/", SubmissionCreateView.as_view(), name="interview-submission-create"),
    path("submissions/latest/", LatestSubmissionView.as_view(), name="interview-submission-latest"),
]
