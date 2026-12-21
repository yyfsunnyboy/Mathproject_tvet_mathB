from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_2101503"
SKILL_ID: Final[str] = "gh_ExponentialFunctionsAndTheirGraphs"
SOURCE_REF: Final[str] = "src_2101503"
SOURCE_KIND: Final[str] = "test"
TEXTBOOK_EXAMPLE_ID: Final[int] = 2101503
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 30
DIFFICULTY_LEVEL: Final[str] = "hard"
DOMAIN_OPERATION: Final[str] = "m3a_u05_worksheet_06_task"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = ""

TARGET_TASK: Final[str] = "m3a_u05_worksheet_06_task"
TEMPLATE_SLOT: Final[str] = "m3a_u05_worksheet_06_task"
PROBLEM_TYPE_ID: Final[str] = "m3a_u05_worksheet_06_task"
PRESENTATION_MODE: Final[str] = "ordered_matching"
RESPONSE_MODE: Final[str] = "ordered_matching"
INTERACTION_TYPE: Final[str] = "ordered_matching"
ANSWER_VALUE_TYPE: Final[str] = "ordered_matching"
ANSWER_TYPE: Final[str] = "ordered_matching"
LEGACY_ANSWER_TYPE: Final[str] = "ordered_matching"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.promoted.math3a_u05_exponential_functions.domain.build_source",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "math3a_u05_verified_answer_checker",
    "equivalence_type": "math3a_u05_verified",
    "response_mode": "ordered_matching",
    "interaction_type": "ordered_matching",
    "answer_value_type": "ordered_matching",
    "answer_type": "ordered_matching",
    "module": "core.gencode.runtime_skill_wrapper",
}

GENERATOR_READINESS: Final[str] = "draft"

SEMANTIC_REQUIRED_CONCEPTS: Final[tuple[str, ...]] = (

)
MATH_OBJECTS: Final[tuple[str, ...]] = (

)
TAXONOMY_PATH: Final[str] = "algebra"
