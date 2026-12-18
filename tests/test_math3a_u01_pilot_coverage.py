"""Validate the non-routable Math3A U01 coverage plan."""
from collections import Counter
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3

import pytest

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "configs/general_high_math3a_u01_pilot_coverage.json"
EXPECTED_ORDER = (
    2101354, 2101355, 2101356, 2101372, 2101357,  # 5 independent T/F
    2101358, 2101359, 2101373, 2101374, 2101375, 2101360, 2101376,  # basic 1-7
    2101377, 2101361, 2101378, 2101379,  # advanced 8-11
)


def test_pilot_covers_each_pinned_source_and_independent_position_without_releasing():
    from core.textbook_processor import find_general_high_source_skill_map
    from core.gencode.services.generator_problem_type_inventory import normalize_problem_type_id

    p = json.loads(PLAN.read_text(encoding="utf8"))
    assert p["status"] == "planned_not_released"
    scope = tuple(p[k] for k in ("curriculum", "volume", "chapter"))
    assert scope == ("general", "數學3A", "單元1 弧度量")
    source_map = find_general_high_source_skill_map(*scope)["titles"]
    ids = {int(k): v for k, v in p["sources"].items()}
    assert set(ids) == set(range(2101343, 2101380))
    assert {r["source_label"].split(" [", 1)[0]:r["skill"] for r in ids.values()} == source_map
    for src in ids.values():
        assert len(bytes.fromhex(src["stem_sha256"])) == 32
    learning = []
    for skill, stages in p["learning"].items():
        for stage, groups in stages.items():
            assert stage in ("basic", "advanced")
            for group in groups.values():
                assert group and all(ids[i]["skill"] == skill for i in group)
                assert all("source_type=chapter_exercise" not in ids[i]["source_label"] for i in group)
                learning.extend(group)
    w = p["worksheet"]
    assert tuple(x["source_id"] for x in w) == EXPECTED_ORDER
    assert [x["position"] for x in w] == list(range(1, 17))
    assert [x["format"] for x in w] == ["standalone_true_false"] * 5 + ["preserve_textbook_response"] * 11
    masteries = [x["mastery_id"] for x in w]
    assert len(set(masteries)) == 16 and all(normalize_problem_type_id(m) == m for m in masteries)
    assert Counter(learning + list(EXPECTED_ORDER)) == Counter(ids.keys())
    for bridge in p["prerequisite_bridges"]:
        assert bridge["target_source_id"] in EXPECTED_ORDER
        assert bridge["status"] == "needed_before_assessment_release"
        assert set(bridge["related_learning_ids"]) <= set(learning)
    assert {x["bridge"] for x in p["prerequisite_bridges"]} >= {
        "annular_sector", "minor_circular_segment", "rotation_height",
    }
    assert [(d["source_id"], d["requires_source_id"]) for d in p["dependencies"]] == [(2101369, 2101364)]
    released = json.loads((ROOT / "configs/general_high_stage_preview.json").read_text(encoding="utf8"))
    assert all(x["volume"] != p["volume"] or x["unit"] != p["chapter"] for x in released["units"])


def test_immutable_source_snapshot_matches_manifest():
    db_name = os.environ.get("MATH3A_U01_SOURCE_DB")
    if not db_name:
        pytest.skip("Provide the Stage 1 source DB for an exact read-only snapshot check.")
    p = json.loads(PLAN.read_text(encoding="utf8"))
    scope = tuple(p[k] for k in ("curriculum", "volume", "chapter"))
    with closing(sqlite3.connect(Path(db_name).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        rows = {str(i): dict(source_label=label, skill=owner,
                             stem_sha256=hashlib.sha256(stem.encode()).hexdigest())
                for i, label, owner, stem in db.execute(
                    "select id,source_description,skill_id,problem_text from textbook_examples "
                    "where source_curriculum=? and source_volume=? and source_chapter=?", scope)}
    assert p["sources"] == rows
