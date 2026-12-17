import json
import re
from pathlib import Path
from hashlib import sha256

from _practice_served_question import stored_question


def test_u5_native_stage_and_references(tmp_path,monkeypatch):
    from config import Config
    from app import create_app
    from models import User,SkillInfo,SkillCurriculum,TextbookExample,db
    from core.general_high_practice_policy import general_high_stage_routes,_catalog
    from core.general_high_math2_u5_staged import unit
    roots=unit()
    data=json.loads((Path(__file__).parent/"fixtures/math2_u5_staged_catalog.json").read_text(encoding="utf8"))
    path=tmp_path/"u5.db"
    uri=f"sqlite:///{path.as_posix()}"
    for k,v in dict(MATHPROJECT_DATABASE_URI=uri,MATHPROJECT_MATH2_ISOLATED_PREVIEW="1",SEED_DB_ONLY="1",SECRET_KEY="isolated-u5-native-stage-scratch-only").items():
        monkeypatch.setenv(k,v)
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",uri)
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False,WTF_CSRF_ENABLED=False)
    with app.app_context():
        assert Path(db.engine.url.database)==path
        u=User(username="u5_isolated_student",password_hash="unused",role="student",curriculum_code="general")
        db.session.add(u)
        for s in roots["skills"]:
            db.session.add(SkillInfo(skill_id=s,skill_en_name=s,skill_ch_name=s,category="test",description="test",gemini_prompt="test",is_active=True))
            db.session.add(SkillCurriculum(skill_id=s,curriculum="general",grade=1,volume=roots["volume"],chapter=roots["unit"],section=roots["unit"],display_order=1))
        cols={x.name for x in TextbookExample.__table__.columns}
        for row in data:db.session.add(TextbookExample(**{k:v for k,v in row.items() if k in cols}))
        db.session.commit()
        uid=u.id
    c=app.test_client()
    with c.session_transaction() as sess:sess.update(_user_id=str(uid),_fresh=True,current_curriculum="general")
    with app.test_request_context():
        assert all(not general_high_stage_routes(s) for s in roots["skills"])
    monkeypatch.setenv("MATHPROJECT_MATH2_MIDDLE_STAGED","1")
    _catalog.cache_clear()
    totals={s:0 for s in ("basic","advanced","assessment")}
    seen=[]
    for skill in roots["skills"]:
        with app.test_request_context():
            routes=general_high_stage_routes(skill)
        assert routes
        for stage,_ in routes.values():totals[stage]+=1
        for j in range(len(routes)):
            r=c.get("/get_next_question",query_string=dict(skill=skill,mode="type_rotation",gen_seed=17))
            q=r.get_json()
            assert r.status_code==200,(skill,q)
            s=stored_question(q);ans=s["correct_answer"]
            kind=q["mastery_problem_type_id"];cid=q["component_id"]
            assert kind not in seen and q["practice_stage"]==routes[kind][0] and cid in routes[kind][1]
            assert "correct_answer" not in q
            seen.append(kind)
            def send(a):
                return c.post("/check_answer", json=dict(skill_id=skill,question_uid=q["question_uid"],answer=a)).get_json()
            if cid.endswith(("_multiset_foundation","_inverse_coefficient")):
                k=next(iter(ans))
                for bad in ({j:v for j,v in ans.items() if j!=k},{**ans,k:"BAD"}):
                    assert send(bad)["correct"] is False
            if isinstance(ans,list):ans=",".join(map(str,ans))
            assert send(ans)["correct"] is True,(cid,ans,q)

    assert totals==dict(basic=9,advanced=12,assessment=15)
    for i in (12838,12845):
        r=c.get("/get_next_question",query_string={"skill":"gh_BinomialTheorem","textbook_example_id":i})
        assert r.status_code==200 and r.get_json()["check_mode"]=="ungraded_self_study"
    ordered=[]
    for j,slot in enumerate(roots["worksheet"],1):
        r=c.get("/chapter-self-practice",query_string=dict(volume=roots["volume"],chapter=roots["unit"],item=j))
        assert r.status_code==200,(j,r.status_code)
        question=json.loads(re.search(r"const CHAPTER_QUESTION = (\{.*?\}|null);",r.get_data(as_text=True))[1])
        ordered.append(question["textbook_example_id"])
    assert ordered==[slot["example"] for slot in roots["worksheet"]]

    raw=c.get("/get_next_question",query_string={"skill":"gh_Combination","textbook_example_id":12834})
    assert raw.status_code==200
    q=raw.get_json()
    assert q["image_assets"]
    original=c.get(q["image_assets"][0]["url"])
    assert original.status_code==200
    source=next(row for row in data if row["id"]==12834)
    assert sha256(original.data).hexdigest()==json.loads(source["notes"])["image_assets"][0]["sha256"]
    # All distinct pairs minus extra diameter pairs; all triples except the four all-diameter triples.
    from math import comb
    assert 45-comb(4,2)+1==40 and comb(10,3)-comb(4,3)==116
    ans={"part_1":"\u2462","part_2":"116"}
    response=c.post("/check_answer",json=dict(skill_id=q["skill_id"],question_uid=q["question_uid"],answer=ans)).get_json()
    assert response["correct"] is True,response
    _catalog.cache_clear()


def test_prerequisite_bridges_exact_oracles():
    from itertools import permutations
    from sympy import Symbol, expand
    from core.general_high_math2_u5_scaffolds import COMB,BINO,COMPONENTS,generate
    x=Symbol("x")
    for seed in range(60):
        q=generate(COMB,COMPONENTS[COMB],seed)
        letters=re.search(r"([A-Z](?:, [A-Z])+)",q["question"])[1].split(", ")
        outcomes=set(permutations(letters,3))
        assert list(map(int,q["answer"].values()))==[
            sum(len(set(t))==3 for t in outcomes),sum(len(set(t))==2 for t in outcomes),len(outcomes)]
        q=generate(BINO,COMPONENTS[BINO],seed)
        n,k,_=map(int,re.findall(r"\^\{(\d+)\}",q["question"])[:3])
        expected=int(re.search(r"\$(-?\d+)\$",q["question"])[1])
        f,g,a=list(map(int,q["answer"].values()))
        pol=expand((1+x)**n)
        assert pol.coeff(x,k)==f and pol.coeff(x,k-1)==g and expand((1+a*x)*pol).coeff(x,k)==expected
