from django.contrib import admin

from apps.interviews.models import InterviewQuestion, InterviewResponse, InterviewSubmission


@admin.register(InterviewQuestion)
class InterviewQuestionAdmin(admin.ModelAdmin):
    list_display = ("code", "order", "phase", "version", "is_active")
    list_filter = ("phase", "version", "is_active")
    search_fields = ("code", "prompt")


@admin.register(InterviewResponse)
class InterviewResponseAdmin(admin.ModelAdmin):
    list_display = ("user", "question", "answered_at")
    search_fields = ("user__email", "question__code")


@admin.register(InterviewSubmission)
class InterviewSubmissionAdmin(admin.ModelAdmin):
    list_display = ("user", "question_version", "status", "submitted_at")
    list_filter = ("status", "question_version")
    search_fields = ("user__email", "input_hash")
