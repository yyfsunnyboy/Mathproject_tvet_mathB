"""Math4A unit 5 isolated candidate: source binding, answers, variants and coverage."""
import ast
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re

import pytest
import sympy

from agent_domains_candidate.math4a_u05_planes_in_space.binding import ReviewedBinding, student_view
from agent_domains_candidate.math4a_u05_planes_in_space import source_contracts as src
from agent_domains_candidate.math4a_u05_planes_in_space.checkers import grade_details

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u05_verified_source/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u05_candidate_coverage.json").read_text(encoding="utf-8"))
PROFILE = json.loads((ROOT / "configs/general_high_math4a_u05_release_profile.json").read_text(encoding="utf-8"))
PINS = json.loads((ROOT / "core/domain/promoted/math4a_u05_planes_in_space/verified_source_pins.json").read_text(encoding="utf-8"))
EXPECTED_SHA = "92a4bd0461e2f100851a1407742829423e072aeabfdedf3c5216c6e3118d7551"

ORACLE = {
    "ex1": {"plane": "3x - 2y + z=2"},
    "pr1": {"plane": "x + 3y + 2z=-3"},
    "ex2": {"plane": "x + 2y - 3z=-7"},
    "pr2": {"plane": "3x + z=7"},
    "ex3": {"plane": "3x - y - z=2"},
    "pr3": {"plane": "2x - y + 2z=0"},
    "ex4": {"plane": "15x + 10y + 6z=30"},
    "pr4": {"k": "7"},
    "pr5": {"yz_normal": "(1, 0, 0)", "xz_normal": "(0, 1, 0)", "yz_equation": "x=0", "xz_equation": "y=0"},
    "ex5": {"angle1": "60", "angle2": "120"},
    "pr6": {"angle": "90"},
    "ex6": {"plane": "3x + 4y + 5z=17", "angle1": "45", "angle2": "135"},
    "pr7": {"sine": r"\frac{\sqrt{6}}{3}", "angle1": "55", "angle2": "125"},
    "ex7": {"distance": "2"},
    "pr8": {"solution1": "-1", "solution2": "11"},
    "ex8": {"distance": "13/6"},
    "pr9": {"solution1": "-9", "solution2": "11"},
    "tf1": {"truth": "○"},
    "tf2": {"truth": "○"},
    "tf3": {"truth": "○"},
    "tf4": {"truth": "×"},
    "q1": {"plane": "x + 2y - 2z=3"},
    "q2": {"c": "1", "d": "-4"},
    "q3": {"plane": "2x + y + 2z=7"},
    "q4": {"sine": r"\frac{\sqrt{10}}{10}"},
    "q5": {"plane": "x - 2y + 2z=2", "distance": "2/3"},
    "q6": {"distance": "11/6", "plane": "2x - 3y + 6z=3"},
    "q7": {"maximum": r"2\sqrt{2}"},
    "q8": {"plane": "3x - 4y - 5z=2", "angle1": "45", "angle2": "135"},
    "q9": {"plane": "x - y + z=0"},
    "q10": {"hd": "6", "ad": r"3\sqrt{2}"},
}

FIGURES = {
    "ex6": "07c747a6277dbdb94616529d021bbc0bcacf4d06ee5d4c5d762cfc8790e5216d",
    "q2": "71d6090af1a5029ec0c2147d54b253a3cfc0c4c2bb8a7225793812a78c8d056f",
    "q8": "3a92066322ad08cd9b3f392523c2a374465048a28ff86a755117a8df9cbedb52",
    "q10": "e0b4259cbd30276d9a49b9afd43e919935d385fb6966ba07f9810b14c799065b",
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
        "general", "數學4A", "單元5 空間中的平面", "5.空間中的平面")
    assert len(src.ORDER) == len(snapshot["rows"]) == 31
    images = [image for row in snapshot["rows"] for image in row["images"]]
    assert len(images) == 4
    assert len({image["sha256"] for image in images}) == 4
    counts = {}
    for key in src.ORDER:
        skill = COVERAGE["sources"][key]["skill_id"]
        counts[skill] = counts.get(skill, 0) + 1
    assert counts == {"gh_PlaneEquation": 14, "gh_AngleBetweenTwoPlanes": 7, "gh_PointToPlaneDistance": 10}
    assert "gh_DistanceFormulas" not in counts
    assert [slot["source_label"] for slot in COVERAGE["worksheet"]] == (
        [f"5習題 觀念澄清{i}" for i in range(1, 5)]
        + [f"5習題 基礎題{i}" for i in range(1, 7)]
        + [f"5習題 進階題{i}" for i in range(7, 11)]
    )
    concepts = COVERAGE["distance_concepts"]
    assert concepts["new_skill_created"] is False
    assert len(concepts["point_to_plane_distance"]) == 6
    assert len(concepts["distance_between_parallel_planes"]) == 4
    assert set(concepts["point_to_plane_distance"]) | set(concepts["distance_between_parallel_planes"]) == {
        key for key in src.ORDER if COVERAGE["sources"][key]["skill_id"] == "gh_PointToPlaneDistance"
    }


def test_original_answers_are_independently_recomputed():
    x, y, z = sympy.symbols("x y z")
    assert sympy.expand(3 * (x - 1) - 2 * (y - 2) + (z - 3)) == 3 * x - 2 * y + z - 2
    assert abs(float(sympy.sqrt(6) / 3 - sympy.sin(sympy.acos(1 / sympy.sqrt(3))))) < 1e-12
    assert round(float(sympy.deg(sympy.asin(sympy.sqrt(6) / 3)))) == 55
    assert sympy.simplify(20 / sympy.sqrt(50) - 2 * sympy.sqrt(2)) == 0
    assert abs(float(abs(-1 - 2 * 3 - 2 * 3 - 5) / 3 - 6)) < 1e-12
    assert sympy.simplify(sympy.sqrt(54 - 36) - 3 * sympy.sqrt(2)) == 0
    assert sympy.simplify(sympy.sqrt(1 - (3 / sympy.sqrt(10)) ** 2) - 1 / sympy.sqrt(10)) == 0
    normal = sympy.Matrix([4 - 1, 5 - 1, 7 - 2])
    assert list(normal) == [3, 4, 5]
    assert sympy.simplify(abs(normal.dot(sympy.Matrix([0, 0, 1]))) / normal.norm() - 1 / sympy.sqrt(2)) == 0


def test_seed_zero_matches_reviewed_oracle_and_source_text(binding):
    assert set(ORACLE) == set(src.ORDER)
    snapshot = {row["id"]: row for row in json.loads(SNAPSHOT.read_text(encoding="utf-8"))["rows"]}
    for key in src.ORDER:
        question = binding.build_local(key, 0)
        source = snapshot[question["textbook_example_id"]]
        if key == "pr5":
            assert question["question_text"] == "完成下表。"
            assert r"\begin{array}" in source["problem_text"]
        else:
            assert source["problem_text"] in question["question_text"], key
        assert question["source_section"] == "5.空間中的平面"
        assert grade_details(question, ORACLE[key])[0] is True, (key, question["answer"])
        figures = question["figure_media"]
        assert [sha256(b64decode(item["url"].split(",", 1)[1])).hexdigest() for item in figures] == [
            image["sha256"] for image in source["images"]
        ], key
        if key in FIGURES:
            assert figures[0]["sha256"] == FIGURES[key]
            assert question["visual_spec"]["placement"] == "stem_with_handwriting"
            assert question["visual_spec"]["handwriting_allowed"] is True
            assert question["visual_spec"]["option_figure"] is False
            assert question["fixed_original"] is True
            assert question["generator_mode"] == "original_fallback"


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
            assert len(question["part_hints"]) == 3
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
                assert question["answer"] == binding.build_local(key, 0)["answer"]
            if key in src.WORKSHEET:
                assert question["records_skill_mastery"] is False
                assert question["assessment_total_score"] is False
            assert "++" not in question["question_text"] and "+-" not in question["question_text"]
            assert "承例題" not in question["question_text"]
        if key not in src.FIXED_ORIGINAL:
            assert len(texts) > 1, key
    assert generated == 1240


def test_equivalent_plane_equations_and_normal_vectors(binding):
    question = binding.build_local("ex1", 0)
    for answer in (
        "3x - 2y + z = 2", "-3x+2y-z=-2", "6x-4y+2z=4", "z-2y+3x=2",
        "3(x-1)-2(y-2)+(z-3)=0", "3x-2y+z-2=0", "3x-2y=2-z",
        r"3x-2y+z=2",
    ):
        assert grade_details(question, {"plane": answer})[0] is True, answer
    for answer in ("3x-2y+z=3", "0=0", "3x-2y+z=2=0", "x+y+z=2", ""):
        assert grade_details(question, {"plane": answer})[0] is False, answer
    intercept = binding.build_local("ex4", 0)
    for answer in ("x/2+y/3+z/5=1", r"\frac{x}{2}+\frac{y}{3}+\frac{z}{5}=1", "15x+10y+6z=30"):
        assert grade_details(intercept, {"plane": answer})[0] is True, answer
    table = binding.build_local("pr5", 0)
    assert grade_details(table, ["(-2, 0, 0)", "(0, 4, 0)", "3x=0", "-5y=0"])[0] is True
    assert grade_details(table, {"yz_normal": "(0,0,0)", "xz_normal": "(0,1,0)",
                                 "yz_equation": "x=0", "xz_equation": "y=0"})[0] is False
    assert grade_details(table, {"yz_normal": "(0,1,0)", "xz_normal": "(1,0,0)",
                                 "yz_equation": "x=0", "xz_equation": "y=0"})[0] is False
    for key in src.ORDER:
        for seed in range(40):
            item = binding.build_local(key, seed)
            for part in item["answer_contract"]["parts"]:
                if part["checker"] == "plane_equation":
                    coefficients = [sympy.Rational(value) for value in part["plane"]]
                    scaled = [-3 * value for value in coefficients]
                    expression = f"{scaled[2]}z+{scaled[1]}y+{scaled[0]}x={scaled[3]}"
                    response = dict(item["answer"])
                    response[part["key"]] = expression
                    assert grade_details(item, response)[0] is True, (key, seed, expression)
                    shifted = dict(item["answer"])
                    shifted[part["key"]] = f"{coefficients[0]}x+{coefficients[1]}y+{coefficients[2]}z={coefficients[3] + 1}"
                    assert grade_details(item, shifted)[0] is False, (key, seed)


def test_angle_pairs_are_unordered_and_perpendicular_is_single(binding):
    for key in src.ORDER:
        for seed in range(40):
            question = binding.build_local(key, seed)
            angles = [part for part in question["answer_contract"]["parts"] if part.get("unordered_group") == "angles"]
            if not angles:
                angle = [part for part in question["answer_contract"]["parts"] if part.get("angle")]
                for part in angle:
                    assert part["answer"] == "90"
                continue
            assert len(angles) == 2
            values = [part["answer"] for part in angles]
            assert sympy.Rational(values[0]) + sympy.Rational(values[1]) == 180
            assert values[0] != values[1]
            swapped = dict(question["answer"])
            swapped[angles[0]["key"]], swapped[angles[1]["key"]] = values[1] + "°", values[0] + "°"
            assert grade_details(question, swapped)[0] is True, (key, seed)
            duplicate = dict(question["answer"])
            duplicate[angles[1]["key"]] = values[0]
            assert grade_details(question, duplicate)[0] is False
            missing = dict(question["answer"])
            missing[angles[1]["key"]] = ""
            assert grade_details(question, missing)[0] is False
    s7 = binding.build_local("pr7", 0)
    assert s7["display_answer"] == "(1) sinθ：√6/3；(2) θ：55° 與 125°"
    assert grade_details(s7, {"sine": "sqrt(6)/3", "angle1": "125", "angle2": "55"})[0] is True
    assert "承例題" not in s7["question_text"]
    assert "xy" in s7["question_text"]
    q8 = binding.build_local("q8", 0)
    assert "45° 與 135°" in q8["display_answer"]
    assert grade_details(q8, {"plane": "3x-4y-5z=2", "angle1": "135°", "angle2": "45°"})[0] is True
    perpendicular = binding.build_local("pr6", 0)
    assert grade_details(perpendicular, {"angle": "90°"})[0] is True
    assert grade_details(perpendicular, {"angle": "60"})[0] is False
    assert len([part for part in perpendicular["answer_contract"]["parts"] if part.get("angle")]) == 1


def test_two_solutions_reject_one_solution_and_duplicates(binding):
    for key in ("pr8", "pr9"):
        for seed in range(40):
            question = binding.build_local(key, seed)
            first, second = question["answer"]["solution1"], question["answer"]["solution2"]
            assert first != second
            assert grade_details(question, {"solution1": second, "solution2": f"d={first}"})[0] is True
            assert grade_details(question, {"solution1": first, "solution2": first})[0] is False
            assert grade_details(question, {"solution1": first, "solution2": ""})[0] is False
            assert grade_details(question, {"solution1": first})[0] is False
    assert binding.build_local("pr8", 0)["display_answer"].count("或") == 1
    assert "d=-1 或 d=11" in binding.build_local("pr8", 0)["display_answer"].replace(" ", "") or (
        "-1" in binding.build_local("pr8", 0)["display_answer"] and "11" in binding.build_local("pr8", 0)["display_answer"])


def test_s5_native_table_keeps_xy_hint_and_four_blank_inputs(binding):
    question = binding.build_local("pr5", 0)
    table = question["table_data"]
    assert table["type"] == "table_fill"
    assert table["headers"] == ["平面", "xy平面", "yz平面", "xz平面"]
    assert "0" in table["rows"][0][1] and "1" in table["rows"][0][1]
    assert "z=0" in table["rows"][1][1]
    assert [cell["field_key"] for cell in table["blank_cells"]] == [
        "yz_normal", "xz_normal", "yz_equation", "xz_equation"]
    assert all(cell["input_type"] == "text" for cell in table["blank_cells"])
    assert all(table["rows"][cell["row"]][cell["col"]] == "" for cell in table["blank_cells"])
    assert question["answer_contract"]["answer_type"] == "table_fill"
    assert question["answer_contract"]["ui_contract"]["inline_table_inputs"] is True
    assert question["fixed_original"] is True
    view = student_view(question)
    assert [cell["field_key"] for cell in view["table_data"]["blank_cells"]] == [
        "yz_normal", "xz_normal", "yz_equation", "xz_equation"]
    serialized = json.dumps(view["table_data"], ensure_ascii=False)
    assert "(1, 0, 0)" not in serialized and "x=0" not in serialized


def test_specific_original_answers(binding):
    assert binding.build_local("q10", 0)["display_answer"] == "(1) HD：6；(2) AD：3√2"
    assert grade_details(binding.build_local("q10", 0), {"hd": "6", "ad": r"3\sqrt{2}"})[0] is True
    assert binding.build_local("q7", 0)["answer"]["maximum"] == r"2\sqrt{2}"
    assert grade_details(binding.build_local("q7", 0), {"maximum": "2√2"})[0] is True
    assert grade_details(binding.build_local("q4", 0), {"sine": "1/√10"})[0] is True
    assert grade_details(binding.build_local("q2", 0), {"c": "c=1", "d": "d=-4"})[0] is True
    for key, expected in zip(("tf1", "tf2", "tf3", "tf4"), ("○", "○", "○", "×")):
        assert grade_details(binding.build_local(key, 0), {"truth": expected})[0] is True


def test_coverage_denominators_and_assessment_positions():
    expected = {
        "gh_PlaneEquation": (14, 9, 4, 5, 5),
        "gh_AngleBetweenTwoPlanes": (7, 4, 2, 2, 3),
        "gh_PointToPlaneDistance": (10, 4, 2, 2, 6),
    }
    for document in (COVERAGE, PROFILE):
        for skill, values in expected.items():
            row = document["denominators"][skill]
            assert (row["source_count"], row["learning_problem_types"], row["basic_problem_types"],
                    row["advanced_problem_types"], row["assessment_positions"]) == values
            assert row["mastery_denominator"] == values[1]
            assert row["assessment_in_mastery_denominator"] == 0
        worksheet = document["worksheet"]
        assert len(worksheet) == 14
        assert [slot["category"] for slot in worksheet] == (
            ["independent_true_false"] * 4 + ["basic_exercise"] * 6 + ["advanced_exercise"] * 4
        )
        assert len({slot["mastery_type"] for slot in worksheet}) == 14
        assert all(slot["records_skill_mastery"] is False for slot in worksheet)
        assert document["human_review"] == ("human_approved" if document is PROFILE else "not_approved")
    assert COVERAGE["status"] == "candidate_unpublished"
    assert PROFILE["status"] == "released"
    assert COVERAGE["runtime_enabled"] is False
    operations = [pin["operation"] for pin in COVERAGE["sources"].values()]
    assert len(set(operations)) == 31
    assert all(operation.startswith("m4a_u05_") for operation in operations)


def test_chapter_regeneration_changes_only_requested_item(binding):
    chapter = binding.chapter([0] * 14)
    assert [item["candidate_source_key"] for item in chapter] == src.WORKSHEET
    index = src.WORKSHEET.index("q7")
    renewed = binding.regenerate_chapter_item(chapter, index, 3)
    for position, (before, after) in enumerate(zip(chapter, renewed, strict=True)):
        if position == index:
            assert after["question_text"] != before["question_text"]
        else:
            assert after == before
    for key in ("q2", "q8", "q10"):
        fixed_index = src.WORKSHEET.index(key)
        again = binding.regenerate_chapter_item(chapter, fixed_index, 4)
        assert again[fixed_index]["question_text"] == chapter[fixed_index]["question_text"]
        assert again[fixed_index]["answer"] == chapter[fixed_index]["answer"]
        assert again[fixed_index]["figure_media"] == chapter[fixed_index]["figure_media"]
        assert [item for position, item in enumerate(again) if position != fixed_index] == [
            item for position, item in enumerate(chapter) if position != fixed_index]


def test_student_view_hides_answers(binding):
    for key in src.ORDER:
        for seed in (0, 1, 7):
            question = binding.build_local(key, seed)
            view = student_view(question)
            for hidden in ("answer", "correct_answer", "display_answer", "reference_solution", "reference_parts",
                           "boundary_notes", "parameters"):
                assert hidden not in view, (key, hidden)
            for part in view["answer_contract"]["parts"]:
                assert "answer" not in part
                if part.get("key") != "plane":
                    assert "plane" not in part
                assert "normal" not in part or part.get("key") == "normal"
            if key in {"pr7", "q8", "ex5", "ex6"}:
                shown = view["question_text"]
                for value in ("55°", "125°", "45°", "135°", "120°", "√6/3"):
                    assert value not in shown


def test_python_311_syntax_promoted_copy_and_lf_bytes():
    files = list((ROOT / "agent_domains_candidate/math4a_u05_planes_in_space").glob("*.py"))
    files += list((ROOT / "core/domain/promoted/math4a_u05_planes_in_space").rglob("*.py"))
    files += [ROOT / "core/math4a_u05_candidate_runtime.py", ROOT / "scripts/build_math4a_u05_release_bundle.py"]
    for path in files:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path), feature_version=(3, 11))
    for name in ("source_contracts.py", "figures.py", "checkers.py"):
        candidate = (ROOT / "agent_domains_candidate/math4a_u05_planes_in_space" / name).read_bytes().replace(b"\r\n", b"\n")
        promoted = (ROOT / "core/domain/promoted/math4a_u05_planes_in_space/candidates" / name).read_bytes()
        assert b"\r\n" not in promoted
        assert candidate == promoted, name
    package = ROOT / "core/domain/promoted/math4a_u05_planes_in_space"
    for path in package.rglob("*"):
        if path.is_file() and path.suffix in {".py", ".json"} and "__pycache__" not in path.parts:
            assert b"\r\n" not in path.read_bytes(), path
    attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8")
    assert "core/domain/promoted/math4a_u05_planes_in_space/** text eol=lf" in attributes
    assert len(PINS["sources"]) == 31 and PINS["figure_count"] == 4
    assert PINS["chapter"] == "單元5 空間中的平面"
    assert PINS["section"] == "5.空間中的平面"
    assert PINS["publisher"] == "longteng"
    assert PINS["stage1_snapshot_sha256"] == EXPECTED_SHA
    source = (ROOT / "agent_domains_candidate/math4a_u05_planes_in_space/checkers.py").read_text(encoding="utf-8")
    assert not re.search(r"\b(eval|exec|sympify|parse_expr)\s*\(", source)


def test_reference_solutions_do_not_show_raw_latex_commands(binding):
    for key in src.ORDER:
        for seed in range(40):
            question = binding.build_local(key, seed)
            for field in ("reference_solution", "display_answer"):
                assert not re.search(r"\\[A-Za-z]+", str(question[field])), (key, seed, field, question[field])


def test_three_skills_have_no_other_promoted_global_default():
    registry = json.loads((ROOT / "configs/gencode_promoted_capabilities.json").read_text(encoding="utf-8"))
    bound = {
        skill
        for name, entry in registry.get("domains", {}).items()
        if name != "general_high.math4a_planes_in_space"
        for skill in (entry.get("skill_bindings") or {})
    }
    skills = {"gh_PlaneEquation", "gh_AngleBetweenTwoPlanes", "gh_PointToPlaneDistance"}
    assert skills.isdisjoint(bound)
    assert set(registry["domains"]["general_high.math4a_planes_in_space"]["skill_bindings"]) == skills
    mapping = json.loads((ROOT / "configs/general_high_source_skill_map.json").read_text(encoding="utf-8"))
    text = json.dumps(mapping, ensure_ascii=False)
    assert all(skill in text for skill in skills)
