from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_2101257"
SKILL_ID: Final[str] = "gh_TrigonometricRatiosOfGeneralizedAngles"
SOURCE_REF: Final[str] = "src_2101257"
SOURCE_KIND: Final[str] = "example"
TEXTBOOK_EXAMPLE_ID: Final[int] = 2101257
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 10
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = "cosine_from_sine_and_quadrant"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = "cosine_from_sine_and_quadrant"

TARGET_TASK: Final[str] = "cosine_from_sine_and_quadrant"
TEMPLATE_SLOT: Final[str] = "cosine_from_sine_and_quadrant"
PROBLEM_TYPE_ID: Final[str] = "cosine_from_sine_and_quadrant"
PRESENTATION_MODE: Final[str] = "short_answer"
RESPONSE_MODE: Final[str] = "short_answer"
INTERACTION_TYPE: Final[str] = "short_answer"
ANSWER_VALUE_TYPE: Final[str] = "numeric_or_radical"
ANSWER_TYPE: Final[str] = "numeric_or_radical"
LEGACY_ANSWER_TYPE: Final[str] = "numeric_or_radical"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.promoted.gh_math2_unit11_trigonometry.build",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "expression_checker",
    "equivalence_type": "algebraic_equivalent",
    "response_mode": "short_answer",
    "interaction_type": "short_answer",
    "answer_value_type": "numeric_or_radical",
    "answer_type": "numeric_or_radical",
    "module": "core.checkers.structured_text_checker",
}

GENERATOR_READINESS: Final[str] = "draft"

SEMANTIC_REQUIRED_CONCEPTS: Final[tuple[str, ...]] = (

)
MATH_OBJECTS: Final[tuple[str, ...]] = (

)
TAXONOMY_PATH: Final[str] = "algebra"
