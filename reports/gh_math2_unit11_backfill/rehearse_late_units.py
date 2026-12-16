"""Append all identified late-unit textbook gaps to a disposable SQLite copy.

This program has no database write-back path. The input is read-only, and
sensitive tables (including user/practice data) are never copied or queried.
"""

from __future__ import annotations

import argparse
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory

from verify_backfill import MANIFEST, grouped_worksheet, insert_only_missing, validate_answers

REPORTS = Path(__file__).resolve().parents[1]
CHAPTERS = {
    10: "單元10 直角三角形的三角比",
    11: "單元11 廣義角三角比與極坐標",
    12: "單元12 三角比的性質",
}
OLD_PRACTICE = {
    10: {1:1542,5:1546},
    11: {1:1563,5:1566,13:1574,15:1577},
    12: {1:1591,3:1597,6:1608,12:1625,13:1627},
}
END = {10:9,11:16,12:14}
SKILL_LABELS = {
    "三角形的面積":"gh_TriangleAreaFormula", "正弦定理":"gh_SineRule",
    "餘弦定理":"gh_CosineRule", "直線的斜角":"gh_AngleOfInclination",
}


def practice_manifest(unit):
    doc = json.loads((REPORTS/f"gh_math2_unit{unit}_backfill"/"practice_missing_slots.json").read_text(encoding="utf-8-sig"))
    if isinstance(doc,dict):
        doc=doc.get("practice") or doc.get("slots") or doc.get("rows")
    assert isinstance(doc,list),unit
    for r in doc:
        yield {
            "n":r.get("sequence") or r.get("practice") or r.get("number") or r.get("slot") or r.get("slot_number") or r.get("ordinal"),
            "skill":SKILL_LABELS.get(r.get("skill"), r.get("skill")) or r.get("skill_id"),
            "stem":r.get("stem") or r.get("prompt") or r.get("question"),
            "page":r.get("printed_page") or r.get("page"),
            "answer":r.get("answer") or r.get("answers"),
            "explanation":r.get("reference") or r.get("verification") or r.get("solution") or r.get("reference_solution") or "",
            "details":r,
        }


def append_practices(conn, unit):
    chapter=CHAPTERS[unit]
    old=conn.execute("""select id,skill_id,source_description,source_section,problem_text
        from textbook_examples where source_curriculum='general' and source_volume='數學2'
        and source_chapter=?""",(chapter,)).fetchall()
    byid={r[0]:r for r in old}
    assert all(i in byid and byid[i][2]=="隨堂練習" for i in OLD_PRACTICE[unit].values()), unit
    sections={r[1]:r[3] for r in old}
    old_explicit={
        int(m[1]): (sid, txt)
        for _,sid,label,_,txt in old
        if (m:=re.fullmatch(r"隨堂練習(\d+)",label or ""))
    }
    items=sorted(practice_manifest(unit),key=lambda r:r["n"])
    assert {r["n"] for r in items} == set(range(1,END[unit]+1))-set(OLD_PRACTICE[unit])
    assert len(items)==END[unit]-len(OLD_PRACTICE[unit]),unit
    result={}
    with conn:
        for row in items:
            n, skill, stem=row["n"],row["skill"],row["stem"]
            assert sections.get(skill) and stem and row["page"],row
            if n in old_explicit:
                assert old_explicit[n] == (skill,stem),f"Would overwrite {unit}#{n}"
                continue
            note={"source_type":"in_class_practice_backfill_candidate","printed_page":row["page"],
                  "official_grade_enabled":False,"source":row["details"]}
            cur=conn.execute("""insert into textbook_examples
                (skill_id,source_curriculum,source_volume,source_chapter,source_section,
                source_description,problem_text,problem_type,correct_answer,detailed_solution,notes,difficulty_level)
                values (?,?,?,?,?,?,?,?,?,?,?,?)""",
                (skill,"general","數學2",chapter,sections[skill],f"隨堂練習{n}",stem,
                 "review_candidate",None,row["explanation"] if isinstance(row["explanation"],str)
                 else json.dumps(row["explanation"],ensure_ascii=False),json.dumps(note,ensure_ascii=False),1))
            result[n]=cur.lastrowid
    return result


def main():
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument("snapshot",type=Path)
    a=args.parse_args()
    worksheet=json.loads(MANIFEST.read_text(encoding="utf-8"))
    validate_answers(worksheet["worksheet"])
    with TemporaryDirectory(prefix="math2-backfill-rehearsal-") as tmp:
        target=Path(tmp)/"late-units-rehearsal.db"
        with closing(sqlite3.connect(a.snapshot.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as src, closing(sqlite3.connect(target)) as dst:
            dst.execute(src.execute("select sql from sqlite_master where name='textbook_examples'").fetchone()[0])
            origin = src.execute("""select * from textbook_examples
                where source_curriculum='general' and source_volume='數學2'
                and source_chapter in (?,?,?) order by id""",tuple(CHAPTERS.values())).fetchall()
            assert len(origin)==89
            dst.executemany("insert into textbook_examples values ("+",".join("?" for _ in origin[0])+")",origin)
            dst.commit()
            counts={}
            for unit in CHAPTERS:
                inserted=append_practices(dst,unit)
                assert not append_practices(dst,unit),unit
                counts[unit]=len(inserted)
            added=insert_only_missing(dst,worksheet)
            assert len(added)==10 and not insert_only_missing(dst,worksheet)
            final=dst.execute("""select * from textbook_examples
                 where source_curriculum='general' and source_volume='數學2' order by id""").fetchall()
            byid={row[0]:row for row in final}
            assert all(byid[r[0]]==r for r in origin)
            assert len(final)==len(origin)+sum(counts.values())+10
            assert dst.execute("pragma quick_check").fetchone()==("ok",)
            print(json.dumps({"practice_added":counts,"unit_11_worksheet_added":len(added),
                "original_rows_unchanged":len(origin),"duplicate_retries":0,"production_write":False},ensure_ascii=False))


if __name__=="__main__":
    main()
