"""B1 3-2 exact arithmetic on the authenticated student route."""
from fractions import Fraction
from importlib import import_module
import re

import pytest

from test_b1_stage_acceptance_repairs import REMAINDER, _grade, _next, student_entry


@pytest.mark.parametrize(("cid", "key"), [(4641, "part_2"), (4643, "part_1"),
                                          (4657, "part_1"), (4668, "part_1")])
def test_evaluation_notation_grades_actual_issued_argument(student_entry, cid, key):
    _, client, _, _ = student_entry
    comp = f"src_{cid}"
    expected = import_module(f"skills.{REMAINDER}").generate(seed=7, component_id=comp)["correct_answer"]
    wrong = (None, "x", "other")
    for arg in wrong:
        q = _next(client, REMAINDER, component_id=comp)
        target = int(re.search(r"f\((-?\d+)\)", q["question_text"])[1])
        lhs = target + 1 if arg is None else arg
        assert not _grade(client, REMAINDER, q, {**expected, key: f"f({lhs})={expected[key]}"})["correct"]
    q = _next(client, REMAINDER, component_id=comp)
    value = Fraction(expected[key])
    text = rf"\(Ｆ\left（{target}\right）＝\frac{{{value.numerator*2}}}{{{value.denominator*2}}}\)"
    assert _grade(client, REMAINDER, q, {**expected, key: text})["correct"]


def test_strict_arithmetic_grammar():
    from core.gencode.b1_division_answer_notation import _exact, _numeric_text

    for formula, value in (("（2＋3）×4−5", 15), (r"\frac{1+2}{2^2}", Fraction(3, 4)),
                           ("−2²", -4), ("(-2)^2", 4), ("2.", 2), ("20e-1", 2)):
        assert _exact(_numeric_text(formula)) == value
    for formula in ("0^0", "1/0", "2^9999", "9"*130, "2x", "2(4)", "1=1",
                    "0.__class__", "2**3", "+".join(["1"]*55)):
        with pytest.raises((ValueError, ZeroDivisionError)):
            _exact(_numeric_text(formula))


@pytest.mark.parametrize(("cid", "key"), [(4657, "part_1"), (4642, "part_2"),
                                            (4656, "part_1"), (4644, "part_1")])
def test_arithmetic_with_or_without_correct_parameter_notation(student_entry, cid, key):
    _, client, _, _ = student_entry
    comp = f"src_{cid}"
    q = _next(client, REMAINDER, component_id=comp)
    assert q["component_id"] == comp
    expected = import_module(f"skills.{REMAINDER}").generate(seed=7, component_id=comp)["correct_answer"]
    expr = f"（{expected[key]}＋3）−3"
    if cid == 4644:
        expr = f"ａ＝{expr}"
    assert _grade(client, REMAINDER, q, {**expected, key: expr})["correct"]



def test_synthetic_division_quotient_unchanged_remainder_accepts_arithmetic(student_entry):
    from models import SkillInfo, db

    app, client, _, _ = student_entry
    skill = "vh_數學B1_PolynomialSyntheticDivision"
    with app.app_context():
        db.session.add(SkillInfo(skill_id=skill, skill_en_name=skill,
                                 skill_ch_name="綜合除法", category="fixture",
                                 description="fixture", gemini_prompt="fixture", is_active=True))
        db.session.commit()
    comp = "src_4616"
    expected = import_module(f"skills.{skill}").generate(seed=7, component_id=comp)["correct_answer"]
    q = _next(client, skill, component_id=comp)
    assert q["component_id"] == comp
    assert _grade(client, skill, q, {**expected, "part_2": f"({expected['part_2']})×2/2"})["correct"]



def test_basic_review_of_synthetic_evaluation_and_ocr_mapped_values(student_entry, monkeypatch):
    from types import SimpleNamespace
    import random
    from core.handwriting_ai_check import _clean_multipart_values
    from core.session import get_current

    app, client, _, _ = student_entry
    target_type = "remainder_theorem_high_deg_value_written"
    choose = random.choice

    def select_eval(options):
        return target_type if target_type in options else choose(options)

    monkeypatch.setattr(random, "choice", select_eval)
    for case, correct in (("matching", True), ("other_argument", False), ("symbolic", False)):
        q = _next(client, REMAINDER, review_stage="basic")
        assert q["problem_type_id"] == target_type
        assert q["component_id"] in {"src_4643", "src_4657", "src_4668"}
        cookie = app.config["SESSION_COOKIE_NAME"]
        with app.test_request_context(headers={"Cookie": f"{cookie}={client.get_cookie(cookie).value}"}):
            saved = get_current()
        ctx = SimpleNamespace(**{key: saved[key] for key in ("answer_contract", "correct_answer",
                                                              "component_id", "skill_id")})
        target = re.search(r"f\((-?\d+)\)", q["question_text"])[1]
        ans = ctx.correct_answer["part_1"]
        value = {"matching": f"f({target})=({ans}+2)-2",
                 "other_argument": f"f({int(target)+1})={ans}",
                 "symbolic": f"f(x)={ans}"}[case]
        mapped = _clean_multipart_values({**ctx.correct_answer, "part_1": value}, ctx)
        assert mapped["part_1"] == value
        result = _grade(client, REMAINDER, q, mapped)
        assert result["correct"] is correct
        assert result.get("mastered_types",0) == 0
