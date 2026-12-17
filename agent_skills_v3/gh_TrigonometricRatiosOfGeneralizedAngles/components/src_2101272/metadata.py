from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_2101272"
SKILL_ID: Final[str] = "gh_TrigonometricRatiosOfGeneralizedAngles"
SOURCE_REF: Final[str] = "src_2101272"
SOURCE_KIND: Final[str] = "quiz"
TEXTBOOK_EXAMPLE_ID: Final[int] = 2101272
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 20
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = "calculator_trig_rounding"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = "calculator_trig_rounding"

TARGET_TASK: Final[str] = "calculator_trig_rounding"
TEMPLATE_SLOT: Final[str] = "calculator_trig_rounding"
PROBLEM_TYPE_ID: Final[str] = "calculator_trig_rounding"
PRESENTATION_MODE: Final[str] = "short_answer"
RESPONSE_MODE: Final[str] = "short_answer"
INTERACTION_TYPE: Final[str] = "short_answer"
ANSWER_VALUE_TYPE: Final[str] = "rational"
ANSWER_TYPE: Final[str] = "rational"
LEGACY_ANSWER_TYPE: Final[str] = "rational"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.promoted.gh_math2_unit11_trigonometry.build",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "rational_checker",
    "equivalence_type": "rational_equivalent",
    "response_mode": "short_answer",
    "interaction_type": "short_answer",
    "answer_value_type": "rational",
    "answer_type": "rational",
    "module": "core.checkers.structured_text_checker",
}

GENERATOR_READINESS: Final[str] = "draft"

SEMANTIC_REQUIRED_CONCEPTS: Final[tuple[str, ...]] = (

)
MATH_OBJECTS: Final[tuple[str, ...]] = (

)
TAXONOMY_PATH: Final[str] = "algebra"
