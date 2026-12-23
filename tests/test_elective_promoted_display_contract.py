"""Approved elective payload identity is retained on the student-facing route."""
from copy import deepcopy
from importlib import import_module
from pathlib import Path

import pytest

from core.elective_promoted_display import restore_promoted_elective_display_contract
from core.practice_keyboard_shortcuts import keyboard_shortcut_groups
from core.practice_student_payload import student_question_payload

ROOT = Path(__file__).resolve().parents[1]
DOMAINS = sorted(p.name for p in (ROOT / "core/domain/promoted").glob("elective*") if p.is_dir())

@pytest.mark.parametrize("domain_name", DOMAINS)
def test_promoted_elective_question_is_validated_and_visible(domain_name):
    domain = import_module("core.domain.promoted." + domain_name + ".domain")
    prefix = domain_name[:15]
    pin = next(iter(domain.PINS["sources"].values()))
    q = domain.build_source(seed=0, domain_operation=pin["operation"],
                            constraints={"source_id": pin["id"], "skill_id": pin["skill"]})["payload"]
    original = deepcopy(q)
    assert restore_promoted_elective_display_contract(q, prefix)
    assert q["source_kind"] == "gencode_promoted"
    assert q["keyboard_groups"]
    assert q["answer_contract"] == original["answer_contract"]
    assert q["correct_answer"] == original["correct_answer"]
    visible = student_question_payload(q, keyboard_source=q)
    assert visible["source_kind"] == "gencode_promoted"
    assert visible["source_anchor_id"] == pin["anchor_id"]
    assert "correct_answer" not in visible
    assert "answer" not in visible
    for field in ("source_anchor_id", "component_id", "problem_type_id", "skill_id"):
        forged = deepcopy(original)
        forged[field] = "unexpected-value"
        assert not restore_promoted_elective_display_contract(forged, prefix)
        assert forged["source_kind"] != "gencode_promoted"
