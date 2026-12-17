"""Scoped, backup-first ownership correction for two approved Math 2 U11 sources."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import sqlite3

RELEASE = [{'source_id': 2101255, 'from_skill': 'gh_GeneralizedAngle', 'to_skill': 'gh_TrigonometricRatiosOfGeneralizedAngles', 'source_label': '11習題 基礎題1 [source_type=basic_exercise | dedupe=4e607652e20252a9]', 'source_sha256': '0174715fd876d530e22ef7c9333f088147f7430b27322d22f25745c922ae4225', 'source_chapter': '單元11 廣義角三角比與極坐標', 'source_curriculum': 'general', 'source_volume': '數學2'}, {'source_id': 2101257, 'from_skill': 'gh_GeneralizedAngle', 'to_skill': 'gh_TrigonometricRatiosOfGeneralizedAngles', 'source_label': '11習題 基礎題3 [source_type=basic_exercise | dedupe=9b634e2b901c8bb2]', 'source_sha256': '44632b700e0248549d958295b071a85e0cbee75a40803ad1fdd9ad84fcb923d9', 'source_chapter': '單元11 廣義角三角比與極坐標', 'source_curriculum': 'general', 'source_volume': '數學2'}]

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--backup-dir", type=Path)
    change = parser.add_mutually_exclusive_group()
    change.add_argument("--apply", action="store_true")
    change.add_argument("--rollback", action="store_true")
    args = parser.parse_args()
    path = args.db.resolve(strict=True)
    writing = args.apply or args.rollback
    if writing and args.backup_dir is None:
        parser.error("Writing requires --backup-dir.")
    with closing(sqlite3.connect(path.as_uri() + ("?mode=rw" if writing else "?mode=ro"),uri=True,timeout=30)) as conn:
        conn.row_factory=sqlite3.Row
        if writing:
            folder=args.backup_dir.resolve()
            if folder==path.parent:
                parser.error("Use a separate backup directory.")
            folder.mkdir(parents=True,exist_ok=True)
            stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
            backup=folder / f"math2-before-u11-owner-{stamp}.db"
            if backup.exists():
                raise RuntimeError("Backup already exists.")
            with closing(sqlite3.connect(backup,timeout=30)) as dest:
                conn.backup(dest)
                if dest.execute("PRAGMA quick_check").fetchall()!=[("ok",)]:
                    raise RuntimeError("Backup integrity check failed.")
            print(f"SQLite backup verified ({backup.name})")
            conn.execute("BEGIN IMMEDIATE")
        n=0
        try:
            for row in RELEASE:
                sid=row["source_id"]
                text=conn.execute("SELECT id,skill_id,source_curriculum,source_volume,source_chapter,source_description,problem_text FROM textbook_examples WHERE id=?",(sid,)).fetchone()
                if not text or any(text[k]!=row[k] for k in ("source_curriculum","source_volume","source_chapter")) or text["source_description"]!=row["source_label"] or hashlib.sha256(text["problem_text"].encode("utf8")).hexdigest()!=row["source_sha256"]:
                    raise RuntimeError(f"Exact textbook source no longer matches: {sid}")
                old,new=row["from_skill"],row["to_skill"]
                if args.rollback: old,new=new,old
                if text["skill_id"] not in (old,new):
                    raise RuntimeError(f"Unexpected source owner: {sid}")
                if not conn.execute("SELECT 1 FROM skills_info WHERE skill_id=?", (new,)).fetchone():
                    raise RuntimeError(f"Target skill missing: {sid}")
                if writing and text["skill_id"]!=new:
                    n+=conn.execute("UPDATE textbook_examples SET skill_id=? WHERE id=? AND skill_id=?", (new,sid,old)).rowcount
            if writing:
                if conn.total_changes!=n or n>2:
                    raise RuntimeError("Unexpected affected database rows.")
                conn.commit()
        except BaseException:
            if writing: conn.rollback()
            raise
    print(f"2 exact sources validated. Rows changed: {n}.")

if __name__=="__main__":
    main()
