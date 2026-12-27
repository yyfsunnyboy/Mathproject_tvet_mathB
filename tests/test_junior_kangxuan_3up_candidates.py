"""Fifth-volume objective generator contracts, platform checker and deterministic smoke cases."""
import base64
import importlib
import math
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree as ET
import pytest
from core.checkers.multi_part_answer_checker import _check_part

CODES=(("11",28),("12",26),("13",28),("14",26),("21",35),("22",27),("31",27),("32",37))

@pytest.mark.parametrize("code,count",CODES)
def test_fifth_volume_seed_bindings_and_platform_checker(code,count):
    domain=importlib.import_module("core.junior_kangxuan_3up_"+code+"_candidate")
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
            assert "givens" not in payload and "private_reference" not in payload
            for part in payload["answer_contract"]["parts"]:
                ans=payload["answer"][part["key"]]
                check=dict(expected_answer=ans,checker=part["checker"],equivalence_type=part["equivalence_type"],part=part)
                assert _check_part(student_answer=ans,**check),(operation,seed,part["key"],ans)
                assert not _check_part(student_answer="INVALID",**check),(operation,seed,part["key"],ans)
                try:val=Fraction(ans)
                except (ValueError,TypeError,ZeroDivisionError):continue
                if val.denominator in (1,2,4,5,8,10,16,20,25,40,50,100) and not part.get("required_form"):
                    assert _check_part(student_answer=str(float(val)),**check),(operation,seed,ans)
            if payload.get("image_base64"):
                uri=payload["image_base64"]
                assert uri.startswith("data:image/svg+xml;base64,")
                doc=ET.fromstring(base64.b64decode(uri.split(",",1)[1],validate=True))
                assert doc.tag.endswith("svg")
                if code=="32":
                    labels=[x for x in doc.iter() if x.get("data-label")]
                    keys=[(x.get("data-panel"),x.get("data-label")) for x in labels]
                    assert len(keys)==len(set(keys))
                    for i,x in enumerate(labels):
                        for y in labels[i+1:]:
                            if x.get("data-panel")==y.get("data-panel"):
                                assert math.hypot(float(x.get("x"))-float(y.get("x")),float(x.get("y"))-float(y.get("y")))>=10
            wrong=dict(envelope,answer=dict(envelope["answer"],part_1="INVALID"))
            assert not domain.validate(wrong)
            with pytest.raises(ValueError):domain.adapt(wrong,domain_operation=operation)


def test_independent_similarity_graph_scale_and_labels():
    from core import junior_kangxuan_3up_13_candidate as domain
    for seed in range(100):
        for order in (5,8,9):
            raw=domain._raw_generate(order,seed)
            d=raw["problem_data"]
            p=domain.generate(order,seed)
            root=ET.fromstring(base64.b64decode(p["image_base64"].split(",")[1],validate=True))
            polygons=[x for x in root.iter() if x.tag.endswith("polygon")]
            assert len(polygons)==2
            def first_edge(poly):
                points=[tuple(map(float,x.split(","))) for x in poly.get("points").split()]
                return math.dist(points[0],points[1])
            expected={5:lambda:d["sides2"][0]/d["sides1"][0],8:lambda:d["r"]/d["p"],9:lambda:d["n"]/d["m"]}[order]()
            assert math.isclose(first_edge(polygons[1])/first_edge(polygons[0]),expected,rel_tol=1e-5)
            _,_,w,h=map(float,root.get("viewBox").split())
            labels=[x for x in root.iter() if x.tag.endswith("text")]
            assert len(labels) in (8,10)
            assert all(8<float(x.get("x"))<w-8 and 18<float(x.get("y"))<h-5 for x in labels)
        assert domain._raw_generate(25,seed)["problem_data"]["partner"]!=list("ABC")
        for order in (13,14):
            assert "題目並未給定" not in domain.generate(order,seed)["question"]
        root=ET.fromstring(base64.b64decode(domain.generate(23,seed)["image_base64"].split(",")[1]))
        assert any(x.tag.endswith("text") and x.text=="O" for x in root.iter())


def test_exact_long_comparison_panels_keep_readable_question_media():
    expected={"13":{1,18,23},"21":{4},"22":{10},"31":{11,12},"32":{4,10,35}}
    for code,_ in CODES:
        domain=importlib.import_module("core.junior_kangxuan_3up_"+code+"_candidate")
        for order in domain.OPERATIONS.values():
            p=domain.generate(order,0)
            assert bool((p.get("visual_spec") or {}).get("choice_panels")) == (order in expected.get(code,set()))
    source=Path(__file__).resolve().parents[1]/"templates"/"index.html"
    assert "13_src(?:01|18|23)|21_src04|22_src10|31_src(?:11|12)|32_src(?:04|10|35)" in source.read_text(encoding="utf8")


def test_source_crop_resolution_is_exact_and_scope_limited():
    from core.junior_kangxuan_reviewed_import import _reviewed_crop_scale
    for code,_ in CODES:
        domain=importlib.import_module("core.junior_kangxuan_3up_"+code+"_candidate")
        assert _reviewed_crop_scale(domain.SCOPE)==(3 if code=="11" else 2)
        assert _reviewed_crop_scale(("junior_high","數學2下",*domain.SCOPE[2:]))==3
        assert _reviewed_crop_scale(("general_high",*domain.SCOPE[1:]))==3
    assert _reviewed_crop_scale(("junior_high","數學3上","other","1-2 比例線段"))==3
