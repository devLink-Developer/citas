from config.celery import app


@app.task(bind=True, autoretry_for=(ConnectionError, TimeoutError), retry_backoff=True, retry_jitter=True, max_retries=3)
def analyze_interview_submission(self, submission_id: str):
    from apps.analysis.services import analyze_submission
    from apps.interviews.models import InterviewSubmission

    submission = InterviewSubmission.objects.select_related("user").get(id=submission_id)
    job = analyze_submission(submission)
    return str(job.id)
