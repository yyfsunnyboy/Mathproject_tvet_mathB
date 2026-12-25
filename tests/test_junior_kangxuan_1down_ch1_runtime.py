"""First chapter integration through the shared student/assessment routes.

Synthetic catalog fixtures exercise all source bindings without pretending to
be signed approvals or touching real student records. Actual promotion is a
separate independent QA/deployment step.
"""
from types import SimpleNamespace
from collections import Counter


def test_first_chapter_student_runtime(monkeypatch):
    from app import app
    from models import SkillInfo,User,db,StudentProblemTypeMastery
    from core import junior_kangxuan_1down_runtime as down,junior_kangxuan_11_runtime as common
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current
    from core.practice_type_mastery import get_skill_type_progress
    from core.b1_practice_stages import pick_stage
    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    domains=tuple(d for d in down.domains() if d.SCOPE[2].startswith("1 ")); assert len(domains)==3
    with app.app_context():
        user=User(username="kx1down_ch1_fixture",email="kx1down_ch1_fixture@example.org",role="student",password_hash="unused-fixture")
        db.session.add(user)
        for d in domains:
            for sid in d.SKILLS:
                if not db.session.get(SkillInfo,sid):db.session.add(SkillInfo(skill_id=sid,skill_en_name="fixture",skill_ch_name="fixture",description="fixture",gemini_prompt="fixture"))
        db.session.commit(); uid=str(user.id)
    catalogs={}
    for i,d in enumerate(domains,1):
        monkeypatch.setattr(d,"reviewed_order",lambda row:row.order)
        rows=[SimpleNamespace(id=410000+i*100+n,order=n) for n in d.OPERATIONS.values()]
        catalog=d.resolve_catalog(rows); assert len(catalog)==len(rows)
        catalogs[d.DOMAIN_KEY]=catalog
        assert all(row["graded"] for row in catalog.values())
    monkeypatch.setattr(down,"_fresh_catalog",lambda domain:catalogs[domain.DOMAIN_KEY])
    original_dispatch=dispatch.resolve_operation_callables
    def resolve(domain,op):
        hit=next((d for d in domains if d.DOMAIN_KEY==domain),None)
        if hit:
            assert op in hit.OPERATIONS
            return {"handler":hit.build,"validator":hit.validate,"payload_adapter":hit.adapt}
        return original_dispatch(domain,op)
    monkeypatch.setattr(dispatch,"resolve_operation_callables",resolve)
    monkeypatch.setitem(app.config,"WTF_CSRF_ENABLED",False)
    with app.test_request_context():
        for d in domains:
            for skill in d.SKILLS:
                stages=get_skill_type_progress(int(uid),skill)["stages"]
                counts=Counter(row["stage"] for row in catalogs[d.DOMAIN_KEY].values() if row["skill_id"]==skill)
                assert {st["id"]:len(st["types"]) for st in stages}=={name:counts[name] for name in ("basic","advanced","assessment")}
                assert pick_stage(stages)
    with app.test_client() as client:
        with client.session_transaction() as ses:ses["_user_id"]=uid;ses["_fresh"]=True
        def submit(question,answer):
            return client.post("/check_answer",json={"skill_id":question["skill_id"],"question_uid":question["question_uid"],"answer":answer})
        for d in domains:
            for skill in d.SKILLS:
                page=client.get("/practice/"+skill);assert page.status_code==200
                assert b'<details id="math2-classroom-originals"' not in page.data
                res=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation"});assert res.status_code==200,res.get_data(as_text=True)[:300]
                q=get_current();assert q["skill_id"]==skill and q["problem_type_id"] in d.OPERATIONS and q["component_id"]==d.anchor(d.OPERATIONS[q["problem_type_id"]])
                assert "correct_answer" not in res.get_json()
                assert submit(q,{"part_1":"999999999"}).get_json()["correct"] is False
                assert submit(q,q["correct_answer"]).get_json()["correct"] is True
            _,volume,chapter,section=d.SCOPE
            slots=common.worksheet_scope(volume,chapter,section)[1]
            assert len(slots)==(5,3,5)[domains.index(d)]
            for s in slots:
                response=client.get("/chapter-self-practice",query_string={"volume":volume,"chapter":chapter,"section":section,"item":s["worksheet_order"]});assert response.status_code==200
                q=get_current();assert q["chapter_assessment"] and q["component_id"]==s["source_anchor_id"] and q["textbook_example_id"]==s["textbook_example_id"]
                assert submit(q,{"part_1":"999999999"}).get_json()["correct"] is False
                assert submit(q,q["correct_answer"]).get_json()["correct"] is True
        for domain, order, expected_groups in ((domains[0],19,["junior_solution_pairs"]),(domains[2],7,["junior_context_age"]),(domains[2],8,["junior_context_date"])):
            target=domain.anchor(order); skill=domain.skill_for(order)
            with monkeypatch.context() as m:
                m.setattr(down,"_fresh_catalog",lambda d: {target:catalogs[d.DOMAIN_KEY][target]} if d is domain else catalogs[d.DOMAIN_KEY])
                res=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation"}); assert res.status_code==200
                issued=res.get_json()
                assert get_current()["problem_type_id"]==domain.mastery_for(order)
                assert issued.get("keyboard_groups")==expected_groups,(order,issued.get("keyboard_groups"),issued.get("skill_id"))
        assert StudentProblemTypeMastery.query.filter_by(user_id=int(uid)).count()>=sum(len(d.SKILLS) for d in domains)
