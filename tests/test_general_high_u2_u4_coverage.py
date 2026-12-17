import re
from fractions import Fraction

from skills import gh_PointDivisionFormulaOnNumberLine as division
from skills import gh_ScientificNotationAndItsOperations as science
from core.general_high_practice_policy import _profiles, _validated_routes
from core.practice_student_payload import student_question_payload


def test_scientific_operations_are_two_independent_required_multipart_routes():
    stages, _ = _validated_routes(science.SKILL_ID)
    assert "lesson_12378_evaluate_scientific_notation_expression" not in stages
    assert stages["lesson_12378_scientific_notation_multiply_subtract"] == ("basic", ("src_12378",))
    assert stages["lesson_12381_scientific_notation_divide_add"] == ("basic", ("src_12381",))
    for seed in range(20):
        for route, ops in [("src_12378", (r"\times", "-")), ("src_12381", (r"\frac", "+"))]:
            q = science.generate(seed=seed, component_id=route)
            assert q["presentation_mode"] == "multiple_inputs"
            first, second = q["question"].splitlines()[-2:]
            assert ops[0] in first and ops[1] in second


def test_weighted_order_requires_complete_order_and_drawing_sources_remain():
    stages, _ = _validated_routes(division.SKILL_ID)
    assert stages["lesson_1029_compare_weighted_number_line_points"] == ("advanced", ("src_1029", "src_12323"))
    assert {1029, 12323} <= {r["example"] for r in _profiles()[1]["reference_only"]}
    for route in ("src_1029", "src_12323"):
        for seed in range(20):
            q = division.generate(seed=seed, component_id=route)
            assert q["presentation_mode"] == "single_choice"
            stem = student_question_payload(q)["question_text"]
            assert "只評分課本第 (2) 小題的排序" in stem
            assert "第 (1) 小題可在手寫區自行標點，不自動評分" in stem
            values = {
                name: Fraction(int(denominator_coeff), int(total))
                for name, _, denominator_coeff, total in re.findall(
                    r"([PQR])=\\frac\{(\d+)a\+(\d+)b\}\{(\d+)\}", q["question"]
                )
            }
            assert len(values) == len(set(values.values())) == 3
            expected = "".join(sorted(values, key=values.__getitem__))
            assert len(q["choices"]) == 6
            assert len({c["value"] for c in q["choices"]}) == 6
            assert next(c["value"] for c in q["choices"] if c["label"] == q["correct_answer"]) == expected
