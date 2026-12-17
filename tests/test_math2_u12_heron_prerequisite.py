"""Native student progression: Heron is taught on the same card before its unchanged exam."""
import json
import re
from itertools import permutations
from pathlib import Path
import sympy as sp

from _practice_served_question import stored_question
from core import general_high_math2_u12_heron_prerequisite as h


def expected(q):
    a,b,c=map(int,re.search(r"(\d+)\u3001(\d+)\u3001(\d+)",q["question"])[0].split("\u3001"))
    assert all(i+j>k for i,j,k in permutations((a,b,c)))
    # Independent area: cosine rule and sine-square identity, not Heron's product.
    result=sp.sqrt(4*a*a*b*b-(a*a+b*b-c*c)**2)/4
    return {"s":str(sp.Rational(a+b+c,2)),"area":str(result)}


def test_heron_oracle():
    from core.checkers.multi_part_answer_checker import check_multi_part_answer
    distinct=set()
    for seed in range(60):
        q=h.generate(seed)
        a=expected(q)
        distinct.add(q["question"])
        for data,correct in ((a,True),({"s":a["s"]},False),({**a,"area":"0"},False)):
            assert check_multi_part_answer(data,q["correct_answer"],answer_contract=q["answer_contract"])["overall_correct"] is correct
    assert len(distinct)>30


def test_u12_heron_native_progression(tmp_path,monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillInfo,SkillCurriculum,TextbookExample,User,db
    from core.general_high_practice_policy import general_high_stage_routes
    root=Path(__file__).resolve().parents[1]
    src=json.loads((root/"tests/fixtures/math2_u12_heron_catalog.json").read_text(encoding="utf8"))
    u=next(i for i in json.loads((root/"configs/general_high_math2_late_staged.json").read_text(encoding="utf8"))["units"] if "12 " in i["unit"])
    path=tmp_path/"heron.sqlite"
    uri="sqlite:///"+path.as_posix()
    for k,v in dict(MATHPROJECT_DATABASE_URI=uri,SEED_DB_ONLY="1",SECRET_KEY="isolated-u12-heron-tests-scratch-only",
                    MATHPROJECT_MATH2_ISOLATED_PREVIEW="1",MATHPROJECT_MATH2_LATE_CATALOG="1",MATHPROJECT_MATH2_LATE_STAGED="1").items():
        monkeypatch.setenv(k,v)
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",uri)
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False,WTF_CSRF_ENABLED=False)
    with app.app_context():
        assert Path(db.engine.url.database)==path
        u0=User(username="u12_heron_scratch",password_hash="unused",role="student",curriculum_code="general")
        db.session.add(u0)
        db.session.add(SkillInfo(skill_id=h.SKILL,skill_en_name=h.SKILL,skill_ch_name=h.SKILL,category="test",description="test",gemini_prompt="test",is_active=True))
        db.session.add(SkillCurriculum(skill_id=h.SKILL,curriculum="general",grade=1,volume=u["volume"],chapter=u["unit"],section=u["unit"],display_order=1))
        db.session.add(SkillInfo(skill_id=h.LESSON_OWNER,skill_en_name=h.LESSON_OWNER,skill_ch_name=h.LESSON_OWNER,category="test",description="test",gemini_prompt="test",is_active=True))
        for r in src:db.session.add(TextbookExample(**r))
        db.session.commit()
        uid=u0.id
    c=app.test_client()
    with c.session_transaction() as sess:sess.update(_user_id=str(uid),_fresh=True,current_curriculum="general")
    with app.test_request_context():
        routes=general_high_stage_routes(h.SKILL)
        assert {stage:sum(v[0]==stage for v in routes.values()) for stage in ("basic","advanced","assessment")}==dict(basic=3,advanced=2,assessment=2)
        assert routes["u12_assess_2101333_slot"]==("assessment",("src_2101333",))
    seen=[]
    for _ in range(len(routes)):
        r=c.get("/get_next_question",query_string=dict(skill=h.SKILL,mode="type_rotation",gen_seed=17))
        q=r.get_json();assert r.status_code==200,q
        kind=q["mastery_problem_type_id"]
        assert kind not in seen and q["practice_stage"]==routes[kind][0]
        seen.append(kind)
        assert "correct_answer" not in q
        def submit(a):
            res=c.post("/check_answer",json=dict(skill_id=h.SKILL,question_uid=q["question_uid"],answer=a))
            assert res.status_code==200,res.get_json()
            return res.get_json()["correct"]
        if kind==h.MASTERY:
            ans=expected({"question":q["question_text"]})
            assert not submit({"s":ans["s"]})
            assert not submit({**ans,"area":"0"})
        else:
            ans=stored_question(q)["correct_answer"]
        assert submit(ans),(kind,ans)
    assert set(seen)==set(routes)
    assert seen.index(h.MASTERY)<seen.index("u12_assess_2101333_slot")
    with app.app_context():
        example=db.session.get(TextbookExample,h.LESSON_ID)
        example.problem_text+=" DRIFT"
        db.session.commit()
    with app.test_request_context():
        remaining=general_high_stage_routes(h.SKILL)
        assert set(remaining)==set(routes)-{h.MASTERY}
