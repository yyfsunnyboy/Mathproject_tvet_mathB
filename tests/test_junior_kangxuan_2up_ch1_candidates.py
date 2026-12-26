"""Regression on the host path, not only the model's isolated tests."""
import base64
from fractions import Fraction
from xml.etree import ElementTree
import pytest
from core import junior_kangxuan_2up_11_candidate as a, junior_kangxuan_2up_12_candidate as b, junior_kangxuan_2up_13_candidate as c
from core.checkers.multi_part_answer_checker import _check_part
from core.checkers.junior_polynomial_order_checker import check_ordered_polynomial


@pytest.mark.parametrize("domain,count",[(a,26),(b,25),(c,35)])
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


@pytest.mark.parametrize("order",[1,21])
def test_exact_editable_table_fields(order):
    p=b.generate(order,17); t=p["table_data"]
    assert t["type"]=="table_fill" and len(t["blank_cells"])==15
    assert {x["field_key"] for x in t["blank_cells"]}==set(p["answer"])
    assert len({(x["row"],x["col"]) for x in t["blank_cells"]})==15
    for x in t["blank_cells"]:assert t["rows"][x["row"]][x["col"]]==""


def test_polynomial_order_and_equivalent_coefficients():
    assert check_ordered_polynomial("1+2x+3x^2","3x^2+2x+1",True)
    assert not check_ordered_polynomial("3x^2+2x+1","3x^2+2x+1",True)
    assert check_ordered_polynomial("3x²+2x+1","1+2x+3x^2",False)
    assert check_ordered_polynomial(r"\frac{1}{2}+0.5x","1/2+x/2",True)
    assert not check_ordered_polynomial("x+x+1","1+2x",False)
    assert not check_ordered_polynomial("x*(x+1)","x^2+x",False)

@pytest.mark.parametrize("domain",[a,b,c])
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

def test_legacy_polynomial_descending_answer():
    import importlib
    module=importlib.import_module("skills.jh_數學2上_PolynomialMultiplication")
    assert module.check("-9x^3-9x^2-6x","-9,-9,-6,0")["correct"]
    assert module.check("4x^2-4","4,0,-4")["correct"]
    assert module.check("4x²-4","4x^2-4")["correct"]
    assert not module.check("-9,-9,-6,0","-9,-9,-6,0")["correct"]
    assert not module.check("-4+4x^2","4x^2-4")["correct"]
