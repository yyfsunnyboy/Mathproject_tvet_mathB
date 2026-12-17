from fractions import Fraction

import pytest

from core.math1_synthetic_feedback import math1_synthetic_solution
from core.practice_question_store import slim_payload_for_store
from core.practice_student_payload import student_question_payload
from skills import gh_FactorTheorem as factor


@pytest.mark.parametrize("source,width", [(12552, 4), (12555, 9)])
@pytest.mark.parametrize("seed", [0, 1, 5, 17])
def test_synthetic_solution_table_matches_branch_and_stays_private(source, width, seed):
    generated = factor.generate(seed=seed, component_id=f"src_{source}")
    table = math1_synthetic_solution(generated)
    assert table["kind"] == "synthetic_division"
    coefficients, products, bottom = [list(map(Fraction, row)) for row in table["rows"]]
    assert len(coefficients) == len(products) == len(bottom)
    assert len(coefficients) == width if source == 12552 or seed == 0 else 4 <= len(coefficients) <= width
    root = Fraction(table["root"])
    assert products == [0] + [root * n for n in bottom[:-1]]
    assert bottom == [a + b for a, b in zip(coefficients, products)]
    if source == 12552:
        assert bottom[-1] == 0
    assert slim_payload_for_store(generated, skill_id=factor.SKILL_ID, question_uid="test-question")["worked_solution"] == table
    assert "worked_solution" not in student_question_payload({**generated, "worked_solution": table})
    assert "worked_solution" not in slim_payload_for_store({**generated, "component_id": "src_12544"}, skill_id=factor.SKILL_ID, question_uid="test-other")
