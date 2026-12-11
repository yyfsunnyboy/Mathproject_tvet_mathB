"""Preview B1 3-3 item 4690 reassignment, or rehearse it on a NEW SQLite copy.

No command mode writes to the source database. This does not promote or publish.
"""
from __future__ import annotations

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

OLD = "vh_數學B1_RationalEquation"
NEW = "vh_數學B1_RationalExpressionArithmeticOperations"
NEW_TYPE = "rational_expression_arithmetic_coefficient_identity"


def _validated_state(conn: sqlite3.Connection) -> dict:
    row = conn.execute(
        "SELECT skill_id, source_curriculum, source_volume, source_chapter, source_section "
        "FROM textbook_examples WHERE id = 4690"
    ).fetchone()
    if not row:
        raise ValueError("B1 3-3 source item 4690 is missing")
    skill, curriculum, volume, chapter, section = row
    if not (
        skill in {OLD, NEW}
        and curriculum == "vocational"
        and volume in {"B1", "數學B1"}
        and str(chapter).strip().startswith("3")
        and str(section).strip().startswith("3-3")
    ):
        raise ValueError("item 4690 is outside the expected 技高 B1 3-3 scope")
    if conn.execute("SELECT 1 FROM skills_info WHERE skill_id = ?", (NEW,)).fetchone() is None:
        raise ValueError("destination skill is missing")
    tracker = conn.execute(
        "SELECT skill_id, component_id, gencode_status FROM gencode_component_tracker "
        "WHERE textbook_example_id = 4690"
    ).fetchone()
    if tracker and (tracker[0] not in {OLD, NEW} or tracker[1] != "src_4690"):
        raise ValueError("source tracker is inconsistent with the expected component")
    conflict = conn.execute(
        "SELECT 1 FROM gencode_component_tracker WHERE skill_id = ? AND component_id = ? "
        "AND textbook_example_id <> 4690",
        (NEW, "src_4690"),
    ).fetchone()
    if conflict:
        raise ValueError("destination tracker key already belongs to another item")
    return {"example_id": 4690, "old_skill_id": skill, "target_skill_id": NEW,
            "target_problem_type_id": NEW_TYPE, "tracker_present": bool(tracker)}


def rehearse(source_db: Path, new_copy: Path | None = None) -> dict:
    source_db = source_db.resolve(strict=True)
    with closing(sqlite3.connect(source_db.as_uri() + "?mode=ro", uri=True)) as source:
        report = _validated_state(source)
        if new_copy is None:
            return {**report, "status": "preview_only"}
        new_copy = new_copy.resolve()
        if new_copy == source_db:
            raise ValueError("the rehearsal destination must not be the source database")
        # Exclusive creation: cannot overwrite any DB or prior rehearsal.
        with new_copy.open("xb"):
            pass
        try:
            with closing(sqlite3.connect(new_copy)) as staging:
                source.backup(staging)
                with staging:
                    staging.execute("PRAGMA foreign_keys = ON")
                    _validated_state(staging)
                    staging.execute("UPDATE textbook_examples SET skill_id = ? WHERE id = 4690", (NEW,))
                    staging.execute(
                        "UPDATE gencode_component_tracker SET skill_id = ?, gencode_status = 'needs_human_review', "
                        "gencode_error_log = ?, updated_at = datetime('now', 'localtime') "
                        "WHERE textbook_example_id = 4690",
                        (NEW, "B1 3-3 candidate rebind; regenerate induced spec and reverify before publish."),
                    )
                    if _validated_state(staging)["old_skill_id"] != NEW:
                        raise ValueError("rehearsal did not bind the intended skill")
        except BaseException:
            new_copy.unlink(missing_ok=True)
            raise
    return {**report, "status": "rehearsed_on_copy", "publishing_pending": True}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, help="source SQLite database; always read-only")
    parser.add_argument("--rehearsal-copy", type=Path, help="optional NEW SQLite copy to write")
    args = parser.parse_args()
    print(json.dumps(rehearse(args.database, args.rehearsal_copy), ensure_ascii=False))


if __name__ == "__main__":
    main()
