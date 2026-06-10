from __future__ import annotations

import json
import re
from collections import defaultdict
from typing import Any

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from openai import OpenAI

from apps.analysis.models import AnalysisJob, PsychProfileSnapshot
from apps.analysis.schemas import ATTRIBUTE_CODES, CATEGORY_CODES, profile_json_schema, validate_profile_payload
from apps.compatibility.catalog import ATTRIBUTE_CATALOG
from apps.compatibility.models import CompatibilityAttribute, UserAttributeScore
from apps.compatibility.tasks import generate_match_suggestions
from apps.interviews.models import InterviewSubmission

PII_PATTERNS = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[email]"),
    (re.compile(r"\+?\d[\d\s().-]{7,}\d"), "[telefono]"),
    (re.compile(r"@\w{3,30}"), "[usuario]"),
]

SENSITIVE_TERMS = {
    "minor": ["tengo 17", "soy menor", "secundaria", "colegio"],
    "self_harm": ["suicidio", "me quiero morir", "autolesion", "lastimarme"],
    "coercion_or_abuse": ["me obliga", "me controla", "me pega", "abuso"],
    "violence": ["golpear", "amenazar", "violencia"],
}


def redact_pii(text: str) -> str:
    redacted = text
    for pattern, replacement in PII_PATTERNS:
        redacted = pattern.sub(replacement, redacted)
    return redacted


def redact_snapshot(snapshot: list[dict]) -> list[dict]:
    return [{**item, "answer": redact_pii(item.get("answer", ""))[:4000]} for item in snapshot]


def deterministic_stub_profile(snapshot: list[dict]) -> dict:
    joined = " ".join(item.get("answer", "").lower() for item in snapshot)
    flags = {flag: any(term in joined for term in terms) for flag, terms in SENSITIVE_TERMS.items()}
    attributes = {}
    category_values: dict[str, list[int]] = defaultdict(list)

    keyword_lifts = {
        "family_orientation": ["familia", "hijos", "cuidar"],
        "career_orientation": ["trabajo", "profesion", "carrera", "crecimiento profesional"],
        "financial_style": ["ahorrar", "finanzas", "dinero", "futuro"],
        "adventure_level": ["viajar", "aventura", "improvisar", "pais"],
        "direct_communication": ["hablar", "conversar", "dialogar", "decir"],
        "solution_orientation": ["solucion", "acuerdo", "resolver"],
        "empathy": ["escuchar", "comprender", "apoyar"],
        "autonomy": ["independiente", "espacio", "autonomia"],
        "stability": ["estabilidad", "rutina", "planificar"],
    }

    for index, (code, category, label) in enumerate(ATTRIBUTE_CATALOG):
        score = 55 + ((index * 7) % 25)
        for keyword in keyword_lifts.get(code, []):
            if keyword in joined:
                score += 12
        if code in {"reassurance_need", "jealousy_management"} and "celos" in joined:
            score += 10
        score = max(0, min(100, score))
        confidence = 0.48 if len(joined) < 600 else 0.72
        attributes[code] = {
            "score": score,
            "confidence": confidence,
            "evidence_question_ids": [snapshot[min(index % max(len(snapshot), 1), len(snapshot) - 1)]["question_id"]] if snapshot else [],
            "rationale_es": f"Estimacion orientativa de {label.lower()} basada en las respuestas de la entrevista.",
            "missing_reason": None,
        }
        category_values[category].append(score)

    category_scores = {
        category: {
            "score": int(sum(values) / len(values)) if values else 0,
            "confidence": 0.7 if values else 0,
        }
        for category, values in category_values.items()
    }
    for category in CATEGORY_CODES:
        category_scores.setdefault(category, {"score": 0, "confidence": 0})

    return {
        "schema_version": "compat_profile_v1",
        "language": "es",
        "attributes": attributes,
        "category_scores": category_scores,
        "dealbreakers": [],
        "safety_flags": flags,
        "summary_es": "Perfil orientativo generado a partir de tus respuestas. Describe tendencias relacionales y no reemplaza una evaluacion profesional.",
        "matching_notes_es": [
            "Usa este perfil como punto de partida para conversar, no como una verdad definitiva.",
            "Las sugerencias priorizan valores, proyecto de vida y formas de resolver diferencias.",
        ],
    }


def build_openai_input(snapshot: list[dict]) -> str:
    return json.dumps(
        {
            "task": "compatibility_profile_non_clinical",
            "language": "es",
            "rules": [
                "No diagnostiques salud mental.",
                "No infieras raza, religion, orientacion sexual, discapacidad, politica, ingresos o trauma si no fueron declarados.",
                "Si falta evidencia, baja confidence y usa missing_reason.",
                "Usa solo question_id q01..q25 como evidencia.",
            ],
            "answers": snapshot,
        },
        ensure_ascii=False,
    )


def call_openai_profile(snapshot: list[dict]) -> tuple[dict, dict]:
    if not settings.OPENAI_API_KEY:
        return deterministic_stub_profile(snapshot), {"provider": "stub", "usage": {}}

    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    response = client.responses.create(
        model=settings.OPENAI_PROFILE_MODEL,
        instructions=(
            "Eres un evaluador de compatibilidad relacional para una app de citas para adultos. "
            "Devuelve solo JSON valido del esquema. El resultado es orientativo, no clinico."
        ),
        input=build_openai_input(snapshot),
        text={
            "format": {
                "type": "json_schema",
                "name": "compat_profile",
                "strict": True,
                "schema": profile_json_schema(),
            },
            "verbosity": settings.OPENAI_TEXT_VERBOSITY,
        },
        reasoning={"effort": settings.OPENAI_REASONING_EFFORT},
        store=settings.OPENAI_STORE_RESPONSES,
        max_output_tokens=8000,
    )
    payload = json.loads(response.output_text)
    meta = {
        "provider": "openai",
        "response_id": getattr(response, "id", ""),
        "model": getattr(response, "model", settings.OPENAI_PROFILE_MODEL),
        "usage": getattr(response, "usage", None).model_dump() if getattr(response, "usage", None) else {},
    }
    return payload, meta


def moderate_snapshot(snapshot: list[dict]) -> dict:
    text = "\n".join(item.get("answer", "") for item in snapshot)
    local_flags = {flag: any(term in text.lower() for term in terms) for flag, terms in SENSITIVE_TERMS.items()}
    if not settings.OPENAI_API_KEY:
        return {"provider": "local", "flags": local_flags, "blocked": any(local_flags.values())}

    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    response = client.moderations.create(model=settings.OPENAI_MODERATION_MODEL, input=text[:12000])
    result = response.results[0]
    flags = result.categories.model_dump()
    blocked = bool(getattr(result, "flagged", False)) or any(local_flags.values())
    return {"provider": "openai", "flags": {**flags, **local_flags}, "blocked": blocked}


def ensure_catalog() -> None:
    for code, category, label in ATTRIBUTE_CATALOG:
        CompatibilityAttribute.objects.update_or_create(
            code=code,
            defaults={"category": category, "label": label, "min_value": 0, "max_value": 100},
        )


@transaction.atomic
def persist_profile(job: AnalysisJob, payload: dict, meta: dict) -> PsychProfileSnapshot:
    result = validate_profile_payload(payload)
    ensure_catalog()
    PsychProfileSnapshot.objects.filter(user=job.user, is_active=True).update(is_active=False)
    snapshot = PsychProfileSnapshot.objects.create(
        user=job.user,
        analysis_job=job,
        version=result.schema_version,
        summary_es=result.summary_es,
        matching_notes_es=result.matching_notes_es,
        traits_json={code: value.model_dump() for code, value in result.attributes.items()},
        category_scores_json={code: value.model_dump() for code, value in result.category_scores.items()},
        risk_flags_json=result.safety_flags,
        is_active=True,
    )
    attributes = {attribute.code: attribute for attribute in CompatibilityAttribute.objects.all()}
    for code, value in result.attributes.items():
        UserAttributeScore.objects.update_or_create(
            user=job.user,
            attribute=attributes[code],
            version=result.schema_version,
            defaults={
                "score": value.score,
                "confidence": value.confidence,
                "source_job": job,
                "evidence_question_ids": value.evidence_question_ids,
                "rationale_es": value.rationale_es,
            },
        )
    job.status = AnalysisJob.Status.COMPLETED
    job.validation_status = "valid"
    job.response_id = meta.get("response_id", "")
    job.model = meta.get("model", settings.OPENAI_PROFILE_MODEL)
    job.token_usage_json = meta.get("usage", {})
    job.raw_response_json = payload
    job.finished_at = timezone.now()
    job.save(update_fields=["status", "validation_status", "response_id", "model", "token_usage_json", "raw_response_json", "finished_at", "updated_at"])
    return snapshot


def analyze_submission(submission: InterviewSubmission) -> AnalysisJob:
    job, _ = AnalysisJob.objects.get_or_create(
        submission=submission,
        defaults={
            "user": submission.user,
            "input_hash": submission.input_hash,
            "model": settings.OPENAI_PROFILE_MODEL,
            "fallback_model": settings.OPENAI_PROFILE_FALLBACK_MODEL,
        },
    )
    if job.status == AnalysisJob.Status.COMPLETED:
        return job

    job.status = AnalysisJob.Status.RUNNING
    job.attempt_count += 1
    job.started_at = timezone.now()
    job.save(update_fields=["status", "attempt_count", "started_at", "updated_at"])

    snapshot = redact_snapshot(submission.response_snapshot)
    moderation = moderate_snapshot(snapshot)
    job.moderation_flags_json = moderation
    job.save(update_fields=["moderation_flags_json", "updated_at"])

    if moderation.get("blocked"):
        job.status = AnalysisJob.Status.BLOCKED
        job.error = "La entrevista requiere revision de seguridad antes de generar compatibilidad."
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "error", "finished_at", "updated_at"])
        submission.status = InterviewSubmission.Status.BLOCKED
        submission.error = job.error
        submission.save(update_fields=["status", "error", "updated_at"])
        return job

    try:
        payload, meta = call_openai_profile(snapshot)
        persist_profile(job, payload, meta)
        submission.status = InterviewSubmission.Status.COMPLETED
        submission.save(update_fields=["status", "updated_at"])
        generate_match_suggestions.delay(str(job.user_id))
    except Exception as exc:
        job.status = AnalysisJob.Status.FAILED_VALIDATION if "catalogo" in str(exc) or "validation" in str(exc).lower() else AnalysisJob.Status.FAILED
        job.error = str(exc)[:4000]
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "error", "finished_at", "updated_at"])
        submission.status = InterviewSubmission.Status.FAILED
        submission.error = job.error
        submission.save(update_fields=["status", "error", "updated_at"])
    return job
