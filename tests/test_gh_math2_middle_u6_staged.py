"""Authentic U6 student path with source-only data from an immutable snapshot."""
from fractions import Fraction
from math import factorial, comb
from pathlib import Path
import os
import re
import sqlite3

import pytest
from core import general_high_practice_policy as policy
from core import general_high_math2_u6_staged as u6
from core.general_high_math2_u6_scaffolds import SPECS, generate


def test_observables_and_reverse_models_are_explicit_and_correct():
    for cid, (skill, _, _) in SPECS.items():
        for seed in range(16):
            q=generate(skill,cid,seed)
            text=q["question_text"]
            a=q["correct_answer"]
            if cid.endswith("_count_heads") or cid.endswith("_toss_position"):
                assert "二進位再換成十進位" in text
                n=int(re.search(r"(\d+) 次",text)[1])
                expected=set(range(n+1)) if cid.endswith("_count_heads") else {0,1}
                assert set(map(int,a["part_3"]))==expected
                assert int(a["part_2"])==2**n
            elif cid.endswith("_inverse_urn"):
                white,numerator,denominator=map(int,re.findall(r"\d+",text))
                all_ways=comb(white,2)/Fraction(numerator,denominator)
                assert Fraction(a["part_1"])==all_ways
                assert comb(white+int(a["part_2"]),2)==all_ways
            else:
                symbols,tries=map(int,re.findall(r"\d+",text))
                assert int(a["part_1"])==factorial(symbols)
                assert Fraction(a["part_2"])==1-Fraction(tries,factorial(symbols))


@pytest.mark.parametrize("sid,counts", [
    ("gh_SampleSpace",(2,2,2)), ("gh_Event",(1,1,1)),
    ("gh_DefinitionOfClassicalProbability",(5,8,13)), ("gh_PropertiesOfProbability",(2,4,0)),
])
def test_u6_authentic_routes(tmp_path,monkeypatch,sid,counts):
    from _practice_served_question import stored_question
    from app import create_app
    from config import Config
    from models import db, SkillCurriculum, SkillInfo, TextbookExample, User

    default=Path(r"C:/Projects/Mathproject_tvet_mathB/instance/backups/gh-math2-u1-u9-20261216-170448/production-backup.db")
    src=Path(os.getenv("MATH2_U6_SOURCE_SNAPSHOT",str(default))).resolve()
    if not src.is_file():
        pytest.skip("Exact Math2 U6 source snapshot unavailable")
    with sqlite3.connect(src.as_uri()+"?mode=ro&immutable=1",uri=True) as conn:
        conn.row_factory=sqlite3.Row
        originals=[dict(row) for row in conn.execute("select * from textbook_examples where id between 12849 and 12890")]
    assert len(originals)==42
    chapter=originals[0]["source_chapter"]
    dbfile=tmp_path/"u6-staged.db"
    uri=f"sqlite:///{dbfile.as_posix()}"
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI",uri)
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",uri)
    monkeypatch.setenv("SEED_DB_ONLY","1")
    monkeypatch.setenv("SECRET_KEY","u6-isolated-math2-acceptance-key")
    monkeypatch.setenv("MATHPROJECT_MATH2_ISOLATED_PREVIEW","1")
    monkeypatch.delenv("MATHPROJECT_MATH2_MIDDLE_STAGED",raising=False)
    caches=(policy._profiles,policy._catalog,policy._validated_routes,u6.unit)
    for cache in caches:
        cache.cache_clear()
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False)
    with app.app_context():
        assert Path(db.engine.url.database)==dbfile
        user=User(username="u6_student_isolated",password_hash="unused",role="student",curriculum_code="general")
        db.session.add(user)
        for owner in u6.SKILLS:
            db.session.add(SkillInfo(skill_id=owner,skill_en_name=owner,skill_ch_name=owner,category="test",
                description="test",gemini_prompt="test",is_active=True))
            db.session.add(SkillCurriculum(skill_id=owner,curriculum="general",grade=10,volume="數學2",
                chapter=chapter,section="6.古典機率",display_order=1))
        cols={c.name for c in TextbookExample.__table__.columns}
        db.session.add_all(TextbookExample(**{k:v for k,v in row.items() if k in cols}) for row in originals)
        db.session.commit()
        uid=user.id
        assert not policy.general_high_stage_routes(sid)
        old_chapter=policy.general_high_chapter_preview("數學2",chapter)
        assert old_chapter["chapter_only"]
        assert len(policy.checked_general_high_worksheet(old_chapter)) == 16
    monkeypatch.setenv("MATHPROJECT_MATH2_MIDDLE_STAGED","1")
    policy._catalog.cache_clear()
    with app.app_context():
        routes=policy.general_high_stage_routes(sid)
        assert policy.general_high_chapter_preview("數學2",chapter) is old_chapter
        assert [sum(stage==s for stage,_ in routes.values()) for s in policy.STAGE_KEYS]==list(counts)
    client=app.test_client()
    with client.session_transaction() as session:
        session.update(_user_id=str(uid),_fresh=True,current_curriculum="general")
    visited=set()
    for _ in range(sum(counts)):
        served=client.get("/get_next_question",query_string={"skill":sid,"mode":"type_rotation","level":1,"gen_seed":0})
        q=served.get_json()
        assert served.status_code==200 and "correct_answer" not in q, q
        key=q["mastery_problem_type_id"]
        assert key not in visited,key
        visited.add(key)
        canonical=stored_question(q)["correct_answer"]
        def typed(value):
            return ",".join(map(str,value)) if isinstance(value,(list,tuple)) else value
        body={"skill_id":sid,"question_uid":q["question_uid"]}
        if isinstance(canonical,dict):
            body["answers"]={k:typed(v) for k,v in canonical.items()}
        else:
            body["answer"]=typed(canonical)
        if q["component_id"]=="src_12854":
            assert "開頭的 0 也要保留" in q["question_text"]
            assert any(isinstance(v,list) and any(str(token).startswith("0") and len(str(token))>=2 for token in v)
                       for v in canonical.values()), canonical
            # Leading-zero omitted in one bit-coded part: exact width must fail.
            bad={k:(",".join(str(token).lstrip("0") or "0" for token in v)
                          if isinstance(v,list) else v) for k,v in canonical.items()}
            rejected=client.post("/check_answer",json={**body,"answers":bad})
            assert rejected.status_code==200 and not rejected.get_json()["correct"],rejected.get_json()
        graded=client.post("/check_answer",json=body)
        assert graded.status_code==200 and graded.get_json()["correct"], (key,body,graded.get_json())
    assert visited==set(routes)
    with app.app_context():
        source_id=next(row["id"] for row in originals if row["skill_id"]==sid)
        db.session.get(TextbookExample,source_id).problem_text="Unreviewed change"
        db.session.commit()
        assert not policy.general_high_stage_routes(sid)
    for cache in caches:
        cache.cache_clear()
