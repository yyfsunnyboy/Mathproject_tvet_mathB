from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_2101594"
SKILL_ID: Final[str] = "gh_VectorRepresentation"
SOURCE_REF: Final[str] = "src_2101594"
SOURCE_KIND: Final[str] = "example"
TEXTBOOK_EXAMPLE_ID: Final[int] = 2101594
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 10
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = "m3a_u08_src_2101594"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = ""

TARGET_TASK: Final[str] = "m3a_u08_src_2101594"
TEMPLATE_SLOT: Final[str] = "m3a_u08_src_2101594"
PROBLEM_TYPE_ID: Final[str] = "m3a_u08_src_2101594"
PRESENTATION_MODE: Final[str] = "multi_choice"
RESPONSE_MODE: Final[str] = "multi_choice"
INTERACTION_TYPE: Final[str] = "multi_choice"
ANSWER_VALUE_TYPE: Final[str] = "choice_label_set"
ANSWER_TYPE: Final[str] = "choice_label_set"
LEGACY_ANSWER_TYPE: Final[str] = "multi_choice"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.promoted.math3a_u08_plane_vectors.domain.build_source",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "math3a_u08_verified_answer_checker",
    "equivalence_type": "math3a_u08_verified",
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
