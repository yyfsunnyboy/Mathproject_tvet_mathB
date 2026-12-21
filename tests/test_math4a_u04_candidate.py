"""Math4A unit 4 isolated candidate: source binding, answers, variants and coverage."""
import ast
from base64 import b64decode
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

import pytest
import sympy

from agent_domains_candidate.math4a_u04_third_order_determinant.binding import ReviewedBinding, student_view
from agent_domains_candidate.math4a_u04_third_order_determinant import source_contracts as src
from agent_domains_candidate.math4a_u04_third_order_determinant.checkers import grade_details

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u04_verified_source/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u04_candidate_coverage.json").read_text(encoding="utf-8"))
PROFILE = json.loads((ROOT / "configs/general_high_math4a_u04_release_profile.json").read_text(encoding="utf-8"))
PINS = json.loads((ROOT / "core/domain/promoted/math4a_u04_third_order_determinant/verified_source_pins.json").read_text(encoding="utf-8"))
EXPECTED_SHA = "3c9b2d3bce479214736063c410d2cc54ecfb48bf09a6fb161a63827ab398f6e0"

ORACLE = {
    "ex1": {"volume": "3"},
    "pr1": {"solution1": "-4", "solution2": "0"},
    "ex2": {"d1": "-48", "d2": "24"},
    "pr2": {"d1": "-3", "d2": "46"},
    "ex3": {"d1": "0", "d2": "1"},
    "pr3": {"d1": "2100", "d2": "0"},
    "ex4": {"d1": "69", "d2": "-190"},
    "pr4": {"k": "-4", "d2": "4"},
    "ex5": {"solution1": "-5", "solution2": "2", "solution3": "3"},
    "pr5": {"solution1": "-3", "solution2": "5"},
    "ex6": {"volume": "14"},
    "pr6": {"solution1": "0", "solution2": "2"},
    "ex7": {"volume": "8"},
    "pr7": {"volume": "6"},
    "ex8": {"a": "-2"},
    "pr8": {"a": "-1"},
    "ex9": {"choice": "3", "fence": "64"},
    "pr9": {"base": r"10\sqrt{17}", "height": r"\frac{6}{\sqrt{17}}"},
    "tf1": {"truth": "○"},
    "tf2": {"truth": "×"},
    "tf3": {"truth": "○"},
    "tf4": {"truth": "×"},
    "tf5": {"truth": "○"},
    "q1": {"cross": "(-4, -9, 10)", "signed": "-14", "volume": "14"},
    "q2": {"d1": "9", "d2": "0", "d3": "-180", "d4": "60"},
    "q3": {"selection": "1,2,4,5"},
    "q4": {"solution1": "-1", "solution2": "1"},
    "q5": {"volume": "2"},
    "q6": {"selection": "1,3,4"},
    "q7": {"solution1": "-5", "solution2": "1", "coplanar": "-2"},
    "q8": {"volume": "4"},
    "q9": {"value": "45"},
    "q10": {"kind": "isosceles"},
    "q11": {"signed": "8"},
    "q12": {"maximum": "24"},
}


@pytest.fixture(scope="module")
def binding():
    if not SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshot is local and is not committed")
    return ReviewedBinding(SNAPSHOT, expected_sha256=EXPECTED_SHA)


def _det(matrix):
    return sympy.Matrix(matrix).det()


def test_snapshot_hash_scope_sources_and_figures(binding):
    assert sha256(SNAPSHOT.read_bytes()).hexdigest() == EXPECTED_SHA
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert (snapshot["curriculum"], snapshot["volume"], snapshot["chapter"], snapshot["section"]) == (
        "general", "數學4A", "單元4 三階行列式", "4.三階行列式")
    assert len(src.ORDER) == len(snapshot["rows"]) == 35
    images = [image for row in snapshot["rows"] for image in row["images"]]
    assert len(images) == 4
    assert len({image["sha256"] for image in images}) == 3
    counts = {}
    for key in src.ORDER:
        skill = COVERAGE["sources"][key]["skill_id"]
        counts[skill] = counts.get(skill, 0) + 1
    assert counts == {"gh_VolumeOfParallelepiped": 11, "gh_ThirdOrderDeterminant": 24}
    assert [slot["source_label"] for slot in COVERAGE["worksheet"]] == (
        [f"4習題 觀念澄清{i}" for i in range(1, 6)]
        + [f"4習題 基礎題{i}" for i in range(1, 8)]
        + [f"4習題 進階題{i}" for i in range(8, 13)]
    )


def test_original_answers_are_independently_recomputed():
    assert _det([[2, 2, 1], [2, -1, 1], [1, 3, 1]]) == -3
    k = sympy.symbols("k", real=True)
    assert set(sympy.solve(sympy.Abs(_det([[1, 2, -1], [2, 2, 1], [-1, k, 1]])) - 6, k)) == {-4, 0}
    assert _det([[1, 8, 7], [2, 9, 6], [3, 4, 5]]) == -48
    assert _det([[1, 2, 3], [0, 4, 5], [0, 0, 6]]) == 24
    assert _det([[1, 2, 2], [1, 3, 1], [2, 0, 5]]) == -3
    assert _det([[1, 2, 0], [3, 4, 5], [6, 0, 7]]) == 46
    assert _det([[22, 3, 4], [33, 4, 5], [55, 6, 7]]) == 0
    assert _det([[-29, 4, 9], [37, 97, 83], [-53, 3, 7]]) + _det([[29, 4, 9], [-38, 97, 83], [53, 3, 7]]) == 1
    assert _det([[45, 35, 5], [5, 28, 0], [16, 0, 4]]) == 2100
    assert _det([[123, 456, 789], [101, 102, 103], [5, -7, 9]]) + _det([[123, 456, 789], [101, 102, 103], [-5, 7, -9]]) == 0
    assert _det([[3, 123, 361], [0, 2, 5], [0, -3, 4]]) == 69
    assert _det([[3, 43, 31], [-1, -11, 23], [-5, -53, 116]]) == -190
    assert _det([[1, 2, 3], [0, 0, 4], [7, 6, 5]]) / _det([[1, 2], [7, 6]]) == -4
    assert _det([[1, 1, 2], [47, 48, 92], [333, 334, 668]]) == 4
    x = sympy.symbols("x", real=True)
    assert set(sympy.solve(_det([[1, x, x**3], [1, 2, 8], [1, 3, 27]]), x)) == {-5, 2, 3}
    assert set(sympy.solve(_det([[1, 1, 1], [x, 5, -3], [x**2, 25, 9]]), x)) == {-3, 5}
    assert _det([[-1, 2, 3], [2, -1, -2], [3, -2, 1]]) == -14
    assert set(sympy.solve(sympy.Abs(_det([[2, 1, -1], [2, k, -1], [-1, 1, 3]])) - 5, k)) == {0, 2}
    assert k.is_real
    assert abs(_det([[2, 1, 0], [0, 1, -2], [0, 0, 1]])) * 4 == 8
    assert 24 * Fraction(1, 2) * Fraction(2, 3) * Fraction(3, 4) == 6
    a = sympy.symbols("a", real=True)
    assert sympy.solve(_det([[1, 1, 1], [2, 3, 1], [1, 4, a]]), a) == [-2]
    ab = sympy.Matrix([1, 0, -1])
    ac = sympy.Matrix([0, 1, 0])
    ad = sympy.Matrix([a - 1, a - 1, 2])
    assert sympy.solve(sympy.Matrix.hstack(ab, ac, ad).det(), a) == [-1]
    oa = sympy.Matrix([-1, 2, 2])
    ob = sympy.Matrix([2, 2, 8])
    oc = sympy.Matrix([5, 0, 0])
    assert abs(sympy.Matrix.hstack(oa, ob, oc).det()) == 60
    fence = 2 * ob.cross(oa).norm() + 2 * oc.cross(oa).norm()
    assert sympy.simplify(fence - (36 + 20 * sympy.sqrt(2))) == 0
    assert round(float(fence)) == 64
    base = ob.cross(oc).norm()
    assert sympy.simplify(base - 10 * sympy.sqrt(17)) == 0
    assert sympy.simplify(60 / base - 6 / sympy.sqrt(17)) == 0
    assert _det([[2, 4, 6], [6, 2, 4], [4, 6, 2]]) != 2 * _det([[1, 2, 3], [3, 1, 2], [2, 3, 1]])
    assert _det([[2, 22, 222], [3, 33, 333], [5, 55, 777]]) == 0
    assert _det([[0, 6, 7], [5, 4, 3], [0, 8, 9]]) != 5 * _det([[6, 7], [8, 9]])
    A, B, C, D = sympy.Matrix([1, -1, 0]), sympy.Matrix([0, 1, 0]), sympy.Matrix([2, 3, 4]), sympy.Matrix([-1, 1, 1])
    product = (C - A).cross(D - A)
    assert list(product) == [-4, -9, 10]
    assert (B - A).dot(product) == -14
    assert [_det(m) for m in (
        [[4, 2, 1], [5, 3, 2], [6, 1, 3]],
        [[10, 30, 40], [37, 53, 91], [22, 66, 88]],
        [[3, 9, 27], [0, 5, 25], [-1, 2, 4]],
        [[1, 2, 4], [3, 9, 27], [1, 7, 49]],
    )] == [9, 0, -180, 60]
    assert set(sympy.solve(_det([[1, 1, 1], [1, 1, x], [1, -x, x]]), x)) == {-1, 1}
    assert abs(_det([[1, 2, 4], [1, 3, 9], [1, 4, 16]])) == 2
    A = sympy.Matrix([1, -1, 0])
    AB = sympy.Matrix([2, 1, 3]) - A
    AC = sympy.Matrix([3, 2, 1]) - A
    AD = sympy.Matrix([2, 0, a]) - A
    signed = sympy.Matrix.hstack(AB, AC, AD).det()
    assert set(sympy.solve(sympy.Abs(signed) - 3, a)) == {-5, 1}
    assert sympy.solve(signed, a) == [-2]
    assert abs(-sympy.Matrix([1, -2, -3]).dot(sympy.Matrix([3, 2, 1]))) == 4
    assert 3 * 1 * 3 * 5 == 45
    sa, sb, sc = sympy.symbols("a b c")
    classification = _det([[1, sb + sc, sb * sc], [1, sc + sa, sc * sa], [1, sa + sb, sa * sb]])
    assert sympy.expand(classification - (sa - sb) * (sa - sc) * (sb - sc)) == 0 or sympy.expand(
        classification + (sa - sb) * (sa - sc) * (sb - sc)) == 0
    assert sympy.factor(classification) == (sa - sb) * (sa - sc) * (sb - sc)
    cube_ab, cube_ad = sympy.Matrix([2, 0, 0]), sympy.Matrix([0, 2, 0])
    cube_ce = sympy.Matrix([0, 0, 2]) - sympy.Matrix([2, 2, 0])
    assert cube_ab.cross(cube_ad).dot(cube_ce) == 8
    normal = sympy.Matrix([1, 2, 3]).cross(sympy.Matrix([3, 2, 1]))
    assert normal.norm() * sympy.sqrt(6) == 24


def test_seed_zero_matches_reviewed_oracle_and_source_text(binding):
    assert set(ORACLE) == set(src.ORDER)
    snapshot = {row["id"]: row for row in json.loads(SNAPSHOT.read_text(encoding="utf-8"))["rows"]}
    for key in src.ORDER:
        question = binding.build_local(key, 0)
        source = snapshot[question["textbook_example_id"]]
        assert source["problem_text"] in question["question_text"], key
        assert question["source_section"] == "4.三階行列式"
        assert question["answer"] == ORACLE[key], key
        assert grade_details(question, ORACLE[key])[0] is True, key
        figures = question["figure_media"]
        assert [sha256(b64decode(item["url"].split(",", 1)[1])).hexdigest() for item in figures] == [
            image["sha256"] for image in source["images"]
        ], key
        if figures:
            assert question["visual_spec"]["placement"] == "stem_with_handwriting"
            assert question["visual_spec"]["handwriting_allowed"] is True
            assert question["visual_spec"]["option_figure"] is False


def test_all_sources_seeds_0_to_39_grade_correct_wrong_and_missing(binding):
    generated = 0
    for key in src.ORDER:
        texts = set()
        for seed in range(40):
            question = binding.build_local(key, seed)
            generated += 1
            texts.add(question["question_text"])
            assert len(question["tutor_hints"]) == 3, (key, seed)
            assert len(question["handwriting_hints"]) == 3, (key, seed)
            assert question["handwriting_allowed"] is True
            assert question["reference_solution"], (key, seed)
            assert grade_details(question, question["answer"])[0] is True, (key, seed)
            assert grade_details(question, "__wrong__")[0] is False, (key, seed)
            wrong = {part: "__wrong__" for part in question["answer"]}
            assert grade_details(question, wrong)[0] is False, (key, seed)
            missing, details = grade_details(question, {})
            assert missing is False, (key, seed)
            assert any(item["reason"] == "missing_part" for item in details), (key, seed)
            if len(question["answer"]) > 1:
                partial = dict(question["answer"])
                partial[next(iter(partial))] = ""
                verdict, partial_details = grade_details(question, partial)
                assert verdict is False
                assert any(item["reason"] == "missing_part" for item in partial_details)
            if key in src.FIXED_ORIGINAL:
                assert question["generator_mode"] == "original_fallback"
                assert question["variation_available"] is False
                assert question["question_text"] == binding.build_local(key, 0)["question_text"]
            elif seed > 0:
                assert not question["figure_media"], (key, seed)
            if key in src.WORKSHEET:
                assert question["records_skill_mastery"] is False
                assert question["assessment_total_score"] is False
        if key not in src.FIXED_ORIGINAL:
            assert len(texts) > 1, key
    assert generated == 1400


def test_roots_can_change_order_and_reject_duplicates_or_missing_roots(binding):
    for key in ("pr1", "pr6", "pr5", "q4", "q7", "ex5"):
        for seed in range(40):
            question = binding.build_local(key, seed)
            roots = [part for part in question["answer_contract"]["parts"] if part.get("unordered_group")]
            values = [part["answer"] for part in roots]
            assert len(values) == len(set(values)) >= 2
            swapped = dict(question["answer"])
            for part, value in zip(roots, reversed(values)):
                swapped[part["key"]] = value
            assert grade_details(question, swapped)[0] is True, (key, seed)
            duplicate = dict(question["answer"])
            for part in roots:
                duplicate[part["key"]] = values[0]
            assert grade_details(question, duplicate)[0] is False, (key, seed)
            missing = dict(question["answer"])
            missing[roots[-1]["key"]] = ""
            assert grade_details(question, missing)[0] is False
    q7 = binding.build_local("q7", 0)
    assert grade_details(q7, {"solution1": "1", "solution2": "-5", "coplanar": "-2"})[0] is True
    assert grade_details(q7, {"solution1": "-5", "solution2": "1", "coplanar": "2"})[0] is False
    ex5 = binding.build_local("ex5", 0)
    assert grade_details(ex5, {"solution1": "3", "solution2": "-5", "solution3": "2"})[0] is True
    assert grade_details(ex5, {"solution1": "3", "solution2": "-5", "solution3": "-5"})[0] is False


def test_multiple_choice_requires_exact_selection(binding):
    q3 = binding.build_local("q3", 0)
    q6 = binding.build_local("q6", 0)
    assert q3["presentation_mode"] == "multi_choice"
    assert q6["presentation_mode"] == "multi_choice"
    for response in ("1,2,4,5", "1245", "(1)(2)(4)(5)", "5,4,2,1", ["1", "2", "4", "5"], "①②④⑤"):
        assert grade_details(q3, {"selection": response})[0] is True, response
    for response in ("1,2,4", "1,2,3,4,5", "1,2,4,5,5", "", "1,2,4,6", "3"):
        assert grade_details(q3, {"selection": response})[0] is False, response
    for response in ("1,3,4", "134", ["4", "1", "3"]):
        assert grade_details(q6, {"selection": response})[0] is True, response
    for response in ("1,3", "1,2,3,4", "1,3,4,4", "2"):
        assert grade_details(q6, {"selection": response})[0] is False, response
    assert len(q3["answer_contract"]["parts"][0]["choices"]) == 5
    assert len(q6["answer_contract"]["parts"][0]["choices"]) == 4
    for key in ("q3", "q6"):
        for seed in range(40):
            question = binding.build_local(key, seed)
            chosen = question["answer"]["selection"].split(",")
            if len(chosen) > 1:
                assert grade_details(question, {"selection": ",".join(chosen[:-1])})[0] is False
            options = [choice["label"] for choice in question["answer_contract"]["parts"][0]["choices"]]
            extra = [label for label in options if label not in chosen]
            if extra:
                assert grade_details(question, {"selection": ",".join(chosen + extra[:1])})[0] is False


def test_signed_values_volume_classification_and_equivalent_forms(binding):
    q1 = binding.build_local("q1", 0)
    assert grade_details(q1, {"cross": "(-4,-9,10)", "signed": "-14", "volume": "14"})[0] is True
    assert grade_details(q1, {"cross": "(-4,-9,10)", "signed": "14", "volume": "14"})[0] is False
    assert grade_details(q1, {"cross": "(4,9,-10)", "signed": "-14", "volume": "14"})[0] is False
    q11 = binding.build_local("q11", 0)
    assert grade_details(q11, {"signed": "+8"})[0] is True
    assert grade_details(q11, {"signed": "8"})[0] is True
    assert grade_details(q11, {"signed": "-8"})[0] is False
    q12 = binding.build_local("q12", 0)
    assert grade_details(q12, {"maximum": "24"})[0] is True
    assert grade_details(q12, {"maximum": "sqrt(576)"})[0] is True
    assert grade_details(q12, {"maximum": "6"})[0] is False
    pr9 = binding.build_local("pr9", 0)
    assert grade_details(pr9, {"base": "10sqrt(17)", "height": "6/sqrt(17)"})[0] is True
    assert grade_details(pr9, {"base": r"10\sqrt{17}", "height": r"\frac{6\sqrt{17}}{17}"})[0] is True
    assert grade_details(pr9, {"base": "60", "height": "64"})[0] is False
    assert "承例題" not in pr9["question_text"]
    assert "60" not in pr9["question_text"] and "64" not in pr9["question_text"]
    assert "底面由" in pr9["question_text"]
    assert pr9["figure_media"][0]["sha256"] == binding.build_local("ex9", 0)["figure_media"][0]["sha256"]
    ex9 = binding.build_local("ex9", 0)
    assert grade_details(ex9, {"choice": "③", "fence": "64"})[0] is True
    assert grade_details(ex9, {"choice": "③", "fence": r"36+20\sqrt{2}"})[0] is False
    q10 = binding.build_local("q10", 0)
    for response in ("至少有兩邊相等的三角形", "至少有兩邊相等的三角形（含正三角形）", "等腰三角形", "等腰三角形（含正三角形）", "等腰三角形或正三角形"):
        assert grade_details(q10, {"kind": response})[0] is True, response
    for response in ("正三角形", "直角三角形", "等邊三角形", "不等邊三角形", "不是等腰三角形", "__import__('os').system('x')"):
        assert grade_details(q10, {"kind": response})[0] is False, response
    q2 = binding.build_local("q2", 0)
    assert set(q2["answer"]) == {"d1", "d2", "d3", "d4"}
    assert grade_details(q2, {"d1": "9", "d2": "0", "d3": "-180"})[0] is False
    q9 = binding.build_local("q9", 0)
    assert grade_details(q9, {"value": "-45"})[0] is False
    for key, expected in zip(("tf1", "tf2", "tf3", "tf4", "tf5"), ("○", "×", "○", "×", "○")):
        assert grade_details(binding.build_local(key, 0), {"truth": expected})[0] is True
    assert grade_details(q1, {"cross": "__import__('os')", "signed": "-14", "volume": "14"})[0] is False


def test_variant_determinants_match_displayed_matrices(binding):
    pattern = re.compile(r"\\begin\{array\}\{ccc\}(.*?)\\end\{array\}", re.S)
    for key, fields in (("ex2", ("d1", "d2")), ("pr2", ("d1", "d2")), ("q2", ("d1", "d2", "d3", "d4"))):
        for seed in range(40):
            question = binding.build_local(key, seed)
            matrices = []
            for body in pattern.findall(question["question_text"]):
                rows = [[int(value) for value in row.split("&")] for row in body.split(r"\\")]
                matrices.append(rows)
            assert len(matrices) == len(fields), (key, seed)
            for field, matrix in zip(fields, matrices):
                assert Fraction(question["answer"][field]) == _det(matrix), (key, seed, field)


def test_coverage_denominators_and_assessment_positions():
    expected = {
        "gh_VolumeOfParallelepiped": (11, 2, 1, 1, 9),
        "gh_ThirdOrderDeterminant": (24, 16, 8, 8, 8),
    }
    for document in (COVERAGE, PROFILE):
        for skill, values in expected.items():
            row = document["denominators"][skill]
            assert (row["source_count"], row["learning_problem_types"], row["basic_problem_types"],
                    row["advanced_problem_types"], row["assessment_positions"]) == values
            assert row["mastery_denominator"] == values[1]
            assert row["assessment_in_mastery_denominator"] == 0
        worksheet = document["worksheet"]
        assert len(worksheet) == 17
        assert [slot["category"] for slot in worksheet] == (
            ["independent_true_false"] * 5 + ["basic_exercise"] * 7 + ["advanced_exercise"] * 5
        )
        assert len({slot["mastery_type"] for slot in worksheet}) == 17
        assert all(slot["records_skill_mastery"] is False for slot in worksheet)
        assert document["human_review"] == ("human_approved" if document is PROFILE else "not_approved")
    assert COVERAGE["status"] == "candidate_unpublished"
    assert PROFILE["status"] == "released"
    operations = [pin["operation"] for pin in COVERAGE["sources"].values()]
    assert len(set(operations)) == 35
    assert len({COVERAGE["sources"][key]["operation"] for key in src.ORDER[:18]}) == 18
    assert COVERAGE["variant_pool"]["chapter_changes_mastery"] is False
    assert COVERAGE["variant_pool"]["chapter_total_score"] is False
    assert COVERAGE["variant_pool"]["chapter_regeneration"] == "current_item_only"


def test_chapter_regeneration_changes_only_requested_item(binding):
    chapter = binding.chapter([0] * 17)
    assert [item["candidate_source_key"] for item in chapter] == src.WORKSHEET
    renewed = binding.regenerate_chapter_item(chapter, 5, 3)
    for index, (before, after) in enumerate(zip(chapter, renewed, strict=True)):
        if index == 5:
            assert after["question_text"] != before["question_text"]
        else:
            assert after == before
    fixed_index = src.WORKSHEET.index("q11")
    assert binding.regenerate_chapter_item(chapter, fixed_index, 4)[fixed_index]["question_text"] == chapter[fixed_index]["question_text"]


def test_student_view_hides_answers_and_hints_do_not_state_answers(binding):
    for key in src.ORDER:
        for seed in (0, 1, 7):
            question = binding.build_local(key, seed)
            view = student_view(question)
            for hidden in ("answer", "correct_answer", "display_answer", "reference_solution", "reference_parts",
                           "boundary_notes", "parameters"):
                assert hidden not in view, (key, hidden)
            for part in view["answer_contract"]["parts"]:
                assert "answer" not in part
            answers = [str(value) for value in question["answer"].values() if len(str(value)) >= 2 and str(value) not in {"○", "×"}]
            for hint in question["tutor_hints"]:
                assert all(not re.search(rf"(?<![\d.]){re.escape(answer)}(?![\d.])", hint) for answer in answers), (key, seed, hint)


def test_python_311_syntax_promoted_copy_and_lf_bytes():
    files = list((ROOT / "agent_domains_candidate/math4a_u04_third_order_determinant").glob("*.py"))
    files += list((ROOT / "core/domain/promoted/math4a_u04_third_order_determinant").rglob("*.py"))
    files += [ROOT / "core/math4a_u04_candidate_runtime.py", ROOT / "scripts/build_math4a_u04_release_bundle.py"]
    for path in files:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path), feature_version=(3, 11))
    for name in ("source_contracts.py", "figures.py", "checkers.py"):
        candidate = (ROOT / "agent_domains_candidate/math4a_u04_third_order_determinant" / name).read_bytes().replace(b"\r\n", b"\n")
        promoted = (ROOT / "core/domain/promoted/math4a_u04_third_order_determinant/candidates" / name).read_bytes()
        assert b"\r\n" not in promoted
        assert candidate == promoted, name
    package = ROOT / "core/domain/promoted/math4a_u04_third_order_determinant"
    for path in package.rglob("*"):
        if path.is_file() and path.suffix in {".py", ".json"} and "__pycache__" not in path.parts:
            assert b"\r\n" not in path.read_bytes(), path
    attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8")
    assert "core/domain/promoted/math4a_u04_third_order_determinant/** text eol=lf" in attributes
    assert len(PINS["sources"]) == 35 and PINS["figure_count"] == 4
    assert PINS["chapter"] == "單元4 三階行列式"
    assert PINS["section"] == "4.三階行列式"
    assert PINS["stage1_snapshot_sha256"] == EXPECTED_SHA
    source = (ROOT / "agent_domains_candidate/math4a_u04_third_order_determinant/checkers.py").read_text(encoding="utf-8")
    assert not re.search(r"\b(eval|exec|sympify|parse_expr)\s*\(", source)


def _numbers(text):
    return tuple(int(value.replace(" ", "")) for value in re.findall(r"-?\s*\d+", text))


def test_q8_signed_value_follows_the_displayed_cross_product_order(binding):
    original = binding.build_local("q8", 0)
    assert r"\vec{c}\ \times \vec{a}" in original["question_text"]
    assert original["answer"]["volume"] == "4"
    assert "a·(b×c)=b·(c×a)=-4" in original["reference_solution"]
    assert "-b·(c×a)" not in original["reference_solution"]
    seen = set()
    for seed in range(40):
        question = binding.build_local("q8", seed)
        stem = question["question_text"]
        normalized = re.sub(r"\\[, ]", lambda match: "," if match.group(0) == "\\," else " ", stem)
        normalized = normalized.replace(r"\left", "").replace(r"\right", "")
        normalized = normalized.replace("{", "").replace("}", "")
        triples = re.findall(r"\(\s*(-?\s*\d+\s*,\s*-?\s*\d+\s*,\s*-?\s*\d+)\s*\)", normalized)
        assert len(triples) >= 2, (seed, stem)
        b = _numbers(triples[0])
        product = _numbers(triples[-1])
        product_value = sum(x * y for x, y in zip(b, product))
        if r"\vec{c}\ \times \vec{a}" in stem:
            expected = product_value
            relation = "a·(b×c)=b·(c×a)"
            seen.add("c×a")
        else:
            assert r"\vec{a}\ \times \vec{c}" in stem
            expected = -product_value
            relation = "a·(b×c)=-b·(a×c)"
            seen.add("a×c")
        reference = question["reference_solution"]
        assert f"{relation}={expected}" in reference, (seed, reference)
        assert f"體積為{abs(expected)}" in reference, (seed, reference)
        assert question["answer"]["volume"] == str(abs(expected)), seed
        assert grade_details(question, {"volume": str(abs(expected))})[0] is True
    assert seen == {"c×a", "a×c"}


def _sympy_entry(entry):
    expression = entry.replace("{", "").replace("}", "")
    expression = re.sub(r"([abc])_\s*([123])", r"\1\2", expression)
    expression = re.sub(r"(\d)\s*([abc][123])", r"\1*\2", expression)
    expression = re.sub(r"(?<![A-Za-z0-9])-\s*([abc][123])", r"-1*\1", expression)
    return sympy.sympify(expression)


def test_q9_answer_matches_determinants_read_from_the_displayed_stem(binding):
    symbols = sympy.symbols("a1 a2 a3 b1 b2 b3 c1 c2 c3")
    array = re.compile(r"\\begin\{array\}\{ccc\}(.*?)\\end\{array\}", re.S)
    seed2 = binding.build_local("q9", 2)
    assert "=-2" in seed2["question_text"].replace(" ", "")
    # The second column starts with the coefficient -2. Its sign belongs to the displayed stem,
    # and the determinant ratio from that stem is -8, so -8 × -2 = 16.
    assert "-2b_1 + 5c_1" in seed2["question_text"]
    assert seed2["answer"]["value"] == "16"
    assert "結果為16" in seed2["reference_solution"]
    assert grade_details(seed2, {"value": "-16"})[0] is False
    negative_leading = False
    for seed in range(40):
        question = binding.build_local(key := "q9", seed)
        stem = question["question_text"]
        bodies = array.findall(stem)
        assert len(bodies) == 2, (key, seed)
        matrices = []
        for body in bodies:
            rows = [[_sympy_entry(cell.strip()) for cell in row.split("&")] for row in body.split(r"\\")]
            matrices.append(sympy.Matrix(rows))
        original, target = matrices
        ratio = sympy.simplify(target.det() / original.det())
        assert ratio.is_number, (seed, ratio)
        given = re.search(r"\\right \|\s*(?:\\\))?\s*=\s*(-?\d+)", stem)
        assert given, (seed, stem)
        expected = ratio * int(given.group(1))
        assert Fraction(question["answer"]["value"]) == expected, (seed, stem, question["answer"])
        assert str(expected) in question["reference_solution"], (seed, question["reference_solution"])
        assert grade_details(question, {"value": str(expected)})[0] is True
        if re.search(r"& -?\s*-?[1-9]\d*[bc]_\d|& -[bc]_\d", bodies[1]) or re.search(r"(^|&)\s*-[bc]_", bodies[1]):
            negative_leading = True
        assert not re.search(r"(?<![0-9])1[abc]_", stem), (seed, stem)
    assert negative_leading


def test_multiplication_between_determinants_is_renderable(binding):
    for key in ("tf2", "tf4", "pr4"):
        for seed in range(40):
            stem = binding.build_local(key, seed)["question_text"]
            outside = re.sub(r"\\\(.*?\\\)", "", stem, flags=re.S)
            assert not re.search(r"\\[A-Za-z]+", outside), (key, seed, stem)
            if seed > 0 and key in {"tf2", "tf4"}:
                assert " × " in stem, (key, seed, stem)


def test_reference_solutions_do_not_show_raw_latex_commands(binding):
    for key in src.ORDER:
        for seed in range(40):
            question = binding.build_local(key, seed)
            for field in ("reference_solution", "display_answer"):
                assert not re.search(r"\\[A-Za-z]+", str(question[field])), (key, seed, field, question[field])
