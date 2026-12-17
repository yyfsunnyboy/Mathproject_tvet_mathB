"""Scoped OCR aliases via the real authenticated handwriting route."""
import json
import re
from importlib import import_module

import pytest

from test_b1_stage_acceptance_repairs import REMAINDER, _grade, _next, student_entry


@pytest.mark.parametrize("case,ok", [
    ("答案＝", True), ("答：", True), ("eval", True), ("餘式=", True), ("wrong_eval", False),
    ("wrong_symbol", False), ("wrong_remainder", False), ("chain", False),
    ("wrong_parameter", False),
])
def test_scoped_handwriting_labels(student_entry, monkeypatch, case, ok):
    from core.routes import adaptive_api

    _, client, _, _ = student_entry
    component = "src_4643"
    q = _next(client, REMAINDER, component_id=component)
    expected = import_module(f"skills.{REMAINDER}").generate(seed=7, component_id=component)["correct_answer"]
    target = int(re.search(r"f\((-?\d+)\)", q["question_text"])[1])
    ans = expected["part_1"]
    mapped = dict(expected)
    value = {
        "eval": f"f({target})=({ans}+2)-2",
        "wrong_eval": f"f({target+1})={ans}",
        "wrong_symbol": f"f(x)={ans}",
        "wrong_remainder": f"餘式={ans}",
        "chain": f"答案=f({target})={ans}",
        "wrong_parameter": f"a={ans}",
    }.get(case, case + ans)
    if case == "餘式=":
        mapped["part_2"] = case + expected["part_2"]
    else:
        mapped["part_1"] = value
    monkeypatch.setattr(adaptive_api, "_looks_blank_image", lambda _: False)
    monkeypatch.setattr(adaptive_api, "_call_ai_handwriting_checker", lambda payload, ctx: {
        "mode": "final_answer_only", "recognized_answer": json.dumps(mapped, ensure_ascii=False),
        "confidence": 0.99,
    })
    r = client.post("/api/practice/ai-check-handwriting", json={
        "image_base64": "data:image/png;base64,fixture",
        "question_uid": q["question_uid"], "skill_id": REMAINDER,
    })
    assert r.status_code == 200, r.get_json()
    data = r.get_json()
    assert data["is_correct"] is ok, data
    if case in {"答案＝", "答："}:
        assert data["normalized_answer"]["part_1"] == ans
    if case == "餘式=":
        assert data["normalized_answer"]["part_2"] == expected["part_2"]


def test_ocr_alias_does_not_extend_typed_answer_contract(student_entry):
    _, client, _, _ = student_entry
    component = "src_4643"
    q = _next(client, REMAINDER, component_id=component)
    expected = import_module(f"skills.{REMAINDER}").generate(seed=7, component_id=component)["correct_answer"]
    assert not _grade(client, REMAINDER, q, {**expected, "part_1": f"答案={expected['part_1']}"})["correct"]
