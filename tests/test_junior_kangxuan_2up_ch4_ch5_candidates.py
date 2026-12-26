import importlib
from fractions import Fraction
import pytest
from core.checkers.multi_part_answer_checker import _check_part
from core.checkers.junior_quadratic_root_set_checker import check_quadratic_root_set as root
from core.checkers.junior_square_root_pair_checker import check_square_root_pair

@pytest.mark.parametrize("code,count",[("41",31),("42",30),("43",16),("51",21)])
def test_all_contract_fields(code,count):
    d=importlib.import_module("core.junior_kangxuan_2up_"+code+"_candidate")
    assert len(d.OPERATIONS)==count
    for op in d.OPERATIONS:
        for seed in range(20):
            q=d.generate(op,seed)
            env=d.build(seed=seed,domain_operation=op)
            assert d.validate(env)
            for p in q["answer_contract"]["parts"]:
                v=q["answer"][p["key"]];kw=dict(expected_answer=v,checker=p["checker"],equivalence_type=p["equivalence_type"],part=p)
                assert _check_part(student_answer=v,**kw),(code,op,seed,p)
                assert not _check_part(student_answer="INVALID",**kw)
                if p.get("required_form")=="junior_statistics_percentage_equivalent":
                    f=Fraction(v)
                    assert _check_part(student_answer=str(f/100),**kw)
                    if f:assert not _check_part(student_answer=str(f/100)+"%",**kw)
            if q.get("table_data",{}).get("type")=="table_fill":
                cells=q["table_data"]["blank_cells"]
                assert len(cells)==len(q["answer"])
                assert {x["field_key"] for x in cells}==set(q["answer"])
            if code=="43" and q["source_order"] in (5,6,7):
                raw=d._RAW_GENERATE(q["source_order"],seed);p=raw["params"];a=q["answer"]
                if q["source_order"] in (5,6):
                    L,W=Fraction(a["part_1"]),Fraction(a["part_2"]);b=p["border"]
                    inner=(L-2*b)*(W-2*b);outer=L*W;assert L-W==p["gap"] and inner>0
                    assert (inner/(outer-inner) if p["inner_ratio"] else (outer-inner)/inner)==Fraction(p["m"],p["n"])
                else:
                    total=Fraction(a["part_1"]);assert total*(p["fee"]-p["d"]*(total-p["base"]))==p["total"]

def test_root_and_radical_regressions():
    assert root("4.5,3","3,9/2")
    assert root(r"\frac{1\pm\sqrt{5}}{2}","(1±sqrt(5))/2")
    assert root("+-sqrt(53)","±sqrt(53)")
    assert root("(-5+-sqrt(33))/(2)","(-5±sqrt(33))/2")
    assert root("2,2","2")
    assert root("無解","無實數解")
    assert not root("2","2,3")
    assert not root("1.414,-1.414","±√2")
    assert check_square_root_pair("+-sqrt(10)","±sqrt(10)")
    kw=dict(expected_answer="5sqrt(6)/3-5sqrt(3)/3",checker="expression_checker",equivalence_type="algebraic_equivalence",part={"required_form":"simplest_radical"})
    assert _check_part(student_answer="(5sqrt(6)-5sqrt(3))/3",**kw)
    assert not _check_part(student_answer="sqrt(150)/3-sqrt(75)/3",**kw)
    kw["expected_answer"]="29"
    assert _check_part(student_answer="29.0",**kw)
    assert not _check_part(student_answer="sqrt(841)",**kw)


def test_actual_mathlive_conversion_root_and_percent():
    import json, shutil, subprocess
    from pathlib import Path
    node=shutil.which("node")
    if not node:pytest.skip("node absent")
    inputs=[r"\pm\sqrt{53}",r"\frac{-5\pm\sqrt{33}}{2}",r"20\%",r"\frac{3}{4}"]
    script="const f=require('./static/js/mathlive_input.js').mathliveLatexToPlain;console.log(JSON.stringify(JSON.parse(process.argv[1]).map(f)));"
    values=json.loads(subprocess.check_output([node,"-e",script,json.dumps(inputs)],cwd=Path(__file__).resolve().parents[1],text=True))
    assert values==["+-sqrt(53)","(-5+-sqrt(33))/(2)","20%","3/4"]
    assert root(values[0],"±sqrt(53)") and root(values[1],"(-5±sqrt(33))/2")


def test_geometry_nested_panel_no_duplicate_visible_heading():
    import base64
    from xml.etree import ElementTree as ET
    from core import junior_kangxuan_1down_61_candidate as geometry
    ns="{http://www.w3.org/2000/svg}"
    for n in (24,25):
        for seed in range(20):
            q=geometry.generate(n,seed)
            root=ET.fromstring(base64.b64decode(q["image_base64"].split(",",1)[1]))
            labels=["".join(el.itertext()) for el in root.iter(ns+"text")]
            for name in ("視圖(一)","視圖(二)"):
                assert labels.count(name)==1,(n,seed,name,labels)
    # Same axis ticks in two distinct stacked charts are correct and retained.
    from core import junior_kangxuan_1down_51_candidate as stats
    root=ET.fromstring(base64.b64decode(stats.generate(35,0)["image_base64"].split(",",1)[1]))
    assert ["".join(el.itertext()) for el in root.iter(ns+"text")].count("0")>=2


def test_statistics_chart_readable_scope_and_actual_aspect_ratios():
    import base64,json,shutil,subprocess
    from pathlib import Path
    from xml.etree import ElementTree as ET
    from core import junior_kangxuan_2up_51_candidate as d
    html=(Path(__file__).resolve().parents[1]/"templates/index.html").read_text(encoding="utf-8")
    start=html.index("function isJuniorKangxuan2upStatsChart(")
    end=html.index("function applyQuestionScratchpadBackground(",start)
    cases=[];expected=[];image_count=0
    for n in range(1,22):
        op=d.mastery_for(n);p=d.adapt(d.build(seed=1,domain_operation=op),domain_operation=op)
        is_image=bool(p.get("image_base64"))
        cases.append({"skill_id":d.skill_for(n),"problem_type_id":op,"visual_spec":p.get("visual_spec")})
        expected.append(is_image)
        if is_image:
            image_count+=1
            root=ET.fromstring(base64.b64decode(p["image_base64"].split(",",1)[1]))
            assert int(root.attrib["width"])==640
            assert int(root.attrib["height"])==(840 if n==10 else 420)
            assert p["visual_spec"].get("junior_geometry_ratio",420/640)==int(root.attrib["height"])/640
    assert image_count==15
    cases.extend([{"skill_id":"gh_EllipseEquationCenteredAtOrigin","problem_type_id":"elective_a2_u06_origin_foci_axis_equation","visual_spec":{"kind":"image"}},
                  {"skill_id":"jh_數學1下_ThreeViewDrawings","problem_type_id":"junior_kx_1down_61_src24","visual_spec":{"kind":"image"}}])
    expected.extend([False,False])
    node=shutil.which("node")
    if node:
        script=html[start:end]+"\nconsole.log(JSON.stringify(JSON.parse(process.argv[1]).map(isJuniorKangxuan2upStatsChart)));"
        actual=json.loads(subprocess.check_output([node,"-e",script,json.dumps(cases,ensure_ascii=True)],text=True))
        assert actual==expected
    assert "|| isJuniorKangxuan2upStatsChart(payload)" in html
    assert "currentQuestion.visual_spec?.junior_geometry_ratio || (isJuniorStatsChart ? 420 / 640 : 0)" in html

def test_statistics_quiz_score_intervals_do_not_exceed_100():
    import random
    from core import junior_kangxuan_2up_51_candidate as candidate
    ctx = next(c for c in candidate.CONTEXTS if c["subject"] == "數學小考成績")
    for count in (4, 5, 6, 8):
        for seed in range(100):
            bounds = candidate._bounds(random.Random(seed), ctx, count)
            assert 0 <= bounds[0] < bounds[-1] <= 100
            assert all(b-a == ctx["w"] for a,b in zip(bounds,bounds[1:]))
