
"""U4 fixed-source stage routes through the actual authenticated student interface."""
import json
import os
from pathlib import Path
import re
import sqlite3

import pytest
from core import general_high_practice_policy as policy
from core import general_high_math2_u4_staged as u4

SKILLS=("gh_LinearPermutation","gh_PermutationWithIdenticalItems","gh_RepeatedPermutation")
DIST={"src_12804","src_12805","src_12806","src_12807"}

def test_u4_exact_stage_practice_and_chapter_roles(tmp_path,monkeypatch):
    from _practice_served_question import stored_answer
    from app import create_app
    from config import Config
    from models import SkillCurriculum,SkillInfo,TextbookExample,User,StudentProblemTypeMastery,db
    original=Path(os.getenv("MATHPROJECT_MATH2_READONLY_SOURCE_FIXTURE") or "instance/kumon_math.db").resolve()
    if not original.is_file():pytest.skip("Exact U4 textbook snapshot not available")
    with sqlite3.connect(original.as_uri()+"?mode=ro&immutable=1",uri=True) as conn:
        conn.row_factory=sqlite3.Row
        rows=[dict(x) for x in conn.execute("select * from textbook_examples where id between 12774 and 12811")]
    assert len(rows)==38
    chapter=rows[0]["source_chapter"]
    target=tmp_path/"u4-stage.sqlite";uri="sqlite:///"+target.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI",uri)
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",uri)
    monkeypatch.setenv("SEED_DB_ONLY","1")
    monkeypatch.setenv("SECRET_KEY","u4-authenticated-sandbox-acceptance-long-test-key")
    monkeypatch.setenv("MATHPROJECT_MATH2_ISOLATED_PREVIEW","1")
    monkeypatch.delenv("MATHPROJECT_MATH2_MIDDLE_STAGED",raising=False)
    caches=(policy._profiles,policy._catalog,policy._validated_routes,policy._math2_middle_unit,u4.unit)
    for cache in caches:cache.cache_clear()
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False)
    with app.app_context():
        assert Path(db.engine.url.database)==target
        student=User(username="u4_stage_fixture",password_hash="unused",role="student",curriculum_code="general")
        db.session.add(student)
        for sid in SKILLS:
            db.session.add(SkillInfo(skill_id=sid,skill_en_name=sid,skill_ch_name=sid,category="test",description="test",gemini_prompt="test",is_active=True))
            db.session.add(SkillCurriculum(skill_id=sid,curriculum="general",grade=10,volume="數學2",chapter=chapter,section=chapter,display_order=1))
        cols={c.name for c in TextbookExample.__table__.columns}
        db.session.add_all(TextbookExample(**{k:v for k,v in row.items() if k in cols}) for row in rows)
        db.session.commit();student_id=student.id
        assert all(not policy.general_high_stage_routes(sid) for sid in SKILLS)
        old=policy.general_high_chapter_preview("數學2",chapter)
        assert len(policy.checked_general_high_worksheet(old))==18
    monkeypatch.setenv("MATHPROJECT_MATH2_MIDDLE_STAGED","1")
    policy._catalog.cache_clear()
    with app.app_context():
        plans={s:policy.general_high_stage_routes(s) for s in SKILLS}
        assert [[sum(t==k for t,_ in p.values()) for k in policy.STAGE_KEYS] for p in plans.values()]==[[5,5,9],[3,3,3],[2,2,4]]
        assert not {"src_12800","src_12801"}.intersection(i for plan in plans.values() for _,ids in plan.values() for i in ids)
        assert len({kind for kind,(_,ids) in plans[SKILLS[2]].items() if set(ids)&DIST})==4
        assert policy.general_high_chapter_preview("數學2",chapter) is old
    client=app.test_client()
    with client.session_transaction() as sess:sess.update(_user_id=str(student_id),_fresh=True,current_curriculum="general")
    for index,slot in enumerate(old["worksheet"],1):
        r=client.get("/chapter-self-practice",query_string=dict(volume="數學2",chapter=chapter,item=index))
        assert r.status_code==200,(index,slot)
        q=json.loads(re.search(r"const CHAPTER_QUESTION = (\{.*?\}|null);",r.get_data(as_text=True))[1])
        assert q["textbook_example_id"]==slot["example"]
        if slot["example"]==12800:
            assert q["skill_id"]=="gh_LinearPermutation"
            grades=client.post("/check_answer",json=dict(skill_id=q["skill_id"],question_uid=q["question_uid"],answers=stored_answer(q)))
            assert grades.get_json()["correct"]
        if slot["example"]==12801:
            assert q["graded"] is False
            verdict=client.post("/check_answer",json=dict(skill_id=q["skill_id"],question_uid=q["question_uid"],reference_only=True))
            assert verdict.get_json()["graded"] is False
    with app.app_context():
        assert StudentProblemTypeMastery.query.count()==0
        assert db.session.get(TextbookExample,12800).skill_id==SKILLS[1]
    seen_distribution=set()
    for sid,plan in plans.items():
        seen=set()
        for _ in plan:
            route=client.get("/get_next_question",query_string=dict(skill=sid,mode="type_rotation",level=1,gen_seed=3))
            q=route.get_json();assert route.status_code==200 and "correct_answer" not in q,q
            key=q["mastery_problem_type_id"];assert key not in seen,(key,q)
            seen.add(key)
            a=stored_answer(q)
            body=dict(skill_id=sid,question_uid=q["question_uid"])
            if q["component_id"] in DIST:
                seen_distribution.add(q["component_id"])
                assert len(a)==(3 if q["component_id"]=="src_12805" else 2)
                k=next(iter(a));wrong={**a,k:"8675309"}
                assert not client.post("/check_answer",json={**body,"answers":wrong}).get_json()["correct"]
            if isinstance(a,list):a=",".join(map(str,a))
            verdict=client.post("/check_answer",json={**body,"answers" if isinstance(a,dict) else "answer":a})
            assert verdict.status_code==200 and verdict.get_json()["correct"],(key,verdict.get_json())
        assert seen==set(plan)
    assert seen_distribution==DIST
    with app.app_context():
        db.session.get(TextbookExample,12804).problem_text+=" unreviewed"
        db.session.commit()
        assert not policy.general_high_stage_routes(SKILLS[2])
        assert all(policy.general_high_stage_routes(s) for s in SKILLS[:2])
    for cache in caches:cache.cache_clear()


@pytest.mark.parametrize("rid", range(12804, 12808))
def test_u4_four_distribution_sources_keep_different_mathematical_actions(rid):
    from functools import lru_cache
    from core.gencode.answer_grading import grade_answer_for_current_question
    from skills.gh_RepeatedPermutation import generate

    chinese = {"一":1,"二":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9,"十":10}
    # Exhaust every occupany vector by dynamic programming over each labelled
    # object's choice, then count cases from the stem instead of answer metadata.
    @lru_cache(maxsize=None)
    def distrib(n,b):
        if not n:
            return {(0,) * b:1}
        out = {}
        for occ, count in distrib(n-1,b).items():
            for i in range(b):
                v = list(occ)
                v[i] += 1
                j = tuple(v)
                out[j] = out.get(j,0) + count
        return out

    def count(n,b,when):
        return sum(w for occ,w in distrib(n,b).items() if when(occ))

    for seed in range(40):
        q = generate(component_id=f"src_{rid}",seed=seed)
        text = q["question_text"].replace("$","")
        answer=q["correct_answer"]
        if rid==12804:
            b,n=(chinese[k] for k in re.search(r"挖了(.)個.*未來的(.)個晚上",text).groups())
            expected=[count(n,b,lambda o:True),count(n,b,lambda o:all(o))]
        elif rid==12805:
            n=int(re.search(r"將 (\d+) 本",text)[1]); k=int(re.search(r"甲至少得 (\d+) 本",text)[1])
            b=next(j for z,j in (("甲、乙、丙、丁",4),("甲、乙、丙",3),("甲、乙",2)) if z in text)
            expected=[count(n,b,lambda o:True),count(n,b,lambda o:o[0]>=k),count(n,b,lambda o:o[0]==k)]
        elif rid==12806:
            b,n=re.search(r"有 (\d+) 種飲料可供選擇，(.)個人",text).groups();b=int(b);n=chinese[n]
            expected=[count(n,b,lambda o:True),count(n,b,lambda o:max(o)<=1)]
        else:
            head=re.search(r"有([A-D, ]+)(.)間房間",text)
            b=chinese[head[2]];cap=int(re.search(r"最多可住 (\d+) 人",text)[1])
            ns=[int(n) for n in re.findall(r"\([12]\)\s*(\d+)\s*人同時住宿",text)]
            assert len(ns)==2 and ns[0]<=cap<ns[1]
            expected=[count(n,b,lambda o:max(o)<=cap) for n in ns]
        assert list(answer.values())==list(map(str,expected)),(rid,seed,text,expected)
        assert grade_answer_for_current_question(answer,q,SKILLS[2])["correct"]
