from __future__ import annotations

from typing import Any

from core.domain.exponential_logarithmic_domain import build_exponential_logarithmic_matrix
from core.gencode.exponential_logarithmic_capability_adapter import adapt_exponential_logarithmic_matrix

PRESENTATION_MODE = 'single_choice'
ANSWER_TYPE = 'single_choice'
PROBLEM_TYPE_ID = 'log_equation_product_quadratic__choice'
DOMAIN_OPERATION = 'log_equation_product_quadratic'
TEXTBOOK_EXAMPLE_ID = 12263
DEFAULT_COMPONENT_ID = "src_12263"


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    matrix = build_exponential_logarithmic_matrix(
        seed,
        {
            "skill_id": 'vh_數學B3_SubSection_4_4_2',
            "problem_type_id": PROBLEM_TYPE_ID,
            "textbook_example_id": TEXTBOOK_EXAMPLE_ID,
            "presentation": PRESENTATION_MODE,
        },
    )
    payload = adapt_exponential_logarithmic_matrix(
        matrix,
        domain_operation=DOMAIN_OPERATION,
        presentation_mode=PRESENTATION_MODE,
        answer_type=ANSWER_TYPE,
        component_id=str(kwargs.get("component_id") or DEFAULT_COMPONENT_ID),
        textbook_example_id=TEXTBOOK_EXAMPLE_ID,
        seed=seed,
    )
    payload["component_id"] = str(kwargs.get("component_id") or DEFAULT_COMPONENT_ID)
    payload["seed"] = seed
    payload["domain_matrix"] = matrix
    payload["skill_id"] = 'vh_數學B3_SubSection_4_4_2'
    payload["problem_type_id"] = PROBLEM_TYPE_ID
    return payload
