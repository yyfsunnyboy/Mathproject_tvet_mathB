"""Coverage plan for unpublished Math 3A Unit 3 candidates."""
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "configs/general_high_math3a_u03_pilot_coverage.json"
SNAP = ROOT / "instance/u03_verified_source/verified-stage1.json"
WORKSHEET = (
    2101437, 2101426, 2101460, 2101449, 2101438,
    2101439, 2101427, 2101440, 2101441, 2101450,
    2101442, 2101461, 2101462, 2101451,
    2101428, 2101443, 2101452, 2101453,
)


def test_coverage_matches_snapshot_and_keeps_eighteen_assessment_slots():
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    snap = json.loads(SNAP.read_text(encoding="utf-8"))
    assert plan["status"] == "planned_not_released"
    assert (plan["curriculum"], plan["volume"], plan["chapter"]) == (
        "general", "數學3A", "單元3 三角的和差角公式")
    rows = {row["id"]: row for row in snap["rows"]}
    assert set(rows) == {int(k) for k in plan["sources"]}
    assert len(rows) == 43
    assert Counter(row["skill_id"] for row in rows.values()) == plan["counts"]["skills"]
    assert sum(len(row["images"]) for row in rows.values()) == 10
    for sid, pin in plan["sources"].items():
        row = rows[int(sid)]
        assert pin["source_label"] == row["source_label"]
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
    assert len(learning) == 25
    worksheet = plan["worksheet"]
    assert tuple(item["source_id"] for item in worksheet) == WORKSHEET
    assert [item["position"] for item in worksheet] == list(range(1, 19))
    assert [item["format"] for item in worksheet[:5]] == ["standalone_true_false"] * 5
    assert len({item["mastery_id"] for item in worksheet}) == 18
    assert Counter(learning + list(WORKSHEET)) == Counter(rows.keys())
    assert plan["learning_group_counts"] == {
        "gh_SineAndCosineSumAndDifferenceFormulas": {"basic": 2, "advanced": 2},
        "gh_TangentSumAndDifferenceFormulas": {"basic": 1, "advanced": 3},
        "gh_DoubleAngleFormulas": {"basic": 1, "advanced": 4},
        "gh_HalfAngleFormulas": {"basic": 1, "advanced": 3},
    }
    assert plan["chapter_behavior"]["total_score"] is False
    assert plan["chapter_behavior"]["skill_mastery"] is False
    assert set(map(int, plan["original_figure_exceptions"])) == {
        2101431, 2101445, 2101447, 2101456, 2101459, 2101442, 2101461, 2101451, 2101428, 2101452}
    assert 2101448 in plan["learning"]["gh_DoubleAngleFormulas"]["advanced"]["independent_triple_angle_sine"]


def test_independent_practices_and_distinct_methods_stay_separate():
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    assert plan["sources"]["2101448"]["linked_example"] is None
    assert plan["sources"]["2101459"]["linked_example"] is None
    types = {
        sid: kind
        for stages in plan["learning"].values()
        for groups in stages.values()
        for kind, members in groups.items()
        for sid in members
    }
    assert types[2101445] != types[2101447]
    assert types[2101448] != types[2101432]
    assert types[2101455] != types[2101458]
    assert types[2101431] != types[2101459]
    assert types[2101420] != types[2101421]
