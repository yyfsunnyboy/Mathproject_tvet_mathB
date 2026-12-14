from __future__ import annotations
from typing import Any
from random import Random
from core.domain.statistics.descriptive_statistics_domain import build_descriptive_statistics_matrix
from core.gencode.domain_matrix_adapter import convert_domain_matrix_to_question_payload

PRESENTATION_MODE = "single_choice"
ANSWER_TYPE = "single_choice"
PROBLEM_TYPE_ID = "empirical_rule_population_count"
TEXTBOOK_EXAMPLE_ID = 3897
DEFAULT_COMPONENT_ID = "src_3897"
SKILL_ID = "vh_數學B4_NormalDistributionAndEmpiricalRule"

def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    constraints = {
        "question_text": "某校500位新生第一次數學段考成績平均分數是58分，標準差是4分，若成績呈常態分配，則成績介於62到54分的學生約有多少人？",
        "textbook_example_id": 3897,
        "presentation_mode": "single_choice",
    }
    rng = Random(seed)
    total = rng.choice([400, 500, 600, 700, 800, 900, 1000, 1200, 1400, 1500, 1600, 1800, 2000])
    mean = rng.choice([51, 53, 54, 55, 57, 58, 59, 61, 62, 63, 64, 66, 67, 68])
    deviation = rng.randint(3, 8)
    question_shape = constraints["question_text"].replace("500", str(total), 1)
    question_shape = question_shape.replace("平均分數是58", f"平均是{mean}", 1)
    constraints["question_text"] = question_shape.replace("標準差是4", f"標準差是{deviation}", 1)
    matrix = build_descriptive_statistics_matrix(
        seed=seed,
        domain_operation="empirical_rule_population_count",
        curriculum_profile="vocational_high_b",
        difficulty_profile="easy",
        constraints=constraints,
    )
    payload = convert_domain_matrix_to_question_payload(
        matrix,
        presentation_mode=PRESENTATION_MODE,
        answer_type=ANSWER_TYPE,
        problem_type_id=PROBLEM_TYPE_ID,
        component_id="src_3897",
        textbook_example_id=3897,
        answer_schema_key="choice_label",
        domain_operation="empirical_rule_population_count",
        seed=seed,
    )
    payload["skill_id"] = SKILL_ID
    payload["checker_key"] = "choice_label_checker"
    payload["equivalence_type"] = "choice_label"
    
    if "answer_contract" not in payload:
        payload["answer_contract"] = {}
    payload["answer_contract"]["equivalence_type"] = "choice_label"
    payload["answer_contract"]["checker_key"] = "choice_label_checker"
    
    return payload
