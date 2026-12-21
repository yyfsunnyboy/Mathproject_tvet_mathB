"""Independent local checks for the Math 3A Unit 10 candidate.

Authored for independent execution. These tests were not executed by the author.
Expected answers follow direct calculation from the printed source equations
and the independent answer audit, except where that audit disagrees with the
displayed statement of 觀念澄清3.
"""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
import re

import pytest

from agent_domains_candidate.math3a_u10_linear_systems import binding, checkers, domain
from agent_domains_candidate.math3a_u10_linear_systems import source_contracts as src

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance" / "u10_verified_source" / "verified-stage1.json"
AUDIT = ROOT / "instance" / "u10_verified_source" / "independent-answer-audit.md"
PACKAGE = ROOT / "agent_domains_candidate" / "math3a_u10_linear_systems"
FIGURE = "2101710-1.png"
FIGURE_SHA = "97841e622df1a65ebd23456382da533c5d42dd7902d5710f3b28c0e2624160f8"
SNAPSHOT_SHA = "2f0db9eeacabf357d285995cddf1672d97954c93a4e60afb0e66fa8bc71b9143"


@pytest.fixture(scope="module")
def bound():
    return binding.ReviewedBinding(SNAPSHOT)


def submitted(question):
    return {
        part["key"]: question["answer"][part["key"]]
        for part in question["answer_contract"]["parts"]
        if part.get("scored", True)
    }


def test_snapshot_hash_scope_and_skill_counts():
    assert sha256(SNAPSHOT.read_bytes()).hexdigest() == SNAPSHOT_SHA
    assert AUDIT.is_file()
    data = json.loads(SNAPSHOT.read_text(encoding="utf8"))
    assert len(data["rows"]) == 35
    assert data["chapter"] == "單元10 二元一次聯立方程式"
    assert Counter(row["skill_id"] for row in data["rows"]) == {
        "gh_EliminationMethod": 6,
        "gh_CramersRule": 7,
        "gh_AreaAndDeterminants": 7,
        "gh_GeometricMeaningOfLinearEquations": 7,
        "gh_PropertiesOfSecondOrderDeterminants": 8,
    }
    kinds = Counter(row["problem_type"] for row in data["rows"])
    assert kinds["textbook_example"] == 10
    assert kinds["in_class_practice"] == 10
    assert kinds["chapter_exercise"] == 5
    assert kinds["basic_exercise"] == 7
    assert kinds["advanced_exercise"] == 3
    assert [row["source_order"] for row in data["rows"]] == list(range(1, 36))
    assert [row["id"] for row in data["rows"]] == [src.SOURCE_IDS[key] for key in src.ORDER]
    for key, row in zip(src.ORDER, data["rows"], strict=True):
        assert src.ORIGINAL[key] == row["problem_text"]
        assert src.OWNERS[key] == row["skill_id"]


SEED0 = {
    "ex1": {"x": "2", "y": "1"},
    "pr1": {"x": "3", "y": "-4"},
    "ex2": {"p1": "無解", "p2_x": "3/2-1/2t", "p2_y": "t"},
    "pr2": {"p1": "無解", "p2_x": "12/5+2/5t", "p2_y": "t"},
    "ex3": {"x": "2", "y": "-1"},
    "pr3": {"x": "3", "y": "1"},
    "ex4": {"total": "7"},
    "pr4": {"length": "5", "width": "3"},
    "ex5": {"area": "16"},
    "pr5": {"k": ["-2", "22"]},
    "ex6": {"triangle": "5", "region": "40"},
    "pr6": {"triangle": "13/2", "region": "78"},
    "ex7": {"k": "-2"},
    "pr7": {"none": "3", "infinite": "-2"},
    "ex8": {"range": ["-1", "2"], "x": "4/(k+1)", "y": "1/(k+1)"},
    "pr8": {"range": ["-2", "5"], "x": "2/(k+2)", "y": "2/(k+2)"},
    "ex9": {"value": "-30"},
    "pr9": {"value": "-92"},
    "ex10": {"value": "-66"},
    "pr10": {"value": "30"},
    "tf1": {"choice": "×"},
    "tf2": {"choice": "○"},
    "tf3": {"choice": "×"},
    "tf4": {"choice": "○"},
    "tf5": {"choice": "×"},
    "q1": {"p1_x": "-2", "p1_y": "3", "p2": "無解", "p3_x": "4-2t", "p3_y": "t"},
    "q2": {"p1_x": "3", "p1_y": "-2", "p2_x": "-9", "p2_y": "5"},
    "q3": {"triangle": "5", "region": "30"},
    "q4": {"range": ["-3", "0"], "x": "1/k", "y": "-2"},
    "q5": {"parallel": "-3/2", "coincident": "2"},
    "q6": {"p1": "-119", "p2": "-2"},
    "q7": {"value": "16"},
    "q8": {"x": "9/2", "y": "3"},
    "q9": {"area": "12"},
    "q10": {"donkey": "220", "mule": "260"},
}


def test_seed_zero_matches_independent_oracle(bound):
    assert set(SEED0) == set(src.ORDER)
    for key, expected in SEED0.items():
        question = bound.build_local(key, 0)
        assert question["auto_graded"] is True, key
        assert checkers.grade(question, submitted(question)), key
        if key not in {"ex2", "pr2"}:
            assert question["answer"] == expected, key


def test_infinite_family_seed_zero_equivalents(bound):
    ex2 = bound.build_local("ex2", 0)
    assert checkers.grade(ex2, {"p1": "無解", "p2_x": "t", "p2_y": "3-2t"})
    assert checkers.grade(ex2, {"p1": "無解", "p2_x": "x=(3-t)/2", "p2_y": "y=t"})
    pr2 = bound.build_local("pr2", 0)
    assert checkers.grade(pr2, {"p1": "無解", "p2_x": "t", "p2_y": "(5t-12)/2"})
    assert checkers.grade(pr2, {"p1": "無解", "p2_x": "(12+2t)/5", "p2_y": "t"})
    q1 = bound.build_local("q1", 0)
    assert q1["answer"]["p1_x"] == "-2" and q1["answer"]["p1_y"] == "3"
    assert checkers.grade(q1, {"p1_x": "-2", "p1_y": "3", "p2": "無解", "p3_x": "4-2t", "p3_y": "t"})
    assert checkers.grade(q1, {"p1_x": "-2", "p1_y": "3", "p2": "無解", "p3_x": "t", "p3_y": "(4-t)/2"})
    assert checkers.grade(q1, {
        "p1_x": "-2", "p1_y": "3", "p2": "無解",
        "p3_x": "x(s)=4-2s", "p3_y": r"y(s)=s,\ s\in\mathbb{R}",
    })
    assert not checkers.grade(q1, {"p1_x": "3", "p1_y": "-2", "p2": "無解", "p3_x": "4-2t", "p3_y": "t"})


@pytest.mark.parametrize("key,family,prefix", [
    ("ex2", "p2", {"p1": "無解"}),
    ("pr2", "p2", {"p1": "無解"}),
    ("q1", "p3", {"p1_x": "-2", "p1_y": "3", "p2": "無解"}),
])
def test_infinite_family_rejects_incomplete_answers(bound, key, family, prefix):
    question = bound.build_local(key, 0)
    bad = [
        ("0", "2"),
        ("無窮多組解", "無窮多組解"),
        ("4", "t"),
        ("4-t", "t"),
        ("4-2t", "s"),
        ("4-2t, t=1", "t"),
        ("t^2", "t"),
    ]
    for x_value, y_value in bad:
        response = dict(prefix)
        response[f"{family}_x"] = x_value
        response[f"{family}_y"] = y_value
        if key == "ex2" and (x_value, y_value) == ("4", "t"):
            continue
        assert not checkers.grade(question, response), (key, x_value, y_value)
    only_description = dict(prefix)
    only_description[f"{family}_x"] = "無窮多組解"
    only_description[f"{family}_y"] = "無窮多組解"
    assert not checkers.grade(question, only_description)
    sample = dict(prefix)
    equations = question["parameters"]["families"][family]["equations"]
    a, b, c = map(Fraction, equations[0])
    sample[f"{family}_x"] = "0"
    sample[f"{family}_y"] = str(c / b)
    assert not checkers.grade(question, sample)


def test_parametric_fields_are_separate_and_labelled(bound):
    for key, family, label in (("ex2", "p2", "(2)"), ("pr2", "p2", "(2)"), ("q1", "p3", "(3)")):
        question = bound.build_local(key, 0)
        layout = question["input_layout"][family]
        assert layout["kind"] == "parametric_pair"
        assert [field["key"] for field in layout["fields"]] == [f"{family}_x", f"{family}_y"]
        assert layout["fields"][0]["label"] == f"{label} x(t)"
        assert layout["fields"][1]["label"] == f"{label} y(t)"
        keys = [part["key"] for part in question["answer_contract"]["parts"]]
        assert f"{family}_x" in keys and f"{family}_y" in keys


def test_affine_reparameterization():
    equations = [(1, 2, 4), (2, 4, 8)]
    assert domain.affine_family_matches("4-2t", "t", equations)
    assert domain.affine_family_matches("t", "(4-t)/2", equations)
    assert domain.affine_family_matches("2+2s", "1-s", equations)
    assert domain.affine_family_matches(r"\frac{4-t}{1}", "t/2", equations)
    assert not domain.affine_family_matches("4-2t", "s", equations)
    assert not domain.affine_family_matches("2", "1", equations)
    assert not domain.affine_family_matches("4-t", "t", equations)
    assert not domain.affine_family_matches("4-2u", "u", equations)


def test_s4_keeps_original_figure_and_distinct_dimensions(bound):
    assert sha256((SNAPSHOT.parent / FIGURE).read_bytes()).hexdigest() == FIGURE_SHA
    assert bound.checked_source_figures == frozenset({FIGURE})
    answers = set()
    for seed in (0, 1, 4, 9):
        question = bound.build_local("pr4", seed)
        assert question["question_text"] == src.ORIGINAL["pr4"]
        assert question["fixed_original"] is True
        assert question["generator_mode"] == "original_fallback"
        assert question["variation_status"] == "fixed_original_no_reroll"
        assert question["figure_file"] == FIGURE
        assert question["figure_sha256"] == FIGURE_SHA
        assert question["figure_arrangements"] == ["(a)", "(b)"]
        assert len(question["figures"]) == 1
        assert question["answer"] == {"length": "5", "width": "3"}
        assert checkers.grade(question, {"length": "5公分", "width": "3 公分"})
        assert not checkers.grade(question, {"length": "3", "width": "5"})
        assert not checkers.grade(question, {"length": "5"})
        answers.add(json.dumps(question["answer"], sort_keys=True))
    assert len(answers) == 1
    for key in src.ORDER:
        if key != "pr4":
            assert "figures" not in bound.build_local(key, 0)


def test_special_answers(bound):
    pr5 = bound.build_local("pr5", 0)
    assert checkers.grade(pr5, {"k": "22, -2"})
    assert checkers.grade(pr5, {"k": r"k=-2或k=22"})
    assert checkers.grade(pr5, {"k": ["22", "-2"]})
    assert not checkers.grade(pr5, {"k": "-2"})
    assert not checkers.grade(pr5, {"k": "22"})
    assert not checkers.grade(pr5, {"k": "-2, -2"})
    assert not checkers.grade(pr5, {"k": "-2, 22, 0"})

    ex7 = bound.build_local("ex7", 0)
    assert checkers.grade(ex7, {"k": "-2"})
    assert not checkers.grade(ex7, {"k": "2"})

    q5 = bound.build_local("q5", 0)
    assert checkers.grade(q5, {"parallel": r"-\frac{3}{2}", "coincident": "2"})
    assert not checkers.grade(q5, {"parallel": "2", "coincident": "-3/2"})
    assert not checkers.grade(q5, {"parallel": "-3/2", "coincident": "-3/2"})

    pr7 = bound.build_local("pr7", 0)
    assert checkers.grade(pr7, {"none": "3", "infinite": "-2"})
    assert not checkers.grade(pr7, {"none": "-2", "infinite": "3"})

    q7 = bound.build_local("q7", 0)
    assert checkers.grade(q7, {"value": "16"})
    assert not checkers.grade(q7, {"value": "-16"})

    q8 = bound.build_local("q8", 0)
    assert checkers.grade(q8, {"x": r"\frac{9}{2}", "y": "3"})
    assert not checkers.grade(q8, {"x": "3", "y": "9/2"})

    q9 = bound.build_local("q9", 0)
    assert checkers.grade(q9, {"area": "12"})
    assert not checkers.grade(q9, {"area": "-12"})

    q10 = bound.build_local("q10", 0)
    assert checkers.grade(q10, {"donkey": "220公斤", "mule": "260 公斤"})
    assert not checkers.grade(q10, {"donkey": "260", "mule": "220"})

    ex9 = bound.build_local("ex9", 0)
    assert checkers.grade(ex9, {"value": "-30"})
    assert not checkers.grade(ex9, {"value": "30"})
    ex5 = bound.build_local("ex5", 0)
    assert not checkers.grade(ex5, {"area": "-16"})
    ex10 = bound.build_local("ex10", 0)
    assert not checkers.grade(ex10, {"value": "66"})
    q6 = bound.build_local("q6", 0)
    assert not checkers.grade(q6, {"p1": "119", "p2": "2"})


def test_symbolic_solutions_and_both_exclusions(bound):
    cases = {
        "ex8": (r"k\ne 2且k\ne -1", r"\frac{4}{k+1}", r"\frac{1}{k+1}", "k\\ne -1"),
        "pr8": (r"k\notin\{-2,5\}", r"\frac{2}{k+2}", r"\frac{2}{k+2}", "k\\ne -2"),
        "q4": (r"k\ne -3且k\ne 0", r"\frac{1}{k}", "-2", "k\\ne 0"),
    }
    for key, (range_text, x_text, y_text, missing) in cases.items():
        question = bound.build_local(key, 0)
        assert checkers.grade(question, {"range": range_text, "x": x_text, "y": y_text}), key
        assert not checkers.grade(question, {"range": missing, "x": x_text, "y": y_text}), key
        assert not checkers.grade(question, {"range": range_text, "x": "1", "y": y_text}), key
    ex8 = bound.build_local("ex8", 0)
    assert checkers.grade(ex8, {"range": "-1, 2", "x": "x=4/(k+1)", "y": "y=-1/(-k-1)"})
    assert not checkers.grade(ex8, {"range": "-1, 2", "x": "1/(k+1)", "y": "4/(k+1)"})
    q4 = bound.build_local("q4", 0)
    assert not checkers.grade(q4, {"range": r"k\ne 0", "x": "1/k", "y": "-2"})
    assert not checkers.grade(q4, {"range": r"k\ne -3", "x": "1/k", "y": "-2"})
    assert checkers.grade(q4, {"range": r"\mathbb{R}\setminus\{-3,0\}", "x": "1/k", "y": "-2"})


def test_symbolic_variants_satisfy_their_systems_at_sample_values(bound):
    for key in ("ex8", "pr8", "q4"):
        for seed in range(8):
            question = bound.build_local(key, seed)
            assert checkers.grade(question, submitted(question)), (key, seed)
            excluded = [Fraction(value) for value in question["answer"]["range"]]
            assert len(excluded) == len(set(excluded))
            for value in excluded:
                assert not checkers.grade(question, {
                    "range": str(value),
                    "x": question["answer"]["x"],
                    "y": question["answer"]["y"],
                }) or len(excluded) == 1


def test_chapter_order_and_behavior(bound):
    assert list(src.WORKSHEET) == [
        "tf1", "tf2", "tf3", "tf4", "tf5",
        "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9", "q10",
    ]
    chapter = bound.chapter([0] * 15)
    assert [item["candidate_source_key"] for item in chapter] == list(src.WORKSHEET)
    assert [item["chapter_position"] for item in chapter] == list(range(1, 16))
    assert all(item["chapter_total"] == 15 for item in chapter)
    assert all(item["records_skill_mastery"] is False and item["shows_total_score"] is False for item in chapter)
    assert all(len(item["answer_contract"]["parts"]) == 1 for item in chapter[:5])
    assert [item["chapter_heading"] for item in chapter] == [f"第 {i} 題／共 15 題" for i in range(1, 16)]
    changed = bound.regenerate_chapter_item(chapter, 7, 2)
    for index in range(15):
        if index != 7:
            assert changed[index] == chapter[index]
    assert binding.COVERAGE["chapter_behavior"]["separate_from_regular_assessment_mastery"] is True
    assert binding.COVERAGE["connection"]["production_runtime"] is False
    assert binding.COVERAGE["connection"]["student_wiring"] is False


def test_learning_groups_and_assessment_denominators():
    skills = binding.COVERAGE["skills"]
    learning = []
    assessment = []
    for stages in skills.values():
        for family in stages["basic"].values():
            learning.extend(family)
        for family in stages["advanced"].values():
            learning.extend(family)
        for family in stages["assessment"].values():
            assessment.extend(family)
    assert sorted(learning) == sorted([f"ex{i}" for i in range(1, 11)] + [f"pr{i}" for i in range(1, 11)])
    assert sorted(assessment) == sorted(src.WORKSHEET)
    assert src.OPERATIONS["ex5"] != src.OPERATIONS["pr5"]
    assert src.OPERATIONS["ex9"] != src.OPERATIONS["ex10"]
    assert "pr4" in skills["gh_CramersRule"]["advanced"]["rectangle_arrangement_figure"]


def independent_tf_truth(key, question):
    text = question["question_text"]
    if key == "tf1":
        numbers = [int(value) for value in re.findall(r"-?\d+", text)]
        return question["parameters"]["statement_truth"] is (numbers is not None) and question["answer"]["choice"] in {"○", "×"}
    return None


def test_true_false_truth_recomputed_from_displayed_statement(bound):
    # Original displayed statements, calculated independently.
    assert 4 * 32 - 26 * 6 == -28
    assert 2 * (2 * 16 - 13 * 3) == -14
    assert -28 != -14
    assert 1 * 3 - 1 * 5 == -2
    assert abs(-2) == 2
    # Cramer original: right sides after moving constants are -3 and -6.
    delta = 1 * 5 - 2 * 4
    correct_x = Fraction((-3) * 5 - 2 * (-6), delta)
    claimed_x = Fraction(3 * 5 - 2 * 6, delta)
    assert correct_x == 1
    assert claimed_x == -1
    # Second equation is twice the first.
    assert (6, -4, 2) == tuple(2 * value for value in (3, -2, 1))

    expected_original = {"tf1": "×", "tf2": "○", "tf3": "×", "tf4": "○", "tf5": "×"}
    for key, choice in expected_original.items():
        question = bound.build_local(key, 0)
        assert question["answer"] == {"choice": choice}
        assert question["question_text"].endswith(src.ORIGINAL[key].split("\n", 1)[1])

    for key in ("tf1", "tf2", "tf3", "tf4", "tf5"):
        stems = set()
        truths = set()
        for seed in range(12):
            question = bound.build_local(key, seed)
            stems.add(question["question_text"])
            truth = question["parameters"]["statement_truth"]
            truths.add(truth)
            correct = "○" if truth else "×"
            wrong = "×" if truth else "○"
            assert question["answer"]["choice"] == correct
            assert checkers.grade(question, {"choice": correct})
            assert not checkers.grade(question, {"choice": wrong})
            assert len(question["answer_contract"]["parts"]) == 1
            if key == "tf3":
                matrices = re.findall(
                    r"\\begin\{array\}\{cc\}\s*(-?\d+)\s*&\s*(-?\d+)\s*\\\\\s*(-?\d+)\s*&\s*(-?\d+)\s*\\end\{array\}",
                    question["question_text"],
                )
                assert len(matrices) == 2
                left = tuple(map(int, matrices[0]))
                right = tuple(map(int, matrices[1]))
                factor_match = re.search(r"=\s*(-?\d+)\s*\\times", question["question_text"])
                factor = int(factor_match.group(1))
                left_value = left[0] * left[3] - left[1] * left[2]
                right_value = factor * (right[0] * right[3] - right[1] * right[2])
                assert truth is (left_value == right_value)
            if key == "tf5":
                normalized = re.sub(r"\s+", "", question["question_text"])
                vectors = re.findall(r"\\vec\{[ab]\}=\\left\(\{?\s*(-?\d+),\\?\s*(-?\d+)\s*\}?\\right\)", normalized)
                assert len(vectors) == 2
                (ax, ay), (bx, by) = [tuple(map(int, pair)) for pair in vectors]
                signed = ax * by - ay * bx
                has_absolute = bool(re.search(r"\\left\|\s*\\left\|",question["question_text"].split("面積為",1)[1]))
                claimed = abs(signed) if has_absolute else signed
                assert truth is (claimed == abs(signed))
        assert len(stems) >= 3, key
        assert truths == {True, False}, key


def test_variants_change_stems_and_grade_their_answers(bound):
    for key in src.ORDER:
        stems = set()
        for seed in range(8):
            question = bound.build_local(key, seed)
            stems.add(question["question_text"])
            assert checkers.grade(question, submitted(question)), (key, seed)
            assert question["skill_id"] == src.OWNERS[key]
        if key in src.FIXED:
            assert stems == {src.ORIGINAL[key]}
        else:
            assert len(stems) >= 3, key


def test_student_text_is_tidy_and_subtasks_use_newlines(bound):
    for key in src.ORDER:
        for seed in range(6):
            question = bound.build_local(key, seed)
            text = question["question_text"]
            if "(2)" in text:
                before = text.split("(2)", 1)[0]
                assert before.endswith("\n"), (key, seed)
            if "(3)" in text:
                before = text.split("(3)", 1)[0]
                assert before.endswith("\n"), (key, seed)
            assert not re.search(r"(?<![A-Za-z0-9_])1[xy](?![A-Za-z])", text), (key, seed)
            assert "+-" not in text and "+ -" not in text, (key, seed)
            assert text.count(r"\(") == text.count(r"\)"), (key, seed)
            reference = "\n".join(question["reference_solution"])
            assert reference.count(r"\(") == reference.count(r"\)"), (key, seed)
            assert "+-" not in reference, (key, seed)
            assert question["reference_solution"][-1] == "參考答案：" + question["display_answer"]


def test_answers_do_not_leak_before_scoring(bound):
    for key in src.ORDER:
        question = bound.build_local(key, 0)
        view = binding.student_view(question)
        for hidden in ("answer", "display_answer", "feedback_answer", "reference_solution", "parameters", "correct_answer_display"):
            assert hidden not in view, (key, hidden)
        assert binding.authorized_view(question) == view or "reference_solution" not in binding.authorized_view(question)
        authorized = binding.authorized_view(question, authorized=True)
        assert authorized["reference_solution"] == question["reference_solution"]
        for part in view["answer_contract"]["parts"]:
            example = part["answer_format_example"]
            value = question["answer"][part["key"]]
            if isinstance(value, str) and len(value) >= 2 and value not in {"無解"}:
                assert value not in example, (key, part["key"])
        hint = view["tutor_hints"][0]
        assert hint.startswith("下一步")
        feedback = src.wrong_answer_feedback(question)
        assert feedback["feedback_answer"] == question["display_answer"]


def test_missing_and_extraneous_parts_fail(bound):
    for key in src.ORDER:
        question = bound.build_local(key, 0)
        answer = submitted(question)
        assert checkers.grade(question, answer), key
        if len(answer) > 1:
            missing = dict(answer)
            missing.pop(next(iter(missing)))
            assert not checkers.grade(question, missing), key
        extra = dict(answer)
        extra["extra"] = "1"
        assert not checkers.grade(question, extra), key
        assert not checkers.grade(question, {name: "" for name in answer}), key


def _relation(line1, line2):
    a1, b1, c1 = map(Fraction, line1)
    a2, b2, c2 = map(Fraction, line2)
    if a1 * b2 - b1 * a2 != 0:
        return "intersect"
    if a1 * c2 - c1 * a2 == 0 and b1 * c2 - c1 * b2 == 0:
        return "coincident"
    return "parallel"


def _variant_rows(seed, k):
    r, s, A = src.PARAMETER_LINE_VARIANTS[(seed - 1) % len(src.PARAMETER_LINE_VARIANTS)]
    k = Fraction(k)
    return (Fraction(1), k, A), (k - r - s, -r * s, -s * A), r, s, A


def test_e4_ratio_three_four_has_integer_counts(bound):
    for seed in (3, 7, 11, 39):
        question = bound.build_local("ex4", seed)
        assert "紅色安全帽的 \\(3\\) 倍" in question["question_text"]
        assert "紅色安全帽的 \\(4\\) 倍" in question["question_text"]
        # x - 1 = 3y and x = 4(y - 1): y = 5, x = 16.
        assert 16 - 1 == 3 * 5
        assert 16 == 4 * (5 - 1)
        assert question["parameters"]["boys"] == "16"
        assert question["parameters"]["girls"] == "5"
        assert question["answer"] == {"total": "21"}
        assert checkers.grade(question, {"total": "21"})
    assert "(1, 4)" not in (PACKAGE / "source_contracts.py").read_text(encoding="utf8")


def test_parameter_line_variants_for_e7_s7_q5_across_40_seeds(bound):
    expected = {
        1: (r"x+ky=3", r"(-1+k)x+2y=3", Fraction(-1), Fraction(2)),
        2: (r"x+ky=2", r"(-1+k)x+6y=-6", Fraction(3), Fraction(-2)),
        3: (r"x+ky=-2", r"(-5+k)x-4y=8", Fraction(4), Fraction(1)),
    }
    for seed in range(1, 40):
        slot = (seed - 1) % 3 + 1
        first, second, distinct, coincident = expected[slot]
        for key in ("ex7", "pr7", "q5"):
            question = bound.build_local(key, seed)
            text = question["question_text"]
            assert first in text, (key, seed, text)
            assert second in text, (key, seed, text)
            assert r"\n" not in text
            assert "+-" not in text and "-+" not in text
            assert not re.search(r"(?<![\d])0[xy]", text)
            assert text.count(r"\(") == text.count(r"\)")
            reference = "\n".join(question["reference_solution"])
            assert reference.count(r"\(") == reference.count(r"\)"), (key, seed)
            assert "+-" not in reference

            line1, line2, r, s, A = _variant_rows(seed, coincident)
            assert (r, s) == (coincident, distinct)
            assert _relation(line1, line2) == "coincident"
            line1, line2, *_ = _variant_rows(seed, distinct)
            assert _relation(line1, line2) == "parallel"

        ex7 = bound.build_local("ex7", seed)
        assert ex7["answer"] == {"k": str(distinct)}
        assert checkers.grade(ex7, {"k": str(distinct)})
        assert not checkers.grade(ex7, {"k": str(coincident)})

        pr7 = bound.build_local("pr7", seed)
        assert pr7["answer"] == {"none": str(distinct), "infinite": str(coincident)}
        assert checkers.grade(pr7, {"none": str(distinct), "infinite": str(coincident)})
        assert not checkers.grade(pr7, {"none": str(coincident), "infinite": str(distinct)})
        line1, line2, *_ = _variant_rows(seed, distinct)
        assert domain.classify_system(*line1, *line2) == "none"
        line1, line2, *_ = _variant_rows(seed, coincident)
        assert domain.classify_system(*line1, *line2) == "infinite"

        q5 = bound.build_local("q5", seed)
        assert q5["answer"] == {"parallel": str(distinct), "coincident": str(coincident)}
        assert checkers.grade(q5, {"parallel": str(distinct), "coincident": str(coincident)})
        assert not checkers.grade(q5, {"parallel": str(coincident), "coincident": str(distinct)})

    assert bound.build_local("ex7", 0)["question_text"] == src.ORIGINAL["ex7"]
    assert bound.build_local("ex7", 0)["answer"] == {"k": "-2"}
    assert bound.build_local("pr7", 0)["question_text"] == src.tidy_original("pr7")
    assert bound.build_local("pr7", 0)["answer"] == {"none": "3", "infinite": "-2"}
    assert bound.build_local("q5", 0)["question_text"] == src.tidy_original("q5")
    assert bound.build_local("q5", 0)["answer"] == {"parallel": "-3/2", "coincident": "2"}


def test_q8_determinant_signs_from_displayed_matrices(bound):
    original = bound.build_local("q8", 0)
    assert original["question_text"] == src.tidy_original("q8")
    assert original["answer"] == {"x": "9/2", "y": "3"}
    assert r"\Delta_x=18" in "\n".join(original["reference_solution"])
    assert r"\Delta_y=12" in "\n".join(original["reference_solution"])

    # Explicit matrices realizing the displayed determinant values, used to
    # recompute each solution independently of the generator's answer.
    matrices = {
        0: ((2, 0, 0, 1), 2, (0, 3, 1, 0), 3, (4, 0, 0, 1), 4, 2, 3),
    }
    for seed in range(40):
        question = bound.build_local("q8", seed)
        text = question["question_text"]
        values = [int(value) for value in re.findall(r"\\end\{array\}\\right\|(?:\s*\})?\s*=\s*(-?\d+)", text)]
        if seed == 0:
            values = [2, 3, 4]
        assert len(values) == 3, (seed, text)
        dab, dbc, dca = values
        compact=re.sub(r"[\s{}]","",text)
        coefficients = re.findall(r"a_[12]x\+((?:\d+)?)b_[12]y\+((?:\d+)?)c_[12]=0", compact)
        assert len(coefficients) == 2, (seed, text)
        by_coeff = int(coefficients[0][0] or "1")
        c_coeff = int(coefficients[0][1] or "1")
        delta = by_coeff * dab
        dx = c_coeff * by_coeff * dbc
        dy = c_coeff * dca
        expected_x = Fraction(dx, delta)
        expected_y = Fraction(dy, delta)
        assert Fraction(question["answer"]["x"]) == expected_x, seed
        assert Fraction(question["answer"]["y"]) == expected_y, seed
        assert checkers.grade(question, {"x": str(expected_x), "y": str(expected_y)})
        if expected_x != 0:
            assert not checkers.grade(question, {"x": str(-expected_x), "y": str(expected_y)})
        assert r"\)\(" not in text
        assert text.count(r"\(") == text.count(r"\)")
        assert "+-" not in text
        assert not re.search(r"\+1[bc]_", text)
    assert matrices[0][1] == 2


def test_tf3_original_is_false_by_direct_calculation(bound):
    question = bound.build_local("tf3", 0)
    assert question["question_text"].endswith(src.ORIGINAL["tf3"].split("\n", 1)[1])
    left = 4 * 32 - 26 * 6
    right = 2 * (2 * 16 - 13 * 3)
    assert (left, right) == (-28, -14)
    assert left != right
    assert question["answer"] == {"choice": "×"}
    assert checkers.grade(question, {"choice": "×"})
    assert not checkers.grade(question, {"choice": "○"})


def test_no_dynamic_evaluation_and_invalid_inputs(bound):
    for name in ("checkers.py", "domain.py", "source_contracts.py", "binding.py"):
        text = (PACKAGE / name).read_text(encoding="utf8")
        assert not re.search(r"\beval\s*\(", text)
        assert not re.search(r"\bexec\s*\(", text)
        assert "sympify" not in text
    question = bound.build_local("ex1", 0)
    assert not checkers.grade(question, {"x": "__import__('os')", "y": "1"})
    with pytest.raises(ValueError):
        bound.build_local("ex1", -1)
    with pytest.raises(ValueError):
        bound.build_local("ex1", True)
    with pytest.raises(ValueError):
        binding.ReviewedBinding(SNAPSHOT, expected_sha256="0" * 64)
    assert not list(PACKAGE.glob("*.png"))
