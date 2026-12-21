from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_2101397"
SKILL_ID: Final[str] = "gh_SineAndCosineFunctionGraphs"
SOURCE_REF: Final[str] = "src_2101397"
SOURCE_KIND: Final[str] = "quiz"
TEXTBOOK_EXAMPLE_ID: Final[int] = 2101397
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 20
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = "m3a_u02_stretch_and_vertical_shift_draw"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = ""

TARGET_TASK: Final[str] = "m3a_u02_stretch_and_vertical_shift_draw"
TEMPLATE_SLOT: Final[str] = "m3a_u02_stretch_and_vertical_shift_draw"
PROBLEM_TYPE_ID: Final[str] = "m3a_u02_stretch_and_vertical_shift_draw"
PRESENTATION_MODE: Final[str] = "multiple_inputs"
RESPONSE_MODE: Final[str] = "multi_part"
INTERACTION_TYPE: Final[str] = "multi_part"
ANSWER_VALUE_TYPE: Final[str] = "expression"
ANSWER_TYPE: Final[str] = "expression"
LEGACY_ANSWER_TYPE: Final[str] = "expression"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.promoted.math3a_u02_trig_graphs.domain.build_source",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "math3a_u02_verified_answer_checker",
    "equivalence_type": "multi_part_answer",
    "response_mode": "multi_part",
    "interaction_type": "multi_part",
    "answer_value_type": "expression",
    "answer_type": "expression",
    "module": "core.gencode.runtime_skill_wrapper",
}

GENERATOR_READINESS: Final[str] = "draft"

SEMANTIC_REQUIRED_CONCEPTS: Final[tuple[str, ...]] = (

)
MATH_OBJECTS: Final[tuple[str, ...]] = (

)
TAXONOMY_PATH: Final[str] = "algebra"
