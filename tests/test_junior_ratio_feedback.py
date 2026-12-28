"""Student feedback for reviewed separate-field simplest ratio contracts."""
from fractions import Fraction
from importlib import import_module

import pytest

from core.checkers.multi_part_answer_checker import (
    _JUNIOR_RATIO_GROUPS,
    check_multi_part_answer,
)
from core.gencode.answer_grading import grade_answer_for_current_question


DOMAINS = {"11": "continuous_ratios", "12": "proportional_segments", "14": "similarity_applications"}
REASON = "ratio_equivalent_not_simplest"


def generated(op, seed):
    code, order = op.split("_src")
    d = import_module("core.domain.promoted.kangxuan_3up_" + code + "_" + DOMAINS[code] + ".domain")
    return d.generate(int(order), seed)


def check(p, answer):
    return check_multi_part_answer(answer, p["answer"], answer_contract=p["answer_contract"], payload=p)


@pytest.mark.parametrize("operation,groups", _JUNIOR_RATIO_GROUPS.items())
def test_reviewed_ratio_groups(operation, groups):
    for seed in range(20):
        p = generated(operation, seed)
        assert p["problem_type_id"] == "junior_kx_3up_" + operation
        assert check(p, p["answer"])["overall_correct"]
        for group in groups:
            keys = [f"part_{i}" for i in group]
            for factor in (Fraction(2), Fraction(1, 2)):
                a = dict(p["answer"])
                for key in keys:
                    a[key] = str(factor * Fraction(a[key]))
                r = check(p, a)
                assert not r["overall_correct"]
                assert {row["key"] for row in r["per_part_results"] if row["reason"] == REASON} == set(keys)
            a = dict(p["answer"])
            for key in keys:
                a[key] = str(2 * Fraction(a[key]))
            changed = next((key for key in keys if not Fraction(p["answer"][key])), keys[0])
            a[changed] = str(Fraction(a[changed]) + 1)
            assert not any(row["reason"] == REASON for row in check(p, a)["per_part_results"])
            a[keys[0]] = ""
            assert not any(row["reason"] == REASON for row in check(p, a)["per_part_results"])


def test_reported_trapezoid_ratio_feedback_and_retry():
    p = generated("12_src02", 50)
    assert list(map(Fraction, p["answer"].values())) == [7, 2, 7]
    def grade(values):
        return grade_answer_for_current_question(dict(zip(p["answer"], values)), p, p["skill_id"])
    wrong = grade(["14", "4", "14"])
    assert not wrong["correct"]
    assert wrong["result"].startswith("\u6bd4\u4f8b\u6b63\u78ba\uff0c\u5c1a\u672a\u5316\u6210\u6700\u7c21\u6574\u6578\u6bd4")
    assert "\u932f\u8aa4" not in wrong["result"]
    assert not grade(["14", "4", "15"])["correct"]
    assert grade(["7", "2", "7"])["correct"]
    assert not any(r["reason"] == REASON for r in grade(["0", "0", "0"])["per_part_results"])


def test_ordinary_fixed_values_never_get_ratio_hint():
    p = generated("11_src02", 0)
    r = check(p, {k: str(2 * Fraction(v)) for k, v in p["answer"].items()})
    assert not r["overall_correct"]
    assert not any(row["reason"] == REASON for row in r["per_part_results"])
