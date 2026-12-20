"""Coverage plan for unpublished Math 3A Unit 2 candidates."""
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "configs/general_high_math3a_u02_pilot_coverage.json"
SNAP = ROOT / "instance/u02_verified_source/verified-stage1.json"
WORKSHEET = (
    2101403, 2101404, 2101405, 2101406, 2101418,
    2101407, 2101408, 2101409, 2101410, 2101411, 2101412, 2101413, 2101414,
    2101415, 2101416, 2101419, 2101417,
)


def test_coverage_matches_snapshot_and_keeps_seventeen_assessment_slots():
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    snap = json.loads(SNAP.read_text(encoding="utf-8"))
    assert plan["status"] == "planned_not_released"
    assert (plan["curriculum"], plan["volume"], plan["chapter"]) == (
        "general", "數學3A", "單元2 三角函數的圖形")
    rows = {row["id"]: row for row in snap["rows"]}
    assert set(rows) == {int(k) for k in plan["sources"]}
    assert len(rows) == 40
    assert Counter(row["skill_id"] for row in rows.values()) == {
        "gh_SineAndCosineFunctionGraphs": 37, "gh_TangentFunctionGraph": 3}
    assert {row["source_label"] for row in rows.values() if row["skill_id"] == "gh_TangentFunctionGraph"} == {
        "隨堂練習13", "2習題 觀念澄清5", "2習題 進階題11"}
    for sid, pin in plan["sources"].items():
        row = rows[int(sid)]
        assert pin["source_label"] == row["source_description"]
        assert pin["skill"] == row["skill_id"]
        assert pin["linked_example"] == row["linked_example"]
        assert pin["source_order"] == row["source_order"]
    learning = []
    for skill, stages in plan["learning"].items():
        for stage, groups in stages.items():
            assert stage in ("basic", "advanced")
            for members in groups.values():
                assert members and all(rows[i]["skill_id"] == skill for i in members)
                assert all(rows[i]["problem_type"] in {"textbook_example", "in_class_practice"} for i in members)
                learning.extend(members)
    worksheet = plan["worksheet"]
    assert tuple(item["source_id"] for item in worksheet) == WORKSHEET
    assert [item["position"] for item in worksheet] == list(range(1, 18))
    assert [item["format"] for item in worksheet] == ["standalone_true_false"] * 5 + ["preserve_textbook_response"] * 12
    assert len({item["mastery_id"] for item in worksheet}) == 17
    assert Counter(learning + list(WORKSHEET)) == Counter(rows.keys())
    assert plan["counts"]["learning_groups_sine"] == {"basic": 8, "advanced": 11}
    assert plan["counts"]["learning_groups_tangent"] == {"basic": 0, "advanced": 1}
    assert 2101414 in WORKSHEET
    assert set(plan["drawing_original_fallback"]) == {2101380, 2101391, 2101383, 2101394, 2101386, 2101397, 2101399}
    released = json.loads((ROOT / "configs/general_high_stage_preview.json").read_text(encoding="utf-8"))
    assert all(unit.get("volume") != plan["volume"] or unit.get("unit") != plan["chapter"]
               for unit in released.get("units", []))

def test_distinct_reading_and_transformation_forms_do_not_share_mastery():
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    groups = plan["learning"]["gh_SineAndCosineFunctionGraphs"]
    types = {sid: kind for stage in groups.values() for kind, members in stage.items()
             for sid in members}
    for pair in [(2101388, 2101400), (2101382, 2101393),
                 (2101385, 2101396), (2101386, 2101397)]:
        left, right = pair
        assert types[left] != types[right]
