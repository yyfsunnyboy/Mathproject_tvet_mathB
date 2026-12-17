import json
import re
from pathlib import Path
from hashlib import sha256

from _practice_served_question import stored_question


def test_u3_native_stage_and_reference(tmp_path,monkeypatch):
    from config import Config
    from app import create_app
    from models import User,SkillInfo,SkillCurriculum,TextbookExample,db
    from core.general_high_practice_policy import general_high_stage_routes,_catalog
    from core.general_high_math2_u3_staged import unit
    roots=unit()
    data=json.loads((Path(__file__).parent/"fixtures/math2_u3_staged_catalog.json").read_text(encoding="utf8"))
    path=tmp_path/"u3.db"
    uri=f"sqlite:///{path.as_posix()}"
    for k,v in dict(MATHPROJECT_DATABASE_URI=uri,MATHPROJECT_MATH2_ISOLATED_PREVIEW="1",SEED_DB_ONLY="1",SECRET_KEY="isolated-u3-native-stage-scratch-only").items():
        monkeypatch.setenv(k,v)
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",uri)
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False,WTF_CSRF_ENABLED=False)
    with app.app_context():
        assert Path(db.engine.url.database)==path
        u=User(username="u3_isolated_student",password_hash="unused",role="student",curriculum_code="general")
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
            if cid in ("src_12756","src_12773"):
                assert q["image_assets"]
                source=next(item for item in data if item["id"]==int(cid[4:]))
                image=c.get(q["image_assets"][0]["url"])
                assert image.status_code==200
                assert sha256(image.data).hexdigest()==json.loads(source["notes"])["image_assets"][0]["sha256"]
            seen.append(kind)
            def send(a):
                return c.post("/check_answer", json=dict(skill_id=skill,question_uid=q["question_uid"],answer=a)).get_json()
            if cid.endswith(("_symbolic_negation","_overlap_bounds")):
                k=next(iter(ans))
                for bad in ({j:v for j,v in ans.items() if j!=k},{**ans,k:"BAD"}):
                    assert send(bad)["correct"] is False
            if isinstance(ans,list):ans=",".join(map(str,ans))
            assert send(ans)["correct"] is True,(cid,ans,q)
    assert totals==dict(basic=10,advanced=10,assessment=11)
    r=c.get("/get_next_question",query_string={"skill":"gh_LogicAndSets","textbook_example_id":12746})
    assert r.status_code==200 and r.get_json()["check_mode"]=="ungraded_self_study"
    r=c.get("/chapter-self-practice",query_string=dict(volume=roots["volume"],chapter=roots["unit"],item=11))
    assert r.status_code==200
    data=json.loads(re.search(r"const CHAPTER_QUESTION = (\{.*?\}|null);",r.get_data(as_text=True))[1])
    assert data["component_id"]=="src_12773" and data.get("image_assets")
    assert "13"==str(stored_question(data)["correct_answer"])
    _catalog.cache_clear()


def test_bridge_ignores_no_actual_math():
    from itertools import product
    from core.general_high_math2_u3_scaffolds import LOGIC,COUNTING,COMPONENTS,generate
    for seed in range(60):
        q=generate(LOGIC,COMPONENTS[LOGIC],seed)
        for i,p in enumerate(q["answer_contract"]["parts"]):
            truth=lambda l,r: not (l and r if i==0 else l or r)
            key=[]
            for c in p["choices"]:
                text=c["text"].strip("$")
                vals=[r"\neg" in x for x in re.split(r"\\(?:lor|land)",text)]
                either=r"\lor" in text
                def candidate(l,r):
                    a,b=[not v if n else v for n,v in zip(vals,(l,r))]
                    return (a or b) if either else (a and b)
                if all(candidate(l,r)==truth(l,r) for l,r in product((False,True),repeat=2)):
                    key.append(c["key"])
            assert key==[q["answer"][p["key"]]]
        q=generate(COUNTING,COMPONENTS[COUNTING],seed)
        n,a,b=map(int,re.findall(r"(\d+) \u4eba",q["question"]))
        # Enumerate occupancy count outside A, and hence every attainable overlap.
        overlaps=[b-out for out in range(b+1) if out<=n-a and 0<=b-out<=a]
        assert list(map(int,q["answer"].values()))==[b-min(overlaps),min(overlaps),max(overlaps)]


def test_tree_drawing_and_numeric_grading_are_clearly_distinct():
    from skills import gh_CountingPrinciples
    note = '請在手寫區畫樹狀圖，完成後可依參考解自我檢查。系統只檢核作答欄的個數，不自動評判圖形。'
    for component in ("src_12749", "src_12756"):
        for seed in (4, 14, 24):
            problem = gh_CountingPrinciples.generate(component_id=component, seed=seed)
            assert problem["question_text"].endswith(note)
            assert problem["question"].endswith(note)
            assert problem["answer_contract"]["presentation_mode"] in ("short_answer", "multiple_inputs")
            assert problem["explanation_steps"]
