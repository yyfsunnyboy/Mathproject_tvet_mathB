from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_2101348"
SKILL_ID: Final[str] = "gh_DefinitionOfRadianMeasure"
SOURCE_REF: Final[str] = "src_2101348"
SOURCE_KIND: Final[str] = "quiz"
TEXTBOOK_EXAMPLE_ID: Final[int] = 2101348
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 20
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = "m3a_u01_closest_degree"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = ""

TARGET_TASK: Final[str] = "m3a_u01_closest_degree"
TEMPLATE_SLOT: Final[str] = "m3a_u01_closest_degree"
PROBLEM_TYPE_ID: Final[str] = "m3a_u01_closest_degree"
PRESENTATION_MODE: Final[str] = "single_choice"
RESPONSE_MODE: Final[str] = "single_choice"
INTERACTION_TYPE: Final[str] = "single_choice"
ANSWER_VALUE_TYPE: Final[str] = "choice_label"
ANSWER_TYPE: Final[str] = "choice_label"
LEGACY_ANSWER_TYPE: Final[str] = "choice_label"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.promoted.math3a_u01_radians.domain.build_source",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "choice_label_checker",
    "equivalence_type": "choice_label",
    "response_mode": "single_choice",
    "interaction_type": "single_choice",
    "answer_value_type": "choice_label",
    "answer_type": "choice_label",
    "module": "core.checkers.choice_label_checker",
}

GENERATOR_READINESS: Final[str] = "draft"

SEMANTIC_REQUIRED_CONCEPTS: Final[tuple[str, ...]] = (

)
MATH_OBJECTS: Final[tuple[str, ...]] = (

)
TAXONOMY_PATH: Final[str] = "algebra"
