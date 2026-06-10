from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from apps.compatibility.catalog import ATTRIBUTE_CATALOG

ATTRIBUTE_CODES = [code for code, _, _ in ATTRIBUTE_CATALOG]
CATEGORY_CODES = sorted({category for _, category, _ in ATTRIBUTE_CATALOG})
QUESTION_CODES = {f"q{i:02d}" for i in range(1, 26)}


class AttributeResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    score: int = Field(ge=0, le=100)
    confidence: float = Field(ge=0, le=1)
    evidence_question_ids: list[str] = Field(default_factory=list)
    rationale_es: str = Field(default="")
    missing_reason: str | None = None

    @field_validator("evidence_question_ids")
    @classmethod
    def valid_question_ids(cls, value: list[str]) -> list[str]:
        invalid = [item for item in value if item not in QUESTION_CODES]
        if invalid:
            raise ValueError(f"question ids invalidos: {invalid}")
        return value


class CategoryScore(BaseModel):
    model_config = ConfigDict(extra="forbid")

    score: int = Field(ge=0, le=100)
    confidence: float = Field(ge=0, le=1)


class Dealbreaker(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    strength: int = Field(ge=0, le=100)
    evidence_question_ids: list[str] = Field(default_factory=list)


class CompatProfileResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: str
    language: str
    attributes: dict[str, AttributeResult]
    category_scores: dict[str, CategoryScore]
    dealbreakers: list[Dealbreaker] = Field(default_factory=list)
    safety_flags: dict[str, bool] = Field(default_factory=dict)
    summary_es: str
    matching_notes_es: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_fixed_catalog(self):
        expected = set(ATTRIBUTE_CODES)
        received = set(self.attributes.keys())
        if received != expected:
            missing = sorted(expected - received)
            extra = sorted(received - expected)
            raise ValueError(f"catalogo de atributos invalido missing={missing} extra={extra}")
        category_set = set(self.category_scores.keys())
        if not set(CATEGORY_CODES).issubset(category_set):
            raise ValueError("faltan category_scores requeridos")
        return self


def validate_profile_payload(payload: dict) -> CompatProfileResult:
    try:
        return CompatProfileResult.model_validate(payload)
    except ValidationError as exc:
        raise ValueError(exc.json()) from exc


def profile_json_schema() -> dict:
    attribute_schema = {
        "type": "object",
        "properties": {
            code: {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "score": {"type": "integer", "minimum": 0, "maximum": 100},
                    "confidence": {"type": "number", "minimum": 0, "maximum": 1},
                    "evidence_question_ids": {
                        "type": "array",
                        "items": {"type": "string", "enum": sorted(QUESTION_CODES)},
                    },
                    "rationale_es": {"type": "string", "maxLength": 360},
                    "missing_reason": {"type": ["string", "null"], "maxLength": 120},
                },
                "required": ["score", "confidence", "evidence_question_ids", "rationale_es", "missing_reason"],
            }
            for code in ATTRIBUTE_CODES
        },
        "additionalProperties": False,
        "required": ATTRIBUTE_CODES,
    }
    category_score_schema = {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            category: {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "score": {"type": "integer", "minimum": 0, "maximum": 100},
                    "confidence": {"type": "number", "minimum": 0, "maximum": 1},
                },
                "required": ["score", "confidence"],
            }
            for category in CATEGORY_CODES
        },
        "required": CATEGORY_CODES,
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": {"type": "string", "const": "compat_profile_v1"},
            "language": {"type": "string", "const": "es"},
            "attributes": attribute_schema,
            "category_scores": category_score_schema,
            "dealbreakers": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "id": {"type": "string"},
                        "strength": {"type": "integer", "minimum": 0, "maximum": 100},
                        "evidence_question_ids": {"type": "array", "items": {"type": "string", "enum": sorted(QUESTION_CODES)}},
                    },
                    "required": ["id", "strength", "evidence_question_ids"],
                },
            },
            "safety_flags": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "self_harm": {"type": "boolean"},
                    "coercion_or_abuse": {"type": "boolean"},
                    "minor": {"type": "boolean"},
                    "violence": {"type": "boolean"},
                },
                "required": ["self_harm", "coercion_or_abuse", "minor", "violence"],
            },
            "summary_es": {"type": "string", "maxLength": 900},
            "matching_notes_es": {"type": "array", "items": {"type": "string", "maxLength": 240}},
        },
        "required": [
            "schema_version",
            "language",
            "attributes",
            "category_scores",
            "dealbreakers",
            "safety_flags",
            "summary_es",
            "matching_notes_es",
        ],
    }
