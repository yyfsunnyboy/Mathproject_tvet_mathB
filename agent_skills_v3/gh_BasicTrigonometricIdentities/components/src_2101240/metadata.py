from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_2101240"
SKILL_ID: Final[str] = "gh_BasicTrigonometricIdentities"
SOURCE_REF: Final[str] = "src_2101240"
SOURCE_KIND: Final[str] = "example"
TEXTBOOK_EXAMPLE_ID: Final[int] = 2101240
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 10
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = "gh_math2_acute_sum_to_reciprocal_ratios"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = "gh_math2_acute_sum_to_reciprocal_ratios"

TARGET_TASK: Final[str] = "gh_math2_acute_sum_to_reciprocal_ratios"
TEMPLATE_SLOT: Final[str] = "gh_math2_acute_sum_to_reciprocal_ratios"
PROBLEM_TYPE_ID: Final[str] = "gh_math2_acute_sum_to_reciprocal_ratios"
PRESENTATION_MODE: Final[str] = "short_answer"
RESPONSE_MODE: Final[str] = "short_answer"
INTERACTION_TYPE: Final[str] = "short_answer"
ANSWER_VALUE_TYPE: Final[str] = "rational"
ANSWER_TYPE: Final[str] = "rational"
LEGACY_ANSWER_TYPE: Final[str] = "rational"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.promoted.gh_math2_unit10_candidate.domain.build",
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
