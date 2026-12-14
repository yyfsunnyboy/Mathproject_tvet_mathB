"""Read the optional B4 textbook catalog pointer without changing legacy installs.

The versioned bank applies to new original-question selection only. Existing
explicit question IDs remain addressable for historical links; Generator IDs and
mastery namespaces stay independent of source provenance.
"""
from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from sqlalchemy import text


def active_b4_textbook_ids(session: Any) -> frozenset[int] | None:
    """None means not configured; an incomplete active catalog fails closed."""
    names = {
        row[0] for row in session.execute(text(
            "SELECT name FROM sqlite_master WHERE type='table' "
            "AND name IN ('b4_textbook_catalog_versions','b4_textbook_catalog_members')"
        ))
    }
    if "b4_textbook_catalog_versions" not in names:
        return None
    active = session.execute(text(
        "SELECT version, expected_rows FROM b4_textbook_catalog_versions "
        "WHERE curriculum='vocational' AND volume='數學B4' AND active=1"
    )).all()
    if not active:
        return None
    if len(active) != 1 or "b4_textbook_catalog_members" not in names:
        return frozenset()
    version, expected = active[0]
    rows = frozenset(
        int(row[0]) for row in session.execute(
            text("SELECT t.id FROM b4_textbook_catalog_members AS m "
                 "JOIN textbook_examples AS t ON t.id=m.textbook_example_id "
                 "WHERE m.version=:version AND t.source_curriculum='vocational' AND t.source_volume='數學B4'"),
            {"version": version},
        )
    )
    if not isinstance(expected, int) or expected <= 0 or len(rows) != expected:
        return frozenset()
    return rows


def is_reviewed_b4_catalog_row(session: Any, row_id: int) -> bool:
    if not session.execute(text(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='b4_textbook_catalog_members'"
    )).first():
        return False
    return session.execute(text(
        "SELECT 1 FROM b4_textbook_catalog_members WHERE textbook_example_id=:row_id"
    ), {"row_id": row_id}).first() is not None


def filter_active_b4_textbook_rows(
    session: Any, skill_id: str, rows: Iterable[Any], *, include_reviewed: bool = True,
) -> list[Any]:
    """Filter ordinary B4 textbook rotation, not explicit historical requests."""
    if not str(skill_id).startswith("vh_數學B4_"):
        return list(rows)
    active = active_b4_textbook_ids(session) if include_reviewed else None
    staged: frozenset[int] = frozenset()
    if active is None and session.execute(text(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='b4_textbook_catalog_members'"
    )).first():
        staged = frozenset(int(r[0]) for r in session.execute(text(
            "SELECT textbook_example_id FROM b4_textbook_catalog_members"
        )))
    return [row for row in rows if (
        getattr(row, "source_curriculum", "") == "vocational"
        and getattr(row, "source_volume", "") == "數學B4"
        and (getattr(row, "id", None) not in staged if active is None else getattr(row, "id", None) in active)
    )]

def stage_reviewed_catalog(
    connection: Any, *, version: str, rows: list[dict[str, Any]],
    component_links: Iterable[dict[str, Any]] = (),
) -> dict[str, int]:
    """Install reviewed B4 source rows in one transaction, without activating.

    Caller owns the SQLite transaction and asset/approval gate. Existing rows and
    student records are never updated. New rows deliberately receive new IDs.
    """
    import hashlib
    import json
    import re

    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", version):
        raise ValueError("invalid B4 catalog version")
    columns = (
        "skill_id", "source_curriculum", "source_volume", "source_chapter", "source_section",
        "source_description", "source_paragraph", "problem_text", "problem_type",
        "difficulty_level", "difficulty_h", "notes",
    )
    if not rows or not connection.in_transaction:
        raise ValueError("require nonempty catalog and caller transaction")
    checked = []
    anchors = {}
    for row in rows:
        scope = (row["source_curriculum"], row["source_volume"])
        if scope != ("vocational", "數學B4") or not row["skill_id"].startswith("vh_數學B4_"):
            raise ValueError("catalog row outside B4")
        notes = json.loads(row["notes"])
        anchor = notes["question_anchor"]["anchor_id"]
        if notes["question_anchor"].get("volume") != "數學B4" or not anchor or anchor in anchors:
            raise ValueError("invalid or duplicate B4 question anchor")
        review = notes.get("b4_reviewed_choice") or notes.get("b4_reviewed_written") or {}
        if review.get("source_sha256") != hashlib.sha256(row["problem_text"].encode("utf-8")).hexdigest():
            raise ValueError("B4 source has no matching reviewed contract")
        if not connection.execute("SELECT 1 FROM skills_info WHERE skill_id=?", (row["skill_id"],)).fetchone():
            raise ValueError("B4 skill does not exist in destination")
        anchors[anchor] = (row["skill_id"], review["source_sha256"])
        checked.append((anchor, tuple(row.get(k) for k in columns)))

    checked_links = []
    components = set()
    for link in component_links:
        component, anchor = link["legacy_component"], link["new_anchor"]
        old_skill, new_skill = link["old_skill"], link["new_skill"]
        if (
            not re.fullmatch(r"src_[0-9]+", component)
            or component == "src_3829" or component in components
            or not old_skill.startswith("vh_數學B4_")
            or anchors.get(anchor) != (new_skill, link["source_sha256"])
        ):
            raise ValueError("invalid B4 generator source link")
        components.add(component)
        checked_links.append((version, component, old_skill, anchor, link["disposition"]))

    connection.execute("""
        CREATE TABLE IF NOT EXISTS b4_textbook_catalog_versions (
            version TEXT PRIMARY KEY, curriculum TEXT NOT NULL CHECK (curriculum='vocational'),
            volume TEXT NOT NULL CHECK (volume='數學B4'), expected_rows INTEGER NOT NULL CHECK (expected_rows>0),
            active INTEGER NOT NULL DEFAULT 0 CHECK (active IN (0,1))
        )
    """)
    connection.execute("CREATE UNIQUE INDEX IF NOT EXISTS b4_one_active_catalog "
                       "ON b4_textbook_catalog_versions(curriculum, volume) WHERE active=1")
    connection.execute("""
        CREATE TABLE IF NOT EXISTS b4_textbook_catalog_members (
            version TEXT NOT NULL REFERENCES b4_textbook_catalog_versions(version),
            anchor_id TEXT NOT NULL,
            textbook_example_id INTEGER NOT NULL REFERENCES textbook_examples(id),
            PRIMARY KEY (version, anchor_id), UNIQUE (textbook_example_id)
        )
    """)
    connection.execute("INSERT INTO b4_textbook_catalog_versions "
                       "(version,curriculum,volume,expected_rows,active) VALUES (?, 'vocational', '數學B4', ?, 0)",
                       (version, len(checked)))
    question_insert = "INSERT INTO textbook_examples (" + ",".join(columns) + ") VALUES (" + ",".join("?" for _ in columns) + ")"
    inserted = {}
    for anchor, values in checked:
        row_id = int(connection.execute(question_insert, values).lastrowid)
        connection.execute("INSERT INTO b4_textbook_catalog_members VALUES (?,?,?)", (version, anchor, row_id))
        inserted[anchor] = row_id
    connection.execute("""
        CREATE TABLE IF NOT EXISTS b4_textbook_catalog_generator_sources (
            version TEXT NOT NULL,
            component_id TEXT NOT NULL,
            generator_skill TEXT NOT NULL,
            anchor_id TEXT NOT NULL,
            disposition TEXT NOT NULL,
            PRIMARY KEY (version, component_id),
            FOREIGN KEY (version, anchor_id)
                REFERENCES b4_textbook_catalog_members(version, anchor_id)
        )
    """)
    connection.executemany("INSERT INTO b4_textbook_catalog_generator_sources VALUES (?,?,?,?,?)", checked_links)
    return inserted


def active_b4_generator_source(session: Any, skill_id: str, component_id: str) -> dict[str, str] | None:
    """Return a provenance link only, never a replacement ID or grading contract."""
    if not skill_id.startswith("vh_數學B4_") or not component_id.startswith("src_") or component_id == "src_3829":
        return None
    if not session.execute(text(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='b4_textbook_catalog_generator_sources'"
    )).first():
        return None
    matches = session.execute(text("""
        SELECT v.version, g.anchor_id, g.disposition, m.textbook_example_id, t.skill_id
        FROM b4_textbook_catalog_generator_sources AS g
        JOIN b4_textbook_catalog_versions AS v ON v.version=g.version
        JOIN b4_textbook_catalog_members AS m ON m.version=g.version AND m.anchor_id=g.anchor_id
        JOIN textbook_examples AS t ON t.id=m.textbook_example_id
        WHERE v.active=1 AND g.generator_skill=:skill AND g.component_id=:component
    """), {"skill": skill_id, "component": component_id}).all()
    if len(matches) != 1:
        return None
    version, anchor, disposition, row_id, original_skill = matches[0]
    if row_id not in (active_b4_textbook_ids(session) or ()):
        return None
    return {"version": version, "anchor_id": anchor, "disposition": disposition, "original_skill_id": original_skill}
