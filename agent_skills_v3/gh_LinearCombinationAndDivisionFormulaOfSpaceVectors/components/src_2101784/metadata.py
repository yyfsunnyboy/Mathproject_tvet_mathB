from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_2101784"
SKILL_ID: Final[str] = "gh_LinearCombinationAndDivisionFormulaOfSpaceVectors"
SOURCE_REF: Final[str] = "src_2101784"
SOURCE_KIND: Final[str] = "example"
TEXTBOOK_EXAMPLE_ID: Final[int] = 2101784
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 10
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = "m4a_u02_linear_combination_region_drawing"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = ""

TARGET_TASK: Final[str] = "m4a_u02_linear_combination_region_drawing"
TEMPLATE_SLOT: Final[str] = "m4a_u02_linear_combination_region_drawing"
PROBLEM_TYPE_ID: Final[str] = "m4a_u02_linear_combination_region_drawing"
PRESENTATION_MODE: Final[str] = "drawing"
RESPONSE_MODE: Final[str] = "drawing"
INTERACTION_TYPE: Final[str] = "drawing"
ANSWER_VALUE_TYPE: Final[str] = "drawing"
ANSWER_TYPE: Final[str] = "drawing"
LEGACY_ANSWER_TYPE: Final[str] = "drawing"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.promoted.math4a_u02_space_vector_coordinates.domain.build_source",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "math4a_u02_verified_answer_checker",
    "equivalence_type": "math4a_u02_verified",
    "response_mode": "drawing",
    "interaction_type": "drawing",
    "answer_value_type": "drawing",
    "answer_type": "drawing",
    "module": "core.gencode.runtime_skill_wrapper",
}

GENERATOR_READINESS: Final[str] = "draft"

SEMANTIC_REQUIRED_CONCEPTS: Final[tuple[str, ...]] = (

)
MATH_OBJECTS: Final[tuple[str, ...]] = (

)
TAXONOMY_PATH: Final[str] = "algebra"
