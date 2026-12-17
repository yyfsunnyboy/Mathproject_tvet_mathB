
"""Authentic student U2 stage regression on a separate immutable source snapshot."""
import os,sqlite3
from pathlib import Path
import pytest
from core import general_high_practice_policy as policy
from core import general_high_math2_u2_staged as u2

SKILLS=("gh_Series","gh_CommonSeriesSummationFormulas")
BRIDGES={"src_12718_reverse_ratio_length","src_12736_invert_cube_total"}

def test_u2_stages_rotate_authentic_student_and_keep_chapter_positions(tmp_path,monkeypatch):
    from _practice_served_question import stored_answer
    from app import create_app
    from config import Config
    from models import SkillCurriculum,SkillInfo,TextbookExample,User,StudentProblemTypeMastery,db
    source=Path(os.getenv("MATHPROJECT_MATH2_READONLY_SOURCE_FIXTURE") or "instance/kumon_math.db").resolve()
    if not source.is_file():pytest.skip("Exact Math2 U2 source snapshot not available")
    with sqlite3.connect(source.as_uri()+"?mode=ro&immutable=1",uri=True) as conn:
        conn.row_factory=sqlite3.Row
        rows=[dict(x) for x in conn.execute("select * from textbook_examples where id between 12707 and 12743")]
    assert len(rows)==37
    chapter=rows[0]["source_chapter"]
    dbfile=tmp_path/"u2-stages.sqlite";uri="sqlite:///"+dbfile.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI",uri)
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",uri)
    monkeypatch.setenv("SEED_DB_ONLY","1")
    monkeypatch.setenv("SECRET_KEY","u2-sandbox-student-key-for-isolated-math2-acceptance")
    monkeypatch.setenv("MATHPROJECT_MATH2_ISOLATED_PREVIEW","1")
    monkeypatch.delenv("MATHPROJECT_MATH2_MIDDLE_STAGED",raising=False)
    caches=(policy._profiles,policy._catalog,policy._validated_routes,policy._math2_middle_unit,u2.unit)
    for c in caches:c.cache_clear()
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False)
    with app.app_context():
        assert Path(db.engine.url.database)==dbfile
        user=User(username="u2_auth_stage_fixture",password_hash="unused",role="student",curriculum_code="general")
        db.session.add(user)
        for sid in SKILLS:
            db.session.add(SkillInfo(skill_id=sid,skill_en_name=sid,skill_ch_name=sid,category="test",description="test",gemini_prompt="test",is_active=True))
            db.session.add(SkillCurriculum(skill_id=sid,curriculum="general",grade=10,volume="數學2",chapter=chapter,section=chapter,display_order=1))
        cols={c.name for c in TextbookExample.__table__.columns}
        db.session.add_all(TextbookExample(**{k:v for k,v in r.items() if k in cols}) for r in rows)
        db.session.commit();uid=user.id
        assert all(not policy.general_high_stage_routes(sid) for sid in SKILLS)
        from importlib import import_module
        for sid,bridge in zip(SKILLS,("src_12718_reverse_ratio_length","src_12736_invert_cube_total")):
            with pytest.raises(RuntimeError,match="u2_guided_bridge_disabled"):
                import_module("skills."+sid).generate(component_id=bridge,seed=0)
        normal_chapter=policy.general_high_chapter_preview("數學2",chapter)
        assert len(policy.checked_general_high_worksheet(normal_chapter))==15
    monkeypatch.setenv("MATHPROJECT_MATH2_MIDDLE_STAGED","1")
    policy._catalog.cache_clear()
    with app.app_context():
        plans={sid:policy.general_high_stage_routes(sid) for sid in SKILLS}
        assert [[sum(s==x for s,_ in plans[sid].values()) for x in policy.STAGE_KEYS] for sid in SKILLS]==[[5,9,11],[2,5,3]]
        assert not {f"src_{i}" for i in u2.REFERENCE_ONLY}.intersection(c for routes in plans.values() for _,ids in routes.values() for c in ids)
        assert policy.general_high_chapter_preview("數學2",chapter) is normal_chapter
    client=app.test_client()
    with client.session_transaction() as session:session.update(_user_id=str(uid),_fresh=True,current_curriculum="general")
    expected_ids=[x["example"] for x in normal_chapter["worksheet"]]
    import json,re
    for pos,rid in enumerate(expected_ids,1):
        page=client.get("/chapter-self-practice",query_string={"volume":"數學2","chapter":chapter,"item":pos})
        assert page.status_code==200,(pos,rid,page.status_code)
        q=json.loads(re.search(r"const CHAPTER_QUESTION = (\{.*?\}|null);",page.get_data(as_text=True))[1])
        assert q["textbook_example_id"]==rid
        if rid==12727:assert q.get("graded") is False
    with app.app_context():assert StudentProblemTypeMastery.query.count()==0
    seen_bridges=set()
    for sid in SKILLS:
        seen=set()
        for _ in plans[sid]:
            r=client.get("/get_next_question",query_string={"skill":sid,"level":1,"mode":"type_rotation"})
            q=r.get_json();assert r.status_code==200 and q and "correct_answer" not in q,q
            key=q["mastery_problem_type_id"];assert key not in seen,(sid,q)
            seen.add(key)
            a=stored_answer(q);body={"skill_id":sid,"question_uid":q["question_uid"]}
            if q["component_id"] in BRIDGES:
                seen_bridges.add(q["component_id"]);assert q["practice_scaffold"] and len(a) in (2,3)
                k=next(iter(a))
                for bad in ({p:v for p,v in a.items() if k!=p},{**a,k:"8675309"}):
                    resp=client.post("/check_answer",json={**body,"answers":bad})
                    assert resp.status_code==200 and resp.get_json().get("correct") is False,resp.get_json()
            if isinstance(a,list): a=",".join(map(str,a)) # exact-rational set uses a student textbox
            body["answers" if isinstance(a,dict) else "answer"]=a
            verdict=client.post("/check_answer",json=body)
            assert verdict.status_code==200 and verdict.get_json().get("correct") is True,(key,verdict.get_json())
        assert seen==set(plans[sid])
    assert seen_bridges==BRIDGES
    with app.app_context():
        row=db.session.get(TextbookExample,12736);row.problem_text+=" changed";db.session.commit()
        assert plans[SKILLS[0]]==policy.general_high_stage_routes(SKILLS[0])
        assert not policy.general_high_stage_routes(SKILLS[1])
    for c in caches:c.cache_clear()



def test_u2_bridge_answers_recomputed_without_domain_oracles():
    from core.general_high_math2_u2_bridge import curriculum_projection
    for seed in range(120):
        q=curriculum_projection(SKILLS[0],"src_12718_reverse_ratio_length",seed)
        a,z,total=q["givens"]; solutions=[]
        for r in range(2,10):
            terms=[a]
            while terms[-1]<z:terms.append(terms[-1]*r)
            if terms[-1]==z and sum(terms)==total:solutions.append([sum(terms[:-1]),r,len(terms)])
        assert len(solutions)==1 and solutions[0][0]>0
        assert list(q["correct_answer"].values())==list(map(str,solutions[0]))
        q=curriculum_projection(SKILLS[1],"src_12736_invert_cube_total",seed)
        S,=q["givens"]; subtotal=0; matches=[]
        for n in range(1,30):
            subtotal+=n**3
            if subtotal==S:matches.append([sum(range(1,n+1)),n])
        assert len(matches)==1 and list(q["correct_answer"].values())==list(map(str,matches[0]))
