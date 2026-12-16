"""Append only the 38 reviewed Math2 Unit 10–12 rows from a validated backup."""
from __future__ import annotations

import argparse
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory

from build_isolated_student_catalog import CHAPTERS, PROFILE, ROOT, seed


def apply(snapshot: Path, target: Path, *, commit: bool = False) -> dict:
    snapshot, target = snapshot.resolve(), target.resolve()
    if not (snapshot.is_file() and target.is_file()) or snapshot == target:
        raise ValueError("expected an intact backup and a different existing target")
    if target.name != "kumon_math.db" and not target.name.startswith("math2-late-rehearsal-"):
        raise ValueError("unexpected target name")
    if target.name == "kumon_math.db" and target != (ROOT / "instance/kumon_math.db").resolve():
        raise ValueError("normal database target is only the bound checkout")
    with TemporaryDirectory(prefix="math2-reviewed-catalog-") as temp:
        catalog = Path(temp) / "math2-late-preview-release.db"
        profile = seed(snapshot, catalog)
        if profile != json.loads(PROFILE.read_text(encoding="utf8")):
            raise ValueError("reviewed profile differs from this backup")
        with closing(sqlite3.connect(catalog.as_uri()+"?mode=ro&immutable=1", uri=True)) as conn:
            plan = conn.execute("SELECT * FROM textbook_examples ORDER BY id")
            columns = [c[0] for c in plan.description]
            original, added = {}, {}
            id_index = columns.index("id")
            for row in plan:
                rid = row[id_index]
                (added if rid >= 2100000 else original)[rid] = tuple(row)
        assert len(original) == 89 and len(added) == 38
        if not all(re.fullmatch(r"[a-z_][a-z_0-9]*", col) for col in columns):
            raise ValueError("unexpected schema column")
        sqlcols = ",".join(f'"{col}"' for col in columns)
        args = ",".join("?" for col in columns)
        with closing(sqlite3.connect(target.as_uri()+"?mode=rw", uri=True, timeout=12)) as db:
            db.execute("BEGIN IMMEDIATE")
            def scoped():
                return {r[id_index]:tuple(r) for r in db.execute(
                    f"SELECT {sqlcols} FROM textbook_examples WHERE source_curriculum=? AND source_volume=? "
                    "AND source_chapter IN (?,?,?)", ("general", "數學2", *CHAPTERS.values()),
                )}
            baseline = scoped()
            if (any(baseline.get(rid) != value for rid,value in original.items())
                    or not set(baseline) <= set(original) | set(added)):
                raise ValueError("formal source drift, old rows not modified")
            inserted = []
            for rid, r in added.items():
                hit = db.execute(f"SELECT {sqlcols} FROM textbook_examples WHERE id=?", (rid,)).fetchone()
                if hit is not None:
                    if tuple(hit) != r:
                        raise ValueError(f"reviewed ID collision {rid}")
                    continue
                db.execute(f"INSERT INTO textbook_examples ({sqlcols}) VALUES ({args})", r)
                inserted.append(rid)
            if scoped() != original | added or db.execute("PRAGMA quick_check").fetchone() != ("ok",):
                raise ValueError("post-insert integrity failed")
            db.commit() if commit else db.rollback()
        return dict(inserted=len(inserted), categorization={"in_class":28,"worksheet":10},
                    original_rows_unchanged=89, final_late_rows=127, committed=commit)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backup", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("--commit", action="store_true")
    args = parser.parse_args()
    print(json.dumps(apply(args.backup, args.target, commit=args.commit), ensure_ascii=False))
