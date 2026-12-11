from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = 'src_4518'
SKILL_ID: Final[str] = 'vh_數學B1_QuadraticInequalitySolution'
SOURCE_REF: Final[str] = 'src_4518'
SOURCE_KIND: Final[str] = "example"
TEXTBOOK_EXAMPLE_ID: Final[int] = 4518
IS_REQUIRED_CORE: Final[bool] = False
ORDER_WEIGHT: Final[int] = 10
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = 'solve_quadratic_inequality_special_cases'
TARGET_TASK: Final[str] = 'solve_quadratic_inequality_special_cases'
TEMPLATE_SLOT: Final[str] = 'solve_quadratic_inequality_special_cases'
PROBLEM_TYPE_ID: Final[str] = 'integer_solve_quadratic_inequality_parameter_range_multiple_choice'
PRESENTATION_MODE: Final[str] = 'single_choice'
RESPONSE_MODE: Final[str] = 'short_answer'
INTERACTION_TYPE: Final[str] = 'short_answer'
ANSWER_VALUE_TYPE: Final[str] = 'choice_label'
ANSWER_TYPE: Final[str] = 'single_choice'
LEGACY_ANSWER_TYPE: Final[str] = 'text_short'
DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.gencode.slot_generators.generate_from_problem_type_spec",
)
ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": 'text_short_checker',
    "equivalence_type": 'exact_string',
    "response_mode": 'short_answer',
    "interaction_type": 'short_answer',
    "answer_value_type": 'text_short',
    "answer_type": 'text_short',
    "module": "core.gencode.runtime_skill_wrapper",
}
GENERATOR_READINESS: Final[str] = "runtime_ready"
