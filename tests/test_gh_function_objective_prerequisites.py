
"""Math 1 recovered objective tasks: independently derive every answer."""
from fractions import Fraction
from importlib import import_module

import pytest
import sympy as sp

from core.gencode.answer_grading import grade_answer_for_current_question


CASES = [
    ("LinearFunctions", 12560, 2),
    ("QuadraticFunctions", 12587, 4),
    ("GraphsOfCubicFunctions", 12606, 1),
    ("GraphsOfCubicFunctions", 12607, 5),
    ("GraphsOfCubicFunctions", 12613, 5),
]


def _pair(h, k):
    return f"({h},{k})"


def _independent_answers(source, question):
    items = question["math_core"]["givens"]["items"]
    if source == 12560:
        (x1, y1), (x2, y2) = items[0]["p1"], items[0]["p2"]
        m = Fraction(y2-y1, x2-x1)
        b = y1-m*x1
        return [str(m*sp.Symbol("x")+b), str(m*items[0]["dx"])]
    if source == 12587:
        out = []
        for item in items:
            a, b, c = map(Fraction, item["coeffs"])
            h = -b / (2*a)
            k = a*h*h+b*h+c
            out.extend([_pair(h,k), f"x={h}"])
        return out
    item = items[0]
    if source == 12606:
        return [_pair(item["form"]["h"], item["form"]["k"])]
    a,b,c,d = map(Fraction,item["coeffs"])
    h = -b/(3*a)
    p = 3*a*h*h+2*b*h+c
    k = a*h**3+b*h*h+c*h+d
    return list(map(str,[a,p,h,k])) + [_pair(h,k)]


@pytest.mark.parametrize("skill,source,n", CASES)
def test_objective_projection_does_not_require_drawing(skill, source, n):
    skill_id = "gh_"+skill
    generate = import_module("skills."+skill_id).generate
    prompts = set()
    for seed in range(20):
        question = generate(component_id=f"src_{source}", seed=seed)
        prompts.add(question["question_text"])
        assert "描繪" not in question["question_text"]
        contract = question["answer_contract"]
        assert not contract.get("drawing_parts")
        assert "expected_drawing_spec" not in question
        answers = _independent_answers(source, question)
        assert len(answers) == n
        parts = contract.get("parts") or []
        if n > 1:
            assert len(parts) == n and all(p["answer_type"] != "drawing" for p in parts)
            good = {p["key"]:ans for p,ans in zip(parts, answers)}
            bad = dict(good)
            bad[parts[-1]["key"]] = ""
        else:
            good, bad = answers[0], "(12345,67890)"
        assert grade_answer_for_current_question(good,question,skill_id)["correct"], (source,seed,answers)
        assert not grade_answer_for_current_question(bad,question,skill_id)["correct"], (source,seed)
    assert len(prompts) >= 8

