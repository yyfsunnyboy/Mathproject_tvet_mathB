"""Independent local checks for the Math 3A Unit 9 candidate.

Authored for independent execution. The author did not run these tests.
Expected answers below follow the independent answer audit and direct calculation
from the printed source equations.
"""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
import re

import pytest

from agent_domains_candidate.math3a_u09_vector_operations import binding, checkers
from agent_domains_candidate.math3a_u09_vector_operations import source_contracts as src

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance" / "u09_verified_source" / "verified-stage1.json"
AUDIT = ROOT / "instance" / "u09_verified_source" / "independent-answer-audit.md"

FIGURE_HASHES = {
    "2101662-1.png": "340b70f7567d75e381afcae5a949db1c3372853eb431f56076c0a3e4b5ede6a7",
    "2101663-1.png": "663d0e9a9bb1786268cedc6457870639039593ea1f952a01d552835608c32128",
    "2101664-1.png": "8e27cdb8935453111b1f2c313ce83d78ad4b9d9f50d4d7e382ead54df11af5dd",
    "2101668-1.png": "01d78371606be5f5db1daf05d2a124009b4a4e37871730e1805b5a5a0802b004",
    "2101654-1.png": "1e94019f5ab8a94215033613acc475bce70e1b8402a2235276cbfaee86101759",
    "2101670-1.png": "5d9800b3734411a301fb1d08a505693cbc7baaf30c32f1e9d16c0333b6dc1b36",
    "2101657-1.png": "0ae1069ccf424d0a2017a4acdf3fadbbe02d8503da35201de8e74009a5532c07",
    "2101672-1.png": "9fd385cca6d961c428c310112e2a2967602e33495eb7379b278cea33e831b922",
    "2101660-1.png": "c098df486400301991915050b3f6059a869c2f78e4adbbbc28985152d9d8f6e6",
    "2101675-1.png": "bb8ca8a57970482bc0a8c3f66b9450283829650d4867497b780929df1fd29ffa",
    "2101682-1.png": "156a0ba84490afd4f942c409a7d28cfabbcb8b4137e45ea73fdbd6c1c2a663e6",
    "2101688-1.png": "c8b6b81008e8009433a5626e4ab43cd71ccd40df12848f2ac418d39c9337f5a1",
}


@pytest.fixture(scope="module")
def bound():
    return binding.ReviewedBinding(SNAPSHOT)


def submitted(question):
    result = {}
    for part in question["answer_contract"]["parts"]:
        if not part.get("scored", True):
            continue
        value = question["answer"][part["key"]]
        if part["checker"] in {"vector", "coordinate", "symbolic_vector"} and isinstance(value, list):
            value = "(" + ",".join(str(item) for item in value) + ")"
        elif part["checker"] in {"multi_choice", "unordered_numbers", "unordered_angles"}:
            value = list(value)
        result[part["key"]] = value
    return result


def test_snapshot_hash_scope_and_skill_counts():
    assert sha256(SNAPSHOT.read_bytes()).hexdigest() == "8044a25b0acdcb8798d9e6b4a7f9969e64ea0cf434841d60759b528143759b49"
    assert AUDIT.is_file()
    data = json.loads(SNAPSHOT.read_text(encoding="utf8"))
    assert len(data["rows"]) == 47
    assert data["chapter"] == "單元9 平面向量的運算"
    assert Counter(row["skill_id"] for row in data["rows"]) == {
        "gh_VectorDotProduct": 23,
        "gh_OrthogonalProjection": 11,
        "gh_CauchySchwarzInequality": 9,
        "gh_AngleBetweenTwoLines": 4,
    }
    kinds = Counter(row["problem_type"] for row in data["rows"])
    assert kinds["textbook_example"] == 13
    assert kinds["in_class_practice"] == 16
    assert [row["source_order"] for row in data["rows"]] == list(range(1, 48))
    assert [row["id"] for row in data["rows"]] == [src.SOURCE_IDS[key] for key in src.ORDER]
    for key, row in zip(src.ORDER, data["rows"], strict=True):
        assert src.ORIGINAL[key] == row["problem_text"]
        assert src.OWNERS[key] == row["skill_id"]
    assert len(set(src.OPERATIONS.values())) == 47
    assert not any("綜合" in skill or "Comprehensive" in skill for skill in src.OWNERS.values())


def test_binding_checks_twelve_figures(bound):
    assert len(FIGURE_HASHES) == 12
    for filename, digest in FIGURE_HASHES.items():
        assert sha256((SNAPSHOT.parent / filename).read_bytes()).hexdigest() == digest
    assert bound.checked_source_figures == frozenset(FIGURE_HASHES)
    for key in src.ORDER:
        question = bound.build_local(key, 0)
        assert question["question_text"] == src.ORIGINAL[key]
    q1 = bound.build_local("q1", 4)
    assert q1["figure_file"] == "2101682-1.png"
    assert q1["figure_sha256"] == FIGURE_HASHES["2101682-1.png"]
    assert q1["figure_shape"] == "regular hexagon ABCDEF"
    q7 = bound.build_local("q7", 3)
    assert q7["figure_file"] == "2101688-1.png"
    assert q7["figure_sha256"] == FIGURE_HASHES["2101688-1.png"]
    assert q7["figure_shape"] == "pulley"
    ex9 = bound.build_local("ex9", 2)
    assert ex9["figure_file"] == "2101657-1.png"
    assert ex9["figure_sha256"] == FIGURE_HASHES["2101657-1.png"]


def test_chapter_order_and_behavior(bound):
    assert list(src.WORKSHEET) == [
        "tf1", "tf2", "tf3", "tf4",
        "q1", "q2", "q3", "q4", "q5", "q6", "q7",
        "q8", "q9", "q10", "q11", "q12", "q13", "q14",
    ]
    chapter = bound.chapter([0] * 18)
    assert [item["candidate_source_key"] for item in chapter] == list(src.WORKSHEET)
    assert [item["chapter_position"] for item in chapter] == list(range(1, 19))
    assert all(item["chapter_total"] == 18 for item in chapter)
    assert all(item["records_skill_mastery"] is False and item["shows_total_score"] is False for item in chapter)
    assert all(len(item["answer_contract"]["parts"]) == 1 for item in chapter[:4])
    assert [item["chapter_heading"] for item in chapter] == [f"第 {i} 題／共 18 題" for i in range(1, 19)]
    changed = bound.regenerate_chapter_item(chapter, 7, 2)
    assert [item["candidate_source_key"] for item in changed] == list(src.WORKSHEET)
    for index in range(18):
        if index != 7:
            assert changed[index] == chapter[index]
    assert binding.COVERAGE["chapter_behavior"]["dependent_subparts_grouped"] is True
    assert binding.COVERAGE["connection"]["production_runtime"] is False


SEED0 = {
    "pr1": {"ac": "45°", "bd": "135°", "cd": "180°"},
    "ex1": {"dot": "-3"},
    "pr2": {"dot": "10"},
    "ex2": {"abac": "19", "abbc": "-6"},
    "pr3": {"ad": "1", "bc": "1", "cd": "-4"},
    "ex3": {"dot": "25", "angle": "45°"},
    "pr4": {"dot": "-10", "angle": "135°"},
    "ex4": {"dot": "-5", "length": "6"},
    "pr5": {"dot": "10", "angle": "60°"},
    "ex5": {"s": "1", "t": "-1"},
    "pr6": {"k": "1"},
    "pr7": {"choice": ["1", "2", "3"]},
    "ex7": {"projection": ["3", "6"], "length": "3sqrt(5)"},
    "pr9": {"oc": ["7/2", "1/2"], "length": "5sqrt(2)/2"},
    "ex8": {"parallel": ["6", "3"], "perpendicular": ["-2", "4"]},
    "pr10": {"parallel": ["4", "4"], "perpendicular": ["4", "-4"]},
    "ex9": {"choice": "5", "weight": "14"},
    "pr11": {"sum": "0", "angle": "120°"},
    "ex10": {"minimum": "288", "x": "4", "y": "12"},
    "pr12": {"minimum": "25", "x": "2", "y": "-1"},
    "ex11": {"maximum": "25", "minimum": "-25", "max_point": ["3", "4"], "min_point": ["-3", "-4"]},
    "pr13": {"maximum": "2", "minimum": "-2", "max_point": ["1", "-1"], "min_point": ["-1", "1"]},
    "ex12": {"sum": "125", "maximum": "25", "x": "5", "y": "10"},
    "pr14": {"sum": "4", "maximum": "30", "x": "8/5", "y": "6/5"},
    "pr15": {"choice": ["1", "2", "3"]},
    "ex13": {"angles": ["45°", "135°"]},
    "pr16": {"angles": ["30°", "150°"]},
    "tf1": {"choice": "×"},
    "tf2": {"choice": "○"},
    "tf3": {"choice": "○"},
    "tf4": {"choice": "×"},
    "q1": {"ad": "4", "ae": "0", "af": "-2"},
    "q2": {"dot": "15", "angle": "45°"},
    "q3": {"dot": "0", "length": "sqrt(21)"},
    "q4": {"t": "1"},
    "q5": {"angle": "90°", "c": ["7", "4"]},
    "q6": {"u": ["14/5", "28/5"], "v": ["6/5", "-3/5"]},
    "q7": {"angle": "90°"},
    "q8": {"maximum": "20", "minimum": "-10"},
    "q9": {"cosines": ["1/sqrt(10)", "-1/sqrt(10)"]},
    "q10": {"dot": "-1", "angle": "120°"},
    "q11": {"bc": ["2-k", "2"], "k": "5"},
    "q12": {"x": "2/3", "y": "1/3", "dot": "15/2"},
    "q13": {"a": "6/5", "b": "8/5", "maximum": "13"},
    "q14": {"dot": "12", "length": "7", "r": "3/16"},
}


def test_seed_zero_matches_independent_oracle(bound):
    for key, expected in SEED0.items():
        question = bound.build_local(key, 0)
        assert question["answer"] == expected, key
        assert checkers.grade(question, submitted(question)), key


def test_manual_proofs_are_visible_reference_only(bound):
    assert src.MANUAL == {"ex6", "pr8"}
    for key in src.MANUAL:
        for seed in (0, 2, 9):
            question = bound.build_local(key, seed)
            assert question["question_text"] == src.ORIGINAL[key]
            assert question["grading_mode"] == "manual_reference"
            assert question["auto_graded"] is False
            assert question["mastery_denominator"] is False
            assert question["mastery_numerator"] is False
            assert question["fixed_original"] is True
            assert question["visible"] is True
            assert question["reference_only"] is True
            assert not checkers.grade(question, {"proof": "90°"})
            assert question["reference_solution"]
            view = binding.student_view(question)
            assert "reference_solution" not in view
            assert "answer" not in view
            assert "display_answer" not in view
    ex6 = bound.build_local("ex6", 0)
    assert any("PO" in line for line in ex6["reference_solution"])
    pr8 = bound.build_local("pr8", 0)
    assert any("CA" in line and "CB" in line for line in pr8["reference_solution"])


def test_special_source_answers(bound):
    pr2 = bound.build_local("pr2", 0)
    assert pr2["diagram_angle_degrees"] == 120
    assert pr2["diagram_angle_between"] == "-a 與 b"
    assert pr2["actual_angle_between_a_b"] == 60
    assert checkers.grade(pr2, {"dot": "10"})
    assert not checkers.grade(pr2, {"dot": "-10"})

    ex9 = bound.build_local("ex9", 0)
    assert checkers.grade(ex9, {"choice": "⑤", "weight": "14公斤"})
    assert checkers.grade(ex9, {"choice": "(5)", "weight": "14 公斤重"})
    assert not checkers.grade(ex9, {"choice": "⑤"})
    assert not checkers.grade(ex9, {"weight": "14"})
    assert not checkers.grade(ex9, {"choice": "②", "weight": "14"})
    assert not checkers.grade(ex9, {"choice": "⑤", "weight": "-14"})

    pr16 = bound.build_local("pr16", 0)
    assert pr16["precision"] == "exact_degrees"
    assert pr16["rounded_approximation_required"] is False
    assert checkers.grade(pr16, {"angles": "150°, 30°"})
    assert checkers.grade(pr16, {"angles": [r"\arccos(\frac{\sqrt{3}}{2})", r"180-\arccos(\frac{\sqrt{3}}{2})"]})
    assert not checkers.grade(pr16, {"angles": "30°"})
    assert not checkers.grade(pr16, {"angles": "53.13°, 126.87°"})
    assert "53.13" not in pr16["display_answer"]
    assert "30°" in pr16["display_answer"] and "150°" in pr16["display_answer"]

    q9 = bound.build_local("q9", 0)
    assert checkers.grade(q9, {"cosines": r"\pm\frac{1}{\sqrt{10}}"})
    assert checkers.grade(q9, {"cosines": r"-\frac{\sqrt{10}}{10}, \frac{\sqrt{10}}{10}"})
    assert checkers.grade(q9, {"cosines": "{1/sqrt(10), -sqrt(10)/10}"})
    assert not checkers.grade(q9, {"cosines": "1/sqrt(10)"})
    assert not checkers.grade(q9, {"cosines": "1/sqrt(10), 1/sqrt(10)"})
    assert not checkers.grade(q9, {"cosines": "1/sqrt(10), -1/sqrt(10), 0"})
    assert not checkers.grade(q9, {"cosines": "1/sqrt(10), 1/sqrt(5)"})

    q8 = bound.build_local("q8", 0)
    assert checkers.grade(q8, {"maximum": "20", "minimum": "-10"})
    assert not checkers.grade(q8, {"maximum": "-10", "minimum": "20"})
    assert not checkers.grade(q8, {"maximum": "15", "minimum": "-15"})
    assert {part["key"] for part in q8["answer_contract"]["parts"]} == {"maximum", "minimum"}

    q10 = bound.build_local("q10", 0)
    assert {part["key"] for part in q10["answer_contract"]["parts"]} == {"dot", "angle"}
    assert checkers.grade(q10, {"dot": "-1", "angle": "120°"})
    assert not checkers.grade(q10, {"dot": "120", "angle": "-1°"})
    assert not checkers.grade(q10, {"dot": "-1", "angle": "60°"})

    q11 = bound.build_local("q11", 0)
    assert checkers.grade(q11, {"bc": r"\overrightarrow{BC}=(2-k,2)", "k": "5"})
    assert checkers.grade(q11, {"bc": "(2 - k, 2)", "k": "5"})
    assert not checkers.grade(q11, {"bc": r"\overrightarrow{CB}=(k-2,-2)", "k": "5"})
    assert not checkers.grade(q11, {"bc": "(k-2,-2)", "k": "5"})
    assert not checkers.grade(q11, {"bc": "(-3,2)", "k": "5"})
    assert not checkers.grade(q11, {"bc": "(2-k,2)", "k": "-5"})

    q7 = bound.build_local("q7", 0)
    assert checkers.grade(q7, {"angle": "90"})
    assert checkers.grade(q7, {"angle": r"90^\circ"})


def test_checker_equivalences_and_rejections(bound):
    ex7 = bound.build_local("ex7", 0)
    assert checkers.grade(ex7, {"projection": r"\left(3,\ 6\right)", "length": r"3\sqrt{5}"})
    assert not checkers.grade(ex7, {"projection": "(6,3)", "length": r"3\sqrt{5}"})
    assert not checkers.grade(ex7, {"projection": "(3,6)", "length": r"-3\sqrt{5}"})
    assert not checkers.grade(ex7, {"projection": "3sqrt(5)", "length": "(3,6)"})

    pr9 = bound.build_local("pr9", 0)
    assert checkers.grade(pr9, {"oc": r"(\frac{7}{2},\frac{1}{2})", "length": r"\frac{5\sqrt{2}}{2}"})
    assert not checkers.grade(pr9, {"oc": "(7/2,-1/2)", "length": r"\frac{5\sqrt{2}}{2}"})

    ex8 = bound.build_local("ex8", 0)
    assert not checkers.grade(ex8, {"parallel": "(-2,4)", "perpendicular": "(6,3)"})
    q6 = bound.build_local("q6", 0)
    assert checkers.grade(q6, {"u": "(14/5, 28/5)", "v": "(6/5, -3/5)"})
    assert not checkers.grade(q6, {"u": "(6/5, -3/5)", "v": "(14/5, 28/5)"})

    pr7 = bound.build_local("pr7", 0)
    assert checkers.grade(pr7, {"choice": "③①②"})
    assert not checkers.grade(pr7, {"choice": "③①②9"})
    assert not checkers.grade(pr7, {"choice": "③①②②"})
    assert not checkers.grade(pr7, {"choice": ["1", "2"]})
    assert not checkers.grade(pr7, {"choice": ["1", "2", "3", "4"]})
    assert not checkers.grade(pr7, {"choice": ["1", "1", "2", "3"]})
    pr15 = bound.build_local("pr15", 0)
    assert checkers.grade(pr15, {"choice": ["3", "2", "1"]})
    assert not checkers.grade(pr15, {"choice": ["1", "2", "3", "4"]})

    pr11 = bound.build_local("pr11", 0)
    assert checkers.grade(pr11, {"sum": r"\overrightarrow{0}", "angle": "120°"})
    assert checkers.grade(pr11, {"sum": "(0,0)", "angle": "120"})
    assert not checkers.grade(pr11, {"sum": "1", "angle": "120°"})
    assert not checkers.grade(pr11, {"sum": "0", "angle": "60°"})

    ex11 = bound.build_local("ex11", 0)
    assert not checkers.grade(ex11, {"maximum": "25", "minimum": "-25", "max_point": "(-3,-4)", "min_point": "(3,4)"})
    ex13 = bound.build_local("ex13", 0)
    assert checkers.grade(ex13, {"angles": ["135°", "45°"]})
    assert not checkers.grade(ex13, {"angles": ["45°"]})
    assert not checkers.grade(ex13, {"angles": ["45°", "45°"]})

    q12 = bound.build_local("q12", 0)
    assert checkers.grade(q12, {"x": r"\frac{2}{3}", "y": r"\frac{1}{3}", "dot": r"\frac{15}{2}"})
    assert not checkers.grade(q12, {"x": "1/3", "y": "2/3", "dot": "15/2"})
    q14 = bound.build_local("q14", 0)
    assert checkers.grade(q14, {"dot": "12", "length": "7", "r": r"\frac{3}{16}"})
    assert not checkers.grade(q14, {"dot": "12", "length": "7", "r": "-3/16"})
    q2 = bound.build_local("q2", 0)
    assert q2["answer"]["dot"] == "15"
    assert not checkers.grade(q2, {"dot": "15", "angle": "135°"})


def test_missing_and_extraneous_parts_fail(bound):
    for key in SEED0:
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
        blank = {name: "" for name in answer}
        assert not checkers.grade(question, blank), key


def test_variants_change_answers_and_fixed_figures_stay_original(bound):
    variable = [
        key for key in src.ORDER
        if key not in src.FIXED and not key.startswith("tf")
    ]
    for key in variable:
        answers = {
            json.dumps(bound.build_local(key, seed)["answer"], ensure_ascii=False, sort_keys=True)
            for seed in range(0, 12)
        }
        assert len(answers) >= 2, key
        for seed in range(0, 12):
            question = bound.build_local(key, seed)
            assert checkers.grade(question, submitted(question)), (key, seed)
    for key in src.FIXED:
        for seed in (0, 1, 5):
            question = bound.build_local(key, seed)
            assert question["question_text"] == src.ORIGINAL[key]
            assert question["fixed_original"] is True
            assert question["generator_mode"] == "original_fallback"
            assert question["variation_status"] == "fixed_original_no_reroll"
            assert question["answer"] == bound.build_local(key, 0)["answer"]


def test_true_false_statements_answered_independently_for_every_distinct_variant():
    # Seed zero is the textbook wording. Truth values are decided from the
    # statement mathematics, independently of the payload answer.
    variants = {
        "tf1": (False, True, True, True, False),
        "tf2": (True, False, True, True, False),
        "tf3": (True, True, False, True, False),
        "tf4": (False, True, True, False, False),
    }
    for key, truth_table in variants.items():
        seen = set()
        for seed, truth in zip((0, 2, 3, 4, 5), truth_table, strict=True):
            payload = src.build(key, seed)
            seen.add(payload["question_text"])
            if seed == 0:
                assert payload["question_text"] == src.ORIGINAL[key]
            correct, wrong = ("○", "×") if truth else ("×", "○")
            assert checkers.grade(payload, {"choice": correct}), (key, seed)
            assert not checkers.grade(payload, {"choice": wrong}), (key, seed)
            assert payload["answer"]["choice"] == correct
        assert len(seen) == len(truth_table), key


def test_variant_oracles_from_question_text(bound):
    for seed in range(1, 5):
        question = bound.build_local("ex1", seed)
        match = re.search(r"夾角為(\d+)°.*?=(\d+),\s*\\ \\left \| \{ \\vec\{b\} \} \\right \|=(\d+)", question["question_text"])
        if match is None:
            numbers = re.findall(r"\d+", question["question_text"])
            angle_value, la, lb = int(numbers[0]), int(numbers[1]), int(numbers[2])
        else:
            angle_value, la, lb = map(int, match.groups())
        cosine = {0: 1, 60: Fraction(1, 2), 90: 0, 120: Fraction(-1, 2), 180: -1}[angle_value]
        expected = la * lb * cosine
        assert checkers.scalar_equal(question["answer"]["dot"], str(expected))

    for seed in range(0, 5):
        question = bound.build_local("q10", seed)
        lengths = [int(value) for value in re.findall(r"\\right \|=(\d+)", question["question_text"])]
        la, lb = lengths[0], lengths[1]
        dot_value = -la * la
        cosine = Fraction(dot_value, la * lb)
        angle_value = {Fraction(-1, 2): 120, Fraction(-1): 180}[cosine]
        assert question["answer"] == {"dot": str(dot_value), "angle": f"{angle_value}°"}


def test_complete_display_answers_and_reference_and_hints(bound):
    for key in src.ORDER:
        for seed in (0, 1, 3):
            question = bound.build_local(key, seed)
            display = question["display_answer"]
            assert isinstance(display, str) and display.strip()
            assert question["feedback_answer"] == display
            assert question["correct_answer_display"] == display
            assert question["reference_solution"][-1] == "參考答案：" + display
            feedback = src.wrong_answer_feedback(question)
            assert feedback["feedback_answer"] == display
            assert display in feedback["message"]
            assert checkers.feedback_answer(question) == display
            hint = question["tutor_hints"][0]
            assert hint.startswith("下一步")
            view = binding.student_view(question)
            assert view["tutor_hints"] == [hint]
            assert not {"answer", "display_answer", "feedback_answer", "reference_solution"} & view.keys()
            for part in question["answer_contract"]["parts"]:
                example = part["answer_format_example"]
                value = question["answer"][part["key"]]
                if part["checker"] == "manual_proof":
                    continue
                if part["checker"] in {"vector", "coordinate", "symbolic_vector"}:
                    rendered = "(" + ", ".join(str(item) for item in value) + ")"
                    assert rendered in display, (key, part["key"])
                elif part["checker"] in {"unordered_numbers", "unordered_angles", "multi_choice"}:
                    if part["checker"] != "multi_choice":
                        for item in value:
                            assert str(item) in display, (key, item)
                elif part["checker"] == "zero_vector":
                    assert r"\overrightarrow{0}" in display
                elif isinstance(value, str) and value not in {"○", "×"}:
                    if part["checker"] == "single_choice":
                        assert "⑤" in display
                    else:
                        assert value in display, (key, value)
                if isinstance(value, str) and len(value) >= 2 and value not in {"○", "×"}:
                    assert value not in example
    q11 = bound.build_local("q11", 0)
    assert "(2-k, 2)" in q11["display_answer"]
    assert "5" in q11["display_answer"]
    q9 = bound.build_local("q9", 0)
    assert "1/sqrt(10)" in q9["display_answer"]
    assert "-1/sqrt(10)" in q9["display_answer"]
    q8 = bound.build_local("q8", 0)
    assert "20" in q8["display_answer"] and "-10" in q8["display_answer"]
    ex7 = bound.build_local("ex7", 0)
    assert "(3, 6)" in ex7["display_answer"] and "3sqrt(5)" in ex7["display_answer"]


def test_regression_bad_variant_seeds(bound):
    for seed in (5, 10, 15):
        question = bound.build_local("ex3", seed)
        assert r"3,\ 1" in question["question_text"]
        assert r"2,\ -1" in question["question_text"]
        assert question["answer"] == {"dot": "5", "angle": "45°"}
        assert checkers.grade(question, {"dot": "5", "angle": "45°"})
        assert not checkers.grade(question, {"dot": "5", "angle": "135°"})

    for seed in (2, 6, 10):
        question = bound.build_local("pr6", seed)
        assert r"k,\ 3" in question["question_text"]
        assert "2k-4" in question["question_text"]
        assert question["answer"] == {"k": "3"}
        assert checkers.grade(question, {"k": "3"})
        assert not checkers.grade(question, {"k": "-3"})
        # -2k + 3(2k - 4) = 4k - 12 = 0
        assert -2 * 3 + 3 * (2 * 3 - 4) == 0

    for seed in (3, 7, 11):
        question = bound.build_local("ex11", seed)
        assert "x ^ { 2 } +y ^ { 2 }=9" in question["question_text"]
        assert "5x+12y" in question["question_text"]
        assert question["answer"] == {
            "maximum": "39", "minimum": "-39",
            "max_point": ["15/13", "36/13"],
            "min_point": ["-15/13", "-36/13"],
        }
        assert checkers.grade(question, submitted(question))
        assert Fraction(15, 13) ** 2 + Fraction(36, 13) ** 2 == 9
        assert 5 * Fraction(15, 13) + 12 * Fraction(36, 13) == 39

    for seed in (4, 8, 12):
        question = bound.build_local("q8", seed)
        assert "x ^ { 2 } +y ^ { 2 }=16" in question["question_text"]
        assert question["answer"] == {"maximum": "54", "minimum": "-50"}
        assert {part["key"] for part in question["answer_contract"]["parts"]} == {"maximum", "minimum"}
        assert checkers.grade(question, {"maximum": "54", "minimum": "-50"})
        assert not checkers.grade(question, {"maximum": "-50", "minimum": "54"})
        assert 4 * 13 + 2 == 54 and -4 * 13 + 2 == -50


def test_tf1_boundary_requires_nonparallel_and_original_unchanged():
    original = src.build("tf1", 0)
    assert original["question_text"] == src.ORIGINAL["tf1"]
    assert original["answer"] == {"choice": "×"}
    assert "不平行" not in original["question_text"]

    for seed in range(1, 11):
        question = src.build("tf1", seed)
        text = question["question_text"]
        if ("內積大於0，則它們的夾角為銳角" in text) or ("內積小於0，則它們的夾角為鈍角" in text):
            assert "非零" in text and "不平行" in text, seed
            assert "不平行" in question["reference_solution"][0]
            assert checkers.grade(question, {"choice": "○"})
            assert not checkers.grade(question, {"choice": "×"})
        if "非零向量的內積等於0" in text:
            assert checkers.grade(question, {"choice": "○"})

    # Boundary counterexamples without the nonparallel condition:
    # same direction: dot > 0 and angle 0°, which is not acute.
    assert (1 * 2 + 0 * 0) > 0
    # opposite direction: dot < 0 and angle 180°, which is not obtuse.
    assert (1 * -2 + 0 * 0) < 0


def test_s16_original_and_distinct_variants(bound):
    original = bound.build_local("pr16", 0)
    assert original["question_text"] == src.ORIGINAL["pr16"]
    assert r"\sqrt[] { 3 }x-y+1=0" in original["question_text"]
    assert r"x-\sqrt[] { 3 }y+2=0" in original["question_text"]
    assert original["answer"] == {"angles": ["30°", "150°"]}

    expected = {
        1: (r"\sqrt{3}x+y-1=0", r"x+\sqrt{3}y+2=0", ["60°", "120°"]),
        2: ("x-y+1=0", "x+2=0", ["45°", "135°"]),
    }
    stems = {original["question_text"]}
    for seed, (first, second, angles) in expected.items():
        question = bound.build_local("pr16", seed)
        assert first in question["question_text"] and second in question["question_text"]
        assert question["answer"] == {"angles": angles}
        assert len(set(angles)) == 2
        assert checkers.grade(question, {"angles": list(reversed(angles))})
        assert not checkers.grade(question, {"angles": [angles[0]]})
        assert not checkers.grade(question, {"angles": [angles[0], angles[0]]})
        assert angles[0] in question["display_answer"] and angles[1] in question["display_answer"]
        stems.add(question["question_text"])
    assert len(stems) == 3

    # Independent normal-vector checks.
    # (sqrt(3), 1) · (1, sqrt(3)) = 2sqrt(3); lengths 2 and 2; cosine sqrt(3)/2.
    # (1, -1) · (1, 0) = 1; lengths sqrt(2) and 1; cosine 1/sqrt(2).


def test_no_dynamic_evaluation_and_invalid_seed(bound):
    for name in ("checkers.py", "domain.py", "source_contracts.py"):
        text = (ROOT / "agent_domains_candidate" / "math3a_u09_vector_operations" / name).read_text(encoding="utf8")
        assert not re.search(r"\beval\s*\(", text)
        assert not re.search(r"\bexec\s*\(", text)
        assert "sympify" not in text.replace("does not call eval, exec, sympify", "")
    question = bound.build_local("ex1", 0)
    assert not checkers.grade(question, {"dot": "__import__('os')"})
    with pytest.raises(ValueError):
        bound.build_local("ex1", -1)
    with pytest.raises(ValueError):
        bound.build_local("ex1", True)
    with pytest.raises(ValueError):
        binding.ReviewedBinding(SNAPSHOT, expected_sha256="0" * 64)
    assert not list((ROOT / "agent_domains_candidate" / "math3a_u09_vector_operations").glob("*.png"))
