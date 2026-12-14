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


from test_b4_staged_practice import _session, staged_app


def test_pascal_reference_is_available_after_request_only(staged_app):
    app, uid = staged_app
    skill = "vh_數學B4_PascalTriangle"
    client = _session(app, uid)
    for version, token in [(0, "1、3、3、1"), (1, "x^3")]:
        q = client.get("/get_next_question", query_string={
            "skill": skill, "mode": "type_rotation", "pascal_triangle_index": version,
        }).get_json()
        assert q["problem_type_id"] == "pascal_triangle_handwriting"
        assert "expected_expansion" not in q and "expected_row" not in q
        result = client.post("/check_answer", json={"skill_id": skill, "question_uid": q["question_uid"],
            "problem_type_id": q["problem_type_id"], "answer": "", "reference_only": True}).get_json()
        assert result["graded"] is False and any(token in s for s in result["reference_solution"]), result


def test_b4_chart_payload_does_not_depend_on_generated_cache_mount(staged_app):
    app, uid = staged_app
    client = _session(app, uid)
    q = client.get("/get_next_question", query_string={
        "skill": "vh_數學B4_CumulativeFrequencyTablesAndGraphs", "mode": "type_rotation",
        "component_id": "src_3830", "problem_type": "cumulative_frequency_graph_reading",
        "gen_seed": 19,
    }).get_json()
    assert q["visual_spec"] or q["image_base64"]
    assert not str(q["image_base64"]).startswith("/uploads/question_assets/generated_cache/")
