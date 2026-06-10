import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework.test import APIClient

from apps.compatibility.catalog import ATTRIBUTE_CATALOG
from apps.compatibility.models import CompatibilityAttribute, UserAttributeScore
from apps.compatibility.scoring import generate_suggestions_for_user
from apps.interviews.models import InterviewSubmission
from apps.profiles.models import DatingProfile


@pytest.fixture(autouse=True)
def seed_catalog(db):
    call_command("seed_catalog", verbosity=0)


@pytest.fixture
def api_client():
    return APIClient()


def register_and_authenticate(api_client: APIClient, email: str = "ana@example.com"):
    response = api_client.post(
        "/api/v1/auth/register/",
        {
            "email": email,
            "password": "strong-password-123",
            "accepted_terms": True,
            "accepted_ai_processing": True,
        },
        format="json",
    )
    assert response.status_code == 201, response.data
    login = api_client.post("/api/v1/auth/login/", {"email": email, "password": "strong-password-123"}, format="json")
    assert login.status_code == 200, login.data
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
    return get_user_model().objects.get(email=email)


@pytest.mark.django_db
def test_register_login_and_me(api_client):
    register_and_authenticate(api_client)
    response = api_client.get("/api/v1/auth/me/")
    assert response.status_code == 200
    assert response.data["email"] == "ana@example.com"
    assert response.data["has_completed_onboarding"] is False


@pytest.mark.django_db
def test_interview_submission_generates_profile_with_stub(api_client, settings):
    settings.OPENAI_API_KEY = ""
    user = register_and_authenticate(api_client)

    questions = api_client.get("/api/v1/interview/questions/")
    assert questions.status_code == 200
    assert len(questions.data) == 25

    for question in questions.data:
        response = api_client.put(
            f"/api/v1/interview/responses/{question['code']}/",
            {"answer": "Valoro la honestidad, la familia, conversar y resolver los problemas con calma."},
            format="json",
        )
        assert response.status_code == 200, response.data

    submit = api_client.post("/api/v1/interview/submissions/", {}, format="json")
    assert submit.status_code == 201, submit.data

    submission = InterviewSubmission.objects.get(user=user)
    submission.refresh_from_db()
    assert submission.status == InterviewSubmission.Status.COMPLETED

    profile = api_client.get("/api/v1/profile/psychological/")
    assert profile.status_code == 200, profile.data
    assert len(profile.data["traits_json"]) == len(ATTRIBUTE_CATALOG)
    assert "diagnostico" not in profile.data["summary_es"].lower()


@pytest.mark.django_db
def test_matching_generates_suggestions_with_high_scores():
    User = get_user_model()
    user = User.objects.create_user(email="a@example.com", password="password")
    candidate = User.objects.create_user(email="b@example.com", password="password")
    DatingProfile.objects.create(user=user, display_name="Ana", birth_date="1992-01-01", visibility_status=DatingProfile.Visibility.VISIBLE)
    DatingProfile.objects.create(user=candidate, display_name="Beto", birth_date="1991-01-01", visibility_status=DatingProfile.Visibility.VISIBLE)
    InterviewSubmission.objects.create(user=user, question_version="compat_25_v1", status=InterviewSubmission.Status.COMPLETED, response_snapshot=[], input_hash="a")
    InterviewSubmission.objects.create(user=candidate, question_version="compat_25_v1", status=InterviewSubmission.Status.COMPLETED, response_snapshot=[], input_hash="b")

    attributes = {item.code: item for item in CompatibilityAttribute.objects.all()}
    for code, _, _ in ATTRIBUTE_CATALOG:
        UserAttributeScore.objects.create(user=user, attribute=attributes[code], score=80, confidence=0.9)
        UserAttributeScore.objects.create(user=candidate, attribute=attributes[code], score=82, confidence=0.9)

    suggestions = generate_suggestions_for_user(user)
    assert len(suggestions) == 1
    assert suggestions[0].candidate == candidate
    assert suggestions[0].score >= 90
