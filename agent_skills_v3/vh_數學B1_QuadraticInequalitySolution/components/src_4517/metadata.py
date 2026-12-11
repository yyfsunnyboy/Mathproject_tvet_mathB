from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = 'src_4517'
SKILL_ID: Final[str] = 'vh_數學B1_QuadraticInequalitySolution'
SOURCE_REF: Final[str] = 'src_4517'
SOURCE_KIND: Final[str] = "example"
TEXTBOOK_EXAMPLE_ID: Final[int] = 4517
IS_REQUIRED_CORE: Final[bool] = False
ORDER_WEIGHT: Final[int] = 10
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = 'applied_quadratic_inequality_problem'
TARGET_TASK: Final[str] = 'applied_quadratic_inequality_problem'
TEMPLATE_SLOT: Final[str] = 'applied_quadratic_inequality_problem'
PROBLEM_TYPE_ID: Final[str] = 'quadratic_inequality_bounded_geometry_multiple_choice'
PRESENTATION_MODE: Final[str] = 'short_answer'
RESPONSE_MODE: Final[str] = 'short_answer'
INTERACTION_TYPE: Final[str] = 'short_answer'
ANSWER_VALUE_TYPE: Final[str] = 'interval'
ANSWER_TYPE: Final[str] = 'interval'
LEGACY_ANSWER_TYPE: Final[str] = 'interval'
DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.gencode.slot_generators.generate_from_problem_type_spec",
)
ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": 'interval_checker',
    "equivalence_type": 'interval_equivalence',
    "response_mode": 'short_answer',
    "interaction_type": 'short_answer',
    "answer_value_type": 'interval',
    "answer_type": 'interval',
    "module": "core.gencode.runtime_skill_wrapper",
}
GENERATOR_READINESS: Final[str] = "runtime_ready"
