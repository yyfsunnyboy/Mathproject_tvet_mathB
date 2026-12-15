from fractions import Fraction
import re

import pytest

from core.gencode.answer_grading import grade_answer_for_current_question
from core.practice_student_payload import student_question_payload
from skills import gh_RealExponentsAndLaws as skill


@pytest.mark.parametrize("seed", range(20))
def test_bode_relation_is_a_readable_table_with_consistent_answers(seed):
    q = skill.generate(component_id="src_12373", seed=seed)
    student = student_question_payload(q)
    table = student["table_data"]
    assert not re.search(r"(?m)^\s*\|", student["question_text"])
    assert "<table" in table["html"] and "<th scope='row'>" in table["html"]
    assert table["interaction_mode"] == "readonly" and not table["blank_cells"]
    assert [row[0] for row in table["rows"]] == ["金星", "地球", "火星"]
    known = [(int(n), Fraction(distance)) for _, n, distance in table["rows"] if distance != "未提供"]
    assert len(known) == 2 and "correct_answer" not in student
    base = int(re.search(r"\\times\s+(\d+)\^\{n\}", student["question_text"])[1])
    (n1, d1), (n2, d2) = known
    beta = (d2 - d1) / (base ** n2 - base ** n1)
    alpha = d1 - beta * base ** n1
    expected = {"part_1": str(alpha), "part_2": str(beta)}
    assert grade_answer_for_current_question(expected, q, "gh_RealExponentsAndLaws")["correct"]
    expected["part_2"] = str(beta + 1)
    assert not grade_answer_for_current_question(expected, q, "gh_RealExponentsAndLaws")["correct"]
