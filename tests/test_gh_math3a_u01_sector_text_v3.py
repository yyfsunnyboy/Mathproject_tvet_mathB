import re

import pytest
from sympy import Rational, pi, sympify

from agent_domains_candidate.gh_math3a_u01_sector_text_v3 import OPERATIONS, generate_candidate
from core.checkers.choice_label_checker import check_choice_label
from core.checkers.multi_part_answer_checker import check_multi_part_answer


def _value(tex):
    tex = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)", tex)
    tex = re.sub(r"(\d)\s*\\pi", r"\1*pi", tex).replace(r"\pi", "pi")
    return sympify(tex.removesuffix(r"^\circ"))


@pytest.mark.parametrize("source", OPERATIONS)
def test_sector_text_v3_source_math_and_grading(source):
    stems, labels = set(), set()
    for seed in range(48):
        q = generate_candidate(source, seed=seed)
        stem = q["question_text"]
        stems.add(stem)
        vals = [_value(t) for t in re.findall(r"\\\((.*?)\\\)", stem)]
        if source == 2101347:
            r, deg = vals
            expected = {"arc": 2*pi*r*deg/360, "area": pi*r*r*deg/360}
        elif source == 2101353:
            r, arc = vals
            expected = {"angle": arc/r, "area": arc*r/2}
        elif source == 2101373:
            area, arc = vals
            expected = {"angle": arc**2/(2*area)}
        else:
            r, given, claim = vals
            actual = given/r if source == 2101354 else r*pi*given/180
            label = "A" if actual == claim else "B"
            labels.add(label)
            assert q["answer"] == label
            assert check_choice_label(label, q["answer"], q["choices"])
            assert not check_choice_label("B" if label=="A" else "A", q["answer"], q["choices"])
            assert not check_choice_label("", q["answer"], q["choices"])
            continue
        assert {k: sympify(v) for k,v in q["answer"].items()} == expected
        def grade(submission):
            return check_multi_part_answer(submission,q["answer"],answer_contract=q["answer_contract"])["is_correct"]
        correct = {k:str(v) for k,v in expected.items()}
        key = next(iter(correct))
        assert grade(correct)
        assert not grade({**correct,key:str(expected[key]+Rational(1,3))})
        assert not grade({k:v for k,v in correct.items() if k!=key})
    assert len(stems)>=20
    if source in (2101354,2101372):
        assert labels=={"A","B"}
