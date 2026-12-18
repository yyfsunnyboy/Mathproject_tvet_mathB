"""Preview or apply the exact source-reviewed Math3A U01 table restoration."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from types import SimpleNamespace

from core.textbook_stage1_auto_review import apply_verified_text_review

ROOT = Path(__file__).resolve().parents[1]
SOURCE_ID = 2101351
SCOPE = ("general", "數學3A", "單元1 弧度量")
KEY = (SOURCE_ID,*SCOPE,"gh_DefinitionOfRadianMeasure")
QUERY = (
    "SELECT problem_text, source_description, detailed_solution, notes FROM textbook_examples "
    "WHERE id=? AND source_curriculum=? AND source_volume=? AND source_chapter=? AND skill_id=?"
)


def _catalog():
    data = json.loads((ROOT / "configs/stage1_verified_visual_regions.json").read_text(encoding="utf-8"))
    return next(e for e in data["sources"] if
                (e.get("curriculum"),e.get("volume"),e.get("chapter")) == SCOPE)


def _read(db):
    db.row_factory = sqlite3.Row
    row = db.execute(QUERY, KEY).fetchone()
    if row is None:
        raise ValueError("Pinned Math3A table source not found")
    return dict(row)


def change(db_path, *, backup=None):
    catalogue = _catalog()
    uri=db_path.resolve(strict=True).as_uri()
    with sqlite3.connect(uri+("?mode=rw" if backup else "?mode=ro"),uri=True) as db:
        if backup:
            db.execute("BEGIN IMMEDIATE")
        before = _read(db)
        row=SimpleNamespace(**before)
        notes=json.loads(row.notes)
        provenance=notes.get("source_provenance") or {}
        if ((provenance.get("primary") or {}).get("sha256") != catalogue["docx_sha256"]
            or (provenance.get("optional_enrich_pdf") or {}).get("sha256") != catalogue["pdf_sha256"]):
            raise ValueError("Math3A table provenance does not match the two approved source files")
        spec = catalogue["verified_stems"]["隨堂練習4"]
        if row.problem_text == spec["problem_text_repair"]:
            return {"source_id":SOURCE_ID,"status":"already_repaired"}
        if apply_verified_text_review(
            row,notes,catalogue,docx_hash=catalogue["docx_sha256"],pdf_hash=catalogue["pdf_sha256"],page_count=20,
        )!=6:
            raise ValueError("Math3A table old text or source review changed")
        previous_backup = json.loads(before["notes"]).get("raw_problem_backup", before["problem_text"])
        if row.detailed_solution != before["detailed_solution"] or notes.get("raw_problem_backup") != previous_backup:
            raise ValueError("Unexpected source repair changes")
        report={"source_id":SOURCE_ID,"status":"ready",
                "old_sha256":sha256(before["problem_text"].encode()).hexdigest(),
                "new_sha256":sha256(row.problem_text.encode()).hexdigest()}
        if backup:
            bpath=backup.resolve(strict=True)
            if bpath==db_path.resolve():
                raise ValueError("Backup must be a different database")
            with sqlite3.connect(bpath.as_uri()+"?mode=ro",uri=True) as snap:
                if snap.execute("PRAGMA quick_check").fetchall()!=[("ok",)] or _read(snap)!=before:
                    raise ValueError("Verified backup does not match the original Math3A row")
            cur=db.execute(
                "UPDATE textbook_examples SET problem_text=?,notes=? WHERE id=? AND source_curriculum=? AND "
                "source_volume=? AND source_chapter=? AND skill_id=? AND problem_text=? AND notes=?",
                (row.problem_text,json.dumps(notes,ensure_ascii=False),*KEY,before["problem_text"],before["notes"]),
            )
            if cur.rowcount!=1 or _read(db)["problem_text"]!=row.problem_text:
                raise ValueError("Math3A repair was not exactly one scoped row")
            db.commit()
            report["status"]="repaired"
        return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("database",type=Path)
    p.add_argument("--apply-with-backup",type=Path,default=None,help="Explicit write; verified immutable pre-change DB backup")
    args=p.parse_args()
    print(json.dumps(change(args.database,backup=args.apply_with_backup),ensure_ascii=False))


if __name__=="__main__":
    main()
