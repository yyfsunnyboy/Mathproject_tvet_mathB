"""Independent checks of displayed B4 inputs and requested precision."""
from decimal import Decimal, ROUND_HALF_UP
from importlib import import_module
import re
from statistics import pstdev, pvariance, stdev, variance

import pytest


@pytest.mark.parametrize("source_id", [3848, 3849, 3850, 3851])
@pytest.mark.parametrize("seed", [7, 19, 41])
def test_b4_stddev_rounding_contract(source_id, seed):
    skill = import_module("skills.vh_數學B4_VarianceAndStandardDeviation")
    question = skill.generate(seed=seed, component_id=f"src_{source_id}")
    stem = question["question_text"]
    values = [int(value) for value in re.search(r"：(-?\d+(?:、-?\d+)*)", stem)[1].split("、")]
    precision = "小數點後 1 位" if source_id == 3851 else "整數"
    assert f"四捨五入至{precision}" in stem
    quantum = Decimal("0.1" if source_id == 3851 else "1")
    functions = (pstdev,) if source_id < 3850 else (pvariance, pstdev) if source_id == 3850 else (variance, stdev)
    expected = [str(Decimal(str(fn(values))).quantize(quantum, rounding=ROUND_HALF_UP)) for fn in functions]
    correct = expected[0] if source_id < 3850 else expected
    wrong_value = str(Decimal(expected[0]) + 20)
    wrong = wrong_value if source_id < 3850 else [wrong_value, *expected[1:]]
    assert skill.check(correct, question["answer"], question)
    assert not skill.check(wrong, question["answer"], question)
