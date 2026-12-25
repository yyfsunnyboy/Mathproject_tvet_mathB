from fractions import Fraction
from core import junior_kangxuan_1down_61_candidate as d
from core.checkers.multi_part_answer_checker import _check_part
from core.practice_student_payload import student_question_payload

def test_ch6_every_20_seeds_and_exact_numeric():
    for op,n in d.OPERATIONS.items():
        for seed in range(20):
            q=d.generate(n,seed);m=d.build(seed,op);assert d.validate(m);assert d.adapt(m,domain_operation=op)==q
            public=student_question_payload(q)
            assert not set(public)&{"answer","correct_answer","reference_solution","reference_drawings","reference_image","audit_data"}
            for p in q["answer_contract"].get("parts",[]):
                v=q["correct_answer"][p["key"]];args=dict(expected_answer=v,checker=p["checker"],equivalence_type=p["equivalence_type"],part=p)
                assert _check_part(student_answer=v,**args)
                assert not _check_part(student_answer="x_wrong",**args)
                if p["checker"]=="rational_checker":
                    f=Fraction(v);assert _check_part(student_answer=f"{f.numerator*2}/{f.denominator*2}",**args)
                    if f.denominator in (1,2,4,5,8,10,20,25,40,50,100):assert _check_part(student_answer=str(float(f)),**args)

def test_ch6_actual_flask_practice_24_and_pure_reference(monkeypatch):
    from app import app
    from models import User,SkillInfo,PracticeAttempt,db
    from core import junior_kangxuan_1down_runtime as down
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current
    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        u=User(username="kx_ch6_fixture",email="kx_ch6_fixture@example.invalid",password_hash="synthetic",role="student");db.session.add(u)
        for sk in d.SKILLS:
            if not db.session.get(SkillInfo,sk):db.session.add(SkillInfo(skill_id=sk,skill_en_name="fixture",skill_ch_name="fixture",description="fixture",gemini_prompt="fixture"))
        db.session.commit();uid=str(u.id)
    catalog={m["source_anchor_id"]:dict(textbook_example_id=490000+m["order"],source_anchor_id=m["source_anchor_id"],skill_id=m["skill_id"],operation=op,mastery_type=op,stage=m["stage"],worksheet_order=m["assessment_position"],graded=m["order"] not in d.PURE,needs_drawing_review=m["order"] in d.PURE) for op,m in d.FORMAL.items()}
    target=[None]
    monkeypatch.setattr(down,"_fresh_catalog",lambda domain:({d.anchor(target[0]):catalog[d.anchor(target[0])]} if target[0] else catalog) if domain.DOMAIN_KEY==d.DOMAIN_KEY else {})
    orig=dispatch.resolve_operation_callables
    monkeypatch.setattr(dispatch,"resolve_operation_callables",lambda dom,op:dict(handler=d.build,validator=d.validate,payload_adapter=d.adapt) if dom==d.DOMAIN_KEY else orig(dom,op))
    with app.test_client() as client:
        with client.session_transaction() as ses:ses["_user_id"]=uid;ses["_fresh"]=True
        import re
        for skill in {d.skill_for(n) for n in d.PURE}:
            page=client.get("/practice/"+skill);assert page.status_code==200
            links=re.findall(r'<a\b[^>]*\bhref="([^"]*)"', page.get_data(as_text=True))
            for n in d.PURE:
                if d.skill_for(n)==skill:assert not any(d.anchor(n) in href for href in links)
        for op,n in d.OPERATIONS.items():
            target[0]=n;skill=d.skill_for(n)
            query={"skill":skill,"mode":"type_rotation"}
            if n in d.PURE:
                query["component_id"]=d.anchor(n)
                assert client.get("/practice/"+skill,query_string={"component_id":d.anchor(n)}).status_code==200
            res=client.get("/get_next_question",query_string=query)
            assert res.status_code==200,(op,res.get_data(as_text=True)[:400])
            public=res.get_json();q=get_current();assert q["problem_type_id"]==op
            assert "reference_image" not in res.get_json()
            if n in d.PURE:
                assert q["check_mode"]=="ungraded_self_study" and res.get_json().get("graded") is False
                with app.app_context():before=PracticeAttempt.query.filter_by(student_id=int(uid)).count()
                res=client.post("/check_answer",json={"skill_id":skill,"question_uid":q["question_uid"],"answer":"","reference_only":True})
                assert res.status_code==200,(op,res.get_data(as_text=True)[:400])
                o=res.get_json();assert o["graded"] is False and o["correct"] is None and o["reference_image"].startswith("data:image/svg+xml;base64,")
                with app.app_context():assert PracticeAttempt.query.filter_by(student_id=int(uid)).count()==before
            else:
                a=dict(q["correct_answer"]);b=dict(a);b[next(iter(b))]="wrong_value"
                for answers,expect in ((b,False),(a,True)):
                    body={"skill_id":skill,"question_uid":q["question_uid"],"answer":answers}
                    res=client.post("/check_answer",json=body)
                    assert res.status_code==200,(op,res.get_data(as_text=True)[:400])
                    result=res.get_json()
                    assert result["correct"] is expect,(op,result)
                    if n in d.MIXED:
                        assert ("geometry_reference_solution" in result) is expect
                        if n!=5:assert ("reference_image" in result) is expect

        # All eight chapter slots include two genuine generated drawing exercises, no attempts.
        target[0]=None
        with app.app_context():before=PracticeAttempt.query.filter_by(student_id=int(uid)).count()
        for pos,n in enumerate(range(30,38),1):
            res=client.get("/chapter-self-practice",query_string={"volume":d.SCOPE[1],"chapter":d.SCOPE[2],"section":d.SCOPE[3],"item":pos})
            assert res.status_code==200,(n,res.status_code)
            q=get_current();assert q["problem_type_id"]==d.operation_id(n)
            before_uid=q["question_uid"]
            with client.session_transaction() as ses:before_seeds=dict(ses["junior_worksheet_seeds_6-1"])
            # A real form POST followed by the 303 GET must yield an immediately gradable new UID.
            res=client.post("/chapter-self-practice",query_string={"volume":d.SCOPE[1],"chapter":d.SCOPE[2],"section":d.SCOPE[3],"item":pos},data={"action":"regenerate"},follow_redirects=True)
            assert res.status_code==200 and len(res.history)==1 and res.history[0].status_code==303
            q=get_current();assert q["problem_type_id"]==d.operation_id(n) and q["question_uid"]!=before_uid
            with client.session_transaction() as ses:
                after_seeds=ses["junior_worksheet_seeds_6-1"]
                assert all(after_seeds[k]==v for k,v in before_seeds.items() if k!=str(pos))
            if n in d.PURE:
                assert q["check_mode"]=="ungraded_self_study"
                res=client.post("/check_answer",json={"skill_id":d.skill_for(n),"question_uid":q["question_uid"],"answer":"","reference_only":True})
                assert res.status_code==200,(n,res.status_code)
                result=res.get_json();assert result["graded"] is False and result["correct"] is None and result["reference_image"].startswith("data:image/svg+xml;base64,")
                continue
            right=dict(q["correct_answer"]);wrong=dict(right);wrong[next(iter(wrong))]="wrong_value"
            for answer,expect in ((wrong,False),(right,True)):
                res=client.post("/check_answer",json={"skill_id":d.skill_for(n),"question_uid":q["question_uid"],"answer":answer})
                assert res.status_code==200,(n,res.status_code)
                result=res.get_json();assert result["correct"] is expect,(n,result)
                if n in d.MIXED:assert ("reference_image" in result) is expect
        with app.app_context():assert PracticeAttempt.query.filter_by(student_id=int(uid)).count()==before
