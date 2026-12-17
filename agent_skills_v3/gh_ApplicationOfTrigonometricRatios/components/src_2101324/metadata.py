from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_2101324"
SKILL_ID: Final[str] = "gh_ApplicationOfTrigonometricRatios"
SOURCE_REF: Final[str] = "src_2101324"
SOURCE_KIND: Final[str] = "quiz"
TEXTBOOK_EXAMPLE_ID: Final[int] = 2101324
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 20
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = "point_angle_line_equation"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = "point_angle_line_equation"

TARGET_TASK: Final[str] = "point_angle_line_equation"
TEMPLATE_SLOT: Final[str] = "point_angle_line_equation"
PROBLEM_TYPE_ID: Final[str] = "point_angle_line_equation"
PRESENTATION_MODE: Final[str] = "short_answer"
RESPONSE_MODE: Final[str] = "short_answer"
INTERACTION_TYPE: Final[str] = "short_answer"
ANSWER_VALUE_TYPE: Final[str] = "linear_equation"
ANSWER_TYPE: Final[str] = "linear_equation"
LEGACY_ANSWER_TYPE: Final[str] = "linear_equation"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.promoted.general_high_math2_triangle.build",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "linear_equation_equivalent_checker",
    "equivalence_type": "equation_equivalent",
    "response_mode": "short_answer",
    "interaction_type": "short_answer",
    "answer_value_type": "linear_equation",
    "answer_type": "linear_equation",
    "module": "core.checkers.structured_text_checker",
}

GENERATOR_READINESS: Final[str] = "draft"

SEMANTIC_REQUIRED_CONCEPTS: Final[tuple[str, ...]] = (

)
MATH_OBJECTS: Final[tuple[str, ...]] = (

)
TAXONOMY_PATH: Final[str] = "algebra"
