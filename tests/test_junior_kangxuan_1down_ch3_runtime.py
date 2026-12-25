from types import SimpleNamespace
from fractions import Fraction
from core import junior_kangxuan_1down_31_candidate as a,junior_kangxuan_1down_32_candidate as b
from core.checkers.multi_part_answer_checker import _check_part
from core.practice_student_payload import student_question_payload

def test_every_ratio_and_proportion_seed_real_host_grading():
    for d in (a,b):
        for order in d.ORDERS:
            for seed in range(20):
                q=d.generate(order,seed)
                for p in q["answer_contract"]["parts"]:
                    v=q["answer"][p["key"]]
                    args=dict(expected_answer=v,checker=p["checker"],equivalence_type=p["equivalence_type"],part=p)
                    assert _check_part(student_answer=v,**args),(d.DOMAIN_KEY,order,seed,p)
                    assert not _check_part(student_answer="not_a_math_answer",**args)
                    assert not _check_part(student_answer="",**args)
                    if p["checker"]=="rational_checker":
                        r=Fraction(v)
                        assert _check_part(student_answer=str(r*2)+"/2" if r.denominator==1 else f"{r.numerator*2}/{r.denominator*2}",**args)
                    if p.get("required_form")=="junior_option_label_set":
                        choices=v.split(",")
                        if len(choices)>1:assert not _check_part(student_answer=choices[0],**args)
                        assert _check_part(student_answer=",".join(reversed(choices)),**args)
                public=student_question_payload(q)
                assert not set(public)&{"answer","correct_answer","reference_solution","variables","self_study_reference"}
                assert all("expected_answer" not in p for p in public["answer_contract"]["parts"])

def test_ratio_proportion_exact_semantics():
    from core.checkers.junior_ratio_proportion_checker import check_ratio,check_proportional_equation
    assert check_ratio("2.5:5","1:2")
    assert check_ratio("2:4","1:2") and not check_ratio("2:4","1:2",True)
    assert check_ratio("-2:3","2:-3",True)
    assert not check_ratio("1:0","1:2")
    assert check_proportional_equation("y=24/x","x*y=24")
    assert check_proportional_equation("x=24/y","x*y=24")
    assert check_proportional_equation("y=1.5x","y=3*x/2")
    assert check_proportional_equation("y=2πx","y=2*pi*x")
    assert not check_proportional_equation("y=6.28x","y=2*pi*x")
    assert not check_proportional_equation("xy(x-1)=24(x-1)","x*y=24")

def test_all_ch3_real_route_wrong_then_correct(monkeypatch):
    from app import app
    from models import User,SkillInfo,db
    from core import junior_kangxuan_1down_runtime as down
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current
    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        u=User(username="kx_ch3_fixture",email="kx_ch3_fixture@example.invalid",password_hash="synthetic",role="student");db.session.add(u)
        for d in (a,b):
            for skill in d.SKILLS:
                if not db.session.get(SkillInfo,skill):db.session.add(SkillInfo(skill_id=skill,skill_en_name="fixture",skill_ch_name="fixture",description="fixture",gemini_prompt="fixture"))
        db.session.commit();uid=str(u.id)
    catalogs={}
    for i,d in enumerate((a,b)):
        monkeypatch.setattr(d,"reviewed_order",lambda row:row.order)
        catalogs[d.DOMAIN_KEY]=d.resolve_catalog([SimpleNamespace(id=440000+i*100+n,order=n) for n in d.ORDERS])
    target=[None,None]
    monkeypatch.setattr(down,"_fresh_catalog",lambda d:({d.anchor(target[1]):catalogs[d.DOMAIN_KEY][d.anchor(target[1])]} if target[0] is d else catalogs.get(d.DOMAIN_KEY,{})) if target[1] is not None else catalogs.get(d.DOMAIN_KEY,{}))
    original=dispatch.resolve_operation_callables
    def resolve(dom,op):
        hit=next((d for d in (a,b) if d.DOMAIN_KEY==dom),None)
        return dict(handler=hit.build,validator=hit.validate,payload_adapter=hit.adapt) if hit else original(dom,op)
    monkeypatch.setattr(dispatch,"resolve_operation_callables",resolve)
    with app.test_client() as client:
        with client.session_transaction() as ses:ses["_user_id"]=uid;ses["_fresh"]=True
        for d in (a,b):
            for order in d.ORDERS:
                target[:]=[d,order];skill=d.skill_for(order)
                res=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation"});assert res.status_code==200,res.get_data(as_text=True)[:500]
                q=get_current();assert q["problem_type_id"]==d.FORMAL[order]["domain_operation"]
                correct=dict(q["correct_answer"]);wrong=dict(correct)
                first=next(iter(correct));wrong[first]="not_a_math_answer"
                for answers,expect in ((wrong,False),(correct,True)):
                    res=client.post("/check_answer",json={"skill_id":skill,"question_uid":q["question_uid"],"answer":answers})
                    assert res.status_code==200,(order,res.get_data(as_text=True)[:500])
                    assert res.get_json()["correct"] is expect,(d.DOMAIN_KEY,order,res.get_json())
        target[:]=[None,None]
        for d in (a,b):
            for skill in d.SKILLS:
                for _ in range(3):
                    res=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation"})
                    assert res.status_code==200,res.get_data(as_text=True)[:500]
                    assert get_current()["skill_id"]==skill


def test_ch3_realistic_tables_and_host_helper_regression():
    for seed in range(200):
        q=b.generate(1,seed)
        rows=q["table_data"]["rows"]
        for i in (0,2):
            xl,*xs=rows[i];yl,*ys=rows[i+1]
            xs=list(map(Fraction,xs));ys=list(map(Fraction,ys))
            if "正多邊形" in xl:assert all(y/x in range(3,9) for x,y in zip(xs,ys))
            if "長方形" in xl:assert all(y>2*x for x,y in zip(xs,ys))
            if "總容量" in yl:assert all(100<=y/x<=550 for x,y in zip(xs,ys))
            if "完成件數" in yl:assert all(y.denominator==1 for y in ys)
    for d in (a,b):
        for n in d.ORDERS:
            for seed in range(3):
                q=d.generate(n,seed)
                assert d.grade(q,q["correct_answer"])["all_correct"]
