from collections import defaultdict
from math import sqrt

from django.contrib.auth import get_user_model
from django.db.models import Q

from apps.compatibility.catalog import FILTER_THRESHOLDS, RANKING_WEIGHTS
from apps.compatibility.models import MatchAction, MatchConfig, MatchSuggestion, UserAttributeScore
from apps.profiles.models import DatingProfile


def _score_map(user):
    scores = UserAttributeScore.objects.select_related("attribute").filter(user=user, version="compat_profile_v1")
    return {score.attribute.code: score for score in scores}


def _attribute_similarity(a: UserAttributeScore, b: UserAttributeScore) -> tuple[float, float]:
    similarity = max(0.0, 100.0 - abs(a.score - b.score))
    confidence = sqrt(max(0.0, a.confidence) * max(0.0, b.confidence))
    return similarity, confidence


def compatibility_breakdown(user, candidate) -> dict:
    left = _score_map(user)
    right = _score_map(candidate)
    buckets: dict[str, list[tuple[float, float]]] = defaultdict(list)
    financial_style = 0.0

    for code, left_score in left.items():
        right_score = right.get(code)
        if not right_score:
            continue
        similarity, confidence = _attribute_similarity(left_score, right_score)
        if code == "financial_style":
            financial_style = similarity
        buckets[left_score.attribute.category].append((similarity, confidence))

    categories = {}
    for category, values in buckets.items():
        weighted_total = sum(score * max(conf, 0.05) for score, conf in values)
        confidence_total = sum(max(conf, 0.05) for _, conf in values)
        categories[category] = round(weighted_total / confidence_total, 2) if confidence_total else 0

    ranking_score = sum(categories.get(category, 0) * weight for category, weight in RANKING_WEIGHTS.items())
    return {
        "categories": categories,
        "financial_style": round(financial_style, 2),
        "final_score": round(ranking_score, 2),
    }


def passes_hard_filters(breakdown: dict) -> bool:
    categories = breakdown["categories"]
    return (
        categories.get("values", 0) > FILTER_THRESHOLDS["values"]
        and categories.get("future", 0) > FILTER_THRESHOLDS["future"]
        and categories.get("attachment", 0) > FILTER_THRESHOLDS["attachment"]
        and breakdown.get("financial_style", 0) > FILTER_THRESHOLDS["financial_style"]
    )


def _blocked_user_ids(user):
    return set(
        MatchAction.objects.filter(
            Q(actor=user, action__in=[MatchAction.Action.BLOCK, MatchAction.Action.REPORT])
            | Q(target=user, action__in=[MatchAction.Action.BLOCK, MatchAction.Action.REPORT])
        ).values_list("actor_id", flat=True)
    ) | set(
        MatchAction.objects.filter(
            Q(actor=user, action__in=[MatchAction.Action.BLOCK, MatchAction.Action.REPORT])
            | Q(target=user, action__in=[MatchAction.Action.BLOCK, MatchAction.Action.REPORT])
        ).values_list("target_id", flat=True)
    )


def eligible_candidates(user):
    User = get_user_model()
    blocked_ids = _blocked_user_ids(user)
    blocked_ids.add(user.id)
    return (
        User.objects.filter(
            is_active=True,
            dating_profile__visibility_status=DatingProfile.Visibility.VISIBLE,
            interview_submissions__status="completed",
        )
        .exclude(id__in=blocked_ids)
        .distinct()
    )


def active_match_config() -> MatchConfig:
    config = MatchConfig.objects.filter(is_active=True).first()
    if config:
        return config
    return MatchConfig.objects.create(
        name="Default v1",
        is_active=True,
        filters_json=FILTER_THRESHOLDS,
        ranking_weights_json=RANKING_WEIGHTS,
        min_score=0,
    )


def generate_suggestions_for_user(user) -> list[MatchSuggestion]:
    config = active_match_config()
    suggestions: list[MatchSuggestion] = []
    for candidate in eligible_candidates(user):
        breakdown = compatibility_breakdown(user, candidate)
        if not passes_hard_filters(breakdown):
            continue
        suggestion, _ = MatchSuggestion.objects.update_or_create(
            user=user,
            candidate=candidate,
            config=config,
            defaults={"score": breakdown["final_score"], "score_breakdown_json": breakdown},
        )
        suggestions.append(suggestion)
    return sorted(suggestions, key=lambda item: item.score, reverse=True)
