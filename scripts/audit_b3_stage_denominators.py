"""Calculate B3 per-skill denominators without changing practice or any DB."""
from __future__ import annotations

import argparse
import csv
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path

from scripts.audit_b3_type_candidates import inventory
from core.b1_practice_stages import source_stage

STAGES = ("basic", "advanced", "assessment")
LABEL = dict(zip(STAGES, ("基礎", "進階", "評量"), strict=True))
EXPLICIT_KIND = {
    "example": "basic", "textbook_example": "basic", "quiz": "basic",
    "in_class_practice": "basic", "basic_exercise": "basic",
    "advanced_exercise": "advanced", "self_assessment": "assessment",
    "exam_practice": "assessment",
}


def _stage(label: str, kind: str = "") -> str | None:
    found = source_stage(label, kind)
    if found == "exam":
        return "assessment"
    if found:
        return found
    if label.startswith(("例", "隨堂")):
        return "basic"
    return None


def from_database(path: Path | None):
    if path is None:
        return {}
    uri = path.resolve(strict=True).as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.execute("PRAGMA query_only = ON")
        rows = db.execute("""SELECT id, skill_id, source_description, problem_type
                             FROM textbook_examples WHERE source_volume = ?""", ("數學B3",))
        return {(int(i), skill): (label or "", kind or "") for i, skill, label, kind in rows}


def classify(rows, database=None):
    db = database or {}
    grouped = defaultdict(list)
    for row in rows:
        key = (row["chapter"], row["skill"], row["existing_type_id"])
        grouped[key].append(row)
    result = []
    for (chapter, skill, type_id), items in sorted(grouped.items()):
        evidence = defaultdict(list)
        unresolved = []
        for row in items:
            source = row["source_id"]
            db_label, db_kind = db.get((source, skill), ("", ""))
            archive = row["archived_source_label_ch1_ch2"]
            kind = row["source_kind_unverified"]
            stage = _stage(db_label, db_kind)
            level = "DB"
            if stage is None:
                stage = _stage(archive)
                level = "archive"
            if stage is None:
                stage = EXPLICIT_KIND.get(kind)
                level = "repo-tag"
            if stage is None:
                unresolved.append(source)
            else:
                evidence[stage].append((source, level))
        # A skill is taught at its earliest source-supported stage; a later
        # assessment variant of the same type must not add another denominator.
        stage = next((s for s in STAGES if s in evidence), None)
        note = "有來源標籤"
        if stage is None:
            stage = "basic"
            note = "暫列基礎（無可定階段的來源）"
        elif unresolved and stage != "basic":
            note = "暫定（未標等級的同型來源可能提早）"
        elif any(lvl == "repo-tag" for _, lvl in evidence[stage]):
            note = "依程式來源標籤，待原頁複核"
        result.append({
            "chapter": chapter, "skill": skill, "type": type_id, "stage": LABEL[stage],
            "confidence": note, "evidence": ";".join(
                f"{LABEL[s]}:{','.join(f'{i}({level})' for i, level in evidence[s])}"
                for s in STAGES if s in evidence
            ),
            "unresolved_sources": ",".join(str(i) for i in unresolved),
        })
    return result


def summarize(rows):
    grouped = defaultdict(Counter)
    for row in rows:
        g = grouped[row["chapter"], row["skill"]]
        g[row["stage"]] += 1
        g["待核"] += row["confidence"] != "有來源標籤"
    return [
        {"chapter": chapter, "skill": skill, **{name: n[name] for name in LABEL.values()},
         "總數": sum(n[name] for name in LABEL.values()), "待核": n["待核"]}
        for (chapter, skill), n in sorted(grouped.items())
    ]


def _write(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", type=Path, help="Optional SQLite backup; read-only")
    p.add_argument("--types", type=Path, help="TSV per distinct type")
    p.add_argument("--skills", type=Path, help="TSV per skill")
    args = p.parse_args()
    rows = classify(inventory(), from_database(args.db))
    skills = summarize(rows)
    if args.types:
        _write(args.types, rows)
    if args.skills:
        _write(args.skills, skills)
    for row in skills:
        print(*row.values(), sep="\t")
    for chapter in sorted({row["chapter"] for row in skills}):
        print("章合計", chapter, *(sum(r[k] for r in skills if r["chapter"] == chapter)
                                  for k in ("基礎", "進階", "評量", "總數", "待核")), sep="\t")


if __name__ == "__main__":
    main()
