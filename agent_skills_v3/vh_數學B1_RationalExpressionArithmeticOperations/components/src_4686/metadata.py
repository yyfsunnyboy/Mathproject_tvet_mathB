from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_4686"
SKILL_ID: Final[str] = "vh_數學B1_RationalExpressionArithmeticOperations"
SOURCE_REF: Final[str] = "src_4686"
SOURCE_KIND: Final[str] = "example"
TEXTBOOK_EXAMPLE_ID: Final[int] = 4686
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 10
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = "rational_expression_arithmetic"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = "rational_expression_arithmetic"

TARGET_TASK: Final[str] = "rational_expression_arithmetic_multiply"
TEMPLATE_SLOT: Final[str] = "rational_expression_arithmetic_multiply"
PROBLEM_TYPE_ID: Final[str] = "rational_expression_arithmetic_multiply"
PRESENTATION_MODE: Final[str] = "short_answer"
RESPONSE_MODE: Final[str] = "short_answer"
INTERACTION_TYPE: Final[str] = "short_answer"
ANSWER_VALUE_TYPE: Final[str] = "expression"
ANSWER_TYPE: Final[str] = "expression"
LEGACY_ANSWER_TYPE: Final[str] = "expression"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.polynomial_domain.build_polynomial_matrix",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "expression_checker",
    "equivalence_type": "algebraic_equivalent",
    "response_mode": "short_answer",
    "interaction_type": "short_answer",
    "answer_value_type": "expression",
    "answer_type": "expression",
    "module": "core.checkers.structured_text_checker",
}

GENERATOR_READINESS: Final[str] = "verified"

SEMANTIC_REQUIRED_CONCEPTS: Final[tuple[str, ...]] = (
    
)
MATH_OBJECTS: Final[tuple[str, ...]] = (
    
)
TAXONOMY_PATH: Final[str] = "algebra"
