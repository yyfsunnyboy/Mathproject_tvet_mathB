"""Source-bound Math4A unit 10 matrix-application candidate checks."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path

import pytest

from agent_domains_candidate.math4a_u10_matrix_applications import source_contracts as src
from agent_domains_candidate.math4a_u10_matrix_applications.algebra import parse_matrix_text, parse_number
from agent_domains_candidate.math4a_u10_matrix_applications.binding import (
    FIGURE_HASHES, ReviewedBinding, student_view,
)
from agent_domains_candidate.math4a_u10_matrix_applications.checkers import grade_details

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u10_verified_source/verified-stage1.json"
EXPECTED_SHA = "ddfb4dc435668a5218878f7984fcbe8c1e3f3e8aab942c0cc3cd562fff85ca52"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u10_candidate_coverage.json").read_text(encoding="utf-8"))
SKILLS = {
    "gh_LinearTransformationsOnAPlane": 8,
    "gh_ImportantLinearTransformations": 16,
    "gh_AreaRatioOfLinearTransformations": 4,
    "gh_TransitionMatrices": 9,
}
ORDER = [
    2102085, 2102088, 2102086, 2102089, 2102087, 2102090,
    2102094, 2102099, 2102095, 2102100, 2102096, 2102101, 2102097, 2102102, 2102098,
    2102109, 2102110, 2102113, 2102114, 2102116, 2102115, 2102117,
    2102103, 2102104, 2102111, 2102118,
    2102091, 2102092, 2102105, 2102106, 2102112, 2102119, 2102120,
    2102093, 2102107, 2102108, 2102121,
]
FIXED = {"pr4", "pr5", "pr6", "q10"}


def cells(prefix, matrix):
    return {
        f"{prefix}_r{i + 1}_c{j + 1}": str(value)
        for i, row in enumerate(matrix)
        for j, value in enumerate(row)
    }


ORACLE = {
    "ex1": {"Pp_x": "-1", "Pp_y": "0", "Q_x": "3", "Q_y": "-2"},
    "pr1": {"Pp_x": "3", "Pp_y": "7", "Q_x": "5", "Q_y": "-7"},
    "ex4": {
        "Pp_x": "12", "Pp_y": "2", "Qp_x": "-12", "Qp_y": "2",
        "Rp_x": "-12", "Rp_y": "-2", "Sp_x": "12", "Sp_y": "-2", "area": "96",
    },
    "ex8": {"area": "2"},
    "ex9": {"area": "7"},
    "pr8": {"area": "48"},
    "ex2": cells("A", [[2, -3], [3, 1]]),
    "pr2": cells("A", [[-1, 2], [1, 3]]),
    "ex3": {"up_x": "8", "up_y": "-3"},
    "pr3": {"u_x": "-3", "u_y": "2"},
    "pr4": {"ratio": "3:1"},
    "ex5": {
        "Q1_x": "2 - sqrt(3)", "Q1_y": "1 + 2sqrt(3)",
        "Q2_x": "2 + sqrt(3)", "Q2_y": "1 - 2sqrt(3)",
    },
    "pr5": {"B_x": "sqrt(2)", "B_y": "3sqrt(2)", "C_x": "2", "C_y": "-4"},
    "ex6": {"Q_x": "3", "Q_y": "7"},
    "pr6": {"R_x": "9", "R_y": "6", "Q_x": "11", "Q_y": "3"},
    "ex7": {"Pp_x": "-2 + sqrt(3)", "Pp_y": "1 + 2sqrt(3)"},
    "pr7": {"Pp_x": "-2", "Pp_y": "-4"},
    "ex10": {"y1_city": "69%", "y1_suburb": "31%", "y2_city": "68.3%", "y2_suburb": "31.7%"},
    "ex11": {**cells("A", [["4/5", "2/5"], ["1/5", "3/5"]]), "step1": "70%", "step2": "68%"},
    "pr9": {
        **cells("A", [["17/20", "7/20"], ["3/20", "13/20"]]),
        "step1": "60%", "step2": "65%",
    },
    "ex12": {
        "initial": "②",
        **cells("A", [["1/3", "2/3"], ["2/3", "1/3"]]),
        "k": "1/2",
    },
    "pr10": {"stable": "40%"},
    "tf1": {"statement": "×"},
    "tf2": {"statement": "○"},
    "tf3": {"statement": "○"},
    "tf4": {"statement": "×"},
    "q1": {"Pp_x": "8", "Pp_y": "-3", "Q_x": "2", "Q_y": "3"},
    "q2": cells("A", [[1, 2], [3, 4]]),
    "q3": {
        "s_x": "12", "s_y": "12",
        "r_x": "-2 + 3sqrt(3)", "r_y": "3 + 2sqrt(3)",
        "m_x": "3 - 2sqrt(3)", "m_y": "-2 - 3sqrt(3)",
        "h_x": "8", "h_y": "4",
    },
    "q4": {"angle": "45"},
    "q5": {"area": "24"},
    "q6": {**cells("A", [["1/10", "2/5"], ["9/10", "3/5"]]), "step1": "60%", "step2": "72%"},
    "q7": {"stable": "25%"},
    "q8": {"a": "14"},
    "q9": {"equation": "(x+1)^2+(y-sqrt(3))^2=4"},
    "q10": {"Q_x": "-1 + sqrt(3)", "Q_y": "1 + sqrt(3)"},
    "q11": {
        **cells("A", [["3/4", "1/2"], ["1/4", "1/2"]]),
        "a2": "195", "stable": "200",
    },
}


@pytest.fixture(scope="module")
def binding():
    if not SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshot is local and is not committed")
    return ReviewedBinding(SNAPSHOT, expected_sha256=EXPECTED_SHA)


def _answer(question):
    return {part["key"]: part["answer"] for part in question["answer_contract"]["parts"] if part.get("scored", True)}


def _grade(question, answer):
    return grade_details(question, answer)[0]


def test_snapshot_hash_scope_skill_counts_and_figures(binding):
    assert sha256(SNAPSHOT.read_bytes()).hexdigest() == EXPECTED_SHA
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert (snapshot["curriculum"], snapshot["volume"], snapshot["chapter"], snapshot["section"]) == (
        "general", "數學4A", "單元10 矩陣的應用", "10.矩陣的應用")
    assert len(src.ORDER) == len(snapshot["rows"]) == 37
    assert [binding.row(key)["id"] for key in src.ORDER] == ORDER
    for name, digest in FIGURE_HASHES.items():
        assert sha256((SNAPSHOT.parent / name).read_bytes()).hexdigest() == digest
    counts = {}
    for key in src.ORDER:
        skill = COVERAGE["sources"][key]["skill_id"]
        counts[skill] = counts.get(skill, 0) + 1
    assert counts == SKILLS
    assert len([key for key in src.ORDER if key.startswith("ex")]) == 12
    assert len([key for key in src.ORDER if key.startswith("pr")]) == 10
    assert len([key for key in src.ORDER if key.startswith("tf")]) == 4
    assert len([key for key in src.ORDER if key.startswith("q")]) == 11
    assert [slot["example"] for slot in COVERAGE["worksheet"]] == ORDER[22:]
    assert len(COVERAGE["worksheet"]) == 15
    assert all(slot.get("records_skill_mastery") is False for slot in COVERAGE["worksheet"])
    assert "綜合習題" not in json.dumps(COVERAGE, ensure_ascii=False)
    operations = {pin["operation"] for pin in COVERAGE["sources"].values()}
    assert len(operations) == 35
    assert all(operation.startswith("m4a_u10_") for operation in operations)
    for key in ("ex1", "ex3", "pr3", "ex2", "ex4", "ex7", "ex8", "ex9", "ex10", "ex12", "pr10"):
        assert COVERAGE["sources"][key]["operation"]
    assert len({COVERAGE["sources"][key]["operation"] for key in ("ex1", "ex3", "pr3", "ex2")}) == 4


def test_original_questions_match_reviewed_answers(binding):
    for key in src.ORDER:
        question = binding.build_local(key, 0)
        assert question["question_text"].strip()
        assert _grade(question, _answer(question)) is True, key
        assert _grade(question, "not an answer") is False, key
        assert len(question["tutor_hints"]) == 3
        expected = ORACLE.get(key)
        if expected:
            answer = _answer(question)
            submitted = dict(answer)
            submitted.update(expected)
            assert set(expected) <= set(answer), (key, set(expected) - set(answer))
            assert _grade(question, submitted) is True, (key, answer)
        view = student_view(question)
        assert {"answer", "correct_answer", "display_answer", "generation_details", "reference_solution"}.isdisjoint(view)
        for part in view["answer_contract"]["parts"]:
            assert "answer" not in part, (key, part)


def test_forty_seeds_generate_and_grade_for_every_source(binding):
    for key in src.ORDER:
        texts = set()
        for seed in range(40):
            question = binding.build_local(key, seed)
            answer = _answer(question)
            assert _grade(question, answer) is True, (key, seed, answer)
            wrong = {name: "99999" for name in answer}
            assert _grade(question, wrong) is False, (key, seed)
            missing = dict(answer)
            missing[next(iter(answer))] = ""
            verdict, details = grade_details(question, missing)
            assert verdict is False, (key, seed)
            assert any(item["reason"] == "missing_part" for item in details), (key, seed, details)
            assert _grade(question, {}) is False
            texts.add(question["question_text"])
            for part in question["answer_contract"]["parts"]:
                if part.get("role") == "matrix_cell":
                    assert {"matrix_group", "matrix_rows", "matrix_cols", "matrix_row", "matrix_col"} <= set(part)
                if part.get("checker") == "matrix_cell" and key in {
                    "ex11", "pr9", "ex12", "q6", "q11",
                }:
                    value = parse_number(part["answer"])
                    assert value.is_rational() and 0 <= value.c[0] <= 1
        if key in FIXED:
            assert len(texts) == 1, key
            assert binding.build_local(key, 0)["fixed_original"] is True
            assert binding.build_local(key, 0)["generator_mode"] == "original_fallback"
            assert binding.build_local(key, 0)["variation_available"] is False
        else:
            assert len(texts) > 1, key


def test_fixed_figures_match_original_coordinates(binding):
    expected = {
        "pr4": "9eff5b1985169c230108858a2baef28f5f3fee14ea5fd299857fc1a1227a538d",
        "pr5": "f0f0bbbd6c3f0b079f07c151b6631685d4feb2aabadd539d176ea370327a6512",
        "pr6": "56b79a4d06494d9d347cfb2301477881063ac08ef5aa2bd48f5309e478b22d73",
        "q10": "15007d7ffcc3cc1b19132c730e0053052d096c1bcf3170080cec3c84e89d00b0",
    }
    for seed in range(40):
        for key, digest in expected.items():
            question = binding.build_local(key, seed)
            media = question["figure_media"]
            assert len(media) == 1
            assert media[0]["sha256"] == digest
            assert sha256(b64decode(media[0]["url"].split(",", 1)[1])).hexdigest() == digest
            spec = question["visual_spec"]
            assert spec["usage"] == "practice_scratchpad_background"
            assert spec["placement"] == "stem_with_handwriting"
            assert spec["handwriting_allowed"] is True
            assert spec["background_separate_from_ink"] is True
            assert question["question_text"] == binding.build_local(key, 0)["question_text"]
            assert _answer(question) == _answer(binding.build_local(key, 0))
        for key in src.ORDER:
            if key not in FIXED:
                assert binding.build_local(key, seed)["figure_media"] == []
    pr4 = binding.build_local("pr4", 0)
    assert [part["key"] for part in pr4["answer_contract"]["parts"]] == ["ratio"]
    assert pr4["drawing_auto_graded"] is False
    assert pr4["generation_details"]["drawing_part"] == {"part": "(1)", "auto_graded": False, "ai_check": False}
    assert "作圖不自動評分" in pr4["question_text"]
    assert r"P\left ( { 3,\ 0 } \right )" in pr4["question_text"]
    assert _grade(pr4, {"ratio": "6:2"}) is True
    assert _grade(pr4, {"ratio": "1:3"}) is False
    assert _answer(binding.build_local("pr5", 0)) == {
        "B_x": "sqrt(2)", "B_y": "3sqrt(2)", "C_x": "2", "C_y": "-4",
    }
    assert _answer(binding.build_local("pr6", 0)) == {"R_x": "9", "R_y": "6", "Q_x": "11", "Q_y": "3"}
    q10 = binding.build_local("q10", 0)
    assert _answer(q10) == {"Q_x": "-1 + sqrt(3)", "Q_y": "1 + sqrt(3)"}
    assert float(parse_number("-1 + sqrt(3)")) > 0 and float(parse_number("1 + sqrt(3)")) > 0


def test_two_solutions_transition_orientation_and_equivalent_forms(binding):
    ex5 = binding.build_local("ex5", 0)
    assert all(part.get("solution_set") == "Q" for part in ex5["answer_contract"]["parts"])
    swapped = {
        "Q1_x": "2 + sqrt(3)", "Q1_y": "1 - 2sqrt(3)",
        "Q2_x": "2 - sqrt(3)", "Q2_y": "1 + 2sqrt(3)",
    }
    assert _grade(ex5, swapped) is True
    reversed_pair = {
        "Q1_x": "1 + 2sqrt(3)", "Q1_y": "2 - sqrt(3)",
        "Q2_x": "2 + sqrt(3)", "Q2_y": "1 - 2sqrt(3)",
    }
    assert _grade(ex5, reversed_pair) is False
    assert _grade(ex5, {
        "Q1_x": "2 - sqrt(3)", "Q1_y": "1 + 2sqrt(3)",
        "Q2_x": "2 - sqrt(3)", "Q2_y": "1 + 2sqrt(3)",
    }) is False
    assert _grade(ex5, {"Q1_x": "2-\\sqrt{3}", "Q1_y": "1+2\\sqrt{3}",
                        "Q2_x": "2+\\sqrt{3}", "Q2_y": "1-2\\sqrt{3}"}) is True

    for seed in range(40):
        question = binding.build_local("ex6", seed)
        answer = _answer(question)
        assert float(parse_number(answer["Q_x"])) > 0
        assert float(parse_number(answer["Q_y"])) > 0

    ex10 = binding.build_local("ex10", 0)
    assert "0.9&0.2" in ex10["question_text"].replace(" ", "")
    assert "0.1&0.8" in ex10["question_text"].replace(" ", "")
    assert _grade(ex10, {"y1_city": "0.69", "y1_suburb": "31/100", "y2_city": "683/1000", "y2_suburb": "31.7％"}) is True

    pr9 = binding.build_local("pr9", 0)
    transposed = {
        **cells("A", [["17/20", "3/20"], ["7/20", "13/20"]]),
        "step1": "60%", "step2": "65%",
    }
    assert _grade(pr9, transposed) is False
    assert "欄代表本期" in pr9["tutor_hints"][0]

    q11 = binding.build_local("q11", 0)
    assert "先將甲瓶" in q11["question_text"]
    assert q11["question_text"].index("先將甲瓶") < q11["question_text"].index("再將乙瓶")
    assert _grade(q11, {"A": "[[3/4,1/2],[1/4,1/2]]", "a2": "195", "stable": "200"}) is True
    assert _grade(q11, {"A": "[[3/4,1/4],[1/2,1/2]]", "a2": "195", "stable": "200"}) is False

    ex12 = binding.build_local("ex12", 0)
    keys = [part["key"] for part in ex12["answer_contract"]["parts"]]
    assert keys[0] == "initial" and keys[-1] == "k"
    assert {key for key in keys if key.startswith("A_")} == {"A_r1_c1", "A_r1_c2", "A_r2_c1", "A_r2_c2"}
    choice = next(part for part in ex12["answer_contract"]["parts"] if part["key"] == "initial")
    assert choice["checker"] == "single_choice"
    assert [item["label"] for item in choice["choices"]] == ["①", "②", "③", "④"]
    assert len(binding.build_local("pr10", 0)["answer_contract"]["parts"]) == 1
    assert _grade(binding.build_local("pr10", 0), {"stable": "2/5"}) is True
    assert _grade(binding.build_local("pr10", 0), {"stable": "0.4"}) is True

    q3 = binding.build_local("q3", 0)
    assert len(q3["answer_contract"]["parts"]) == 8
    assert {part["key"][0] for part in q3["answer_contract"]["parts"]} == {"s", "r", "m", "h"}

    q4 = binding.build_local("q4", 0)
    assert _grade(q4, {"angle": "45°"}) is True
    assert _grade(q4, {"angle": "-45"}) is False
    assert _grade(q4, {"angle": "315"}) is False

    q9 = binding.build_local("q9", 0)
    for equivalent in (
        "(x+1)^2+(y-sqrt(3))^2=4",
        r"\left(x+1\right)^2+\left(y-\sqrt{3}\right)^2=4",
        "x^2+2x+y^2-2sqrt(3)y=0",
        "2(x+1)^2+2(y-sqrt(3))^2=8",
    ):
        assert _grade(q9, {"equation": equivalent}) is True, equivalent
    for wrong in (
        "(x-1)^2+(y+sqrt(3))^2=4",
        "(x+1)^2+(y-sqrt(3))^2=2",
        "(x+1)^2+(y-sqrt(3))^2",
        "(x+1)^2+(y+sqrt(3))^2=4",
    ):
        assert _grade(q9, {"equation": wrong}) is False, wrong


def test_variant_matrices_stay_invertible_and_transition_columns_sum_to_one(binding):
    for seed in range(40):
        for key in ("ex1", "pr1", "pr3", "q1"):
            question = binding.build_local(key, seed)
            matrices = [
                parse_matrix_text(r"\begin{array}" + block.split(r"\end{array}")[0] + r"\end{array}")
                for block in question["question_text"].split(r"\begin{array}")[1:]
            ]
            assert matrices, key
            matrix = matrices[0]
            determinant = matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]
            assert not determinant.is_zero(), (key, seed)
        for key in ("ex2", "pr2", "q2"):
            question = binding.build_local(key, seed)
            assert _grade(question, _answer(question)) is True
        for key in ("ex11", "pr9", "ex12", "q6", "q11"):
            answer = _answer(binding.build_local(key, seed))
            for column in (1, 2):
                total = parse_number(answer[f"A_r1_c{column}"]) + parse_number(answer[f"A_r2_c{column}"])
                assert total == parse_number("1"), (key, seed, column)
        for key in ("ex9", "pr8", "q5", "ex8", "ex4"):
            answer = _answer(binding.build_local(key, seed))
            area = next(value for name, value in answer.items() if "area" in name or name == "area")
            assert float(parse_number(area)) > 0, (key, seed)


def test_chapter_order_and_regeneration_of_one_position(binding):
    chapter = binding.chapter([0] * 15)
    assert [question["textbook_example_id"] for question in chapter] == ORDER[22:]
    assert [_answer(question)["statement"] for question in chapter[:4]] == ["×", "○", "○", "×"]
    assert all(question["records_skill_mastery"] is False for question in chapter)
    assert all(question["assessment_total_score"] is False for question in chapter)
    regenerated = binding.regenerate_chapter_item(chapter, 6, 5)
    for index in range(15):
        assert regenerated[index]["textbook_example_id"] == chapter[index]["textbook_example_id"]
        if index != 6:
            assert regenerated[index]["question_text"] == chapter[index]["question_text"]
    assert regenerated[6]["question_text"] != chapter[6]["question_text"]
    fixed = binding.regenerate_chapter_item(chapter, 13, 9)
    assert fixed[13]["textbook_example_id"] == 2102108
    assert fixed[13]["question_text"] == chapter[13]["question_text"]


def test_hints_do_not_contain_the_displayed_answer(binding):
    for key in src.ORDER:
        for seed in range(40):
            question = binding.build_local(key, seed)
            display = str(question.get("display_answer") or "")
            for hint in question["tutor_hints"]:
                if len(display) > 3:
                    assert display not in hint, (key, seed)
            assert len(question["handwriting_hints"]) == 3
    q3 = binding.build_local("q3", 0)
    assert "面積" not in "".join(q3["tutor_hints"])
    assert "推移" in "".join(q3["tutor_hints"])
