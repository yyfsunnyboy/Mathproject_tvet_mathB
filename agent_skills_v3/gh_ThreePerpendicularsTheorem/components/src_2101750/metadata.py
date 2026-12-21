from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_2101750"
SKILL_ID: Final[str] = "gh_ThreePerpendicularsTheorem"
SOURCE_REF: Final[str] = "src_2101750"
SOURCE_KIND: Final[str] = "quiz"
TEXTBOOK_EXAMPLE_ID: Final[int] = 2101750
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 20
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = "m4a_u01_three_view_drawing_reference"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = ""

TARGET_TASK: Final[str] = "m4a_u01_three_view_drawing_reference"
TEMPLATE_SLOT: Final[str] = "m4a_u01_three_view_drawing_reference"
PROBLEM_TYPE_ID: Final[str] = "m4a_u01_three_view_drawing_reference"
PRESENTATION_MODE: Final[str] = "drawing"
RESPONSE_MODE: Final[str] = "drawing"
INTERACTION_TYPE: Final[str] = "drawing"
ANSWER_VALUE_TYPE: Final[str] = "drawing"
ANSWER_TYPE: Final[str] = "drawing"
LEGACY_ANSWER_TYPE: Final[str] = "drawing"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.promoted.math4a_u01_space_concepts.domain.build_source",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "math4a_u01_verified_answer_checker",
    "equivalence_type": "math4a_u01_verified",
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
