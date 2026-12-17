"""Integration QA on isolated workbook rows, genuine figure bytes and app routes."""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import tempfile
from pathlib import Path

BASE = Path(os.environ.get("MATH2_QA_SOURCE_ROOT", r"C:\Projects\Mathproject_tvet_mathB")).resolve()
ROOT = Path.cwd().resolve()
assert ROOT != BASE
temp = tempfile.TemporaryDirectory(prefix="math2-u9-objective-qa-", ignore_cleanup_errors=True)
dbpath = Path(temp.name) / "isolated.sqlite"
uri = f"sqlite:///{dbpath.as_posix()}"
os.environ.update(MATHPROJECT_DATABASE_URI=uri, SEED_DB_ONLY="1",
                  SECRET_KEY="isolated-scatter-qa-not-production-20261217",
                  MATHPROJECT_MATH2_ISOLATED_PREVIEW="1")
from config import Config
Config.SQLALCHEMY_DATABASE_URI=uri
from app import create_app
from models import TextbookExample,SkillInfo,SkillCurriculum,User,db,PracticeAttempt
from core.math2_verified_scatter_originals import ORIGINALS
from core.practice_question_store import load_current_question
from core.general_high_practice_policy import general_high_chapter_preview
from core.practice_student_payload import student_question_payload

app=create_app(production=True)
app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False,WTF_CSRF_ENABLED=False)
VOLUME="數學2"; CHAPTER="單元9 二維數據分析"
cases={
    12948: ("A", "B"),
    12954: (
        {"part_1":"D","part_2":"B","part_3":"A","part_4":"C"},
        {"part_1":"D","part_2":"A","part_3":"B","part_4":"C"},
        {"part_1":"D","part_2":"D","part_3":"A","part_4":"C"},
        {"part_1":"D","part_2":"B","part_3":"A"},
    ),
    12960: ("C","D","B"),
    12963: (
        {"part_1":"A","part_2":"168.0"},
        {"part_1":"B","part_2":"168"},
        {"part_1":"A","part_2":"168.24"},
        {"part_1":"A","part_2":""},
        {"part_2":"168"},
    ),
}
with sqlite3.connect((BASE/"instance/kumon_math.db").as_uri()+"?mode=ro",uri=True) as conn, app.app_context():
    assert Path(db.engine.url.database).resolve()==dbpath.resolve()
    conn.row_factory=sqlite3.Row
    rows=conn.execute("select * from textbook_examples where source_curriculum='general' and source_volume=? and source_chapter=?",(VOLUME,CHAPTER)).fetchall()
    byid={r["id"]:r for r in rows}
    assert set(cases)<=set(byid)
    user=User(username="isolated_u9_objective",password_hash="unused",role="student",curriculum_code="general")
    db.session.add(user)
    for sk in {r["skill_id"] for r in rows}:
        row=next(r for r in rows if r["skill_id"]==sk)
        db.session.add(SkillInfo(skill_id=sk,skill_en_name=sk,skill_ch_name=sk,category="test",description="test",gemini_prompt="test",is_active=True))
        db.session.add(SkillCurriculum(skill_id=sk,curriculum="general",grade=1,volume=VOLUME,chapter=CHAPTER,section=row["source_section"],display_order=1))
    valid=set(TextbookExample.__table__.columns.keys())
    for row in rows:
        db.session.add(TextbookExample(**{k:row[k] for k in row.keys() if k in valid}))
    db.session.commit()
    uid=user.id
    assets={}
    for rid in cases:
        im=json.loads(byid[rid]["notes"])["image_assets"][0]
        path=Path(im["path"])
        raw=(BASE/path).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==im["sha256"]==ORIGINALS[rid]["sha256"]
        target=ROOT/path
        target.parent.mkdir(exist_ok=True,parents=True)
        if not target.exists():
            target.write_bytes(raw)
        assert target.read_bytes()==raw
        assets[rid]=(target,raw)
    unit=general_high_chapter_preview(VOLUME,CHAPTER)
    assert unit["chapter_only"]
    pos=next(j for j,e in enumerate(unit["worksheet"],1) if e["example"]==12960)
    assert len(unit["worksheet"])==12 and pos==7

def authenticated(client):
    with client.session_transaction() as sess:
        sess.update(_user_id=str(uid),_fresh=True,current_curriculum="general")

def attempt(client,current,answer):
    return client.post("/check_answer",json={"skill_id":current["skill_id"],"question_uid":current["question_uid"],"answer":answer})

def request_fixed(client,rid):
    response=client.get("/get_next_question",query_string={"skill":byid[rid]["skill_id"],"textbook_example_id":rid})
    assert response.status_code==200,(rid,response.status_code,response.get_json())
    return response.get_json(),load_current_question()

with app.test_client() as client:
    authenticated(client)
    for rid,(correct,*wrong) in cases.items():
        data,current=request_fixed(client,rid)
        assert current["textbook_example_id"]==rid and data["fixed_textbook_practice"]=="graded"
        assert data["image_assets"][0]["url"].startswith("data:image/png;base64,")
        assert "correct_answer" not in data and "answer" not in data
        if isinstance(correct,dict):
            assert data["presentation_mode"]=="multiple_inputs"
            assert len(data["answer_contract"]["parts"])==len(correct)
            assert all("expected_answer" not in x for x in data["answer_contract"]["parts"])
        for bad in wrong:
            res=attempt(client,current,bad)
            assert res.status_code==200 and res.get_json()["correct"] is False,(rid,bad,res.status_code,res.get_json())
        res=attempt(client,current,correct)
        assert res.status_code==200 and res.get_json()["correct"] is True,(rid,correct,res.status_code,res.get_json())
        print("OBJECTIVE_ORDINARY_PASS",rid,data["presentation_mode"])
        target,raw=assets[rid]
        try:
            target.write_bytes(b"corrupted isolation fixture")
            data,current=request_fixed(client,rid)
            assert data["check_mode"]=="ungraded_self_study" and data["image_assets"]==[]
            res=attempt(client,current,correct)
            assert res.get_json()["graded"] is False,(rid,res.get_json())
        finally:
            target.write_bytes(raw)
    with app.app_context():
        prev=db.session.query(PracticeAttempt).count()
    args={"volume":VOLUME,"chapter":CHAPTER,"item":pos}
    response=client.get("/chapter-self-practice",query_string=args)
    assert response.status_code==200
    current=load_current_question()
    assert current["textbook_example_id"]==12960 and current["chapter_assessment"]
    assert "重新出這一題" not in response.get_data(as_text=True)
    assert "第 7 題" in response.get_data(as_text=True)
    assert attempt(client,current,"B").get_json()["correct"] is False
    assert attempt(client,current,"C").get_json()["correct"] is True
    with app.app_context():
        assert db.session.query(PracticeAttempt).count()==prev
    target,raw=assets[12960]
    try:
        target.write_bytes(b"corrupted isolation fixture")
        response=client.get("/chapter-self-practice",query_string=args)
        current=load_current_question()
        assert response.status_code==200 and "暫不判分" in current["question_text"]
        assert not student_question_payload(current).get("image_assets")
        res=attempt(client,current,"C")
        assert res.get_json()["graded"] is False
    finally:
        target.write_bytes(raw)
    print("OBJECTIVE_CHAPTER_PASS 12960 Q7/12, zero practice attempts added")
