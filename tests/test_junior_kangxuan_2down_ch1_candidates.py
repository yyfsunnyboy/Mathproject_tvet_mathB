"""Fourth-volume host contracts: actual platform checker, scope, and SVG."""
import base64
from fractions import Fraction
from xml.etree import ElementTree
import pytest
from core import junior_kangxuan_2down_11_candidate as a, junior_kangxuan_2down_12_candidate as b, junior_kangxuan_2down_13_candidate as c, junior_kangxuan_2down_21_candidate as d, junior_kangxuan_2down_31_candidate as e, junior_kangxuan_2down_32_candidate as f, junior_kangxuan_2down_33_candidate as g, junior_kangxuan_2down_34_candidate as h, junior_kangxuan_2down_35_candidate as i, junior_kangxuan_2down_41_candidate as j, junior_kangxuan_2down_42_candidate as k, junior_kangxuan_2down_43_candidate as m
from core.checkers.multi_part_answer_checker import _check_part

@pytest.mark.parametrize("domain,count",[(a,25),(b,27),(c,26),(d,38),(e,34),(f,27),(g,24),(h,24),(i,27),(j,28),(k,27),(m,34)])
def test_seed_envelopes_and_checkers(domain,count):
    assert len(domain.OPERATIONS)==count
    for operation,order in domain.OPERATIONS.items():
        for seed in range(20):
            envelope=domain.build(seed=seed,domain_operation=operation)
            assert domain.validate(envelope)
            payload=domain.adapt(envelope,domain_operation=operation)
            assert payload["answer"]==payload["correct_answer"]==envelope["answer"]
            assert payload["component_id"]==domain.anchor(order)
            assert payload["skill_id"]==domain.skill_for(order)
            assert payload["source_kind"]==domain.stage(order)
            assert "seed" not in payload and "private_reference" not in payload
            for part in payload["answer_contract"]["parts"]:
                ans=payload["answer"][part["key"]]
                check=dict(expected_answer=ans,checker=part["checker"],equivalence_type=part["equivalence_type"],part=part)
                assert _check_part(student_answer=ans,**check)
                assert not _check_part(student_answer="INVALID",**check)
                try:
                    val=Fraction(ans)
                except (ValueError,TypeError,ZeroDivisionError):
                    continue
                if val.denominator in (1,2,4,5,8,10,20,25,40,50,100) and not part.get("required_form"):
                    assert _check_part(student_answer=str(float(val)),**check)
            if payload.get("image_base64"):
                uri=payload["image_base64"]
                assert uri.startswith("data:image/svg+xml;base64,")
                doc=ElementTree.fromstring(base64.b64decode(uri.split(",",1)[1],validate=True))
                assert doc.tag.endswith("svg")
            wrong=dict(envelope,answer=dict(envelope["answer"],part_1="INVALID"))
            assert not domain.validate(wrong)
            with pytest.raises(ValueError):domain.adapt(wrong,domain_operation=operation)
            with pytest.raises(ValueError):domain.adapt({"seed":seed},domain_operation=operation)


@pytest.mark.parametrize("domain",[a,b,c,d,e,f,g,h,i,j,k,m])
def test_actual_reviewed_scope_binding_not_synthetic_override(domain,monkeypatch):
    import json
    from types import SimpleNamespace
    from core import junior_kangxuan_originals as source
    monkeypatch.setattr(source,"entry_for_junior_reviewed_row",lambda row:True)
    curriculum,volume,chapter,section=domain.SCOPE
    rows=[]
    for order in domain.OPERATIONS.values():
        row=SimpleNamespace(id=900000+order,source_curriculum=curriculum,source_volume=volume,
            source_chapter=chapter,source_section=section,skill_id=domain.skill_for(order),
            notes=json.dumps({"question_anchor":{"publisher":"kangxuan","source_order":order,"anchor_id":domain.anchor(order)}}))
        assert domain.reviewed_order(row)==order
        rows.append(row)
    assert len(domain.resolve_catalog(rows))==len(domain.OPERATIONS)
    rows[0].source_volume="other"
    assert domain.resolve_catalog(rows)=={}



def test_independent_graph_review_regressions():
    import random
    from xml.etree import ElementTree as ET
    for seed in range(400):
        raw=d.g28(random.Random(seed))
        assert Fraction(raw["answers"][1]) != raw["variant"]["t2"]
        assert all(Fraction(raw["answers"][1]) != q[0] for q in raw["variant"]["marks"])
        for order in (21,27):
            sc=f._scenario(order,seed); root=ET.fromstring(sc["main"])
            labels={e.text for e in root.iter() if e.tag.endswith("text")}
            assert {"A","B","P","Q","M"} <= labels and not labels.intersection({"X","Y"})
        stem,parts,dia,solution=h.op21(random.Random(seed))
        assert any((v,a,b)==("C","D","O") and val.endswith("°") and (val[:-1]+r"^\circ") in stem for v,a,b,val in dia.texts)
        assert not any(v=="C" for v,a,b,count in dia.arcs)


def test_parallel_construction_choice_panels_are_a_b_c():
    for order in (20,29):
        for seed in range(100):
            payload=j.generate(order,seed)
            assert payload["visual_spec"]["choice_panels"]
            root=ElementTree.fromstring(base64.b64decode(payload["image_base64"].split(",",1)[1],validate=True))
            assert len(root)==3
            for panel,label in zip(root,("A","B","C")):
                assert any(e.text==f"({label})" for e in panel.iter() if e.tag.endswith("text"))


def test_diagonal_classification_real_table_contract_order():
    from pathlib import Path
    from core.junior_kangxuan_2down_43_candidate import _gen_32
    import random
    truth={"平行四邊形":(True,False,False),"長方形":(True,False,True),"菱形":(True,True,False),"箏形":(False,True,False),"正方形":(True,True,True),"等腰梯形":(False,False,True)}
    prop=("互相平分","互相垂直","等長")
    for seed in range(100):
        raw=_gen_32(seed,random.Random(seed))
        assert len(raw["parts"])==18
        actual=[]
        for part in raw["parts"]:
            label=part["label"]
            shape,property_name=label.split("：")
            actual.append((shape,property_name))
            assert raw["answer"][part["key"]]==("是" if truth[shape][prop.index(property_name)] else "否")
        columns=[p for _,p in actual[:3]]
        rows=[actual[i][0] for i in range(0,18,3)]
        assert len(set(columns))==3 and len(set(rows))==6
        assert actual==[(shape,p) for shape in rows for p in columns]
    js=Path("static/js/multipart_field_renderer.js").read_text(encoding="utf8")
    css=Path("templates/index.html").read_text(encoding="utf8")
    assert 'junior_kx_2down_43_src32' in js and 'layoutKangxuan2downDiagonalTable(container, payload);' in js
    assert 'createTHead()' in js and 'createTBody()' in js and 'cell.appendChild(e.row)' in js
    assert 'select.kx2down-hidden-choice' in css and 'min-width:0!important; max-width:1px!important' in css


def test_geometry_independent_visual_math_regressions():
    import math
    import re
    from core import junior_kangxuan_2down_41_candidate as p41
    from core import junior_kangxuan_2down_42_candidate as p42
    from core import junior_kangxuan_2down_43_candidate as p43

    def root(payload):
        return ElementTree.fromstring(base64.b64decode(payload['image_base64'].split(',',1)[1],validate=True))

    def polygons(svg):
        return [tuple(tuple(float(x) for x in v.split(',')) for v in el.attrib['points'].split())
                for el in svg.iter() if el.tag.endswith('}polygon')]

    def angle(a,b,c):
        u=(a[0]-b[0],a[1]-b[1]);v=(c[0]-b[0],c[1]-b[1])
        return math.degrees(math.acos(max(-1,min(1,(u[0]*v[0]+u[1]*v[1])/(math.hypot(*u)*math.hypot(*v))))))

    for seed in range(100):
        p=p41.generate(30,seed); svg=root(p); q,qt,r,rr=polygons(svg)
        aa,dd=map(int,re.search(r'BAD = (\d+)\D+ADC = (\d+)',p['question']).groups())
        for poly in (q,qt,r,rr):
            assert abs(angle(poly[1],poly[0],poly[3])-aa)<0.3
            assert abs(angle(poly[0],poly[3],poly[2])-dd)<0.3
        assert all(abs(x2-x-166)<0.15 and y==y2 for (x,y),(x2,y2) in zip(q,qt))
        assert all(abs(x2+x-360)<0.15 and y==y2 for (x,y),(x2,y2) in zip(r,rr))
        labels=[el.text for el in svg.iter() if el.tag.endswith('}text')]
        for name in 'ABCD':
            assert labels.count(name)==2
            assert labels.count(name+"'")==1 and labels.count(name+"''")==1
        assert 'image_base64' not in p42.generate(18,seed)
        assert '**' not in p42.generate(20,seed)['question']
        p=p43.generate(8,seed); q=polygons(root(p))[0]
        nums=[int(x) for x in re.findall(r'= (\d+)\\\)',p['question'])[:2]]
        assert len(nums)==2
        assert abs((q[2][0]-q[0][0])*nums[1]-(q[1][1]-q[3][1])*nums[0])<3
        assert 'p 與 q' not in p['question']
        labs={el.text for el in root(p).iter() if el.tag.endswith('}text')}
        assert {f'QA={nums[0]}',f'QB={nums[1]}'} <= labs
        p=p43.generate(14,seed); svg=root(p); q=polygons(svg)[0]
        labs={el.text for el in svg.iter() if el.tag.endswith('}text')}
        rr,pp,qq=(int(next(x.split('=')[1] for x in labs if x.startswith(k+'='))) for k in ('OA','OB','OD'))
        oa=(q[2][0]-q[0][0])/2; ob=q[0][1]-q[1][1]; od=q[3][1]-q[0][1]
        assert abs(oa*pp-ob*rr)<2 and abs(oa*qq-od*rr)<2
        p=p43.generate(22,seed); q=polygons(root(p))[0]
        assert abs(angle(q[0],q[1],q[2])-45)<0.3
        p=p43.generate(31,seed); q=polygons(root(p))[0]
        assert abs((q[2][0]-q[1][0]+q[3][0]-q[0][0])/2-(q[1][1]-q[0][1]))<0.2
