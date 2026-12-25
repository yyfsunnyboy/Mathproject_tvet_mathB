from types import SimpleNamespace

def test_generated_drawing_study_student_route(monkeypatch):
    from app import app
    from models import User,SkillInfo,StudentProblemTypeMastery,db
    from core import junior_kangxuan_1down_runtime as down
    from core import junior_kangxuan_1down_21_candidate as c
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current
    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        u=User(username="kx_ch2_study_fixture",email="kx_ch2_study_fixture@example.invalid",password_hash="synthetic",role="student")
        db.session.add(u)
        for s in c.SKILLS:
            if not db.session.get(SkillInfo,s):db.session.add(SkillInfo(skill_id=s,skill_en_name="fixture",skill_ch_name="fixture",description="fixture",gemini_prompt="fixture"))
        db.session.commit();uid=str(u.id)
    monkeypatch.setattr(c,"reviewed_order",lambda row:row.order)
    slots=c.resolve_catalog([SimpleNamespace(id=420000+n,order=n) for n in c.FORMAL])
    monkeypatch.setattr(down,"_fresh_catalog",lambda d:slots if d is c else {})
    original=dispatch.resolve_operation_callables
    monkeypatch.setattr(dispatch,"resolve_operation_callables",lambda d,op:dict(handler=c.build,validator=c.validate,payload_adapter=c.adapt) if d==c.DOMAIN_KEY else original(d,op))
    with app.test_client() as client:
        with client.session_transaction() as ses:ses["_user_id"]=uid;ses["_fresh"]=True
        page=client.get("/practice/"+c.RC);assert page.status_code==200
        import re
        links = re.findall(r'<a\b[^>]*\bhref="([^"]*)"', page.get_data(as_text=True))
        for order in (6,7):
            a=c.anchor(order);assert not any(a in href for href in links)
            assert client.get("/practice/"+c.RC, query_string={"component_id":a}).status_code==200
            res=client.get("/get_next_question",query_string={"skill":c.RC,"component_id":a});assert res.status_code==200,res.get_data(as_text=True)[:500]
            q=res.get_json();assert q["graded"] is False and q["check_mode"]=="ungraded_self_study" and q["visual_spec"]["kind"]=="cartesian_canvas"
            assert "correct_answer" not in q and "expected_drawing_spec" not in q
            assert q["component_id"]==a
            count=StudentProblemTypeMastery.query.filter_by(user_id=int(uid)).count()
            reference=client.post("/check_answer",json={"skill_id":c.RC,"question_uid":q["question_uid"],"answer":"","reference_only":True})
            assert reference.status_code==200 and reference.get_json()["graded"] is False,reference.get_data(as_text=True)[:500]
            assert len(reference.get_json()["reference_solution"]) >= 4
            assert "坐標作圖練習" in reference.get_json()["result"]
            assert StudentProblemTypeMastery.query.filter_by(user_id=int(uid)).count()==count


def _line_png(spec,ratio=1,offset=0,short=False,extra=False):
    import io,base64
    from PIL import Image,ImageDraw
    w,h=300*ratio,260*ratio
    a=spec["axis_range"];x0,x1,y0,y1=(a[k] for k in ("x_min","x_max","y_min","y_max"));p,q=spec["expected_line"]["points"]
    # Move away from the expected line mathematically, not just along it.
    import math
    dx=q[0]-p[0];dy=q[1]-p[1];length=math.hypot(dx,dy);ox=-dy/length*offset;oy=dx/length*offset
    def to_pixel(t):return ((p[0]+t*dx+ox-x0)/(x1-x0)*w,(y1-p[1]-t*dy-oy)/(y1-y0)*h)
    img=Image.new("RGBA",(w,h));d=ImageDraw.Draw(img)
    d.line([to_pixel(.43 if short else .08),to_pixel(.48 if short else .92)],fill=(29,78,216,255),width=3*ratio)
    if extra:d.line([(0,0),(w,h)],fill=(29,78,216,255),width=3*ratio)
    bio=io.BytesIO();img.save(bio,format="PNG");data="data:image/png;base64,"+base64.b64encode(bio.getvalue()).decode();return {"strokes":data,"composite":data}


def test_junior_line_stroke_grader_exact_and_wrong():
    from core.junior_kangxuan_1down_22_candidate import generate,DRAW_ORDERS
    from core.checkers.junior_coordinate_line_stroke_checker import grade_line_strokes
    for order in sorted(DRAW_ORDERS):
        for seed in (1,7,20):
            q=generate(order,seed)
            for p in q["answer_contract"]["parts"]:
                if p.get("input_type")!="canvas":continue
                spec=p["expected_drawing_spec"]
                assert grade_line_strokes(_line_png(spec)["strokes"],spec),(order,seed)
                assert grade_line_strokes(_line_png(spec,ratio=3)["strokes"],spec),(order,seed,"DPR3")
                assert not grade_line_strokes(_line_png(spec,offset=.5)["strokes"],spec),(order,seed,"wrong parallel")
                assert not grade_line_strokes(_line_png(spec,short=True)["strokes"],spec),(order,seed,"short")
                assert not grade_line_strokes("",spec)


def test_junior_ch2_real_route_drawing_and_normal_next(monkeypatch):
    from app import app
    from models import User,SkillInfo,db
    from core import junior_kangxuan_1down_runtime as down
    from core import junior_kangxuan_1down_22_candidate as c
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current
    import json
    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        u=User(username="kx_ch2_draw_fixture",email="kx_ch2_draw_fixture@example.invalid",password_hash="synthetic",role="student");db.session.add(u)
        for skill in c.SKILLS:
            if not db.session.get(SkillInfo,skill):db.session.add(SkillInfo(skill_id=skill,skill_en_name="fixture",skill_ch_name="fixture",description="fixture",gemini_prompt="fixture"))
        db.session.commit();uid=str(u.id)
    monkeypatch.setattr(c,"reviewed_order",lambda row:row.order)
    slots=c.resolve_catalog([SimpleNamespace(id=430000+n,order=n) for n in c.FORMAL]);target=[None]
    monkeypatch.setattr(down,"_fresh_catalog",lambda d:({c.anchor(target[0]):slots[c.anchor(target[0])]} if target[0] else slots) if d is c else {})
    original=dispatch.resolve_operation_callables
    monkeypatch.setattr(dispatch,"resolve_operation_callables",lambda d,op:dict(handler=c.build,validator=c.validate,payload_adapter=c.adapt) if d==c.DOMAIN_KEY else original(d,op))
    with app.test_client() as client:
        with client.session_transaction() as ses:ses["_user_id"]=uid;ses["_fresh"]=True
        for order in sorted(c.DRAW_ORDERS):
            target[0]=order;skill=c.skill_for(order)
            res=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation"});assert res.status_code==200,res.get_data(as_text=True)[:500]
            q=get_current();assert q["problem_type_id"]==c.mastery_for(order)
            current=q["correct_answer"];parts=q["answer_contract"]["parts"]
            answers={k:v for k,v in current.items()};wrong=dict(answers)
            for p in parts:
                if p.get("input_type")=="canvas":
                    assert p["expected_drawing_spec"]["drawing_type"]=="line_graph"
                    answers[p["key"]]=json.dumps(_line_png(p["expected_drawing_spec"]));wrong[p["key"]]=json.dumps(_line_png(p["expected_drawing_spec"],offset=.5))
            for body,expected in ((wrong,False),(answers,True)):
                r=client.post("/check_answer",json={"skill_id":skill,"question_uid":q["question_uid"],"answer":body});assert r.status_code==200,(order,r.get_data(as_text=True)[:500]);assert r.get_json()["correct"] is expected,(order,r.get_json())
                if expected is False:
                    display=r.get_json()["correct_answer_display"]
                    assert "expected_line" not in json.dumps(display) and "drawing_type" not in json.dumps(display)
                    assert any("直線" in item["value"] or "水平線" in item["value"] or "鉛直線" in item["value"] for item in display["items"])
            # Even after mastery all parts of a single isolated case remain available as review/next.
            again=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation"});assert again.status_code==200,(order,again.get_data(as_text=True)[:500])
        target[0]=None
        for skill in c.SKILLS:
            for _ in range(4):
                r=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation"});assert r.status_code==200,r.get_data(as_text=True)[:500]
                assert get_current()["skill_id"]==skill

def test_middle_school_horizontal_vertical_strokes_with_normal_hand_jitter():
    from core.junior_kangxuan_1down_22_candidate import generate
    from core.checkers.junior_coordinate_line_stroke_checker import grade_line_strokes
    for order in (8,9):
        for seed in range(20):
            for part in generate(order,seed)["answer_contract"]["parts"]:
                spec=part["expected_drawing_spec"]
                for ratio in (1,3):
                    assert grade_line_strokes(_line_png(spec,ratio=ratio,offset=.14)["strokes"],spec),(order,seed,ratio)
                    assert not grade_line_strokes(_line_png(spec,ratio=ratio,offset=.42)["strokes"],spec),(order,seed,ratio)

def test_read_coordinate_points_never_overlap_for_student():
    from core.junior_kangxuan_1down_21_candidate import generate
    for order in (9,10):
        for seed in range(200):
            pts=generate(order,seed)["visual_spec"]["points"]
            assert all(max(abs(p["x"]-q["x"]),abs(p["y"]-q["y"]))>=3 for i,p in enumerate(pts) for q in pts[:i])
