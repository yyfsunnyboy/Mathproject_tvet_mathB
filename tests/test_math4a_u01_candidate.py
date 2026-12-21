"""Math4A unit 1 isolated candidate: source binding, oracle, seeds and student entries."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile

import pytest
import sympy as sp

from agent_domains_candidate.math4a_u01_space_concepts.binding import ReviewedBinding, student_view
from agent_domains_candidate.math4a_u01_space_concepts import source_contracts as src
from agent_domains_candidate.math4a_u01_space_concepts.checkers import grade_details

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u01_verified_source/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u01_candidate_coverage.json").read_text(encoding="utf-8"))
EXPECTED_SHA = "6d9076dc45e5a4fdc48cdef031d637c020c65b29d31ed18fbad5b37800929289"

# Independent textbook oracle supplied for this unit and checked against the source.
ORACLE = {
    "ex1": {"choice": ["3", "4"]},
    "pr1": {"choice": ["3", "4"]},
    "ex2": {"p1": "是", "p2": "是", "p3": "13"},
    "pr2": {"p1": "是", "p2": "是", "p3": "7"},
    "ex3": {"p3": r"2\sqrt{6}"},
    "pr3": {"length": r"\sqrt{2}"},
    "ex4": {"p2": "121"},
    "pr4": {"choice": "3"},
    "ex5": {"length": "5"},
    "pr5": {"length": r"\sqrt{2}"},
    "ex6": {"p1": "3", "p2": "13"},
    "pr6": {"p1": "24", "p2": "25"},
    "tf1": {"tf": "○"},
    "tf2": {"tf": "○"},
    "tf3": {"tf": "○"},
    "tf4": {"tf": "×"},
    "tf5": {"tf": "○"},
    "q1": {"edges": ["BF", "DH", "EF", "FG", "GH", "HE"]},
    "q2": {"length": r"\sqrt{7}"},
    "q3": {"length": r"\sqrt{13}"},
    "q4": {"p1": "2", "p2": "30"},
    "q5": {"length": r"\sqrt{2}"},
    "q6": {"area": "13"},
    "q7": {"length": r"\sqrt{6}"},
    "q8": {"length": r"\sqrt{34}"},
    "q9": {"area": r"\sqrt{5}"},
}


@pytest.fixture(scope="module")
def binding():
    if not SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshot is local and is not committed")
    return ReviewedBinding(SNAPSHOT, expected_sha256=EXPECTED_SHA)


def test_snapshot_hash_and_all_sources(binding):
    assert sha256(SNAPSHOT.read_bytes()).hexdigest() == EXPECTED_SHA
    assert len(src.ORDER) == 27
    assert set(binding.label_keys_by_id().values()) == set(src.ORDER)
    assert sum(len(binding.row(key)["images"]) for key in src.ORDER) == 23
    assert COVERAGE["status"] == "candidate_unpublished"
    assert COVERAGE["runtime_enabled"] is False
    assert COVERAGE["human_review"] == "not_approved"


def test_seed_zero_matches_independent_oracle(binding):
    for key, expected in ORACLE.items():
        question = binding.build_local(key, 0)
        assert question["fixed_original"] is True
        assert question["question_text"].startswith(binding.row(key)["problem_text"])
        assert question["answer"] == expected, key
        verdict, _ = grade_details(question, expected)
        assert verdict is True, key
        for image, source_image in zip(question["figure_media"], binding.row(key)["images"], strict=True):
            assert image["sha256"] == source_image["sha256"]
            assert image["origin"] == "reviewed_source"


def test_independent_geometry_of_original_answers():
    assert sp.sqrt(3**2 + 4**2) == 5
    assert sp.sqrt(5**2 + 12**2) == 13
    assert sp.sqrt(3**2 + 2**2 + 6**2) == 7
    side = 6
    circumradius = side / sp.sqrt(3)
    assert sp.simplify(sp.sqrt(side**2 - circumradius**2)) == 2 * sp.sqrt(6)
    assert sp.simplify(sp.sqrt(2**2 - (sp.sqrt(2))**2)) == sp.sqrt(2)
    cosine = sp.Rational(19**2 + 19**2 - 33**2, 2 * 19 * 19)
    assert cosine == sp.Rational(-367, 722)
    assert round(float(sp.deg(sp.acos(cosine)))) == 121
    assert sp.sqrt(4**2 + 3**2) == 5
    assert sp.sqrt(2**2 - 1**2 - 1**2) == sp.sqrt(2)
    oh = sp.Rational(15 * 20, 25)
    assert sp.sqrt(oh**2 + 5**2) == 13
    assert sp.sqrt(30**2 - 18**2) == 24
    assert sp.sqrt(24**2 + 7**2) == 25
    assert sp.sqrt(4**2 - 3**2) == sp.sqrt(7)
    assert sp.simplify(sp.sqrt(5**2 - sp.Rational(6**2, 3))) == sp.sqrt(13)
    assert sp.deg(sp.atan(1 / sp.sqrt(3))) == 30
    assert 7**2 - 6**2 == 13
    assert sp.sqrt(2**2 + sp.sqrt(2)**2) == sp.sqrt(6)
    assert sp.sqrt(5**2 + 5**2 - 4**2) == sp.sqrt(34)
    # Cube edges skew to face diagonal AC, from the labeled cube.
    edges = ["AB", "BC", "CD", "DA", "EF", "FG", "GH", "HE", "AE", "BF", "CG", "DH"]
    adjacent = {"AB", "BC", "CD", "DA", "AE", "CG"}
    parallel = set()
    skew = [edge for edge in edges if edge not in adjacent and edge not in parallel]
    assert set(skew) == set(ORACLE["q1"]["edges"])


def test_q1_accepts_reverse_and_order_rejects_duplicates_and_omissions(binding):
    question = binding.build_local("q1", 0)
    assert grade_details(question, "{HE, GH, GF, FE, HD, FB}")[0] is True
    assert grade_details(question, r"\{\overline{BF},\overline{DH},\overline{EF},\overline{FG},\overline{GH},\overline{HE}\}")[0] is True
    assert grade_details(question, "{BF,DH,EF,FG,GH,HE,FB}")[0] is False
    assert grade_details(question, "{BF,DH,EF,FG,GH}")[0] is False
    assert grade_details(question, "{BF,DH,EF,FG,GH,AB}")[0] is False


def test_equivalent_wrong_and_missing_answers(binding):
    ex3 = binding.build_local("ex3", 0)
    assert grade_details(ex3, {"p3": r"\sqrt{24}"})[0] is True
    assert grade_details(ex3, {"p3": "5"})[0] is False
    missing, details = grade_details(ex3, {"p3": ""})
    assert missing is False
    assert details[0]["reason"] == "missing_part"
    assert "(1)說明H為△BCD的外心" in ex3["question_text"]
    assert "(2)說明H為△BCD的重心" in ex3["question_text"]
    assert [part["key"] for part in ex3["answer_contract"]["parts"]] == ["p3"]

    ex4 = binding.build_local("ex4", 0)
    assert grade_details(ex4, {"p2": r"121^\circ"})[0] is True
    assert "(1)說明" in ex4["question_text"]
    assert [part["key"] for part in ex4["answer_contract"]["parts"]] == ["p2"]

    ex2 = binding.build_local("ex2", 0)
    assert grade_details(ex2, {"p1": "是", "p2": "是", "p3": ""})[0] is False
    assert grade_details(ex2, {"p1": "是", "p2": "否", "p3": "13"})[0] is False
    tf4 = binding.build_local("tf4", 0)
    assert grade_details(tf4, "✗")[0] is True
    assert grade_details(tf4, "✓")[0] is False
    ex1 = binding.build_local("ex1", 0)
    assert grade_details(ex1, "(4)(3)")[0] is True
    assert grade_details(ex1, "(3)(3)(4)")[0] is False


@pytest.mark.parametrize(("response", "expected"), [
    (r"\sqrt{7}", True),
    ("√7", True),
    ("sqrt(7)", True),
    ("sqrt{7}", True),
    (r"\frac{\sqrt{28}}{2}", True),
    ("sqrt(28)/2", True),
    (r"\sqrt{8}", False),
    ("7^0*sqrt(7)", False),
    (r"7^{2}", False),
    ("sqrt(7)" + " " * 100, False),
    ("1234567", False),
    ("__import__('os')", False),
    ("sqrt(sqrt(49))", False),
    ("((((((((7))))))))", False),
])
def test_bounded_radical_input(binding, response, expected):
    question = binding.build_local("q2", 0)
    assert grade_details(question, response)[0] is expected


@pytest.mark.parametrize("response", [r"121^{\circ}", r"121^\circ", "121°", "121度", "242/2", r"\frac{242}{2}"])
def test_angle_and_fraction_keyboard_forms(binding, response):
    assert grade_details(binding.build_local("ex4", 0), {"p2": response})[0] is True


@pytest.mark.parametrize("response", [
    "{BF1,DH,EF,FG,GH,HE}",
    "{BF!,DH,EF,FG,GH,HE}",
    "{BF,DH,EF,FG,GH,HE}junk",
    "{BF,DH,EF,FG,GH,HE",
    "BF,DH,EF,FG,GH,HE,",
    "{BF,,DH,EF,FG,GH,HE}",
    ["BF?", "DH", "EF", "FG", "GH", "HE"],
    "{BFF,DH,EF,FG,GH,HE}",
])
def test_segment_set_rejects_invalid_tokens(binding, response):
    assert grade_details(binding.build_local("q1", 0), response)[0] is False


def test_segment_set_accepts_wrapped_complete_tokens(binding):
    question = binding.build_local("q1", 0)
    assert grade_details(question, r"\{\overline{BF}, \overline{DH}, 直線EF, 線段FG, GH, HE\}")[0] is True


def test_s7_keeps_original_figures_and_is_ungraded(binding):
    question = binding.build_local("pr7", 0)
    assert question["graded"] is False
    assert question["check_mode"] == "ungraded_self_study"
    assert len(question["figure_media"]) == 2
    assert question["visual_spec"]["placement"] == "stem_with_handwriting"
    assert question["question_text"].startswith(binding.row("pr7")["problem_text"])
    assert grade_details(question, "anything") == (None, [])
    assert "pr7" in COVERAGE["self_study"]


def test_chapter_positions_and_skill_ownership():
    worksheet = COVERAGE["worksheet"]
    assert len(worksheet) == 14
    assert [slot["local_key"] for slot in worksheet] == [
        "tf1", "tf2", "tf3", "tf4", "tf5", "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9",
    ]
    assert [slot["source_order"] for slot in worksheet] == list(range(14, 28))
    assert all(slot["records_skill_mastery"] is False for slot in worksheet)
    assert "gh_ComprehensiveExercises" not in COVERAGE["skills"]
    for slot in worksheet:
        assessment = COVERAGE["skills"][slot["skill"]]["assessment"]
        assert slot["mastery_type"] in assessment
        assert assessment[slot["mastery_type"]]["examples"] == [slot["example"]]
    covered = set()
    for stages in COVERAGE["skills"].values():
        for stage in ("basic", "advanced", "assessment"):
            for spec in stages[stage].values():
                covered.update(spec["examples"])
    covered.add(COVERAGE["sources"]["pr7"]["source_id"])
    assert covered == {COVERAGE["sources"][key]["source_id"] for key in src.ORDER}
    mastery = []
    for stages in COVERAGE["skills"].values():
        mastery.extend(stages["basic"])
        mastery.extend(stages["advanced"])
    assert "m4a_u01_three_view_drawing_reference" not in mastery


def _numbers(text):
    import re
    return [int(value) for value in re.findall(r"(?<![A-Za-z])\d+", text.replace("\\", ""))]


def test_variants_follow_displayed_measurements_and_keep_source_figures(binding):
    variable = [key for key in src.ORDER if key not in src.FIXED_ORIGINAL]
    for key in src.ORDER:
        texts = set()
        originals = 0
        for seed in range(40):
            question = binding.build_local(key, seed)
            texts.add(question["question_text"])
            originals += question["fixed_original"]
            assert len(question["tutor_hints"]) == 3
            assert len(question["handwriting_hints"]) == 3
            assert [item["sha256"] for item in question["figure_media"]] == [
                image["sha256"] for image in binding.row(key)["images"]
            ]
            if question["figure_media"]:
                assert question["visual_spec"]["placement"] == "stem_with_handwriting"
                assert question["visual_spec"]["handwriting_allowed"] is True
            verdict, _ = grade_details(question, question["answer"])
            if key == "pr7":
                assert verdict is None
            else:
                assert verdict is True, (key, seed, question["answer"])
            if not question["fixed_original"]:
                params = question["parameters"]
                answer = question["answer"]
                if key == "ex2":
                    cp2 = params["pb"] ** 2 + params["bc"] ** 2
                    from agent_domains_candidate.math4a_u01_space_concepts.checkers import parse_number
                    parsed = parse_number(answer["p3"])
                    assert parsed * parsed == parse_number(cp2 + params["ce"] ** 2)
                elif key == "pr2":
                    from agent_domains_candidate.math4a_u01_space_concepts.checkers import parse_number
                    parsed = parse_number(answer["p3"])
                    assert parsed * parsed == parse_number(params["ab"] ** 2 + params["bc"] ** 2 + params["cd"] ** 2)
                elif key == "ex3":
                    from agent_domains_candidate.math4a_u01_space_concepts.checkers import check_number
                    assert check_number(answer["p3"], str(sp.latex(sp.simplify(params["side"] * sp.sqrt(6) / 3))))
                    assert "(1)說明H為△BCD的外心" in question["question_text"]
                elif key == "pr3":
                    assert f"各邊長皆為{params['side']}" in question["question_text"]
                elif key == "ex5":
                    from agent_domains_candidate.math4a_u01_space_concepts.checkers import parse_number
                    parsed = parse_number(answer["length"])
                    assert parsed * parsed == parse_number(params["ac"] ** 2 + params["dc"] ** 2)
                elif key == "pr5":
                    assert params["ad"] ** 2 - params["dc"] ** 2 - params["bc"] ** 2 > 0
                elif key == "q5":
                    assert params["ad"] ** 2 - params["ab"] ** 2 - params["bc"] ** 2 > 0
                elif key == "pr6":
                    from agent_domains_candidate.math4a_u01_space_concepts.checkers import parse_number
                    first = parse_number(answer["p1"])
                    second = parse_number(answer["p2"])
                    assert first * first == parse_number(params["diameter"] ** 2 - params["chord"] ** 2)
                    assert second * second == first * first + parse_number(params["height"] ** 2)
                elif key == "q2":
                    assert params["ac"] > params["ab"]
                elif key == "q3":
                    assert params["lateral"] ** 2 > sp.Rational(params["base"] ** 2, 3)
                elif key == "q6":
                    assert int(answer["area"]) == params["ag"] ** 2 - params["af"] ** 2
                elif key == "q8":
                    assert 2 * params["oa"] > params["ab"]
        assert originals > 0, key
        if key in variable:
            assert len(texts) > 1, key
        else:
            assert len(texts) == 1, key


def test_student_view_hides_answers(binding):
    for key in src.ORDER:
        question = binding.build_local(key, 0)
        view = student_view(question)
        assert not {"answer", "correct_answer", "display_answer", "parameters"} & view.keys()
        for part in view["answer_contract"]["parts"]:
            assert "answer" not in part
        for part in question["answer_contract"]["parts"]:
            example = str(part.get("answer_format_example") or "")
            value = part["answer"]
            if isinstance(value, str) and len(value) >= 2 and part["checker"] not in {"true_false", "yes_no"}:
                assert value not in example, (key, part["key"])
