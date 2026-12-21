from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_2101990"
SKILL_ID: Final[str] = "gh_IndependentEvents"
SOURCE_REF: Final[str] = "src_2101990"
SOURCE_KIND: Final[str] = "test"
TEXTBOOK_EXAMPLE_ID: Final[int] = 2101990
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 30
DIFFICULTY_LEVEL: Final[str] = "hard"
DOMAIN_OPERATION: Final[str] = "m4a_u07_assessment_figure_drawing_with_and_without_replacement"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = ""

TARGET_TASK: Final[str] = "m4a_u07_assessment_figure_drawing_with_and_without_replacement"
TEMPLATE_SLOT: Final[str] = "m4a_u07_assessment_figure_drawing_with_and_without_replacement"
PROBLEM_TYPE_ID: Final[str] = "m4a_u07_assessment_figure_drawing_with_and_without_replacement"
PRESENTATION_MODE: Final[str] = "multi_part"
RESPONSE_MODE: Final[str] = "multi_part"
INTERACTION_TYPE: Final[str] = "multi_part"
ANSWER_VALUE_TYPE: Final[str] = "structured_parts"
ANSWER_TYPE: Final[str] = "structured_parts"
LEGACY_ANSWER_TYPE: Final[str] = "structured_parts"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.promoted.math4a_u07_conditional_probability.domain.build_source",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "math4a_u07_verified_answer_checker",
    "equivalence_type": "math4a_u07_verified",
    "response_mode": "multi_part",
    "interaction_type": "multi_part",
    "answer_value_type": "structured_parts",
    "answer_type": "structured_parts",
    "module": "core.gencode.runtime_skill_wrapper",
}

GENERATOR_READINESS: Final[str] = "draft"

SEMANTIC_REQUIRED_CONCEPTS: Final[tuple[str, ...]] = (

)
MATH_OBJECTS: Final[tuple[str, ...]] = (

)
TAXONOMY_PATH: Final[str] = "algebra"
