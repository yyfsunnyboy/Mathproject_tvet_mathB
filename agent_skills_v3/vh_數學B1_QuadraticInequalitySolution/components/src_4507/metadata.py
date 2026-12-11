from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = 'src_4507'
SKILL_ID: Final[str] = 'vh_數學B1_QuadraticInequalitySolution'
SOURCE_REF: Final[str] = 'src_4507'
SOURCE_KIND: Final[str] = "example"
TEXTBOOK_EXAMPLE_ID: Final[int] = 4507
IS_REQUIRED_CORE: Final[bool] = False
ORDER_WEIGHT: Final[int] = 10
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = 'reverse_quadratic_inequality_coefficients'
TARGET_TASK: Final[str] = 'reverse_quadratic_inequality_coefficients'
TEMPLATE_SLOT: Final[str] = 'reverse_quadratic_inequality_coefficients'
PROBLEM_TYPE_ID: Final[str] = 'integer_reverse_quadratic_inequality_coefficients_multiple_choice'
PRESENTATION_MODE: Final[str] = 'single_choice'
RESPONSE_MODE: Final[str] = 'single_choice'
INTERACTION_TYPE: Final[str] = 'single_choice'
ANSWER_VALUE_TYPE: Final[str] = 'choice_label'
ANSWER_TYPE: Final[str] = 'choice_label'
LEGACY_ANSWER_TYPE: Final[str] = 'choice_label'
DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.gencode.slot_generators.generate_from_problem_type_spec",
)
ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": 'choice_label_checker',
    "equivalence_type": 'choice_label',
    "response_mode": 'single_choice',
    "interaction_type": 'single_choice',
    "answer_value_type": 'choice_label',
    "answer_type": 'choice_label',
    "module": "core.gencode.runtime_skill_wrapper",
}
GENERATOR_READINESS: Final[str] = "runtime_ready"
