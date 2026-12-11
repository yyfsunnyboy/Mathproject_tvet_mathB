"""B1 chapter 2 practice and mastery regression, using only isolated fixtures."""

import importlib
from fractions import Fraction
from math import isqrt

import pytest
import sympy as sp


CHAPTER_SKILLS = (
    "SlopeOfALine", "PropertiesOfParallelLines", "PropertiesOfPerpendicularLines",
    "PointSlopeForm", "HorizontalAndVerticalLineEquations", "SlopeInterceptForm",
    "InterceptForm", "GeneralFormOfLinearEquation",
    "DistanceBetweenPointAndLine", "DistanceBetweenTwoParallelLines",
)


def _skill(suffix):
    return importlib.import_module(f"skills.vh_數學B1_{suffix}")


def _ok(result):
    if isinstance(result, dict):
        return bool(result.get("overall_correct", result.get("is_correct", result.get("correct"))))
    return bool(result)


def _equation_coeffs(text):
    from sympy.parsing.sympy_parser import implicit_multiplication_application, parse_expr, standard_transformations
    x,y=sp.symbols("x y")
    left,right=text.split("=")
    transforms=standard_transformations+(implicit_multiplication_application,)
    poly=sp.Poly(parse_expr(left, transformations=transforms)-parse_expr(right, transformations=transforms), x,y)
    return poly.coeff_monomial(x),poly.coeff_monomial(y),poly.coeff_monomial(1)


@pytest.mark.parametrize("suffix", CHAPTER_SKILLS)
def test_each_chapter_component_routes_to_its_declared_type_and_grades(suffix):
    mod = _skill(suffix)
    specs = {item["component_id"]:item["problem_type_id"] for item in mod.GENERATOR_SPECS}
    choices_by_type = {}
    for cid in mod.GENERATOR_KEYS:
        for seed in range(16):
            q=mod.generate(component_id=cid,seed=seed)
            assert q["skill_id"]==mod.SKILL_ID and q["component_id"]==cid,(cid,seed)
            assert q["problem_type_id"]==specs[cid],(cid,seed,q["problem_type_id"],specs[cid])
            ans=q["correct_answer"]
            choices=q.get("choices") or []
            assert choices_by_type.setdefault(q["problem_type_id"], bool(choices)) == bool(choices), (cid, seed)
            if choices:
                assert len(choices)==4,(cid,seed)
                labels=[c["label"] if isinstance(c,dict) else l for l,c in zip("ABCD",choices)]
                assert set(labels)==set("ABCD") and ans in labels,(cid,seed)
                assert len({str(c.get("text")) if isinstance(c,dict) else str(c) for c in choices})==4,(cid,seed)
                bad=next(l for l in labels if l!=ans)
            elif isinstance(ans,dict):
                bad={k:"-987654" for k in ans}
            else:
                bad="-987654"
            assert _ok(mod.check(str(ans) if isinstance(ans,int) else ans,ans,q)),(cid,seed)
            assert not _ok(mod.check(bad,ans,q)),(cid,seed)


@pytest.mark.parametrize(("source","old","new"), [
    (4525,"SlopeOfALine","PropertiesOfParallelLines"),
    (4558,"InterceptForm","PointSlopeForm"),
    (4559,"InterceptForm","PropertiesOfParallelLines"),
    (4583,"DistanceBetweenTwoParallelLines","DistanceBetweenPointAndLine"),
    (4599,"GeneralFormOfLinearEquation","PointSlopeForm"),
    (4606,"PointSlopeForm","GeneralFormOfLinearEquation"),
])
def test_wrong_skill_no_longer_owns_source(source,old,new):
    cid=f"src_{source}"
    a,b=_skill(old),_skill(new)
    assert cid not in a.GENERATOR_KEYS
    with pytest.raises(RuntimeError,match="unknown_component_id"):
        a.generate(component_id=cid,seed=0)
    assert b.generate(component_id=cid,seed=0)["skill_id"]==b.SKILL_ID


@pytest.mark.parametrize("source",[4543,4551,4560,4552,4558,4561])
def test_two_point_or_median_line_has_genuine_geometry(source):
    m=_skill("PointSlopeForm")
    for seed in range(32):
        q=m.generate(component_id=f"src_{source}",seed=seed)
        facts=q["metadata"]["source_constraints"]
        a,b,c=_equation_coeffs(q["correct_answer"])
        if "p" in facts:
            p,r=facts["p"],facts["q"]
        else:
            u,v,p=facts["base_A"],facts["base_B"],facts["vertex"]
            r=tuple(Fraction(x+y,2) for x,y in zip(u,v))
            assert (v[0]-u[0])*(p[1]-u[1]) != (v[1]-u[1])*(p[0]-u[0])
        assert p!=r and all(a*x+b*y+c==0 for x,y in (p,r))
        assert _ok(m.check(f"{2*a}x+({2*b})y+({2*c})=0",q["correct_answer"],q))


def test_perpendicular_parameter_has_one_solution_not_a_cancelled_equation():
    m=_skill("PropertiesOfPerpendicularLines")
    for seed in range(64):
        q=m.generate(component_id="src_4537",seed=seed)
        raw=q["math_core"]["raw_givens"]
        xa=raw["line_1_points"][0][0]
        yb=raw["line_1_points"][1][1]
        (xc,yc),(xd,yd)=raw["line_2_points"]
        m2=Fraction(yd-yc,xd-xc)
        k=int(q["correct_answer"])
        assert m2 not in (0,-1) and k != -xa
        assert Fraction(yb-k-1,-k-xa)*m2==-1
        assert r"$A\left(" in q["question_text"]


def test_distance_question_has_quadrant_needed_for_single_answer():
    m=_skill("DistanceBetweenPointAndLine")
    for seed in range(24):
        q=m.generate(component_id="src_4607",seed=seed)
        raw=q["math_core"]["raw_givens"]
        a,b,c=_equation_coeffs(raw["equation"])
        x=raw["point"][0]
        d=raw["distance"]
        assert x<0 and "位於第二象限" in q["question_text"]
        norm=isqrt(int(a*a+b*b))
        roots=[(sign*d*norm-a*x-c)/b for sign in [-1,1]]
        positive,=[v for v in roots if v>0]
        row=next(o for o in q["choices"] if o["label"]==q["correct_answer"])
        assert int(row["text"])==positive


def test_intercept_form_requires_form_but_accepts_reordering_and_latex():
    m=_skill("InterceptForm")
    for seed in range(16):
        q=m.generate(component_id="src_4547",seed=seed)
        raw=q["math_core"]["raw_givens"]
        a,b=(int(raw[k]) for k in ("x_intercept","y_intercept"))
        ans=q["correct_answer"]
        assert Fraction(ans["area"])==abs(Fraction(a*b,2))
        reorder=f"\\frac{{y}}{{{b}}}+\\frac{{x}}{{{a}}}=1"
        assert _ok(m.check({**ans,"equation":reorder},ans,q))
        assert not _ok(m.check({**ans,"equation":raw["equation"]},ans,q))
        assert not _ok(m.check({**ans,"area":"-987654"},ans,q))


@pytest.mark.parametrize(("suffix","same","distinct"), [
    ("SlopeOfALine",(4523,4524,4529,4534),4601),
    ("PropertiesOfParallelLines",(4525,4530,4535),4600),
    ("PropertiesOfPerpendicularLines",(4531,4536,4537),4527),
    ("PointSlopeForm",(4540,4546,4549,4556),4543),
    ("PointSlopeForm",(4552,4558,4561),4542),
    ("DistanceBetweenPointAndLine",(4569,4576,4587),4607),
])
def test_mastery_types_group_same_method_and_same_response_mode(suffix,same,distinct):
    m=_skill(suffix)
    mapping={item["textbook_example_id"]:item["problem_type_id"] for item in m.GENERATOR_SPECS}
    assert len({mapping[i] for i in same})==1
    assert mapping[distinct]!=mapping[same[0]]


def test_numbered_ocr_routes_two_equations_without_filling_missing_parts():
    from core.handwriting_ai_check import HandwritingCheckContext, normalize_multi_part_handwriting_answer
    m=_skill("PointSlopeForm")
    q=m.generate(component_id="src_4549",seed=0)
    ans=q["correct_answer"]
    ctx=HandwritingCheckContext(skill_id=m.SKILL_ID,answer_contract=q["answer_contract"],correct_answer=ans)
    assert normalize_multi_part_handwriting_answer(f"（１）{ans['part_1']}②{ans['part_2']}",ctx)==ans
    incomplete=normalize_multi_part_handwriting_answer(f"（１）{ans['part_1']}",ctx)
    assert not _ok(m.check(incomplete,ans,q))


def test_isolated_second_chapter_dashboard_and_three_section_grading(tmp_path,monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, User, db
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",f"sqlite:///{tmp_path/'ch2.db'}")
    app=create_app()
    app.config.update(TESTING=True)
    chapter="2 直線方程式"
    rows=[
        ("2-1 斜率","SlopeOfALine","斜率","src_4522"),
        ("2-2 直線方程式","PointSlopeForm","點斜式","src_4549"),
        ("2-3 直線的一般式與點到直線的距離","DistanceBetweenPointAndLine","點到直線的距離","src_4607"),
    ]
    with app.app_context():
        user=User(username="b1_ch2_fixture",password_hash="x",role="student",curriculum_code="vocational")
        db.session.add(user)
        for i,(section,suffix,label,_) in enumerate(rows):
            sid=_skill(suffix).SKILL_ID
            db.session.add(SkillInfo(skill_id=sid,skill_en_name=sid,skill_ch_name=label,category=section,
                                      description=label,gemini_prompt="fixture",is_active=True))
            db.session.flush()
            db.session.add(SkillCurriculum(skill_id=sid,curriculum="vocational",grade=10,volume="數學B1",
                                           chapter=chapter,section=section,display_order=i))
        db.session.commit()
        uid=user.id
    client=app.test_client()
    with client.session_transaction() as session:session.update(_user_id=str(uid),_fresh=True)
    page=client.get("/dashboard",query_string={"view":"curriculum","curriculum":"vocational","volume":"數學B1","chapter":chapter})
    assert page.status_code==200
    assert all(section in page.get_data(as_text=True) for section,*_ in rows)
    for _,suffix,_,cid in rows:
        m=_skill(suffix)
        q=client.get("/get_next_question",query_string={"skill":m.SKILL_ID,"component_id":cid,"level":1,"gen_seed":0})
        assert q.status_code==200,q.get_json()
        data=q.get_json()
        assert data["component_id"]==cid and "correct_answer" not in data
        raw=m.generate(component_id=cid,seed=0)["correct_answer"]
        body={"skill_id":m.SKILL_ID,"question_uid":data["question_uid"],"problem_type_id":data["problem_type_id"],
              "answer":str(raw) if isinstance(raw,int) else raw}
        if isinstance(raw,dict):body["answers"]=raw
        result=client.post("/check_answer",json=body)
        assert result.status_code==200 and result.get_json()["correct"] is True,result.get_json()


def test_chapter2_mastery_denominator_counts_tasks_not_component_count():
    from core.practice_type_mastery import list_required_problem_types

    expected = (6, 3, 4, 5, 2, 3, 4, 11, 6, 2)
    actual = tuple(len(list_required_problem_types(_skill(suffix).SKILL_ID))
                   for suffix in CHAPTER_SKILLS)
    assert actual == expected
    assert sum(len(_skill(suffix).GENERATOR_KEYS) for suffix in CHAPTER_SKILLS) == 89


def test_old_mixed_mastery_does_not_credit_either_new_mode(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from core.practice_type_mastery import get_skill_type_progress
    from models import SkillInfo, StudentProblemTypeMastery, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path / 'ch2-modes.db'}")
    app = create_app()
    app.config.update(TESTING=True)
    skill = _skill("SlopeOfALine")
    old = "solve_parameter_from_known_slope"
    with app.app_context():
        user = User(username="ch2_modes", password_hash="x", role="student", curriculum_code="vocational")
        db.session.add(user)
        db.session.add(SkillInfo(skill_id=skill.SKILL_ID, skill_en_name=skill.SKILL_ID, skill_ch_name="斜率",
                                 category="2-1 斜率", description="fixture", gemini_prompt="fixture", is_active=True))
        db.session.flush()
        uid = user.id
        db.session.add(StudentProblemTypeMastery(user_id=uid, skill_id=skill.SKILL_ID, problem_type_id=old,
                                                status="MASTERED"))
        db.session.commit()
        assert get_skill_type_progress(uid, skill.SKILL_ID)["mastered_count"] == 0

    client = app.test_client()
    with client.session_transaction() as session:
        session.update(_user_id=str(uid), _fresh=True)
    earned = set()
    for cid, mode in (("src_4590", "multiple_choice"), ("src_4522", "written")):
        response = client.get("/get_next_question", query_string={
            "skill": skill.SKILL_ID, "component_id": cid, "level": 1, "gen_seed": 0})
        q = response.get_json()
        assert response.status_code == 200 and q["problem_type_id"] == f"{old}_{mode}", q
        assert bool(q.get("choices")) == (mode == "multiple_choice")
        expected = skill.generate(component_id=cid, seed=0)["correct_answer"]
        result = client.post("/check_answer", json={
            "skill_id": skill.SKILL_ID, "question_uid": q["question_uid"],
            "problem_type_id": q["problem_type_id"], "answer": str(expected)})
        assert result.status_code == 200 and result.get_json()["correct"] is True, result.get_json()
        earned.add(q["problem_type_id"])
        with app.app_context():
            progress = get_skill_type_progress(uid, skill.SKILL_ID)
            assert progress["total_types"] == 6
            assert {v["problem_type_id"] for v in progress["types"] if v["status"] == "MASTERED"} == earned
            assert StudentProblemTypeMastery.query.filter_by(user_id=uid, skill_id=skill.SKILL_ID,
                                                             problem_type_id=old).one().status == "MASTERED"
