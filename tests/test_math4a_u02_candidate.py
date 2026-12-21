"""Math4A unit 2 isolated candidate: source binding, answers, variants and coverage."""
import ast
from hashlib import sha256
import json
from pathlib import Path

import pytest

from agent_domains_candidate.math4a_u02_space_vector_coordinates.binding import (
    ReviewedBinding, student_view,
)
from agent_domains_candidate.math4a_u02_space_vector_coordinates import source_contracts as src
from agent_domains_candidate.math4a_u02_space_vector_coordinates.checkers import grade_details

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u02_verified_source/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u02_candidate_coverage.json").read_text(encoding="utf-8"))
PROFILE = json.loads((ROOT / "configs/general_high_math4a_u02_release_profile.json").read_text(encoding="utf-8"))
PINS = json.loads((ROOT / "core/domain/promoted/math4a_u02_space_vector_coordinates/verified_source_pins.json").read_text(encoding="utf-8"))
EXPECTED_SHA = "ca050d8452444e36c37e8f19ba41e0875c9f33e6fdf8e7c87274658fe14fdb60"
INDEPENDENT = Path("C:/Users/yehiv/AppData/Local/Temp/mathb-4a-u02-audit/independent-chapter-answers.json")

ORACLE = {
    "ex1": {"A": "(2, 0, 0)", "B": "(0, 3, 0)", "C": "(0, 0, 4)", "Q": "(2, 3, 0)", "S": "(0, 3, 4)", "R": "(2, 0, 4)"},
    "pr1": {"A": "(3, 0, 0)", "B": "(0, -4, 0)", "C": "(0, 0, 2)", "E": "(3, 0, 2)", "G": "(3, -4, 2)"},
    "ex2": {"distance": "3", "vertex": "G"},
    "pr2": {"AB": "7", "AC": "7", "BC": r"7\sqrt{2}"},
    "ex3": {"P": "(0, 0, 1)"},
    "pr3": {"x": "2", "z": "0"},
    "ex4": {"median": "7"},
    "pr4": {"midpoint": "(2, 3, 5)", "D": "(2, 2, 7)"},
    "pr5": {"OP": "(3, 8, 5)", "OQ": "(3, 8, 0)", "lenOP": r"7\sqrt{2}", "lenOQ": r"\sqrt{73}"},
    "ex5": {"BC": "(1, 1, 2)", "D": "(2, 3, 5)"},
    "pr6": {"AB": "(-2, 2, -1)", "length": "3", "C": "(3, 3, 1)"},
    "ex6": {"v1": "(3, 6, 2)", "l1": "7", "v2": "(1, 2, 2)", "l2": "3"},
    "pr7": {"v": "(3, 4, 0)", "length": "5"},
    "ex7": {"AB": "(-3, 1, 2)", "AC": "(-9, 3, 6)", "collinear": "是"},
    "pr8": {"y": "0", "z": "13"},
    "ex8": {"x": r"\frac{1}{2}", "y": r"\frac{2}{3}", "k": "-2"},
    "pr9": {"x": "2", "y": "-1"},
    "pr10": {"ratio": r"\frac{3}{4}"},
    "ex10": {"north": "(-3, 26, 7)"},
    "pr11": {"bench": "(6, 3, 3)", "monument": "(4, 2, 2)"},
    "tf1": {"truth": "○"},
    "tf2": {"truth": "○"},
    "tf3": {"truth": "×"},
    "tf4": {"truth": "×"},
    "tf5": {"truth": "×"},
    "q1": {"A": "(-2, 0, 0)", "B": "(-2, 6, 0)", "G": "(0, 6, 4)", "F": "(-2, 6, 4)"},
    "q2": {"length": "5"},
    "q3": {"solution1": "(0, 8, 0)", "solution2": "(0, -8, 0)"},
    "q4": {"solution1": "(1, 2, 2)", "solution2": "(1, 2, -2)"},
    "q5": {"v": "(-4, 4, 2)", "length": "6"},
    "q6": {"C": "(12, 0, -12)"},
    "q7": {"area": "18"},
    "q8": {"solution1": "(4, 3, 2)", "solution2": "(7, 9, -1)"},
    "q9": {"G": "(1, 3, 2)"},
    "q10": {"v": r"(-\frac{15}{13}, \frac{20}{13}, -\frac{60}{13})"},
    "q11": {"C": r"(\frac{6}{5}, \frac{9}{5}, \frac{8}{5})"},
    "q12": {"x": r"\frac{3}{8}", "y": r"\frac{5}{8}"},
    "q13": {"x": r"\frac{1}{2}", "y": "1", "z": r"\frac{1}{2}"},
    "q14": {"hole": "(8, 6, 0)"},
}


@pytest.fixture(scope="module")
def binding():
    if not SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshot is local and is not committed")
    return ReviewedBinding(SNAPSHOT, expected_sha256=EXPECTED_SHA)


def test_snapshot_hash_scope_sources_and_figures(binding):
    assert sha256(SNAPSHOT.read_bytes()).hexdigest() == EXPECTED_SHA
    assert len(src.ORDER) == 40
    assert set(binding.label_keys_by_id().values()) == set(src.ORDER)
    assert sum(len(binding.row(key)["images"]) for key in src.ORDER) == 10
    assert {binding.row(key)["source_section"] for key in src.ORDER} == {"2.空間向量的坐標表示法"}
    counts = {}
    for key in src.ORDER:
        skill = binding.row(key)["skill_id"]
        counts[skill] = counts.get(skill, 0) + 1
    assert counts == {
        "gh_SpatialCoordinateSystem": 13,
        "gh_CoordinateRepresentationOfSpaceVectors": 5,
        "gh_AdditionSubtractionAndScalarMultiplicationOfSpaceVectors": 8,
        "gh_LinearCombinationAndDivisionFormulaOfSpaceVectors": 14,
    }
    assert COVERAGE["status"] == "candidate_unpublished"
    assert COVERAGE["runtime_enabled"] is False
    assert COVERAGE["human_review"] == "not_approved"
    assert PROFILE["status"] == "review_candidate_not_released"
    assert PROFILE["human_review"] == "not_approved"


def test_seed_zero_matches_oracle_and_reviewed_figures(binding):
    assert set(ORACLE) == set(src.ORDER) - {"ex9"}
    for key, expected in ORACLE.items():
        question = binding.build_local(key, 0)
        assert question["question_text"].startswith(binding.row(key)["problem_text"]), key
        assert question["answer"] == expected, key
        assert grade_details(question, expected)[0] is True, key
        for image, source_image in zip(question["figure_media"], binding.row(key)["images"], strict=True):
            assert image["sha256"] == source_image["sha256"]
            assert image["origin"] == "reviewed_source"


def test_q1_original_uses_negative_x_side_of_origin(binding):
    question = binding.build_local("q1", 0)
    assert question["answer"] == {
        "A": "(-2, 0, 0)", "B": "(-2, 6, 0)", "G": "(0, 6, 4)", "F": "(-2, 6, 4)",
    }
    assert "x軸箭頭由O往左下" in question["reference_solution"]
    assert "A的x坐標為負" in question["reference_solution"]
    wrong_sign = {"A": "(2, 0, 0)", "B": "(2, 6, 0)", "G": "(0, 6, 4)", "F": "(2, 6, 4)"}
    assert grade_details(question, wrong_sign)[0] is False
    if INDEPENDENT.exists():
        checks = json.JSONDecoder().raw_decode(INDEPENDENT.read_text(encoding="utf-8").lstrip())[0]
        assert checks["verified_stage1_sha256"] == EXPECTED_SHA
        assert checks["checks"][5] == ["(-2,0,0)", "(-2,6,0)", "(0,6,4)", "(-2,6,4)"]
    for seed in range(1, 40):
        variant = binding.build_local("q1", seed)
        for vertex in ("A", "B", "F"):
            x = int(variant["answer"][vertex].strip("()").split(",")[0])
            assert x < 0, (seed, vertex, variant["answer"])
        assert int(variant["answer"]["G"].strip("()").split(",")[0]) == 0
        assert variant["figure_media"][0]["origin"] == "generated_variant"
        assert "x軸箭頭" in variant["reference_solution"] or "負" in variant["reference_solution"]


def test_chapter_originals_match_independent_audit(binding):
    if not INDEPENDENT.exists():
        pytest.skip("independent chapter answer file is outside this checkout")
    checks = json.JSONDecoder().raw_decode(INDEPENDENT.read_text(encoding="utf-8").lstrip())[0]["checks"]
    assert len(checks) == 19
    assert len(src.WORKSHEET) == 19
    for key, expected in zip(src.WORKSHEET, checks, strict=True):
        question = binding.build_local(key, 0)
        values = list(question["answer"].values())
        if isinstance(expected, bool):
            assert values == ["○" if expected else "×"], key
            continue
        submitted = dict(zip(question["answer"], expected if isinstance(expected, list) else [expected], strict=True))
        assert grade_details(question, submitted)[0] is True, (key, values, expected)
        assert grade_details(question, question["answer"])[0] is True


def test_all_sources_seeds_0_to_39_grade_correct_wrong_and_missing(binding):
    generated = 0
    for key in src.ORDER:
        for seed in range(40):
            question = binding.build_local(key, seed)
            generated += 1
            assert len(question["tutor_hints"]) == 3, (key, seed)
            assert len(question["handwriting_hints"]) == 3, (key, seed)
            assert question["handwriting_allowed"] is True
            assert question["answer_contract"]["submission"] == "per_question"
            if key == "ex9":
                assert question["graded"] is False
                assert grade_details(question, "[drawing]")[0] is None
                assert question["fixed_original"] is True
                continue
            assert grade_details(question, question["answer"])[0] is True, (key, seed)
            assert grade_details(question, "__wrong__")[0] is False, (key, seed)
            missing, details = grade_details(question, {})
            assert missing is False, (key, seed)
            assert any(item["reason"] == "missing_part" for item in details), (key, seed)
            if seed > 0 and question["figure_media"]:
                assert all(item["origin"] == "generated_variant" for item in question["figure_media"]), key
    assert generated == 1600


def test_q3_variants_keep_double_distance_and_two_integer_solutions(binding):
    seen = set()
    for seed in range(40):
        question = binding.build_local("q3", seed)
        seen.add(question["question_text"])
        assert "=2 " in question["question_text"] or "=2{" in question["question_text"]
        answers = [question["answer"]["solution1"], question["answer"]["solution2"]]
        assert answers[0] != answers[1]
        assert grade_details(question, {"solution1": answers[1], "solution2": answers[0]})[0] is True
        assert grade_details(question, {"solution1": answers[0], "solution2": answers[0]})[0] is False
    assert len(seen) == 6


def test_all_two_solution_variants_are_distinct():
    for key in ("q3", "q4", "q8"):
        for seed in range(1, 41):
            _stem, parts, _solution, _figure, _reference = src._variant(key, seed)
            assert len(parts) == 2 and len({p["answer"] for p in parts}) == 2, (key, seed)


def test_pr3_keeps_confirmed_equilateral_prototype(binding):
    source = (ROOT / "agent_domains_candidate/math4a_u02_space_vector_coordinates/source_contracts.py").read_text(encoding="utf-8")
    assert "add((3, 0, 1), shift)" in source
    assert "add((1, 1, 2), shift)" in source
    assert "add((2, 2, 0), shift)" in source
    sides = []
    points = [(3, 0, 1), (1, 1, 2), (2, 2, 0)]
    for first, second in ((points[0], points[1]), (points[0], points[2]), (points[1], points[2])):
        sides.append(sum((a - b) ** 2 for a, b in zip(first, second)))
    assert sides == [6, 6, 6]
    assert binding.build_local("pr3", 0)["answer"] == {"x": "2", "z": "0"}
    for seed in range(40):
        question = binding.build_local("pr3", seed)
        assert grade_details(question, question["answer"])[0] is True


def test_equivalent_inputs_and_rejected_answers(binding):
    q3 = binding.build_local("q3", 0)
    assert grade_details(q3, {"solution1": "(0,-8,0)", "solution2": "(0,8,0)"})[0] is True
    ex8 = binding.build_local("ex8", 0)
    assert grade_details(ex8, {"x": "1/2", "y": "2/3", "k": "-2"})[0] is True
    assert grade_details(ex8, {"x": "0.5", "y": r"\dfrac{2}{3}", "k": "-2"})[0] is True
    assert grade_details(ex8, {"x": "1/2", "y": "2/3", "k": "2"})[0] is False
    pr2 = binding.build_local("pr2", 0)
    assert grade_details(pr2, {"AB": "7", "AC": "7", "BC": r"\sqrt{98}"})[0] is True
    q10 = binding.build_local("q10", 0)
    assert grade_details(q10, {"v": "(-15/13, 20/13, -60/13)"})[0] is True
    assert grade_details(q10, {"v": "(15/13, -20/13, 60/13)"})[0] is False
    tf3 = binding.build_local("tf3", 0)
    assert grade_details(tf3, {"truth": "✗"})[0] is True
    assert grade_details(tf3, {"truth": "○"})[0] is False
    pr10 = binding.build_local("pr10", 0)
    assert grade_details(pr10, {"ratio": "3/4"})[0] is True
    assert "承" not in pr10["question_text"] or "例題" not in pr10["question_text"]
    assert "口頭" in binding.build_local("pr2", 0)["question_text"] or binding.build_local("pr2", 0)["ungraded_explanation"] is True


def test_example9_is_drawing_reference_and_practice10_is_self_contained(binding):
    ex9 = binding.build_local("ex9", 0)
    assert ex9["fixed_original"] is True
    assert ex9["variation_available"] is False
    assert ex9["graded"] is False
    assert "作圖參考" in ex9["original_retention_reason"]
    assert COVERAGE["fixed_originals"] == {"ex9": ex9["original_retention_reason"]}
    later = binding.build_local("ex9", 5)
    assert later["question_text"] == ex9["question_text"]
    pr10 = binding.build_local("pr10", 0)
    assert pr10["answer"] == {"ratio": r"\frac{3}{4}"}
    assert not ("承" in pr10["question_text"] and "例題" in pr10["question_text"])


def test_coverage_splits_three_vector_and_unknown_coordinate_mastery():
    addition = "gh_AdditionSubtractionAndScalarMultiplicationOfSpaceVectors"
    combination = "gh_LinearCombinationAndDivisionFormulaOfSpaceVectors"
    for document in (COVERAGE, PROFILE):
        assert document["skills"][addition]["advanced"]["m4a_u02_three_vector_linear_operation_and_length"]["examples"] == [2101776]
        assert document["skills"][addition]["basic"]["m4a_u02_two_vector_linear_operation_and_length"]["examples"] == [2101778]
        assert document["skills"][combination]["advanced"]["m4a_u02_plane_combination_with_unknown_coordinate"]["examples"] == [2101783]
        assert document["skills"][combination]["basic"]["m4a_u02_plane_combination_coefficients"]["examples"] == [2101786]
        assert len(document["worksheet"]) == 19
    assert COVERAGE["sources"]["ex6"]["operation"] != COVERAGE["sources"]["pr7"]["operation"]
    assert COVERAGE["sources"]["ex6"]["stage"] == "advanced"
    assert COVERAGE["sources"]["pr7"]["stage"] == "basic"
    assert COVERAGE["sources"]["ex8"]["operation"] != COVERAGE["sources"]["pr9"]["operation"]
    assert COVERAGE["sources"]["ex8"]["stage"] == "advanced"
    assert COVERAGE["sources"]["pr9"]["stage"] == "basic"
    assert PINS["sources"]["2101776"]["operation"] == "m4a_u02_three_vector_linear_operation_and_length"
    assert PINS["sources"]["2101778"]["operation"] == "m4a_u02_two_vector_linear_operation_and_length"
    assert PINS["sources"]["2101783"]["operation"] == "m4a_u02_plane_combination_with_unknown_coordinate"
    assert PINS["sources"]["2101786"]["operation"] == "m4a_u02_plane_combination_coefficients"
    expected = {
        "gh_SpatialCoordinateSystem": (13, 7, 4, 3, 5),
        "gh_CoordinateRepresentationOfSpaceVectors": (5, 3, 2, 1, 2),
        addition: (8, 4, 1, 3, 4),
        combination: (14, 5, 3, 2, 8),
    }
    for skill, (sources, learning, basic, advanced, assessment) in expected.items():
        row = COVERAGE["denominators"][skill]
        assert (row["source_count"], row["learning_problem_types"], row["basic_problem_types"],
                row["advanced_problem_types"], row["assessment_positions"]) == (
            sources, learning, basic, advanced, assessment)
        assert row["mastery_denominator"] == learning == basic + advanced
        assert row["assessment_in_mastery_denominator"] == 0
        stages = COVERAGE["skills"][skill]
        assert len(stages["basic"]) == basic
        assert len(stages["advanced"]) == advanced
    worksheet = COVERAGE["worksheet"]
    assert [slot["category"] for slot in worksheet].count("independent_true_false") == 5
    categories = [slot["category"] for slot in worksheet]
    assert categories.count("basic_exercise") == 9
    assert categories.count("advanced_exercise") == 5
    assert len({slot["mastery_type"] for slot in worksheet}) == 19
    assert all(slot["records_skill_mastery"] is False for slot in worksheet)
    assert COVERAGE["variant_pool"]["chapter_changes_mastery"] is False
    assert COVERAGE["variant_pool"]["chapter_total_score"] is False
    assert COVERAGE["variant_pool"]["chapter_regeneration"] == "current_item_only"
    assert sum(row["assessment_positions"] for row in COVERAGE["denominators"].values()) == 19


def test_example6_requires_three_vector_part_and_example8_requires_k(binding):
    ex6 = binding.build_local("ex6", 0)
    assert set(ex6["answer"]) == {"v1", "l1", "v2", "l2"}
    assert r"\vec{c}" in ex6["question_text"]
    partial = dict(ex6["answer"])
    partial["v2"] = "(0, 0, 0)"
    assert grade_details(ex6, partial)[0] is False
    ex8 = binding.build_local("ex8", 0)
    assert "k" in ex8["answer"]
    assert grade_details(ex8, {"x": ex8["answer"]["x"], "y": ex8["answer"]["y"], "k": ""})[0] is False
    pr9 = binding.build_local("pr9", 0)
    assert set(pr9["answer"]) == {"x", "y"}


def test_chapter_regeneration_changes_only_requested_item(binding):
    chapter = binding.chapter([0] * 19)
    renewed = binding.regenerate_chapter_item(chapter, 7, 3)
    assert len(renewed) == 19
    for index, (before, after) in enumerate(zip(chapter, renewed, strict=True)):
        if index == 7:
            assert after["question_text"] != before["question_text"]
        else:
            assert after == before
    assert all(item["records_skill_mastery"] is False for item in chapter)


def test_student_view_hides_answers_and_boundaries(binding):
    for key in src.ORDER:
        view = student_view(binding.build_local(key, 0))
        for hidden in ("answer", "correct_answer", "display_answer", "reference_solution", "reference_parts", "boundary_notes", "parameters"):
            assert hidden not in view, (key, hidden)
        for part in view["answer_contract"]["parts"]:
            assert "answer" not in part
    notes = COVERAGE["boundary_notes"]
    assert set(notes) == {"zero_vector", "collinear", "nonexistent"}
    assert all(notes.values())


def test_python_311_syntax_and_promoted_copy_matches():
    files = list((ROOT / "agent_domains_candidate/math4a_u02_space_vector_coordinates").glob("*.py"))
    files += list((ROOT / "core/domain/promoted/math4a_u02_space_vector_coordinates").rglob("*.py"))
    files += [ROOT / "core/math4a_u02_candidate_runtime.py", ROOT / "scripts/build_math4a_u02_release_bundle.py"]
    for path in files:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path), feature_version=(3, 11))
    for name in ("source_contracts.py", "figures.py", "checkers.py"):
        candidate = (ROOT / "agent_domains_candidate/math4a_u02_space_vector_coordinates" / name).read_bytes().replace(b"\r\n", b"\n")
        promoted = (ROOT / "core/domain/promoted/math4a_u02_space_vector_coordinates/candidates" / name).read_bytes().replace(b"\r\n", b"\n")
        assert candidate == promoted, name
    text = (ROOT / "core/domain/promoted/math4a_u02_space_vector_coordinates/verified_source_pins.json").read_text(encoding="utf-8")
    assert len(PINS["sources"]) == 40
    assert PINS["figure_count"] == 10
    assert PINS["section"] == "2.空間向量的坐標表示法"
    assert "problem_text" not in text and "detailed_solution" not in text
    assert "C:/" not in text and "C:\\" not in text
