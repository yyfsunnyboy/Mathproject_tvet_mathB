from pathlib import Path
import sqlite3
import re
import json
from fractions import Fraction

import sympy as sp
from _practice_served_question import stored_question

SOURCES={12350:12346,12393:12389,12424:12421,12461:12456}


def test_audited_math1_rows_are_served_and_generated_variants_graded(tmp_path,monkeypatch):
    from app import create_app
    from config import Config
    from core.gencode.source_structure_context import parse_structure_fields
    from core.textbook_source_dependency import resolve_from_conn
    from models import db,TextbookExample,User,SkillInfo,SkillCurriculum
    data=json.loads((Path(__file__).parent/"fixtures/math1_audited_source_catalog.json").read_text(encoding="utf8"))
    rows={r["id"]:r for r in data}
    assert len(rows)==8 and parse_structure_fields(rows[12393])["linked_example_number"]==8
    path=tmp_path/"gh1-audit.db"
    uri="sqlite:///"+path.as_posix()
    for k,v in dict(MATHPROJECT_DATABASE_URI=uri,SEED_DB_ONLY="1",SECRET_KEY="isolated-gh1-audited-source-route-tests").items():
        monkeypatch.setenv(k,v)
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",uri)
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False,WTF_CSRF_ENABLED=False)
    with app.app_context():
        assert Path(db.engine.url.database).resolve()==path
        u=User(username="gh1_audit_scratch",password_hash="unused",role="student",curriculum_code="general")
        db.session.add(u)
        for i in SOURCES:
            r=rows[i]; sk=r["skill_id"]
            db.session.add(SkillInfo(skill_id=sk,skill_en_name=sk,skill_ch_name=sk,category="test",description="test",gemini_prompt="test",is_active=True))
            db.session.add(SkillCurriculum(skill_id=sk,curriculum="general",grade=1,volume=r["source_volume"],chapter=r["source_chapter"],section=r["source_section"],display_order=1))
        cols={col.name for col in TextbookExample.__table__.columns}
        for r in rows.values(): db.session.add(TextbookExample(**{k:v for k,v in r.items() if k in cols}))
        db.session.commit();uid=u.id
    with sqlite3.connect(path.as_uri()+"?mode=ro",uri=True) as conn:
        assert resolve_from_conn(conn,12393)["linked_example"].endswith("8")
        for i in (12350,12461):
            d=resolve_from_conn(conn,i)
            assert d["status"]=="resolved" and d["example_id"]==SOURCES[i]
    from core.textbook_source_dependency import resolve_source_dependency
    for i in (12350,12461):
        modified={**rows[SOURCES[i]],"problem_text":rows[SOURCES[i]]["problem_text"]+" UPDATED"}
        assert resolve_source_dependency(rows[i],[modified])["status"]=="blocked"

    c=app.test_client()
    with c.session_transaction() as sess:sess.update(_user_id=str(uid),_fresh=True,current_curriculum="general")
    for i,expected in ((12350,"E=300d^{-2}"),(12461,"B=(6,0)")):
        sk=rows[i]["skill_id"]
        r=c.get("/get_next_question",query_string=dict(skill=sk,textbook_example_id=i))
        q=r.get_json()
        assert r.status_code==200 and expected in q["question_text"],q
        assert q["check_mode"]=="ungraded_self_study"
    for i in SOURCES:
        sk=rows[i]["skill_id"]
        r=c.get("/get_next_question",query_string=dict(skill=sk,component_id=f"src_{i}",gen_seed=0))
        q=r.get_json()
        assert r.status_code==200 and q["component_id"]==f"src_{i}",q
        stem=q["question_text"]; stored=stored_question(q); ans=stored["correct_answer"]
        if i==12350:
            pow_=int(re.search(r"d\^\{(-\d+)\}",stem)[1])
            hs=re.findall(r"([0-9][0-9./]*)\s*\u516c\u5c3a",stem)
            assert sp.Rational(ans)==sp.Rational(Fraction(hs[-1])/Fraction(hs[-2]))**pow_
        elif i==12393:
            p=int(re.search(r"\^\{(\d+)\}",stem)[1])
            assert int(ans)==len(str(2**p-1))
        elif i==12424:
            assert "\u627f\u4f8b\u984c" not in stem and "\u53f3\u5716" not in stem and q["visual_spec"]
            w,h=map(int,re.findall(r"\\le [xy]\\le (\d+)",stem))
            dc=2*int(re.search(r"(\d+)\\sqrt\{2\}",stem)[1])
            center=Fraction(w+h,2)
            assert sp.simplify(sp.sympify(ans["part_1"])-sp.Rational(center)/sp.sqrt(2))==0
            assert int(ans["part_2"])==sum(0<center+n*dc<w+h for n in range(-w-h,w+h+1))
        else:
            b=int(re.search(r"B\\left\((\d+),",stem)[1])
            x,y=sp.symbols("x y")
            lhs,rhs=ans.split("=")
            difference=sp.expand(sp.sympify(lhs)-sp.sympify(rhs))
            assert sp.expand(difference-(x*x+y*y-((x-b)**2+y*y)/4)*sp.Rational(4,3))==0
        attempt={"skill_id":sk,"question_uid":q["question_uid"],"answer":ans}
        assert c.post("/check_answer",json=attempt).get_json()["correct"] is True
