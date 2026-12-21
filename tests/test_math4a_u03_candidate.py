"""Math4A unit 3 isolated candidate: source binding, answers, variants and coverage."""
import ast
from base64 import b64decode
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
import time

import pytest

from agent_domains_candidate.math4a_u03_space_vector_operations.binding import ReviewedBinding, student_view
from agent_domains_candidate.math4a_u03_space_vector_operations import source_contracts as src
from agent_domains_candidate.math4a_u03_space_vector_operations.checkers import grade_details

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u03_verified_source/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u03_candidate_coverage.json").read_text(encoding="utf-8"))
PROFILE = json.loads((ROOT / "configs/general_high_math4a_u03_release_profile.json").read_text(encoding="utf-8"))
PINS = json.loads((ROOT / "core/domain/promoted/math4a_u03_space_vector_operations/verified_source_pins.json").read_text(encoding="utf-8"))
EXPECTED_SHA = "111eb64bc56ab8906e146837c1ee6110d145c195585a90b563effcec00601342"

ORACLE = {
    "ex1": {"dot": "-3", "angle": "120"},
    "pr1": {"dot": "0", "angle": "90"},
    "ex2": {"cos": r"\frac{2}{3}", "angle": "48"},
    "pr2": {"cos": r"\frac{2}{\sqrt{6}}", "angle": "35"},
    "ex3": {"angle": "90"},
    "pr3": {"angle": "30"},
    "ex4": {"s": "2", "t": "-1"},
    "pr4": {"solution1": "(2, 0, 0)", "solution2": "(5, 0, 0)"},
    "ex5": {"projection": "(2, 4, 4)", "length": "6"},
    "pr5": {"AD": r"(\frac{2}{3}, \frac{4}{3}, -\frac{4}{3})", "length": "2", "D": r"(\frac{5}{3}, \frac{7}{3}, -\frac{1}{3})"},
    "ex6": {"parallel": "(-2, 4, 2)", "perpendicular": "(1, 0, 1)"},
    "pr6": {"u": "(4, 2, 4)", "v": "(-1, 2, 0)"},
    "ex7": {"minimum": "9", "x": "1", "y": "1", "z": "2"},
    "pr7": {"minimum": "3", "x": "1", "y": "-1", "z": "1"},
    "ex8": {"maximum": "3", "max_x": "1", "max_y": r"-\frac{1}{2}", "max_z": r"\frac{1}{3}",
            "minimum": "-3", "min_x": "-1", "min_y": r"\frac{1}{2}", "min_z": r"-\frac{1}{3}"},
    "pr8": {"maximum": "9", "max_x": "1", "max_y": "2", "max_z": "-2",
            "minimum": "-9", "min_x": "-1", "min_y": "-2", "min_z": "2"},
    "ex9": {"choice": "④", "cost": "1200"},
    "pr9": {"first": "4", "second": "4", "third": "4", "minimum": "3"},
    "ex10": {"ab": "(0, 0, 3)", "ba": "(0, 0, -3)"},
    "ex11": {"area": r"3\sqrt{3}"},
    "pr11": {"area": "9"},
    "ex12": {"area": "5"},
    "pr12": {"area": r"2\sqrt{6}"},
    "ex13": {"solution1": "(2, 4, 4)", "solution2": "(-2, -4, -4)"},
    "pr13": {"x": r"-\sqrt{2}", "y": r"-\sqrt{2}", "z": r"\sqrt{2}"},
    "tf1": {"truth": "○"},
    "tf2": {"truth": "×"},
    "tf3": {"truth": "×"},
    "tf4": {"truth": "○"},
    "tf5": {"truth": "○"},
    "q1": {"v": "(2, -1, 1)", "dot": "3", "angle": "60"},
    "q2": {"cos": r"\frac{3}{\sqrt{15}}"},
    "q3": {"P": r"(\frac{2}{7}, \frac{3}{7}, \frac{6}{7})"},
    "q4": {"projection": "(4, 2, -2)", "length": r"2\sqrt{6}"},
    "q5": {"minimum": "27", "x": "1", "y": "-3", "z": "3"},
    "q6": {"maximum": "56", "x": "4", "y": "-4", "z": "6"},
    "q7": {"ab": "(1, 2, -2)", "ba": "(-1, -2, 2)", "area": "3"},
    "q8": {"solution1": "-2", "solution2": "0"},
    "q9": {"solution1": "(-2, 3, 6)", "solution2": "(2, -3, -6)"},
    "q10": {"AB": "(0, 6, 1)", "AD": "(-6, 0, 1)", "cos": r"\frac{1}{37}"},
    "q11": {"length": "12"},
    "q12": {"area": r"15\sqrt{17}"},
    "q13": {"C": "(-2, -1, 2)"},
    "q14": {"relation": "12", "minimum": r"\frac{72}{25}"},
}


@pytest.fixture(scope="module")
def binding():
    if not SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshot is local and is not committed")
    return ReviewedBinding(SNAPSHOT, expected_sha256=EXPECTED_SHA)


def test_snapshot_hash_scope_sources_and_figures(binding):
    assert sha256(SNAPSHOT.read_bytes()).hexdigest() == EXPECTED_SHA
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert (snapshot["curriculum"], snapshot["volume"], snapshot["chapter"], snapshot["section"]) == (
        "general", "數學4A", "單元3 空間向量的運算", "3.空間向量的運算")
    assert len(src.ORDER) == 45
    assert len(snapshot["rows"]) == 45
    assert sum(len(row["images"]) for row in snapshot["rows"]) == 13
    counts = {}
    for key in src.ORDER:
        skill = COVERAGE["sources"][key]["skill_id"]
        counts[skill] = counts.get(skill, 0) + 1
    assert counts == {
        "gh_InnerProductOfSpaceVectors": 13,
        "gh_OrthogonalProjection": 6,
        "gh_CauchySchwarzInequality": 10,
        "gh_CrossProductOfSpaceVectors": 16,
    }
    assert [slot["source_label"] for slot in COVERAGE["worksheet"]] == (
        [f"3習題 觀念澄清{i}" for i in range(1, 6)]
        + [f"3習題 基礎題{i}" for i in range(1, 10)]
        + [f"3習題 進階題{i}" for i in range(10, 15)]
    )


def test_seed_zero_matches_reviewed_oracle_and_source_text(binding):
    assert set(ORACLE) == set(src.ORDER) - {"pr10"}
    snapshot = {row["id"]: row for row in json.loads(SNAPSHOT.read_text(encoding="utf-8"))["rows"]}
    for key in src.ORDER:
        question = binding.build_local(key, 0)
        source = snapshot[question["textbook_example_id"]]
        assert source["problem_text"] in question["question_text"], key
        assert question["source_section"] == "3.空間向量的運算"
        if key == "pr10":
            assert question["graded"] is False
            continue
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
            assert r"\frac{1\sqrt" not in json.dumps(question["answer"])
            if key == "pr10":
                assert question["graded"] is False
                assert grade_details(question, "證明")[0] is None
                assert question["records_skill_mastery"] is False
                assert "i×j" in question["proof_reference"]
                continue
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
                assert [item["sha256"] for item in question["figure_media"]] == [
                    item["sha256"] for item in binding.build_local(key, 0)["figure_media"]
                ]
            elif seed > 0:
                assert not question["figure_media"], (key, seed)
        if key not in src.FIXED_ORIGINAL:
            assert len(texts) > 1, key
    assert generated == 1800


def test_two_roots_and_opposite_vectors_are_complete_and_unordered(binding):
    for key in ("pr4", "q8", "ex13", "q9"):
        for seed in range(40):
            question = binding.build_local(key, seed)
            first, second = question["answer"]["solution1"], question["answer"]["solution2"]
            assert first != second, (key, seed)
            assert grade_details(question, {"solution1": second, "solution2": first})[0] is True
            assert grade_details(question, {"solution1": first, "solution2": first})[0] is False
            assert grade_details(question, {"solution1": first, "solution2": ""})[0] is False
    for key in ("ex13", "q9"):
        for seed in range(40):
            answer = binding.build_local(key, seed)["answer"]
            left = src_vector(answer["solution1"])
            right = src_vector(answer["solution2"])
            assert left == tuple(-value for value in right)
    assert binding.build_local("pr13", 0)["answer"]["z"] == r"\sqrt{2}"
    assert binding.build_local("q13", 0)["answer"] == {"C": "(-2, -1, 2)"}


def src_vector(text):
    from agent_domains_candidate.math4a_u03_space_vector_operations.checkers import parse_vector
    return parse_vector(text, 3)


def test_equivalent_inputs_and_rejected_answers(binding):
    pr2 = binding.build_local("pr2", 0)
    assert grade_details(pr2, {"cos": r"2/\sqrt{6}", "angle": "35°"})[0] is True
    assert grade_details(pr2, {"cos": r"\sqrt{\frac{2}{3}}", "angle": "35"})[0] is True
    assert grade_details(pr2, {"cos": r"\frac{\sqrt{2}}{2}", "angle": "45"})[0] is False
    q10 = binding.build_local("q10", 0)
    assert grade_details(q10, {"AB": "(0,6,1)", "AD": "(-6,0,1)", "cos": "1/37"})[0] is True
    q12 = binding.build_local("q12", 0)
    assert grade_details(q12, {"area": "15√17"})[0] is True
    assert grade_details(q12, {"area": r"\sqrt{3825}"})[0] is True
    q14 = binding.build_local("q14", 0)
    assert grade_details(q14, {"relation": "3x+4y+5z=12", "minimum": "72/25"})[0] is True
    assert grade_details(q14, {"relation": "12", "minimum": "2.88"})[0] is True
    assert grade_details(q14, {"relation": "3x+4y+5z=6", "minimum": "72/25"})[0] is False
    q8 = binding.build_local("q8", 0)
    assert grade_details(q8, {"solution1": "0", "solution2": "-2"})[0] is True
    ex9 = binding.build_local("ex9", 0)
    assert set(ex9["answer"]) == {"choice", "cost"}
    assert grade_details(ex9, {"choice": "(4)", "cost": "1200"})[0] is True
    assert grade_details(ex9, {"choice": "③", "cost": "1200"})[0] is False
    for key, expected in zip(("tf1", "tf2", "tf3", "tf4", "tf5"), ("T", "F", "F", "T", "T")):
        assert grade_details(binding.build_local(key, 0), {"truth": expected})[0] is True
    assert grade_details(pr2, {"cos": "__import__('os')", "angle": "35"})[0] is False


def test_tf5_variants_keep_cross_product_and_combination_nonzero(binding):
    from agent_domains_candidate.math4a_u03_space_vector_operations import source_contracts as contracts

    for seed in range(40):
        question = binding.build_local("tf5", seed)
        text = question["question_text"]
        vectors = re.findall(r"\\vec\{([ab])\}=\\left \( \{ ([^}]*) \} \\right \)", text)
        assert len(vectors) == 2, (seed, text)
        parsed = {name: tuple(Fraction(value.strip()) for value in body.replace("\\", "").split(",")) for name, body in vectors}
        product = contracts.cross(parsed["a"], parsed["b"])
        assert any(product), (seed, text)
        assert "(1,\\ 1,\\ 1" not in text or "2,\\ 2,\\ 2" not in text
        combination_text = text.split(r"\bot", 1)[1]
        coefficients = {"a": Fraction(0), "b": Fraction(0)}
        for sign, coefficient, name in re.findall(r"([+-]?)\s*(\d*)\\vec\{([ab])\}", combination_text):
            value = Fraction(int(coefficient) if coefficient else 1)
            coefficients[name] += -value if sign == "-" else value
        combination = contracts.add(
            contracts.scale(coefficients["a"], parsed["a"]),
            contracts.scale(coefficients["b"], parsed["b"]),
        )
        assert any(combination), (seed, combination_text)
        expected_truth = "○" if contracts.dot(product, combination) == 0 else "×"
        assert question["answer"] == {"truth": expected_truth}, seed
    assert binding.build_local("tf5", 0)["answer"] == {"truth": "○"}
    assert "3,\\ 5,\\ 7" in binding.build_local("tf5", 0)["question_text"]


def test_vector_components_accept_sqrt_parentheses_and_latex(binding):
    from agent_domains_candidate.math4a_u03_space_vector_operations.checkers import (
        check_vector, check_vector_set, parse_number, _square_free,
    )

    expected = r"(\sqrt{2}, 0, -\sqrt{2})"
    for response in (
        "(sqrt(2),0,-sqrt(2))",
        r"(\sqrt{2},0,-\sqrt{2})",
        r"\left(\sqrt{2}, 0, -\sqrt{2}\right)",
        "sqrt(2), 0, -sqrt(2)",
        r"(\sqrt{2}, 0, (-\sqrt{2}))",
    ):
        assert check_vector(response, expected), response
    assert check_vector("(sqrt(2),0,sqrt(2))", expected) is False
    assert check_vector("(sqrt(2),0,-sqrt(2)", expected) is False
    pr13 = binding.build_local("pr13", 0)
    assert grade_details(pr13, {"x": "-sqrt(2)", "y": r"-\sqrt{2}", "z": "sqrt(2)"})[0] is True
    q3 = binding.build_local("q3", 0)
    for response in (r"(\frac{2}{7}, \frac{3}{7}, \frac{6}{7})", "(2/7,3/7,6/7)", r"\left(\frac{2}{7},\frac{3}{7},\frac{6}{7}\right)"):
        assert grade_details(q3, {"P": response})[0] is True, response
    assert grade_details(q3, {"P": "(2/7,3/7,5/7)"})[0] is False
    assert check_vector_set(
        "{(sqrt(2),0,-sqrt(2)), (-sqrt(2),0,sqrt(2))}",
        r"{(\sqrt{2},0,-\sqrt{2}); (-\sqrt{2},0,\sqrt{2})}",
    )

    for expression in ("sqrt(999983)", "sqrt(999983/999979)", "sqrt(999983)*sqrt(999979)", "999999"):
        parse_number(expression)
    started = time.perf_counter()
    with pytest.raises(ValueError, match="radicand too large"):
        _square_free(10 ** 12 + 1)
    with pytest.raises(ValueError):
        parse_number("sqrt(999983)*sqrt(999979)*sqrt(999961)*sqrt(999959)")
    assert time.perf_counter() - started < 2


def test_proof_is_original_ungraded_reference(binding):
    proof = binding.build_local("pr10", 0)
    assert proof["fixed_original"] is True
    assert proof["variation_available"] is False
    assert proof["graded"] is False and proof["auto_graded"] is False
    assert proof["answer_input_type"] == "handwriting"
    assert proof["records_skill_mastery"] is False
    assert binding.build_local("pr10", 17)["question_text"] == proof["question_text"]
    assert PROFILE["self_study"][0]["example"] == 2101832


def test_coverage_denominators_and_assessment_positions():
    expected = {
        "gh_InnerProductOfSpaceVectors": (13, 8, 4, 4, 5),
        "gh_OrthogonalProjection": (6, 4, 2, 2, 2),
        "gh_CauchySchwarzInequality": (10, 6, 3, 3, 4),
        "gh_CrossProductOfSpaceVectors": (16, 7, 4, 3, 8),
    }
    for document in (COVERAGE, PROFILE):
        for skill, (sources, learning, basic, advanced, assessment) in expected.items():
            row = document["denominators"][skill]
            assert (row["source_count"], row["learning_problem_types"], row["basic_problem_types"],
                    row["advanced_problem_types"], row["assessment_positions"]) == (
                sources, learning, basic, advanced, assessment)
            assert row["mastery_denominator"] == learning == basic + advanced
            assert row["assessment_in_mastery_denominator"] == 0
            assert len(document["skills"][skill]["basic"]) == basic
            assert len(document["skills"][skill]["advanced"]) == advanced
            staged = [sid for stage in ("basic", "advanced") for spec in document["skills"][skill][stage].values()
                      for sid in spec["examples"]]
            assert 2101832 not in staged
        worksheet = document["worksheet"]
        assert len(worksheet) == 19
        categories = [slot["category"] for slot in worksheet]
        assert categories == ["independent_true_false"] * 5 + ["basic_exercise"] * 9 + ["advanced_exercise"] * 5
        assert len({slot["mastery_type"] for slot in worksheet}) == 19
        assert all(slot["records_skill_mastery"] is False for slot in worksheet)
        assert (document["status"], document["human_review"]) == (
            ("candidate_unpublished", "not_approved") if document is COVERAGE else ("released", "human_approved")
        )
    operations = [pin["operation"] for pin in COVERAGE["sources"].values()]
    assert len(set(operations)) == 45
    assert COVERAGE["variant_pool"]["chapter_changes_mastery"] is False
    assert COVERAGE["variant_pool"]["chapter_total_score"] is False
    assert COVERAGE["variant_pool"]["chapter_regeneration"] == "current_item_only"


def test_chapter_regeneration_changes_only_requested_item(binding):
    chapter = binding.chapter([0] * 19)
    assert [item["candidate_source_key"] for item in chapter] == src.WORKSHEET
    renewed = binding.regenerate_chapter_item(chapter, 5, 3)
    for index, (before, after) in enumerate(zip(chapter, renewed, strict=True)):
        if index == 5:
            assert after["question_text"] != before["question_text"]
        else:
            assert after == before
    for index, key in enumerate(src.WORKSHEET):
        if key in src.FIXED_ORIGINAL:
            assert binding.regenerate_chapter_item(chapter, index, 4)[index]["question_text"] == chapter[index]["question_text"]


def test_student_view_hides_answers_and_reference(binding):
    for key in src.ORDER:
        question = binding.build_local(key, 0)
        view = student_view(question)
        for hidden in ("answer", "correct_answer", "display_answer", "reference_solution", "reference_parts",
                       "boundary_notes", "parameters"):
            assert hidden not in view, (key, hidden)
        for part in view["answer_contract"]["parts"]:
            assert "answer" not in part
        answers = [str(value) for value in question["answer"].values() if len(str(value)) >= 3]
        for hint in question["tutor_hints"]:
            assert all(answer not in hint for answer in answers), (key, hint)


def test_python_311_syntax_and_promoted_copy_matches():
    files = list((ROOT / "agent_domains_candidate/math4a_u03_space_vector_operations").glob("*.py"))
    files += list((ROOT / "core/domain/promoted/math4a_u03_space_vector_operations").rglob("*.py"))
    files += [ROOT / "core/math4a_u03_candidate_runtime.py", ROOT / "scripts/build_math4a_u03_release_bundle.py"]
    for path in files:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path), feature_version=(3, 11))
    for name in ("source_contracts.py", "figures.py", "checkers.py"):
        candidate = (ROOT / "agent_domains_candidate/math4a_u03_space_vector_operations" / name).read_bytes().replace(b"\r\n", b"\n")
        promoted = (ROOT / "core/domain/promoted/math4a_u03_space_vector_operations/candidates" / name).read_bytes().replace(b"\r\n", b"\n")
        assert candidate == promoted, name
    assert len(PINS["sources"]) == 45 and PINS["figure_count"] == 13
    assert PINS["chapter"] == "單元3 空間向量的運算"
    assert PINS["section"] == "3.空間向量的運算"
    assert PINS["stage1_snapshot_sha256"] == EXPECTED_SHA
