"""Independent local checks for the Math 3A Unit 8 candidate.

Authored for independent execution. The author did not run these tests.
Expected answers below follow the independent answer audit.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json

import pytest

from agent_domains_candidate.math3a_u08_plane_vectors import binding, checkers
from agent_domains_candidate.math3a_u08_plane_vectors import source_contracts as src

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance" / "u08_verified_source" / "verified-stage1.json"
AUDIT = ROOT / "instance" / "u08_verified_source" / "independent-answer-audit.md"


@pytest.fixture(scope="module")
def bound():
    return binding.ReviewedBinding(SNAPSHOT)


def submitted(question):
    result = {}
    for part in question["answer_contract"]["parts"]:
        if not part.get("scored", True):
            continue
        value = question["answer"][part["key"]]
        if part["checker"] in {"vector", "coordinate"} and isinstance(value, list):
            value = "(" + ",".join(value) + ")"
        elif part["checker"] == "point_set":
            value = "{" + ",".join("(" + ",".join(point) + ")" for point in value) + "}"
        elif part["checker"] == "multi_choice":
            value = list(value)
        result[part["key"]] = value
    return result


def test_snapshot_hash_scope_and_skill_counts():
    assert sha256(SNAPSHOT.read_bytes()).hexdigest() == "bcfc1f9b7adc1e28b6fb725ef1c2c708463da1dac0a85c00c5b92c29c3a76f30"
    assert AUDIT.is_file()
    data = json.loads(SNAPSHOT.read_text(encoding="utf8"))
    assert len(data["rows"]) == 55
    assert data["chapter"] == "單元8 平面向量"
    assert Counter(row["skill_id"] for row in data["rows"]) == {
        "gh_VectorRepresentation": 9,
        "gh_VectorAdditionAndSubtraction": 6,
        "gh_ScalarMultiplicationOfVectors": 11,
        "gh_LinearCombinationOfVectors": 13,
        "gh_VectorSectionFormula": 16,
    }
    assert Counter(row["problem_type"] for row in data["rows"])["textbook_example"] == 15
    assert Counter(row["problem_type"] for row in data["rows"])["in_class_practice"] == 19
    assert [row["source_order"] for row in data["rows"]] == list(range(1, 56))
    for key, row in zip(src.ORDER, data["rows"], strict=True):
        assert src.ORIGINAL[key] == row["problem_text"]
        assert src.SOURCE_IDS[key] == row["id"]
        assert src.OWNERS[key] == row["skill_id"]
    assert not any("綜合" in skill or "Comprehensive" in skill for skill in src.OWNERS.values())


def test_binding_checks_figures_and_inherited_fence(bound):
    for key, figures in src.SOURCE_FIGURES.items():
        for filename, digest in figures:
            assert sha256((SNAPSHOT.parent / filename).read_bytes()).hexdigest() == digest, key
    for key in src.ORDER:
        question = bound.build_local(key, 0)
        assert question["question_text"] == src.ORIGINAL[key]
    pr9 = bound.build_local("pr9", 3)
    assert pr9["figure_file"] == "2101624-1.png"
    assert pr9["figure_sha256"] == "765d9a0fc25822c146d9709b451eee951532514db8c4f56350b2a1b14ab7f413"
    assert pr9["inherited_figure_from"] == "ex6"
    assert pr9["figure_file"] != "2101612-1.png"
    assert "2101624-1.png" in bound.checked_source_figures
    pr14 = bound.build_local("pr14", 0)
    assert [figure["file"] for figure in pr14["figures"]] == ["2101629-1.png", "2101629-2.png"]
    assert pr14["drawing_canvas"]["panel_count"] == 2
    assert pr14["drawing_canvas"]["shaded_answer"] is False


def test_chapter_order_and_behavior(bound):
    assert list(src.WORKSHEET) == [
        "tf1", "tf2", "tf3", "tf4", "tf5",
        "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8",
        "q9", "q10", "q11", "q12", "q13", "q14", "q15", "q16",
    ]
    chapter = bound.chapter([0] * 21)
    assert [item["candidate_source_key"] for item in chapter] == list(src.WORKSHEET)
    assert [item["chapter_position"] for item in chapter] == list(range(1, 22))
    assert all(item["chapter_total"] == 21 for item in chapter)
    assert all(item["records_skill_mastery"] is False and item["shows_total_score"] is False for item in chapter)
    assert all(item["answer_contract"]["parts"] for item in chapter[:5])
    assert all(len(item["answer_contract"]["parts"]) == 1 for item in chapter[:5])
    changed = bound.regenerate_chapter_item(chapter, 7, 2)
    assert [item["candidate_source_key"] for item in changed] == list(src.WORKSHEET)
    for index in range(21):
        if index != 7:
            assert changed[index] == chapter[index]
    assert binding.COVERAGE["chapter_behavior"]["dependent_subparts_grouped"] is True
    assert binding.COVERAGE["connection"]["production_runtime"] is False


SEED0 = {
    "ex1": {"choice": ["2", "4"]},
    "pr1": {"count": "4"},
    "pr2": {"oa": ["4", "0"], "ob": ["-2", "2sqrt(3)"]},
    "ex2": {"ab": ["2", "1"], "bc": ["1", "3"], "d": ["2", "4"]},
    "pr3": {"ab": ["-4", "3"], "norm": "5", "d": ["-6", "6"]},
    "ex3": {"sum": ["3", "4"], "sum_norm": "5", "difference": ["1", "-6"], "difference_norm": "sqrt(37)"},
    "pr5": {"difference": ["8", "-6"], "norm": "10"},
    "ex4": {"bc": ["4", "-3"], "perimeter": "10+5sqrt(2)"},
    "pr6": {"ab": ["-3", "-1"], "dc": ["1", "-2"], "ac": ["-1", "-5"]},
    "pr7": {"x": "3/2", "y": "-1/3"},
    "ex5": {"first": ["8", "6"], "first_norm": "10", "second": ["4", "-3"], "second_norm": "5"},
    "pr8": {"value": ["-4", "3"], "norm": "5"},
    "ex6": {"op": "3a+4b", "oq": "-2a+3b", "combination": "7a-2b"},
    "pr9": {"pq": "-5a-b"},
    "pr10": {"r": "1/3"},
    "ex8": {"t": "-2"},
    "pr11": {"parallel": "是", "x": "3"},
    "ex9": {"x": "3/4", "y": "3/4", "r": "1/4", "s": "-1/4"},
    "pr12": {"x": "2/3", "y": "2/3", "r": "1/3", "s": "-2/3"},
    "ex10": {"combination": "2a+1b"},
    "pr13": {"x": "2", "y": "-3"},
    "ex12": {"x": "2/3", "y": "1/3", "r": "2/3", "s": "-1/6"},
    "pr15": {"x": "1/3", "y": "1/3"},
    "ex13": {"x": "-3/2", "y": "5/2"},
    "pr16": {"x": "5/2", "y": "-3/2"},
    "ex14": {"inside": ["0", "3"], "outside": ["12", "15"]},
    "pr17": {"p": ["1", "1"]},
    "pr19": {"g": ["2", "3"]},
    "tf1": {"choice": "×"},
    "tf2": {"choice": "○"},
    "tf3": {"choice": "○"},
    "tf4": {"choice": "○"},
    "tf5": {"choice": "○"},
    "q1": {"b": ["-2", "6"], "norm": "5"},
    "q2": {"a": "1", "b": "5"},
    "q3": {"value": ["-4", "-3"], "norm": "5"},
    "q4": {"op": "2a+b", "oq": "a+2b", "combination": "a-4b"},
    "q5": {"t": "4/3"},
    "q6": {"x": "-1/2", "y": "3/2"},
    "q7": {"x": "1", "y": "2"},
    "q8": {"x": "[-1,3]", "y": "[-1,2]"},
    "q9": {"x": "3/5", "y": "1/5"},
    "q10": {"points": [["0", "-3"], ["24", "-27"]]},
    "q11": {"c": ["3", "-2"]},
    "q12": {"x": "2", "y": "2", "r": "2", "s": "1"},
    "q13": {"r": "-5/2", "d": ["1/5", "28/5"]},
    "q14": {"ratio": "6:1", "a": "-1", "b": "6"},
    "q15": {"r": "5/3", "bd_cd": "2:1", "area": "2:5"},
    "q16": {"d": ["9", "3"]},
}


def test_seed_zero_matches_independent_oracle(bound):
    for key, expected in SEED0.items():
        question = bound.build_local(key, 0)
        assert question["answer"] == expected, key
        assert checkers.grade(question, submitted(question)), key


def test_manual_originals_are_ungraded(bound):
    assert src.MANUAL == {"ex7", "ex11", "pr4", "pr18"}
    for key in src.MANUAL:
        for seed in (0, 2, 9):
            question = bound.build_local(key, seed)
            assert question["question_text"] == src.ORIGINAL[key]
            assert question["grading_mode"] == "manual_reference"
            assert question["auto_graded"] is False
            assert question["mastery_denominator"] is False
            assert question["fixed_original"] is True
            assert not checkers.grade(question, {part["key"]: "任意內容" for part in question["answer_contract"]["parts"]})
            view = binding.student_view(question)
            assert "reference_solution" not in view
            assert "reference_drawing" not in view
            assert "answer" not in view
    ex11 = bound.build_local("ex11", 0)
    assert ex11["drawing_canvas"]["kind"] == "blank_grid"
    assert ex11["drawing_canvas"]["show_solved_polygons"] is False
    assert "image_base64" not in ex11
    assert src.reference_view(ex11)["reference_drawing"]["point"] == [[4, 2]]
    pr4 = bound.build_local("pr4", 0)
    assert pr4["drawing_canvas"]["kind"] == "given_oblique_grid"
    assert pr4["drawing_canvas"]["writable"] is True
    assert pr4["figure_sha256"] == "cb88d58176ef57425cde8b67f1c8da678857cca7deb429705dbe0cbe390f307e"
    assert pr4["reference_drawing"]["targets"] == ["3u+2v", "2u-v"]


def test_mixed_questions_score_only_numeric_parts(bound):
    ex15 = bound.build_local("ex15", 0)
    assert ex15["answer"]["x"] == "1/3" and ex15["answer"]["y"] == "1/3"
    proof = next(part for part in ex15["answer_contract"]["parts"] if part["key"] == "proof")
    assert proof["scored"] is False and proof["checker"] == "manual_proof"
    assert checkers.grade(ex15, {"x": "1/3", "y": r"\frac{1}{3}"})
    assert not checkers.grade(ex15, {"x": "1/3"})
    assert "證明" in ex15["scoring_note"]
    pr14 = bound.build_local("pr14", 0)
    assert pr14["answer"]["area1"] == "12" and pr14["answer"]["area2"] == "24"
    assert checkers.grade(pr14, {"area1": "12", "area2": "24"})
    assert not checkers.grade(pr14, {"area1": "12", "area2": "12"})
    assert not checkers.grade(pr14, {"area1": "24", "area2": "12"})
    assert pr14["drawing_canvas"]["show_solution"] is False
    assert all(part["scored"] is False for part in pr14["answer_contract"]["parts"] if part["key"].startswith("draw"))


def test_checker_equivalences_and_rejections(bound):
    ex1 = bound.build_local("ex1", 0)
    assert checkers.grade(ex1, "(2)(4)")
    assert checkers.grade(ex1, ["4", "2"])
    assert not checkers.grade(ex1, ["2"])
    assert not checkers.grade(ex1, ["2", "3", "4"])
    assert not checkers.grade(ex1, ["2", "2", "4"])

    pr2 = bound.build_local("pr2", 0)
    assert checkers.grade(pr2, {"oa": "(4, 0)", "ob": r"\left(-2,\ 2\sqrt{3}\right)"})
    assert checkers.grade(pr2, {"oa": "4;0", "ob": "(-2, sqrt(12))"})
    assert not checkers.grade(pr2, {"oa": "(4, 0)", "ob": "(-2, -2sqrt(3))"})
    assert not checkers.grade(pr2, {"oa": "(0, 4)", "ob": "(-2, 2sqrt(3))"})

    ex3 = bound.build_local("ex3", 0)
    assert checkers.grade(ex3, {"sum": "(3,4)", "sum_norm": "5", "difference": "(1,-6)", "difference_norm": r"\sqrt{37}"})
    assert not checkers.grade(ex3, {"sum": "(3,4)", "sum_norm": "5", "difference": "(1,-6)"})

    pr7 = bound.build_local("pr7", 0)
    assert checkers.grade(pr7, {"x": r"\frac{3}{2}", "y": r"-\frac{1}{3}"})
    assert not checkers.grade(pr7, {"x": "3/2", "y": "1/3"})

    ex6 = bound.build_local("ex6", 0)
    assert checkers.grade(ex6, {"op": r"4\vec{b}+3\vec{a}", "oq": r"-2\vec a+3\vec b", "combination": "7a-2b"})
    assert not checkers.grade(ex6, {"op": "7", "oq": "-2a+3b", "combination": "7a-2b"})
    q4 = bound.build_local("q4", 0)
    assert not checkers.grade(q4, {"op": "2a+b", "oq": "a+2b", "combination": "a+4b"})

    q8 = bound.build_local("q8", 0)
    assert checkers.grade(q8, {"x": "-1 ≤ x ≤ 3", "y": "[-1，2]"})
    assert not checkers.grade(q8, {"x": "[-1,2]", "y": "[-1,3]"})
    assert not checkers.grade(q8, {"x": "(-1,3]", "y": "[-1,2]"})
    assert not checkers.grade(q8, {"x": "[-1,3)", "y": "[-1,2]"})

    q10 = bound.build_local("q10", 0)
    assert checkers.grade(q10, {"points": "{(24,-27); (0,-3)}"})
    assert checkers.grade(q10, {"points": [[24, -27], [0, -3]]})
    assert not checkers.grade(q10, {"points": "{(0,-3)}"})
    assert not checkers.grade(q10, {"points": "{(0,-3), (0,-3)}"})
    assert not checkers.grade(q10, {"points": "{(-3,0), (-27,24)}"})
    assert not checkers.grade(q10, {"points": "{(0,-3), (24,-27), (1,1)}"})

    q13 = bound.build_local("q13", 0)
    assert checkers.grade(q13, {"r": r"-\frac{5}{2}", "d": "(1/5, 28/5)"})
    assert not checkers.grade(q13, {"r": "5/2", "d": "(1/5, 28/5)"})
    q14 = bound.build_local("q14", 0)
    assert checkers.grade(q14, {"ratio": "12:2", "a": "-1", "b": "6"})
    assert not checkers.grade(q14, {"ratio": "1:6", "a": "-1", "b": "6"})
    assert not checkers.grade(q14, {"ratio": "6:1", "a": "1", "b": "6"})
    q15 = bound.build_local("q15", 0)
    assert checkers.grade(q15, {"r": "5/3", "bd_cd": "4:2", "area": "4:10"})
    assert not checkers.grade(q15, {"r": "5/3", "bd_cd": "1:2", "area": "2:5"})
    q16 = bound.build_local("q16", 0)
    assert q16["equal_sides_meet_at"] == "A"
    assert not checkers.grade(q16, {"d": "(-13, -5)"})
    assert not checkers.grade(q16, {"d": "(-5, 1)"})

    pr13 = bound.build_local("pr13", 0)
    assert not checkers.grade(pr13, {"x": "-3", "y": "2"})
    q7 = bound.build_local("q7", 0)
    assert not checkers.grade(q7, {"x": "2", "y": "1"})


def test_missing_and_extraneous_parts_fail(bound):
    question = bound.build_local("ex2", 0)
    answer = submitted(question)
    assert checkers.grade(question, answer)
    missing = dict(answer)
    missing.pop("d")
    assert not checkers.grade(question, missing)
    extra = dict(answer)
    extra["extra"] = "1"
    assert not checkers.grade(question, extra)
    assert not checkers.grade(question, {"ab": "", "bc": "(1,3)", "d": "(2,4)"})


def test_variants_change_answers_and_fixed_figures_stay_original(bound):
    variable = [key for key in src.ORDER if key not in src.FIXED]
    for key in variable:
        answers = {json.dumps(bound.build_local(key, seed)["answer"], ensure_ascii=False, sort_keys=True) for seed in range(0, 12)}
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
    for key in ("tf1", "tf2", "tf3", "tf4", "tf5"):
        values = {bound.build_local(key, seed)["answer"]["choice"] for seed in range(0, 12)}
        assert values == {"○", "×"}, key


def test_ex14_keeps_internal_and_external_and_hints_do_not_reveal(bound):
    for seed in range(6):
        question = bound.build_local("ex14", seed)
        assert {part["key"] for part in question["answer_contract"]["parts"]} == {"inside", "outside"}
        assert question["answer"]["inside"] != question["answer"]["outside"]
    for key in src.ORDER:
        question = bound.build_local(key, 0)
        hint = question["tutor_hints"][0]
        assert hint.startswith("下一步")
        view = binding.student_view(question)
        assert view["tutor_hints"] == [hint]
        assert "answer" not in view
        for part in question["answer_contract"]["parts"]:
            example = part["answer_format_example"]
            value = question["answer"][part["key"]]
            if isinstance(value, str) and len(value) >= 2 and value not in {"○", "×"}:
                assert value not in example


def test_pr16_orientation_and_invalid_seed(bound):
    question = bound.build_local("pr16", 0)
    assert question["point_order"] == "P-A-B"
    assert question["answer"] == {"x": "5/2", "y": "-3/2"}
    assert bound.build_local("ex13", 0)["point_order"] == "A-B-P"
    assert bound.build_local("ex8", 0)["resulting_vector"] == ["-3", "-4"]
    assert bound.build_local("ex8", 0)["orientation"] == "方向相反"
    with pytest.raises(ValueError):
        bound.build_local("ex2", -1)
    with pytest.raises(ValueError):
        bound.build_local("ex2", True)
    with pytest.raises(ValueError):
        binding.ReviewedBinding(SNAPSHOT, expected_sha256="0" * 64)


def test_true_false_statements_answered_independently_for_every_distinct_variant():
    # Seed zero is the textbook wording. Variant fixture values are checked
    # against independently calculated vectors rather than each payload's answer.
    variants = {
        "tf1": (False, False, True, False, False),  # AM and MB agree; BM and MA reverse direction.
        "tf2": (True, True, True, False, False),  # Three displacement sums, including (3,1) and (4,4).
        "tf3": (True, True, False, True, False, False),  # Same-direction normalization, not merely unit length.
        "tf4": (True, True, False, False, True),  # The two coefficients must both be 1/2.
        "tf5": (True, True, False, False, True),  # Independent vectors imply only zero coefficients.
    }
    for key, truth_table in variants.items():
        for seed, truth in enumerate(truth_table):
            payload = src.build(key, seed)
            if seed == 0:
                assert payload["question_text"] == src.ORIGINAL[key]
            correct, wrong = ("\u25cb", "\u2573") if truth else ("\u2573", "\u25cb")
            assert checkers.grade(payload, {"choice": correct}), (key, seed)
            assert not checkers.grade(payload, {"choice": wrong}), (key, seed)


def test_tf4_variant_prints_a_single_operator_for_the_negative_half():
    positive = src.build("tf4", 1)["question_text"]
    negative = src.build("tf4", 2)["question_text"]
    assert r"\overrightarrow{AB}+\frac{1}{2}\overrightarrow{AC}" in positive
    assert r"\overrightarrow{AB}-\frac{1}{2}\overrightarrow{AC}" in negative
    assert "+-" not in negative
