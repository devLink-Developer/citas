from django.core.management.base import BaseCommand

from apps.compatibility.catalog import ATTRIBUTE_CATALOG, FILTER_THRESHOLDS, RANKING_WEIGHTS
from apps.compatibility.models import CompatibilityAttribute, MatchConfig
from apps.interviews.catalog import QUESTION_CATALOG, QUESTION_VERSION
from apps.interviews.models import InterviewQuestion


class Command(BaseCommand):
    help = "Seed fixed interview questions, compatibility attributes, and default match config."

    def handle(self, *args, **options):
        for item in QUESTION_CATALOG:
            InterviewQuestion.objects.update_or_create(
                code=item["code"],
                defaults={
                    "order": item["order"],
                    "phase": item["phase"],
                    "prompt": item["prompt"],
                    "analyzes": item["analyzes"],
                    "answer_type": "text",
                    "options": [],
                    "version": QUESTION_VERSION,
                    "is_active": True,
                },
            )
        for code, category, label in ATTRIBUTE_CATALOG:
            CompatibilityAttribute.objects.update_or_create(
                code=code,
                defaults={
                    "category": category,
                    "label": label,
                    "description": "",
                    "min_value": 0,
                    "max_value": 100,
                    "is_sensitive": False,
                },
            )
        MatchConfig.objects.update_or_create(
            name="Default v1",
            defaults={
                "is_active": True,
                "filters_json": FILTER_THRESHOLDS,
                "ranking_weights_json": RANKING_WEIGHTS,
                "min_score": 0,
            },
        )
        self.stdout.write(self.style.SUCCESS("Catalogos sembrados correctamente."))
