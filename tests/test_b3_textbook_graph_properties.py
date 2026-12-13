from collections import Counter
import importlib

import pytest

from core.checkers.multi_part_answer_checker import check_multi_part_answer
from scripts.audit_b3_stage_denominators import classify
from scripts.audit_b3_type_candidates import inventory


def skill(sub):
    return importlib.import_module("skills.vh_數學B3_SubSection_" + sub)


@pytest.mark.parametrize("source,sub,fields,point,asymptote",
    [(12162,"4_2_1",9,"(0,1)","y=0"),(12212,"4_4_1",8,"(1,0)","x=0")])
def test_open_answer_textbook_shape_and_checker(source, sub, fields, point, asymptote):
    s = skill(sub)
    for seed in (7,19):
        q = s.generate(seed=seed, component_id=f"src_{source}")
        a = q["correct_answer"]
        assert q["problem_type_id"] == "graph_property_fill" and q["presentation_mode"] == "short_answer"
        assert not q.get("choices")
        parts = q["answer_contract"]["parts"]
        assert {p["group_label"] for p in parts} == {f"({i})" for i in range(1,7)}
        assert len(parts) == fields
        assert a["(2) 必經點"] == point and a["(2) 漸近線"] == asymptote
        assert s.check(a, a, q)
        equiv = dict(a, **{"(2) 必經點":point.replace(",", "，"),
                          "(2) 漸近線":"0="+asymptote[0]})
        assert s.check(equiv, a, q)
        for key, bad in (("(2) 必經點","(0,0)"),("(3)","遞減"),("(6)","y=42")):
            verdict = check_multi_part_answer(dict(a, **{key:bad}), a, payload=q)
            assert verdict["failed_parts"] == [key]
        if source == 12162:
            assert not s.check(dict(a, **{"(5) 值域":"[0,oo)"}), a, q)


def test_stage_counts_derived_from_new_ownership():
    rows = inventory()
    selected = {r["source_id"]:r for r in rows if r["source_id"] in {12075,12160,12162,12212}}
    assert selected[12075]["source_kind_unverified"] == "advanced_exercise"
    assert selected[12160]["skill"].endswith("_4_2_1")
    assert selected[12162]["existing_type_id"] == selected[12212]["existing_type_id"] == "graph_property_fill"
    assert "src_12160" not in skill("4_2_2").GENERATOR_KEYS
    q = skill("4_2_1").generate(seed=7, component_id="src_12160")
    assert q["presentation_mode"] == "single_choice" and len(q["choices"]) == 4
    assert skill("4_2_1").check(q["correct_answer"],q["correct_answer"],q)
    audit = classify(rows)
    for sub in ("4_2_1","4_4_1"):
        stages = {r["type"]:r["stage"] for r in audit if r["skill"].endswith("_"+sub)}
        assert stages["graph_property_fill"] == "基礎"
        assert stages["graph_property_choice"] in {"進階","評量"}
    assert Counter(r["stage"] for r in audit) == {"基礎":93,"進階":13,"評量":67}
