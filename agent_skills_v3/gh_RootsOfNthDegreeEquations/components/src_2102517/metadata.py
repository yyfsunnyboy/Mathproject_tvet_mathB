from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_2102517"
SKILL_ID: Final[str] = "gh_RootsOfNthDegreeEquations"
SOURCE_REF: Final[str] = "src_2102517"
SOURCE_KIND: Final[str] = "example"
TEXTBOOK_EXAMPLE_ID: Final[int] = 2102517
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 10
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = "elective_a2_u03_quartic_given_complex_root_parameters"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = ""

TARGET_TASK: Final[str] = "elective_a2_u03_quartic_given_complex_root_parameters"
TEMPLATE_SLOT: Final[str] = "elective_a2_u03_quartic_given_complex_root_parameters"
PROBLEM_TYPE_ID: Final[str] = "elective_a2_u03_quartic_given_complex_root_parameters"
PRESENTATION_MODE: Final[str] = "multi_part"
RESPONSE_MODE: Final[str] = "multi_part"
INTERACTION_TYPE: Final[str] = "multi_part"
ANSWER_VALUE_TYPE: Final[str] = "structured_parts"
ANSWER_TYPE: Final[str] = "structured_parts"
LEGACY_ANSWER_TYPE: Final[str] = "structured_parts"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.promoted.elective_a2_u03_complex_polynomial_roots.domain.build_source",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "elective_a2_u03_verified_answer_checker",
    "equivalence_type": "elective_a2_u03_verified",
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
