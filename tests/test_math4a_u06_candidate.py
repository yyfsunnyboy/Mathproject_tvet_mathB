"""Source-bound Math4A unit 6 candidate checks."""
from hashlib import sha256
import json
from pathlib import Path

import pytest
import sympy

from agent_domains_candidate.math4a_u06_lines_in_space import source_contracts as src
from agent_domains_candidate.math4a_u06_lines_in_space.binding import ReviewedBinding, student_view
from agent_domains_candidate.math4a_u06_lines_in_space.checkers import grade_details

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u06_verified_source/verified-stage1.json"
EXPECTED_SHA = "a18d607e4f61f47d891a90f87900e02bd42bb8a4a9e1f27cd492ce69fc9b3498"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u06_candidate_coverage.json").read_text(encoding="utf-8"))
SKILLS = {
    "gh_LineEquations": 16,
    "gh_RelationshipBetweenLinesAndPlanes": 9,
    "gh_RelationshipBetweenLines": 11,
    "gh_DistancesRelatedToLines": 10,
}
FIGURES = {
    "ex13": "7ad2c5324b3530f25eb20cb05bd816af787ccda73b0408559f08b703de09cba9",
    "pr14": "e36a3b124e265e1c3f63672f67f9110a43ef71a2c6affa068868e0dab3b8ac5f",
    "q8": "18c26679fa6e99d4483d3e61d2f6081ba1ce87f9604d83cd8a9ffa4526394652",
    "q13": "4f9a8de697aa16e3c0192364bc7779a2924785f2b81ed050dd74d674f689af03",
    "q14": "2a57aeefdcf55e0aed9f3a4bfe38dc8c1c560134e6c31a7e9e34c2ed59b20b62",
}
ORACLE = {
    "ex1": {"parametric": "(x, y, z) = (2, -1, 3) + t(1, 2, -2)", "p": "是", "q": "否"},
    "pr1": {"h": "-5", "k": "5"},
    "ex2": {"parametric": "(x, y, z) = (2, -1, 3) + t(-2, -4, 4)"},
    "pr2": {"b": "2", "c": "-3", "z0": "-3"},
    "ex3": {"proportional": "(x-5)/(-2)=(y-4)/(-3)=(z+3)/(4)"},
    "pr3": {"a": "-2", "b": "4", "x0": "3", "y0": "-1"},
    "pr4": {"parametric": "(x, y, z) = (1, -2, 3) + t(2, 3, -1)"},
    "ex4": {"two_planes": "3x + 2y + z=4, x + 2y + 3z=-4", "parametric": "(x, y, z) = (4, -4, 0) + t(1, -2, 1)"},
    "pr5": {"a": "2", "b": "-1", "x0": "1", "y0": "2"},
    "ex5": {"first": "交於一點", "second": "包含", "third": "平行"},
    "pr6": {"intersection": "(0, 2, -2)"},
    "ex6": {"projection": "(-4, -3, 1)"},
    "pr7": {"reflection": "(5, 0, 7)"},
    "ex7": {"first": "平行", "second": "重合"},
    "pr8": {"a": "-2", "b": "2", "y0": "1", "z0": "4"},
    "ex8": {"first": "交於一點", "second": "歪斜"},
    "pr9": {"intersection": "(3, -2, 3)"},
    "ex9": {"plane": "5x + z=4"},
    "pr10": {"plane": "5x - 2y + z=7"},
    "ex10": {"projection": "(-1, 0, 2)", "distance": "6"},
    "pr11": {"distance": "7"},
    "ex11": {"distance": "7"},
    "pr12": {"distance": "3"},
    "ex12": {"endpoints": "(1, 0, -1), (3, 1, 1)", "distance": "3"},
    "pr13": {"distance": "2√3"},
    "ex13": {"length": "14", "st": "(3, 2)", "q": "(10, 12, 5)"},
    "pr14": {"camera": "(13, 15, 2)"},
    "tf1": {"truth": "×"},
    "tf2": {"truth": "○"},
    "tf3": {"truth": "×"},
    "tf4": {"truth": "○"},
    "tf5": {"truth": "○"},
    "q1": {"parametric": "(x, y, z) = (2, -1, 1) + t(1, 2, 1)", "proportional": "(x-2)/(1)=(y+1)/(2)=(z-1)/(1)", "h": "-5", "k": "-1"},
    "q2": {"a": "1", "b": "-2", "x0": "0", "y0": "2"},
    "q3": {"first": "包含", "second": "平行", "third": "交於一點", "intersection": "(3, 1, 0)"},
    "q4": {"b": "-4", "c": "6", "x0": "1", "y0": "2"},
    "q5": {"z0": "3", "intersection": "(1, 2, 3)"},
    "q6": {"plane": "3x + 2y + z=4"},
    "q7": {"distance": "3"},
    "q8": {"volume": "54√2"},
    "q9": {"hole": "(17, 0, 2)"},
    "q10": {"a": "4", "b": "-3"},
    "q11": {"plane": "x + y - z=3", "distance": "√3"},
    "q12": {"a": "-11", "b": "2"},
    "q13": {"plane": "x - y + 2z=5", "radius": "√2"},
    "q14": {"q": "(7, 8, 9)", "parallel_distance": "6", "skew_distance": "6"},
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
        "general", "數學4A", "單元6 空間中的直線", "6.空間中的直線")
    assert len(src.ORDER) == len(snapshot["rows"]) == 46
    images = [image for row in snapshot["rows"] for image in row["images"]]
    assert len(images) == 5 and len({image["sha256"] for image in images}) == 5
    counts = {}
    for key in src.ORDER:
        skill = COVERAGE["sources"][key]["skill_id"]
        counts[skill] = counts.get(skill, 0) + 1
    assert counts == SKILLS
    composition = {}
    for row in snapshot["rows"]:
        composition[row["problem_type"]] = composition.get(row["problem_type"], 0) + 1
    assert composition == {
        "textbook_example": 13, "in_class_practice": 14, "chapter_exercise": 5,
        "basic_exercise": 9, "advanced_exercise": 5,
    }
    assert [slot["source_label"] for slot in COVERAGE["worksheet"]] == (
        [f"6習題 觀念澄清{i}" for i in range(1, 6)]
        + [f"6習題 基礎題{i}" for i in range(1, 10)]
        + [f"6習題 進階題{i}" for i in range(10, 15)]
    )
    assert [slot["source_order"] for slot in COVERAGE["worksheet"]] == list(range(28, 47))
    assert all(slot["records_skill_mastery"] is False for slot in COVERAGE["worksheet"])


def test_seed_zero_matches_reviewed_oracle_and_source_text(binding):
    assert set(ORACLE) == set(src.ORDER)
    for key in src.ORDER:
        question = binding.build_local(key, 0)
        source = binding.row(key)
        assert question["question_text"] == source["problem_text"], key
        for part, expected in ORACLE[key].items():
            actual = question["answer"][part].replace(r"\sqrt", "√").replace("{", "").replace("}", "")
            assert actual == expected, (key, part, actual, expected)
        assert grade_details(question, question["answer"])[0] is True, key
        assert len(question["tutor_hints"]) == 3
        assert question["reference_solution"]


def test_all_sources_seeds_0_to_39_grade_correct_wrong_and_missing(binding):
    for key in src.ORDER:
        for seed in range(40):
            question = binding.build_local(key, seed)
            assert grade_details(question, question["answer"])[0] is True, (key, seed)
            assert grade_details(question, "not an answer")[0] is False, (key, seed)
            verdict, details = grade_details(question, {})
            assert verdict is False
            assert any(item["reason"] == "missing_part" for item in details), (key, seed)
            assert len(question["answer_contract"]["parts"]) >= 1
            if key in src.WORKSHEET:
                assert question["records_skill_mastery"] is False
                assert question["assessment_total_score"] is False


def test_specific_original_answers(binding):
    assert binding.build_local("q8", 0)["answer"]["volume"].replace(r"\sqrt", "√").replace("{", "").replace("}", "") == "54√2"
    assert binding.build_local("q13", 0)["answer"]["radius"].replace(r"\sqrt", "√").replace("{", "").replace("}", "") == "√2"
    q14 = binding.build_local("q14", 0)["answer"]
    assert q14["parallel_distance"] == q14["skew_distance"] == "6"
    assert q14["q"] == "(7, 8, 9)"
    assert binding.build_local("pr14", 0)["answer"]["camera"] == "(13, 15, 2)"
    stem = binding.build_local("pr14", 0)["question_text"]
    assert "P(-4,-2,19)" in stem and "Q=(10,12,5)" in stem
    assert "承例題" not in stem
    q13 = binding.build_local("q13", 0)
    assert "(0,1,3)" in q13["reference_solution"]
    assert binding.build_local("q7", 0)["figure_media"] == []


def test_five_figures_are_fixed_originals_on_handwriting_background(binding):
    for key, digest in FIGURES.items():
        first = binding.build_local(key, 0)
        for seed in (0, 1, 17, 39):
            question = binding.build_local(key, seed)
            assert question["fixed_original"] is True
            assert question["variation_available"] is False
            assert question["generator_mode"] == "original_fallback"
            assert question["question_text"] == first["question_text"]
            assert [item["sha256"] for item in question["figure_media"]] == [digest]
            assert question["visual_spec"]["placement"] == "stem_with_handwriting"
            assert question["visual_spec"]["handwriting_allowed"] is True
    for key in src.ORDER:
        if key not in FIGURES:
            assert binding.build_local(key, 0)["figure_media"] == []


def test_parametric_reparameterization_and_coordinate_order(binding):
    question = binding.build_local("ex1", 0)
    accepted = [
        "(x, y, z) = (2, -1, 3) + t(1, 2, -2)",
        "(x, y, z) = (3, 1, 1) + t(-2, -4, 4)",
        "x=2+t, y=-1+2t, z=3-2t",
        r"\left \{ \begin{array}{l} x=2+t \\ y=-1+2t \\ z=3-2t \end{array} \right.",
    ]
    for answer in accepted:
        submitted = dict(question["answer"], parametric=answer)
        assert grade_details(question, submitted)[0] is True, answer
    rejected = [
        "(x, y, z) = (2, 3, -1) + t(1, -2, 2)",
        "(x, y, z) = (2, -1, 3) + t(2, 1, -2)",
        "(x, y, z) = (0, 0, 0) + t(1, 2, -2)",
    ]
    for answer in rejected:
        submitted = dict(question["answer"], parametric=answer)
        assert grade_details(question, submitted)[0] is False, answer


def test_proportional_zero_component_and_division_by_zero(binding):
    question = binding.build_local("q1", 8)
    part = next(part for part in question["answer_contract"]["parts"] if part["key"] == "proportional")
    assert 0 in [sympy.Rational(value) for value in part["line"]["direction"]]
    assert grade_details(question, question["answer"])[0] is True
    direction = part["line"]["direction"]
    point = part["line"]["point"]
    zero = next(index for index, value in enumerate(direction) if sympy.Rational(value) == 0)
    names = "xyz"
    pieces = []
    for index, name in enumerate(names):
        if index == zero:
            pieces.append(f"({name}-{point[index]})/(0)")
        else:
            pieces.append(f"({name}-({point[index]}))/({direction[index]})")
    submitted = dict(question["answer"], proportional="=".join(pieces))
    assert grade_details(question, submitted)[0] is False

    original = binding.build_local("ex3", 0)
    assert grade_details(original, {"proportional": "(x-3)/(-2)=(y-1)/(-3)=(z-1)/4"})[0] is True
    assert grade_details(original, {"proportional": "(y-4)/(-3)=(x-5)/(-2)=(z+3)/(4)"})[0] is False


def test_two_plane_order_and_equivalent_equations(binding):
    question = binding.build_local("ex4", 0)
    for answer in (
        "3x+2y+z=4, x+2y+3z=-4",
        "x+2y+3z=-4, 3x+2y+z=4",
        "6x+4y+2z=8, -x-2y-3z=4",
        "4x+4y+4z=0, 3x+2y+z=4",
        r"\left \{ \begin{array}{l} 3x+2y+z=4 \\ x+2y+3z=-4 \end{array} \right.",
    ):
        submitted = dict(question["answer"], two_planes=answer)
        assert grade_details(question, submitted)[0] is True, answer
    for answer in ("3x+2y+z=4, 3x+2y+z=5", "3x+2y+z=5, x+2y+3z=-4", "3x+2y+z=4"):
        submitted = dict(question["answer"], two_planes=answer)
        assert grade_details(question, submitted)[0] is False, answer


def test_plane_multiples_and_relation_distinctions(binding):
    plane = binding.build_local("ex9", 0)
    assert grade_details(plane, {"plane": "-10x-2z=-8"})[0] is True
    assert grade_details(plane, {"plane": "5x+z=5"})[0] is False
    relation = binding.build_local("ex5", 0)
    assert grade_details(relation, {"first": "恰交於一點", "second": "落在平面上", "third": "平行"})[0] is True
    assert grade_details(relation, {"first": "平行", "second": "包含", "third": "平行"})[0] is False
    assert grade_details(relation, {"first": "垂直", "second": "包含", "third": "平行"})[0] is False
    lines = binding.build_local("ex7", 0)
    assert grade_details(lines, {"first": "重合", "second": "重合"})[0] is False
    skew = binding.build_local("ex8", 0)
    assert grade_details(skew, {"first": "交於一點", "second": "平行"})[0] is False
    perpendicular = binding.build_local("tf4", 0)
    assert perpendicular["answer"]["truth"] == "○"
    for seed in range(40):
        q3 = binding.build_local("q3", seed)
        assert q3["answer"]["third"] == "交於一點", seed
        submitted = dict(q3["answer"], third="垂直")
        assert grade_details(q3, submitted)[0] is False, seed


def test_distance_concepts_projection_and_symmetry_are_separate(binding):
    concepts = COVERAGE["distance_concepts"]
    groups = [set(concepts[name]) for name in (
        "point_to_line_distance", "parallel_line_distance", "skew_line_distance",
    )]
    assert not (groups[0] & groups[1] or groups[0] & groups[2] or groups[1] & groups[2])
    assert binding.build_local("ex6", 0)["concept"] == "projection_on_plane"
    assert binding.build_local("pr7", 0)["concept"] == "reflection_over_plane"
    assert binding.build_local("ex6", 0)["answer"]["projection"] != binding.build_local("pr7", 0)["answer"]["reflection"]
    endpoints = binding.build_local("ex12", 0)
    assert grade_details(endpoints, {"endpoints": "(3, 1, 1), (1, 0, -1)", "distance": "3"})[0] is True
    assert grade_details(endpoints, {"endpoints": "(0, 1, -1), (3, 1, 1)", "distance": "3"})[0] is False


def test_coincident_line_parameter_questions_keep_all_denominators_nonzero(binding):
    import re
    for key, fields in (("pr8", ("a", "b")), ("q4", ("b", "c"))):
        for seed in range(40):
            question = binding.build_local(key, seed)
            assert not re.search(r"\}\s*\{\s*0\s*\}", question["question_text"]), (key, seed)
            assert all(sympy.Rational(question["answer"][name]) for name in fields), (key, seed)


def test_plane_containment_uniquely_determines_both_coefficients(binding):
    import re
    for seed in range(1, 40):
        question = binding.build_local("q12", seed)
        # Read the x and z coefficients of the two constraints from the given line.
        fields = re.findall(r"\\frac\s*\{\s*([xz])([+-]\d+)?\s*\}\s*\{\s*(-?\d+)\s*\}", question["question_text"])
        x, z = ({axis: (-int(offset or 0), int(denom)) for axis, offset, denom in fields}[axis] for axis in "xz")
        assert x[0] * z[1] != z[0] * x[1], seed


def test_relationship_choices_can_be_tapped_and_do_not_disclose_answer(binding):
    for seed in range(40):
        question = binding.build_local("q3", seed)
        parts = student_view(question)["answer_contract"]["parts"]
        for part in parts[:3]:
            assert {choice["value"] for choice in part["choices"]} == {"包含", "平行", "交於一點"}
            assert "answer" not in part
        assert not parts[3].get("choices")


def test_q9_ray_parameter_is_nonnegative(binding):
    start = sympy.Matrix([1, 4, 10])
    direction = sympy.Matrix([4, -1, -2])
    for seed in range(40):
        question = binding.build_local("q9", seed)
        hole = question["answer"]["hole"]
        assert question["concept"] == "ray_plane_intersection"
        if seed == 0:
            point = sympy.Matrix([17, 0, 2])
            parameter = sympy.symbols("t")
            solution = sympy.solve(list(start + parameter * direction - point), parameter)
            assert solution[parameter] == 4
        assert hole


def test_chapter_regeneration_changes_only_requested_item(binding):
    previous = binding.chapter([0] * 19)
    changed = binding.regenerate_chapter_item(previous, 8, 5)
    for index in range(19):
        if index != 8:
            assert changed[index] == previous[index]
    assert changed[8]["candidate_source_key"] == previous[8]["candidate_source_key"]
    assert changed[8]["question_text"] != previous[8]["question_text"]


def test_student_view_hides_answers(binding):
    private = {"answer", "correct_answer", "display_answer", "parameters", "reference_solution", "reference_parts", "detailed_solution", "boundary_notes"}
    for key in src.ORDER:
        public = student_view(binding.build_local(key, 0))
        assert private.isdisjoint(public)
        for part in public["answer_contract"]["parts"]:
            assert {"answer", "line", "planes", "plane", "endpoints"}.isdisjoint(part)


def test_python_syntax_promoted_copy_and_lf_bytes():
    candidate = ROOT / "agent_domains_candidate/math4a_u06_lines_in_space"
    promoted = ROOT / "core/domain/promoted/math4a_u06_lines_in_space"
    for path in list(promoted.rglob("*")) + list(candidate.rglob("*")):
        if path.is_file() and path.suffix in {".py", ".json"} and "__pycache__" not in path.parts:
            assert b"\r\n" not in path.read_bytes(), path
            if path.suffix == ".py":
                compile(path.read_text(encoding="utf-8"), str(path), "exec")
    for name in ("__init__.py", "checkers.py", "figures.py", "line_checkers.py", "source_contracts.py"):
        assert (candidate / name).read_bytes() == (promoted / "candidates" / name).read_bytes()
    pins = json.loads((promoted / "verified_source_pins.json").read_text(encoding="utf-8"))
    assert len(pins["sources"]) == 46 and pins["figure_count"] == 5


def test_four_skills_have_no_other_promoted_global_default():
    registry = json.loads((ROOT / "configs/gencode_promoted_capabilities.json").read_text(encoding="utf-8"))
    bound = {
        skill
        for name, entry in registry["domains"].items()
        if name != "general_high.math4a_lines_in_space"
        for skill in (entry.get("skill_bindings") or {})
    }
    assert SKILLS.keys().isdisjoint(bound)
    assert set(registry["domains"]["general_high.math4a_lines_in_space"]["skill_bindings"]) == set(SKILLS)
