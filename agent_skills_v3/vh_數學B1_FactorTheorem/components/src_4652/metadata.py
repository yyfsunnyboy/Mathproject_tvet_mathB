from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_4652"
SKILL_ID: Final[str] = "vh_數學B1_FactorTheorem"
SOURCE_REF: Final[str] = "src_4652"
SOURCE_KIND: Final[str] = "example"
TEXTBOOK_EXAMPLE_ID: Final[int] = 4652
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 10
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = "factor_theorem_root_factor"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = "factor_theorem_quadratic_factor_params"

TARGET_TASK: Final[str] = "factor_theorem_quadratic_factor_params_written"
TEMPLATE_SLOT: Final[str] = "factor_theorem_quadratic_factor_params_written"
PROBLEM_TYPE_ID: Final[str] = "factor_theorem_quadratic_factor_params_written"
PRESENTATION_MODE: Final[str] = "short_answer"
RESPONSE_MODE: Final[str] = "short_answer"
INTERACTION_TYPE: Final[str] = "short_answer"
ANSWER_VALUE_TYPE: Final[str] = "multi_part"
ANSWER_TYPE: Final[str] = "multi_part"
LEGACY_ANSWER_TYPE: Final[str] = "expression"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.polynomial_domain.build_polynomial_matrix",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "multi_part_answer_checker",
    "equivalence_type": "multi_part_answer",
    "response_mode": "short_answer",
    "interaction_type": "short_answer",
    "answer_value_type": "expression",
    "answer_type": "multi_part",
    "module": "core.checkers.structured_text_checker",
}

GENERATOR_READINESS: Final[str] = "verified"

SEMANTIC_REQUIRED_CONCEPTS: Final[tuple[str, ...]] = (
    
)
MATH_OBJECTS: Final[tuple[str, ...]] = (
    
)
TAXONOMY_PATH: Final[str] = "algebra"
