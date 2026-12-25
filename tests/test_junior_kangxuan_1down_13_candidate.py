"""Kangxuan 1-down 1-3 PENDING candidate: oracle, variation, answer and contract tests.

Every oracle re-derives the expected answer from the *rendered* stem (sympy),
and the contextual no-solution orders (7, 8, 13) apply an independent
reality check (calendar module, whole positive ages, non-negative scores).
"""
import calendar
import importlib
import re
from collections import Counter
from fractions import Fraction
from types import SimpleNamespace

import pytest
import sympy as sp

from core import junior_kangxuan_1down_13_candidate as c
from core.checkers.multi_part_answer_checker import check_multi_part_answer

X, Y = sp.symbols("x y")
SEEDS = range(20)
OTHER_VOLUME_MODULES = ("11", "12", "13", "14", "21", "22", "23", "24", "31", "32", "33", "1down_11", "1down_12")


def numbers(text):
    return [int(v) for v in re.findall(r"\d+", text)]


def solve(*equations):
    sol = sp.solve(list(equations), [X, Y], dict=True)
    assert len(sol) == 1
    return Fraction(str(sol[0][X])), Fraction(str(sol[0][Y]))


def grader(p):
    ans = p["correct_answer"]
    return ans, lambda v: check_multi_part_answer(v, ans, answer_contract=p["answer_contract"])["is_correct"]


def wrong_value(part, answer):
    if part.get("choices"):
        return next(v for v in part["choices"] if v != answer)
    return "999999"


def check_pair(p, ans, expected):
    assert (Fraction(ans["part_1"]), Fraction(ans["part_2"])) == expected, (p["question_text"], ans, expected)


# ---------------------------------------------------------------- per-order oracles
def oracle_1(p, ans, grade):
    pa, pb, n, m = numbers(p["question_text"])[:4]
    check_pair(p, ans, solve(X + Y - n, pa * X + pb * Y - m))


def oracle_2(p, ans, grade):
    total, hi, lo, n = numbers(p["question_text"])[:4]
    check_pair(p, ans, solve(X + Y - n, hi * X + lo * Y - total))


def oracle_3(p, ans, grade):
    text = p["question_text"]
    s = int(re.search(r"共要 (\d+) 元", text).group(1))
    a, b = (int(v) for v in re.search(r"點了 (\d+) \D+?與 (\d+) ", text).groups())
    e = int(re.search(r"多花了 (\d+) 元", text).group(1))
    check_pair(p, ans, solve(X + Y - s, (b * X + a * Y) - (a * X + b * Y) - e))


def oracle_4(p, ans, grade):
    text = p["question_text"]
    d = int(re.search(r"結果答案為 (\d+)；", text).group(1))
    s = int(re.search(r"正確答案為 (\d+)。", text).group(1))
    check_pair(p, ans, solve(X + Y - s, X - Y - d))
    big, small = Fraction(ans["part_1"]), Fraction(ans["part_2"])
    assert 10 <= small < big <= 99 and big.denominator == small.denominator == 1


def oracle_5(p, ans, grade):
    a, left, b, short = numbers(p["question_text"])
    total, boxes = solve(X - a * Y - left, X - b * Y + short)
    check_pair(p, ans, (total, boxes))
    assert boxes >= 3 and boxes.denominator == 1


def oracle_6(p, ans, grade):
    n, m, a, b = numbers(p["question_text"])
    check_pair(p, ans, solve(X + Y - n, X / a + Y / b - m))


def solve_age(p):
    yl, k, ya, a, b, extra = numbers(p["question_text"])
    return (yl, k, ya, a, b, extra), solve(X + yl - k * (Y + yl), a * (X - ya) - b * (Y - ya) - extra)


def oracle_7(p, ans, grade):
    (yl, k, ya, a, b, extra), (elder, younger) = solve_age(p)
    # Independent reality check: whole, positive now and positive ya years ago.
    real = (elder.denominator == younger.denominator == 1 and younger > ya and elder > ya and elder > 0 and younger > 0)
    expected = str(int(younger)) if real else "無解"
    assert ans["part_1"] == expected, (p["question_text"], ans, elder, younger)
    other = "無解" if real else "1"
    assert grade(ans) and not grade({"part_1": other})
    assert "無解" not in p["question_text"]


def oracle_8(p, ans, grade):
    text = p["question_text"]
    n = int(re.search(r"相加是 (\d+)", text).group(1))
    first, k1, second, k2, c0 = re.search(r"，(月分|日期)的 (\d+) 倍減去(月分|日期)的 (\d+) 倍是 (\d+)，", text).groups()
    assert {first, second} == {"月分", "日期"}
    k1, k2, c0 = int(k1), int(k2), int(c0)
    coef = {first: k1, second: -k2}
    month, day = solve(X + Y - n, coef["月分"] * X + coef["日期"] * Y - c0)
    real = (month.denominator == day.denominator == 1 and 1 <= month <= 12
            and 1 <= day <= calendar.monthrange(2023, int(month))[1])
    expected = f"{int(month)}月{int(day)}日" if real else "無解"
    assert ans["part_1"] == expected, (text, ans, month, day)
    assert grade(ans) and not grade({"part_1": "無解" if real else "1月1日"})
    assert "無解" not in text


def oracle_9(p, ans, grade):
    a1, b1, t1, a2, b2, _, fee, t2 = numbers(p["question_text"])[:8]
    check_pair(p, ans, solve(a1 * X + b1 * Y - t1, a2 * X + b2 * Y - (t2 - fee)))


def oracle_10(p, ans, grade):
    d, e, k, s = numbers(p["question_text"])
    boys, girls = solve(X - Y - d, X - k * (Y - e) + s)
    assert boys.denominator == girls.denominator == 1 and girls > e
    assert Fraction(ans["part_1"]) == boys + girls


def oracle_11(p, ans, grade):
    a, b, n, e = numbers(p["question_text"])
    check_pair(p, ans, solve(X + Y - n, (b * X + a * Y) - (a * X + b * Y) - e))


def oracle_12(p, ans, grade):
    boxes, _, left_boxes, left, _, short = numbers(p["question_text"])
    students, per = solve(boxes * Y - X - left_boxes * Y - left, 2 * X - boxes * Y - short)
    check_pair(p, ans, (students, per))
    assert students.denominator == per.denominator == 1 and students > 0


def oracle_13(p, ans, grade):
    total = int(re.search(r"共 (\d+) 分", p["question_text"]).group(1))
    margin = int(re.search(r"多 (\d+) 分", p["question_text"]).group(1))
    winner, loser = Fraction(total + margin, 2), Fraction(total - margin, 2)
    real = winner.denominator == loser.denominator == 1 and winner >= 0 and loser >= 0
    assert (ans["part_1"] == "是") == (not real)


ORACLES = {1: oracle_1, 2: oracle_2, 3: oracle_3, 4: oracle_4, 5: oracle_5, 6: oracle_6, 7: oracle_7, 8: oracle_8,
           9: oracle_9, 10: oracle_10, 11: oracle_11, 12: oracle_12, 13: oracle_13}


# ----------------------------------------------------------------------- tests
def test_pending_roundtrip_and_no_operation_collisions(tmp_path):
    from scripts.prepare_junior_kangxuan_1down_13_v3_candidate import prepare
    assert set(prepare(tmp_path / "pending")["blockers"]) == {"human_review_not_approved", "approved_revision_mismatch"}
    assert len(c.OPERATIONS) == 13 and all(k.startswith("junior_kx_1down_13_src") for k in c.OPERATIONS)
    assert len({c.mastery_for(i) for i in c.OPERATIONS.values()}) == 13
    modules = [importlib.import_module(f"core.junior_kangxuan_{n}_candidate") for n in OTHER_VOLUME_MODULES]
    taken = set().union(*(set(getattr(m, "OPERATIONS", {})) for m in modules))
    assert taken and not taken & set(c.ALL_OPERATIONS)
    assert c.DOMAIN_KEY not in {getattr(m, "DOMAIN_KEY", "") for m in modules}


def test_skill_stage_anchor_contract():
    assert c.SKILLS == ("jh_數學1下_ApplicationProblems",)
    anchors = [c.anchor(i) for i in range(1, 14)]
    assert len(set(anchors)) == 13
    assert anchors[0] == "junior_high_math_jh_1_down_1-3_example_001_001"
    assert anchors[1] == "junior_high_math_jh_1_down_1-3_in_class_practice_001_002"
    assert anchors[6] == "junior_high_math_jh_1_down_1-3_example_004_007"
    assert anchors[7] == "junior_high_math_jh_1_down_1-3_in_class_practice_004_008"
    assert anchors[8] == "junior_high_math_jh_1_down_1-3_exercise_001_009"
    assert anchors[12] == "junior_high_math_jh_1_down_1-3_exercise_005_013"
    assert all(c.skill_for(i) == c.SKILLS[0] for i in range(1, 14)) and c.skill_for(14) is None
    assert [c.stage(i) for i in range(1, 14)] == ["basic"] * 2 + ["advanced"] * 6 + ["assessment"] * 5
    with pytest.raises(ValueError):
        c.anchor(14)
    with pytest.raises(ValueError):
        c.generate(14, 1)


def test_catalog_resolution_and_stage_counts():
    from unittest.mock import patch
    with patch.object(c, "reviewed_order", side_effect=lambda r: r.order):
        rows = [SimpleNamespace(id=13000 + i, order=i) for i in range(1, 14)]
        catalog = c.resolve_catalog(rows)
        assert len(catalog) == 13 and not c.resolve_catalog(rows[:-1]) and not c.resolve_catalog(rows + [rows[0]])
        counts = Counter(row["stage"] for row in catalog.values())
        assert (counts["basic"], counts["advanced"], counts["assessment"]) == (2, 6, 5)
        assert sorted(row["worksheet_order"] for row in catalog.values() if row["worksheet_order"]) == [1, 2, 3, 4, 5]
        assert all(row["graded"] and row["operation"].startswith("junior_kx_1down_13_src") for row in catalog.values())


@pytest.mark.parametrize("operation,order", list(c.ALL_OPERATIONS.items()))
def test_operation_twenty_seeds(operation, order):
    other = next(o for o in c.ALL_OPERATIONS if o != operation)
    seen = set()
    for seed in SEEDS:
        matrix = c.build(seed=seed, domain_operation=operation)
        assert c.validate(matrix)
        assert not c.validate(dict(matrix, domain_operation=other)) and not c.validate(dict(matrix, answer={"part_1": "999999"}))
        p = c.adapt(matrix, domain_operation=operation)
        assert p == c.generate(order, seed) and p["component_id"] == c.anchor(order)
        assert p["source_kind"] == c.stage(order) and p["variation_available"] and p["answer_type"] == "multi_part"
        ans, grade = grader(p)
        parts = p["answer_contract"]["parts"]
        assert [x["key"] for x in parts] == list(ans) and all(v != "" for v in ans.values())
        assert grade(ans), (order, seed, p)
        for part in parts:  # one field wrong, one field missing, one field empty
            assert not grade(dict(ans, **{part["key"]: wrong_value(part, ans[part["key"]])})), (order, part)
            assert not grade({k: v for k, v in ans.items() if k != part["key"]})
            assert not grade(dict(ans, **{part["key"]: ""}))
        ORACLES[order](p, ans, grade)
        assert p["problem_type_id"] == c.mastery_for(order) == f"junior_kx_1down_13_src{order:02}"
        seen.add((p["question_text"], repr(sorted(ans.items()))))
    assert len(seen) > 1, f"no variation for order {order}"


def test_contextual_orders_mix_valid_and_invalid_variants():
    for order in (7, 8):
        answers = [c.generate(order, s)["correct_answer"]["part_1"] for s in range(60)]
        assert "無解" in answers and any(a != "無解" for a in answers), order
        invalid = [s for s in range(60) if c.generate(order, s)["correct_answer"]["part_1"] == "無解"]
        # Each no-solution variant still has a unique algebraic solution (a real context failure).
        for s in invalid[:10]:
            p = c.generate(order, s)
            ORACLES[order](p, p["correct_answer"], grader(p)[1])
    assert {c.generate(13, s)["correct_answer"]["part_1"] for s in range(60)} == {"是", "否"}


def test_context_checks_are_independent_of_the_generator_branch():
    assert c.age_context_valid(30, 10, 3) and not c.age_context_valid(30, -2, 3) and not c.age_context_valid(30, 3, 3)
    assert not c.age_context_valid(Fraction(61, 2), 10, 3)
    assert c.calendar_date_valid(2, 28) and not c.calendar_date_valid(2, 30) and not c.calendar_date_valid(4, 31)
    assert not c.calendar_date_valid(13, 5) and not c.calendar_date_valid(Fraction(5, 2), 5)
    assert c.score_pair_valid(7, 0) and not c.score_pair_valid(7, -1) and not c.score_pair_valid(Fraction(15, 2), 3)


def test_answer_contract_response_modes_and_layout():
    for order in range(1, 14):
        p = c.generate(order, 5)
        assert p["presentation_mode"] == "multiple_inputs"
        for part in p["answer_contract"]["parts"]:
            if order == 13:
                assert part["checker"] == "text_short_checker" and part["input_type"] == "select" and part["choices"] == ["是", "否"]
            elif order in (7, 8):
                assert part["checker"] == "contextual_value_checker" and "choices" not in part
                assert part["answer_format_example"] and not re.search(r"\d", part["answer_format_example"])
                assert "無解" in part["answer_format_example"]
            else:
                assert part["checker"] == "rational_checker" and "choices" not in part
    assert [len(c.generate(o, 1)["correct_answer"]) for o in range(1, 14)] == [2, 2, 2, 2, 2, 2, 1, 1, 2, 1, 2, 2, 1]


def test_stem_does_not_expose_answers():
    for order in range(1, 14):
        for seed in (1, 9, 23):
            p = c.generate(order, seed)
            stem = p["question_text"]
            assert p["reference_solution"] and all(ref not in stem for ref in p["reference_solution"])
            assert "答案是" not in stem and "解為" not in stem


def test_contextual_value_formats_and_shortcuts():
    from core.checkers.contextual_value_checker import check_contextual_value_answer as check
    from core.practice_keyboard_shortcuts import keyboard_shortcut_groups
    for answer in ("5", "5歲", "5.0", "10/2", r"\frac{10}{2}"):
        assert check(answer,"5",kind="age")
        assert not check(answer,"無解",kind="age")
    assert check("沒有解","無解",kind="age")
    assert check("此題無解","無解",kind="age") and check("此題無解","無解",kind="date")
    assert check(r"\text{無解}","無解",kind="date")
    for answer in ("05月26日","5/26","5月26號",r"5\text{月}26\text{日}"):
        assert check(answer,"5月26日",kind="date")
        assert not check(answer,"無解",kind="date")
    assert not check("13月1日","13月1日",kind="date")
    assert not check("-5","5",kind="age")
    for order,group in [(7,"junior_context_age"),(8,"junior_context_date")]:
        assert keyboard_shortcut_groups(dict(c.generate(order,0),skill_id=c.skill_for(order)))==[group]
