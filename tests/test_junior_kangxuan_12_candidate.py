import re
from collections import Counter
from types import SimpleNamespace
from core import junior_kangxuan_12_candidate as c
from core.checkers.multi_part_answer_checker import check_multi_part_answer

def test_native_candidate_and_denominators(tmp_path):
    from scripts.prepare_junior_kangxuan_12_v3_candidate import prepare
    proof=prepare(tmp_path/"pending")
    assert set(proof["blockers"])=={"human_review_not_approved","approved_revision_mismatch"}
    assert len(c.OPERATIONS)==len({c.anchor(i) for i in range(1,39)})==38
    counts=[Counter({c.mastery_for(i):c.stage(i) for i in range(1,39) if c.skill_for(i)==owner}.values()) for owner in c.SKILLS]
    assert [tuple(row[k] for k in ("basic","advanced","assessment")) for row in counts]==[(6,5,0),(3,1,1),(1,9,2),(5,2,1)]
    for operation, order in c.OPERATIONS.items():
        assert len({c.generate(order,seed)["question_text"] for seed in range(20)})>=2
        for seed in range(20):
            matrix=c.build(seed=seed,domain_operation=operation)
            assert c.validate(matrix)
            p=c.adapt(matrix,domain_operation=operation)
            expected=p["correct_answer"]
            grade=lambda x:check_multi_part_answer(x,expected,answer_contract=p["answer_contract"])["is_correct"]
            assert grade(expected)
            assert not grade(dict(expected,part_1="9999999"))
            assert not grade(dict(list(expected.items())[1:]))
            if order in (27,28):
                a,b=expected["part_1"].split(",")
                assert grade({"part_1":f"{b},{a}"})
                assert not grade({"part_1":f"{a},{b},{a}"})
            if order==35:
                assert len(expected)==6
            if order in (1,2,5,6):
                assert p["visual_spec"]["kind"]=="number_line_canvas"
                assert all(point.get("label_only") for point in p["visual_spec"]["points"])

def test_independent_math_oracle_and_source_slot_integrity(monkeypatch):
    def signed(x):
        return int(x.replace("−","-"))
    for seed in range(20):
        p=c.generate(21,seed)
        a,b=map(int,re.findall(r"[0-9]+",p["question_text"])[1:3])
        assert p["reference_solution"][0].endswith(f"{-(a+b)}。")
        assert p["correct_answer"]=={"part_1":"是","part_2":"是"}
        p=c.generate(37,seed)
        x,y=(signed(x) for x in re.findall(r"[−-]?[0-9]+",p["question_text"]))
        assert p["correct_answer"]=={"part_1":str(y-x),"part_2":str((x+y)//2)}
        p=c.generate(36,seed)
        high,low=(signed(x) for x in re.findall(r"[−-]?[0-9]+",p["question_text"]))
        assert p["correct_answer"]=={"part_1":str(high-low)}
    monkeypatch.setattr(c,"reviewed_order",lambda row:row.order)
    rows=[SimpleNamespace(id=54300+i,order=i) for i in range(1,39)]
    catalog=c.resolve_catalog(rows)
    assert len(catalog)==38
    assert len({entry["mastery_type"] for entry in catalog.values()})==36
    assert catalog[c.anchor(3)]["mastery_type"]==catalog[c.anchor(4)]["mastery_type"]
    assert catalog[c.anchor(7)]["mastery_type"]==catalog[c.anchor(8)]["mastery_type"]
    assert len([r for r in catalog.values() if r["worksheet_order"] is not None])==4
    assert not c.resolve_catalog(rows[:-1])
    assert not c.resolve_catalog(rows+[rows[0]])

def test_authenticated_routes_and_separate_worksheet(monkeypatch):
    from app import app
    from models import SkillInfo, User, StudentProblemTypeMastery, db
    from core import junior_kangxuan_11_runtime as r
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current

    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        user=User(username="kx12-stage-fixture",role="student",password_hash="session-fixture")
        db.session.add(user)
        for skill in c.SKILLS:
            if not db.session.get(SkillInfo,skill):
                db.session.add(SkillInfo(skill_id=skill,skill_en_name="fixture",skill_ch_name="fixture",
                                         description="fixture",gemini_prompt="fixture"))
        db.session.commit()
        uid=str(user.id)
    with app.test_request_context():
        assert r.worksheet(c.SCOPE[3])==[]
    monkeypatch.setattr(c,"reviewed_order",lambda row:row.order)
    catalog=c.resolve_catalog([SimpleNamespace(id=12000+i,order=i) for i in range(1,39)])
    monkeypatch.setattr(r,"_fresh_catalog_12",lambda:catalog)
    def native(domain,key):
        assert domain==c.DOMAIN_KEY and key in c.OPERATIONS
        return {"handler":c.build,"validator":c.validate,"payload_adapter":c.adapt}
    monkeypatch.setattr(dispatch,"resolve_operation_callables",native)
    monkeypatch.setitem(app.config,"WTF_CSRF_ENABLED",False)
    with app.test_client() as client:
        with client.session_transaction() as session:
            session["_user_id"]=uid
            session["_fresh"]=True
        skill=c.skill_for(1)
        start=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation"})
        assert start.status_code==200
        assert start.get_json()["visual_spec"]["kind"]=="number_line_canvas"
        assert start.get_json()["total_types"]==11
        def submit(question, payload):
            return client.post("/check_answer",
                json={"skill_id":question["skill_id"],"question_uid":question["question_uid"],**payload}).get_json()
        assert submit(get_current(),{"answer":get_current()["correct_answer"]})["mastered_types"]==1
        query={"volume":c.SCOPE[1],"chapter":c.SCOPE[2],"section":c.SCOPE[3]}
        for pos in range(1,5):
            response=client.get("/chapter-self-practice",query_string=dict(query,item=pos))
            assert response.status_code==200
            q=get_current()
            assert q["chapter_assessment"] and q["problem_type_id"] in c.OPERATIONS
            assert not submit(q,{"answer":{"part_1":"99999999"}})["correct"]
            assert submit(q,{"answer":q["correct_answer"]})["correct"]
            if pos==2:
                assert q["problem_type_id"]=="junior_kx_12_src36"
                answer=q["correct_answer"]["part_1"]
                assert submit(q,{"answer":{"part_1":answer+"°C"}})["correct"]
                assert not submit(q,{"answer":{"part_1":answer+"°F"}})["correct"]
            if pos==4:
                assert submit(q,{"reference_only":True})["error_code"]=="REFERENCE_NOT_AVAILABLE"
        changed=client.post("/chapter-self-practice",query_string=dict(query,item=1),data={"action":"regenerate"})
        assert changed.status_code==303 and "1-2" in changed.location
        with client.session_transaction() as session:
            assert "junior_worksheet_seeds_1-2" in session
            assert "junior_worksheet_seeds_1-1" not in session
        assert StudentProblemTypeMastery.query.filter_by(user_id=int(uid)).count()==1
