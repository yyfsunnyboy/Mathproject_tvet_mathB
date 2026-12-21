from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_2101497"
SKILL_ID: Final[str] = "gh_ExponentialFunctionsAndTheirGraphs"
SOURCE_REF: Final[str] = "src_2101497"
SOURCE_KIND: Final[str] = "quiz"
TEXTBOOK_EXAMPLE_ID: Final[int] = 2101497
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 20
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = "m3a_u05_reflect_and_compare_exponential_curves"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = ""

TARGET_TASK: Final[str] = "m3a_u05_reflect_and_compare_exponential_curves"
TEMPLATE_SLOT: Final[str] = "m3a_u05_reflect_and_compare_exponential_curves"
PROBLEM_TYPE_ID: Final[str] = "m3a_u05_reflect_and_compare_exponential_curves"
PRESENTATION_MODE: Final[str] = "multi_choice"
RESPONSE_MODE: Final[str] = "multi_choice"
INTERACTION_TYPE: Final[str] = "multi_choice"
ANSWER_VALUE_TYPE: Final[str] = "choice_label_set"
ANSWER_TYPE: Final[str] = "choice_label_set"
LEGACY_ANSWER_TYPE: Final[str] = "multi_choice"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.promoted.math3a_u05_exponential_functions.domain.build_source",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "math3a_u05_verified_answer_checker",
    "equivalence_type": "math3a_u05_verified",
    "response_mode": "multi_choice",
    "interaction_type": "multi_choice",
    "answer_value_type": "choice_label_set",
    "answer_type": "choice_label_set",
    "module": "core.gencode.runtime_skill_wrapper",
}

GENERATOR_READINESS: Final[str] = "draft"

SEMANTIC_REQUIRED_CONCEPTS: Final[tuple[str, ...]] = (

)
MATH_OBJECTS: Final[tuple[str, ...]] = (

)
TAXONOMY_PATH: Final[str] = "algebra"
