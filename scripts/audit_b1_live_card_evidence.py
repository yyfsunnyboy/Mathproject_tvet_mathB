#!/usr/bin/env python3
"""Report three B1 rollout discrepancies from a read-only SQLite snapshot.

Run against a copy exported by the site administrator:
    python scripts/audit_b1_live_card_evidence.py --db /path/to/copy.sqlite3
Only textbook source labels and curriculum placements are read; never student data.
The tool neither imports the main application nor initializes tables.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from flask import Flask

from core.b1_practice_stages import source_stage
from core.practice_type_mastery import get_skill_type_progress, normalize_type_id
from core.practice_type_rotation import get_practice_type_pool
from core.utils import get_skills_by_volume_chapter
from models import SkillCurriculum, SkillInfo, TextbookExample, db

CHAPTER = "1 坐標系與函數圖形"
FUNCTION = "vh_數學B1_FunctionConcept"
AUDIT_SKILLS = (FUNCTION, "vh_數學B1_DivisionPointCoordinates", "vh_數學B1_RemainderTheorem")


def audit(path: Path) -> dict:
    path = path.resolve(strict=True)

    def read_only_connection():
        conn = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        conn.execute("PRAGMA query_only = ON")
        return conn

    app = Flask(__name__)
    app.config.update(
        SQLALCHEMY_DATABASE_URI="sqlite://",
        SQLALCHEMY_ENGINE_OPTIONS={"creator": read_only_connection},
    )
    db.init_app(app)
    defaults = {sid: _stage_counts(sid) for sid in AUDIT_SKILLS}
    with app.app_context():
        skill = db.session.get(SkillInfo, FUNCTION)
        binding = SkillCurriculum.query.filter_by(skill_id=FUNCTION).all()
        visible_cards = [
            row for row in get_skills_by_volume_chapter("數學B1", CHAPTER, "vocational")
            if row["skill_id"] == FUNCTION
        ]
        cards = {}
        for sid in AUDIT_SKILLS:
            pools = {}
            for pt, source in get_practice_type_pool(sid).items():
                pools.setdefault(normalize_type_id(pt), []).extend(
                    int(row["textbook_example_id"]) for row in source if row.get("textbook_example_id")
                )
            examples = db.session.query(
                TextbookExample.id, TextbookExample.skill_id,
                TextbookExample.source_description, TextbookExample.problem_type,
            ).filter(TextbookExample.id.in_({i for ids in pools.values() for i in ids})).all()
            by_id = {row.id: row for row in examples}
            stages = get_skill_type_progress(0, sid)["stages"]
            cards[sid] = {
                "code_only_defaults": defaults[sid],
                "database_effective": {row["id"]: row["total"] for row in stages},
                "types": {
                    pt: {
                        "stage": stage["id"],
                        "sources": [
                            {
                                "textbook_example_id": eid,
                                "database_skill_id": by_id[eid].skill_id,
                                "source_description": by_id[eid].source_description,
                                "source_type": by_id[eid].problem_type,
                                "explicit_label": source_stage(
                                    by_id[eid].source_description, by_id[eid].problem_type
                                ),
                                "counted_as_stage_evidence": (
                                    by_id[eid].skill_id == sid and source_stage(
                                        by_id[eid].source_description, by_id[eid].problem_type
                                    ) is not None
                                ),
                            } if eid in by_id else {"textbook_example_id": eid, "source_missing": True}
                            for eid in pools.get(pt, [])
                        ],
                    }
                    for stage in stages for pt in stage["types"]
                },
            }
        return {
            "function_concept": {
                "skill_present": skill is not None,
                "active": bool(skill.is_active) if skill else None,
                "explicit_bindings": [
                    {key: getattr(row, key) for key in ("curriculum", "volume", "chapter", "section")}
                    for row in binding
                ],
                "chapter_card_visible": bool(visible_cards),
                "chapter_card_section": visible_cards[0]["section"] if visible_cards else None,
            },
            "cards": cards,
        }


def _stage_counts(skill_id: str) -> dict[str, int]:
    return {stage["id"]: stage["total"] for stage in get_skill_type_progress(0, skill_id)["stages"]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True, help="Read-only SQLite copy (no student data exported).")
    print(json.dumps(audit(parser.parse_args().db), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
