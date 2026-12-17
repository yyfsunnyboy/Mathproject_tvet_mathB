"""Heron lesson-12 preparation in the area Skill; not a textbook row or exam."""
from random import Random
import sympy as sp

SKILL="gh_TriangleAreaFormula"
COMPONENT="src_2101294_guided_heron"
MASTERY="u12_basic_heron_prerequisite"
OPERATION="heron_area"
LESSON_ID=2101321
LESSON_OWNER="gh_ApplicationOfTrigonometricRatios"
LESSON_SHA="d3b5fc3c92bc7db27492f0b922949409777f736e0f72d87ecbafa84c6b679ade"


def source_valid(unit):
    from core.fixed_textbook_practice import stem_sha256
    from models import TextbookExample,db
    pin=unit["skills"].get(LESSON_OWNER,{}).get("sources",{}).get(str(LESSON_ID),{})
    if pin.get("role")!="lesson" or pin.get("source_sha256")!=LESSON_SHA:
        return False
    r=db.session.get(TextbookExample,LESSON_ID)
    return bool(r and r.skill_id==LESSON_OWNER and r.source_curriculum==unit["curriculum"]
                and r.source_volume==unit["volume"] and r.source_chapter==unit["unit"]
                and r.source_description==pin.get("source_label") and stem_sha256(r.problem_text)==LESSON_SHA)


def generate(seed=None):
    rng=Random(seed)
    a=rng.randrange(4,13); b=rng.randrange(a,16); c=rng.randrange(b,a+b)
    s=sp.Rational(a+b+c,2)
    area=sp.sqrt(s*(s-a)*(s-b)*(s-c))
    stem=(f"先備練習：三角形三邊長為 {a}、{b}、{c}。\n"
          r"(1) 先求半周長 $s$。 (2) 用海龍公式 $\sqrt{s(s-a)(s-b)(s-c)}$ 求面積，請填精確值。")
    ans={"s":str(s),"area":str(area)}
    parts=[{"key":k,"label":lbl,"answer_type":"expression","checker_key":"expression_checker",
            "equivalence_type":"algebraic_equivalent","expected_answer":ans[k]}
           for k,lbl in (("s","(1) 半周長"),("area","(2) 面積"))]
    contract=dict(answer_type="multi_part",presentation_mode="multiple_inputs",checker="multi_part_answer_checker",
                  checker_key="multi_part_answer_checker",answer_equivalence="multi_part_answer",parts=parts)
    return dict(skill_id=SKILL,problem_type_id=OPERATION,component_id=COMPONENT,question_text=stem,question=stem,
                answer=ans,correct_answer=ans,answer_contract=contract,answer_type="multi_part",
                presentation_mode="multiple_inputs",display_answer=rf"$s={sp.latex(s)}$；面積 ${sp.latex(area)}$",
                explanation_steps=[rf"半周長 $s=({a}+{b}+{c})/2={sp.latex(s)}$。",
                rf"代入海龍公式，面積 $=\sqrt{{{sp.latex(s)}\cdot{sp.latex(s-a)}\cdot{sp.latex(s-b)}\cdot{sp.latex(s-c)}}}={sp.latex(area)}$。"])
