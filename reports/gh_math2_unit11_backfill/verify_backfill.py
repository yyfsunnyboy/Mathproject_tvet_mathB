"""Verify proposed Math 2 Unit 11 worksheets in a fresh, textbook-only copy."""

from __future__ import annotations

import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory

import sympy as S

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "worksheet_missing_slots.json"
SLOT = re.compile(r"^(?:11\s*)?習題\s*(?:基礎題|進階題)\s*(\d+)(?:\(\d+\))?")


def source_slots(conn, scope):
    return conn.execute(
        """select id, skill_id, source_description, problem_text
           from textbook_examples
           where source_curriculum=? and source_volume=? and source_chapter=?
           order by id""", scope
    ).fetchall()


def grouped_worksheet(rows):
    notes, numbered = [], {}
    for id_, skill, label, stem in rows:
        if "觀念澄清" in (label or ""):
            notes.append((id_, skill, label))
        if m := SLOT.match(label or ""):
            numbered.setdefault(int(m[1]), []).append((id_, skill, label, stem))
    return sorted(notes, key=lambda item: item[2]), numbered


def validate_answers(rows):
    expected = {r["number"]: [p["expected"] for p in r["parts"]] for r in rows}
    rad = S.pi / 180
    assert expected[2] == [list(i for i, value in enumerate(
        [S.sin(230*rad), S.tan(-170*rad), S.cos(-350*rad), S.sin(1000*rad)], 1
    ) if value.is_positive)]
    assert expected[3] == [str(-S.sqrt(1-S.Rational(3,5)**2))]
    val = [S.sin(225*rad), S.cos(-60*rad), S.tan(150*rad), S.cos(675*rad)]
    assert all(S.simplify(expected_answer - S.sympify(given)) == 0
               for expected_answer, given in zip(val, expected[4], strict=True))
    assert list(map(str, (S.sin(90*rad)+S.cos(180*rad)+S.tan(360*rad),
                         S.sin(330*rad)*S.tan(225*rad)+S.cos(210*rad)*S.tan(120*rad)))) == expected[5]
    x = S.Symbol("theta", real=True)
    v1 = S.trigsimp(S.sin(S.pi-x)*S.sin(-x)+S.cos(S.pi+x)*S.cos(-x))
    v2 = S.trigsimp(S.sin(-x)/S.sin(S.pi+x)-S.tan(S.pi-x)/S.tan(S.pi+x)+S.cos(2*S.pi-x)/S.cos(S.pi-x))
    assert [str(v1),str(v2)] == expected[6]
    assert ["<".join(sorted("abc", key=lambda key: S.sin(dict(a=5,b=179,c=370)[key]*rad).evalf()))] == expected[7]
    sin, cos = S.symbols("sin cos", real=True)
    only = S.solve([3*sin+4*cos-5,sin*sin+cos*cos-1],[sin,cos])
    assert len(only)==1 and str(only[0][0]) == expected[9][0]
    theta = S.pi-S.asin(S.Rational(5,13))
    assert [str(S.trigsimp(f(theta))) for f in (
        lambda a:S.sin(S.pi+a),lambda a:S.cos(S.pi-a),lambda a:S.tan(-a)
    )] == expected[10]
    k = S.Symbol("k",real=True)
    for idx, v in enumerate((S.cos(50*rad),S.tan(50*rad))):
        assert abs((v-S.sympify(expected[11][idx],locals={"k":k}).subs(k,S.cos(-130*rad))).evalf()) < 1e-12
    fig = next(r["figure"] for r in rows if r["number"]==12)
    A,B,C,D = [S.Point(*fig["vertices"][k]) for k in "ABCD"]
    AB, BC, AC = A.distance(B), B.distance(C), A.distance(C)
    bcos_a = (C-A).dot(B-A)/AB
    acos_b = (C-B).dot(A-B)/AB
    actual = [i for i, ok in enumerate((
        C.distance(D) == BC*S.sqrt(1-(acos_b/BC)**2),
        C.distance(D) == AC*S.sqrt(1-(bcos_a/AC)**2),
        A.distance(D) == bcos_a,
        AB == acos_b+bcos_a,
    ),1) if ok]
    assert expected[12] == [actual]
    return len(expected)


def insert_only_missing(conn, data):
    scope = (data["curriculum"], data["volume"], data["chapter"])
    old = source_slots(conn, scope)
    concepts, numbered = grouped_worksheet(old)
    assert len(concepts) == 5, concepts
    planned = {r["number"] for r in data["worksheet"]}
    assert set(range(1,15)) - set(numbered) in (planned, set()), sorted(numbered)
    sections = dict(conn.execute(
        "select distinct skill_id, source_section from textbook_examples "
        "where source_curriculum=? and source_volume=? and source_chapter=?", scope
    ).fetchall())
    added = []
    with conn:
        for row in data["worksheet"]:
            num = row["number"]
            assert sections.get(row["skill"])
            if num in numbered:
                matches = numbered[num]
                assert len(matches)==1 and matches[0][1:] == (
                    row["skill"],row["source_description"],row["stem"]
                ), f"Existing positions differ at worksheet {num}"
                continue
            meta = {"source_type":"worksheet_backfill_candidate","source_sha256":data["source_sha256"],
                    "official_grade_enabled":False,"printed_page":row["printed_page"],
                    "proposed_parts":row["parts"]}
            if "figure" in row:
                meta["figure"]=row["figure"]
            cur = conn.execute(
                """insert into textbook_examples
                    (skill_id,source_curriculum,source_volume,source_chapter,source_section,
                    source_description,source_paragraph,problem_text,problem_type,
                    correct_answer,detailed_solution,notes,difficulty_level)
                    values (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (row["skill"],*scope,sections[row["skill"]],row["source_description"],None,row["stem"],
                 "review_candidate",None,row["explanation"],json.dumps(meta,ensure_ascii=False),1),
            )
            added.append((num, cur.lastrowid))
    post = source_slots(conn, scope)
    after_concepts, after = grouped_worksheet(post)
    assert after_concepts == concepts
    assert set(after) == set(range(1,15))
    lookup = {item[0]: item for item in post}
    assert all(lookup[r[0]] == r for r in old)
    return added


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("read_only_source_db",type=Path)
    ap.add_argument("--materials",type=Path,required=True)
    args=ap.parse_args()
    data=json.loads(MANIFEST.read_text(encoding="utf8"))
    for name, sha in data["source_sha256"].items():
        assert hashlib.sha256((args.materials/name).read_bytes()).hexdigest()==sha, name
    n=validate_answers(data["worksheet"])
    src=args.read_only_source_db.resolve()
    with TemporaryDirectory(prefix="mathb-m2-u11-") as tmp:
        target=Path(tmp)/"textbook-only.db"
        with closing(sqlite3.connect(src.as_uri()+"?mode=ro&immutable=1",uri=True)) as origin, closing(sqlite3.connect(target)) as conn:
            conn.execute(origin.execute("select sql from sqlite_master where name='textbook_examples'").fetchone()[0])
            scope=(data["curriculum"],data["volume"],data["chapter"])
            original=origin.execute("select * from textbook_examples where source_curriculum=? and source_volume=? and source_chapter=?",scope).fetchall()
            assert len(original)==28
            conn.executemany("insert into textbook_examples values ("+",".join("?" for _ in original[0])+")",original)
            conn.commit()
            added=insert_only_missing(conn,data)
            assert n==len(added)==10 and not insert_only_missing(conn,data)
            assert conn.execute("pragma quick_check").fetchone()==("ok",)
            print(f"PASS: {n} answers independently derived, ten new worksheet positions, nineteen chapter slots; existing rows unchanged, retry adds zero. Temporary copy only.")


if __name__=="__main__":
    main()
