"""B4 QA report: make each graph/table appear exactly once, in a usable format."""
from fractions import Fraction

from core.b4_textbook_display import reviewed_b4_table_display


def test_reviewed_frequency_and_discount_tables():
    prefix = "題幹資料\n請根據下表作答。"
    age = "年齡（歲）\n歸類畫記\n次數（人）\n25～30\n30～35\n35～40\n40～45\n總計"
    stem, table = reviewed_b4_table_display(
        "vh_數學B4_FrequencyDistributionTableConstruction", f"{prefix}\n{age}",
    )
    assert stem == prefix and table["interaction_mode"] == "readonly"
    assert table["rows"][0] == ["25～30", "", ""]
    assert table["html"].count("<tr>") == 6 and not table["blank_cells"]

    discount = "折扣\n9折\n8折\n6折\n3折\n1折\n籤的數量（支）\n32\n10\n5\n2\n1"
    stem, table = reviewed_b4_table_display("vh_數學B4_ApplicationsOfExpectation", f"{prefix}\n{discount}")
    assert stem == prefix
    assert table["headers"] == ["折扣", "9折", "8折", "6折", "3折", "1折"]
    assert sum(map(int, table["rows"][0][1:])) == 50
    assert "expected_answer" not in str(table)
    assert reviewed_b4_table_display("unrelated", f"{prefix}\n{discount}") == (f"{prefix}\n{discount}", {})


def test_polygon_modes_each_show_closed_outline_and_distinct_count():
    from core.vocational_math_b4.services.question_router import generate_for_skill
    from math import comb

    for name, expected in [
        ("diagonal", lambda n: comb(n, 2) - n),
        ("triangle", lambda n: comb(n, 3)),
    ]:
        for seed in range(10):
            q = generate_for_skill(skill_id="vh_數學B4_CombinationApplications", seed=seed,
                                   problem_type_id=f"combination_polygon_{name}_written")
            n = q["parameters"]["n"]
            outline = q["visual_spec"]["curves"][0]["points"]
            assert len(outline) == n + 1 and outline[0] == outline[-1]
            assert Fraction(q["correct_answer"]) == expected(n)


def test_normal_distribution_chart_has_one_primary_image():
    from importlib import import_module

    module = import_module("agent_skills_v3.vh_數學B4_NormalDistributionAndEmpiricalRule")
    q = module.generate(component_id="src_3859", seed=19)
    assert q.get("image_base64")
    assert not (q.get("visual_spec") or {}).get("image_base64")
    assert not (q.get("table_data") or {}).get("image_base64")
