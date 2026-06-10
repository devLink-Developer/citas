import hashlib
import json

from django.db import transaction

from apps.interviews.catalog import QUESTION_VERSION
from apps.interviews.models import InterviewQuestion, InterviewResponse, InterviewSubmission


class IncompleteInterviewError(ValueError):
    pass


def build_response_snapshot(user) -> list[dict]:
    responses = (
        InterviewResponse.objects.select_related("question")
        .filter(user=user, question__is_active=True, question__version=QUESTION_VERSION)
        .order_by("question__order")
    )
    return [
        {
            "question_id": response.question.code,
            "order": response.question.order,
            "prompt": response.question.prompt,
            "answer": response.answer_json.get("answer", ""),
        }
        for response in responses
    ]


def hash_snapshot(snapshot: list[dict]) -> str:
    serialized = json.dumps(snapshot, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


@transaction.atomic
def submit_interview(user) -> InterviewSubmission:
    expected_count = InterviewQuestion.objects.filter(is_active=True, version=QUESTION_VERSION).count()
    snapshot = build_response_snapshot(user)
    if len(snapshot) != expected_count:
        raise IncompleteInterviewError(f"Faltan {expected_count - len(snapshot)} respuestas.")
    input_hash = hash_snapshot(snapshot)
    existing = InterviewSubmission.objects.filter(user=user, input_hash=input_hash).first()
    if existing:
        return existing
    return InterviewSubmission.objects.create(
        user=user,
        question_version=QUESTION_VERSION,
        response_snapshot=snapshot,
        input_hash=input_hash,
    )
