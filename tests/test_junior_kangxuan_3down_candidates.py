"""Sixth-volume seeded, student-answer and exact source-binding regression."""
from fractions import Fraction
from importlib import import_module
import base64
from xml.etree import ElementTree as ET
import pytest
from core.checkers.multi_part_answer_checker import _check_part

CODES=("11","21","22","31")
COUNTS=(44,20,27,33)
ASSESSMENTS=(8,5,6,6)
NS="{http://www.w3.org/2000/svg}"

@pytest.mark.parametrize("section,count,assessment",zip(CODES,COUNTS,ASSESSMENTS))
def test_every_operation_20_seeds(section,count,assessment):
    m=import_module("core.junior_kangxuan_3down_"+section+"_candidate")
    assert len(m.OPERATIONS)==count
    assert sorted(v["assessment_position"] for v in m.FORMAL.values() if v["assessment_position"] is not None)==list(range(1,assessment+1))
    assert len(set(v["source_anchor_id"] for v in m.FORMAL.values()))==count
    for operation,order in m.OPERATIONS.items():
        for seed in range(1,21):
            q=m.generate(order,seed)
            assert q["component_id"]==m.anchor(order)
            assert q["skill_id"]==m.skill_for(order)
            assert q["problem_type_id"]==operation
            assert q["stage"]==m.stage(order)
            item=m.build(seed=seed,domain_operation=operation)
            assert m.validate(item)
            assert not m.validate({**item,"givens":{**item["givens"],"seed":seed+1}})
            assert q["answer"]==q["correct_answer"]
            parts=q["answer_contract"]["parts"]
            assert [p["mode"] for p in parts]==list(m.FORMAL[operation]["modes"])
            for part in parts:
                v=q["answer"][part["key"]]
                def check(value):
                    return _check_part(student_answer=value,expected_answer=v,checker=part["checker"],equivalence_type=part["equivalence_type"],part=part)
                assert check(v),(section,order,seed,part)
                assert part["label"].strip() and "correct_answer" not in part
                if part["mode"] in ("yes_no","A_B_C","A_B_C_D"):
                    bad=next(c for c in part["choices"] if c!=v)
                elif part["mode"]=="number":
                    n=Fraction(str(v));bad=str(n+1)
                    if n.denominator in (1,2,4,5,8,10,20,25,40,50,100):
                        assert check(format(float(n),".10g"))
                else:
                    bad="987654321"
                assert not check(bad),(section,order,seed,part,v,bad)
            if q.get("image_base64"):
                xml=ET.fromstring(base64.b64decode(q["image_base64"].split(",",1)[1]))
                assert xml.tag==NS+"svg"
                assert all("href" not in k.lower() and "url(" not in v.lower() for e in xml.iter() for k,v in e.attrib.items())
            assert not any(k in q for k in ("spec","givens","solution_figures","figures"))

def test_explicit_figure_choice_headings():
    m=import_module("core.junior_kangxuan_3down_22_candidate")
    for order in (13,25):
        q=m.generate(order,13)
        root=ET.fromstring(base64.b64decode(q["image_base64"].split(",",1)[1]))
        text=["".join(e.itertext()) for e in root.iter(NS+"text")]
        assert all("圖 "+ch in text for ch in "ABC")
    m=import_module("core.junior_kangxuan_3down_11_candidate")
    q=m.generate(37,13)
    root=ET.fromstring(base64.b64decode(q["image_base64"].split(",",1)[1]))
    text=["".join(e.itertext()) for e in root.iter(NS+"text")]
    assert "第一題候選圖形" in text and "第二題候選圖形" in text

def test_quartile_rule_and_histogram_labels():
    m=import_module("core.junior_kangxuan_3down_21_candidate")
    assert tuple(m.quartiles([1,3,5,7,9,11,13,15]))==(4,8,12)
    assert tuple(m.quartiles([0,3,7,11,12,13,14,14,15,15]))==(7,Fraction(25,2),14)
    for order in (11,12,20,21):
        for seed in range(1,21):
            q=m.generate(order,seed)
            assert "圖是依下列五數摘要繪製" not in q["question_text"]
            root=ET.fromstring(base64.b64decode(q["image_base64"].split(",",1)[1]))
            for e in root.iter(NS+"g"):
                if e.get("data-kind")=="boxplot":
                    assert 0<=Fraction(e.get("data-min"))<=Fraction(e.get("data-max"))<=100

def test_cylinder_net_oblique_seam():
    """Kangxuan accepts oblique-seam parallelogram lateral nets."""
    import math
    m=import_module("core.junior_kangxuan_3down_31_candidate")
    observed=set()
    for seed in range(1,101):
        q=m.generate(13,seed)
        model=m._chunk_a_instance(13,seed)["params"]
        radius=model["radius"]
        for i,p in enumerate(model["panels"]):
            if p["shape"]!="parallelogram":
                continue
            a,b,c,d=p["poly"]
            top=math.dist(a,b);bottom=math.dist(c,d)
            valid=math.isclose(top,2*math.pi*radius) and math.isclose(bottom,2*math.pi*radius)
            assert math.isclose(abs(p["circles"][0][1]-d[1]),radius)
            assert math.isclose(abs(p["circles"][1][1]-a[1]),radius)
            assert q["answer"][f"part_{i+1}"]==("\u5426" if valid else "\u662f")
            observed.add(valid)
    assert observed=={True,False}
