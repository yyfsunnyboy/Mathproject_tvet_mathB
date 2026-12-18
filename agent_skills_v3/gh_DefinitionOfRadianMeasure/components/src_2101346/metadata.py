from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_2101346"
SKILL_ID: Final[str] = "gh_DefinitionOfRadianMeasure"
SOURCE_REF: Final[str] = "src_2101346"
SOURCE_KIND: Final[str] = "example"
TEXTBOOK_EXAMPLE_ID: Final[int] = 2101346
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 10
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = "m3a_u01_coterminal_multiselect"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = ""

TARGET_TASK: Final[str] = "m3a_u01_coterminal_multiselect"
TEMPLATE_SLOT: Final[str] = "m3a_u01_coterminal_multiselect"
PROBLEM_TYPE_ID: Final[str] = "m3a_u01_coterminal_multiselect"
PRESENTATION_MODE: Final[str] = "multi_choice"
RESPONSE_MODE: Final[str] = "multi_choice"
INTERACTION_TYPE: Final[str] = "multi_choice"
ANSWER_VALUE_TYPE: Final[str] = "multi_choice"
ANSWER_TYPE: Final[str] = "multi_choice"
LEGACY_ANSWER_TYPE: Final[str] = "multi_choice"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.promoted.math3a_u01_radians.domain.build_source",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "choice_label_checker",
    "equivalence_type": "unordered_solution_set",
    "response_mode": "multi_choice",
    "interaction_type": "multi_choice",
    "answer_value_type": "multi_choice",
    "answer_type": "multi_choice",
    "module": "core.gencode.runtime_skill_wrapper",
}

GENERATOR_READINESS: Final[str] = "draft"

SEMANTIC_REQUIRED_CONCEPTS: Final[tuple[str, ...]] = (

)
MATH_OBJECTS: Final[tuple[str, ...]] = (

)
TAXONOMY_PATH: Final[str] = "algebra"
