import copy,json,io,base64
from fractions import Fraction
from core import junior_kangxuan_1down_41_candidate as a,junior_kangxuan_1down_42_candidate as b
from core.checkers.multi_part_answer_checker import _check_part,_check_drawing_part
from core.practice_student_payload import student_question_payload

def _response(v,p):
    return json.dumps({"segments":v["segments"]}) if p["input_type"]=="canvas" else v

def test_ch4_52_ops_20_seeds_real_equivalence_and_drawing():
    for d in (a,b):
        for op,n in d.OPERATIONS.items():
            for seed in range(20):
                q=d.generate(n,seed);m=d.build(seed,op);assert d.validate(m);assert d.adapt(m,domain_operation=op)==q
                for p in q["answer_contract"]["parts"]:
                    v=q["correct_answer"][p["key"]]
                    if p["input_type"]=="canvas":
                        r={"segments":v["segments"]};assert _check_drawing_part(json.dumps(r),p,q)
                        bad=copy.deepcopy(r);s=bad["segments"][0];k="lower_closed" if s["lower"] is not None else "upper_closed";s[k]=not s[k]
                        assert not _check_drawing_part(json.dumps(bad),p,q)
                        assert not _check_drawing_part("",p,q)
                    else:
                        args=dict(expected_answer=v,checker=p["checker"],equivalence_type=p["equivalence_type"],part=p)
                        assert _check_part(student_answer=v,**args),(op,seed,p,v)
                        assert not _check_part(student_answer="not_math",**args)
                        if p.get("required_form")=="junior_option_label_set" and "," in v:
                            assert not _check_part(student_answer=v.split(",")[0],**args)
                            assert _check_part(student_answer=",".join(reversed(v.split(","))),**args)
                public=student_question_payload(q)
                assert not set(public)&{"answer","correct_answer","reference_solution","reference_drawings","audit_data"}
                assert all("expected_drawing_spec" not in p and "segments" not in str(p.get("canvas")) for p in public["answer_contract"]["parts"])

def test_duet_real_ink_png_and_precise_fraction():
    from core.checkers.junior_duet_numberline import NumberLineSpec,plan_from_intervals,parse_inequality,simulate_strokes
    from core.checkers.junior_numberline_stroke_checker import grade_numberline_ink,grade_exact_numberline
    from PIL import Image,ImageDraw
    spec=NumberLineSpec(300,170,110,22,278,-8,8,1,3.5,80,4,20,1)
    def png(expr):
        strokes=simulate_strokes(spec,plan_from_intervals(parse_inequality(expr)),seed=3,wobble=.2)
        im=Image.new("RGBA",(300,170));draw=ImageDraw.Draw(im)
        for s in strokes:draw.line(s,fill=(29,78,216,255),width=4,joint="curve")
        out=io.BytesIO();im.save(out,format="PNG");return "data:image/png;base64,"+base64.b64encode(out.getvalue()).decode()
    e={"segments":[{"lower":"2","upper":None,"lower_closed":True,"upper_closed":False}],"axis_range":{"min":-8,"max":8,"tick_step":1}}
    assert grade_numberline_ink(png("x>=2"),e)
    assert not grade_numberline_ink(png("x>2"),e)
    assert not grade_numberline_ink(png("x<=2"),e)
    frac={"segments":[{"lower":"1/3","upper":None,"lower_closed":False,"upper_closed":False}],"axis_range":e["axis_range"]}
    assert grade_exact_numberline({"segments":frac["segments"]},frac)
    assert not grade_numberline_ink(png("x>1/3"),frac)
    assert not grade_exact_numberline({"segments":[{"lower":"0.33","upper":None,"lower_closed":False,"upper_closed":False}]},frac)

def test_ch4_actual_flask_all_52_wrong_correct(monkeypatch):
    from app import app
    from models import User,SkillInfo,db
    from core import junior_kangxuan_1down_runtime as down
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current
    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        u=User(username="kx_ch4_fixture",email="kx_ch4_fixture@example.invalid",password_hash="synthetic",role="student");db.session.add(u)
        for d in (a,b):
            for sk in d.SKILLS:
                if not db.session.get(SkillInfo,sk):db.session.add(SkillInfo(skill_id=sk,skill_en_name="fixture",skill_ch_name="fixture",description="fixture",gemini_prompt="fixture"))
        db.session.commit();uid=str(u.id)
    catalogs={d.DOMAIN_KEY:{m["source_anchor_id"]:dict(textbook_example_id=450000+i*100+m["order"],source_anchor_id=m["source_anchor_id"],skill_id=m["skill_id"],operation=op,mastery_type=op,stage=m["stage"],worksheet_order=m["assessment_position"],graded=True,needs_drawing_review=False) for op,m in d.FORMAL.items()} for i,d in enumerate((a,b))}
    target=[None,None]
    monkeypatch.setattr(down,"_fresh_catalog",lambda d:({d.anchor(target[1]):catalogs[d.DOMAIN_KEY][d.anchor(target[1])]} if target[0] is d else catalogs.get(d.DOMAIN_KEY,{})) if target[1] is not None else catalogs.get(d.DOMAIN_KEY,{}))
    orig=dispatch.resolve_operation_callables
    def resolve(dom,op):
        hit=next((d for d in (a,b) if d.DOMAIN_KEY==dom),None)
        return dict(handler=hit.build,validator=hit.validate,payload_adapter=hit.adapt) if hit else orig(dom,op)
    monkeypatch.setattr(dispatch,"resolve_operation_callables",resolve)
    with app.test_client() as client:
        with client.session_transaction() as ses:ses["_user_id"]=uid;ses["_fresh"]=True
        for d in (a,b):
            for op,n in d.OPERATIONS.items():
                target[:]=[d,n];skill=d.skill_for(n)
                res=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation"});assert res.status_code==200,res.get_data(as_text=True)[:400]
                q=get_current();assert q["problem_type_id"]==op
                correct={p["key"]:_response(q["correct_answer"][p["key"]],p) for p in q["answer_contract"]["parts"]}
                wrong=dict(correct);wrong[next(iter(wrong))]="not_a_math_answer"
                for answers,expect in ((wrong,False),(correct,True)):
                    res=client.post("/check_answer",json={"skill_id":skill,"question_uid":q["question_uid"],"answer":answers})
                    assert res.status_code==200,(op,res.get_data(as_text=True)[:400])
                    assert res.get_json()["correct"] is expect,(op,res.get_json())


def test_junior_inequality_repeating_decimal_and_mixed_contract():
    from core.checkers.junior_inequality_checker import check_junior_inequality
    assert check_junior_inequality("x<=-1.(6)","x<=-5/3","solution")
    assert not check_junior_inequality("x<=-1.6","x<=-5/3","solution")
    assert not check_junior_inequality("x<-1.(6)","x<=-5/3","solution")
