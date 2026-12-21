import pytest

from core import math3a_u09_candidate_runtime as runtime
from core.practice_keyboard_shortcuts import keyboard_shortcut_groups
from core.practice_student_payload import _u09_vector_product_fields


@pytest.mark.parametrize(("sid", "checker", "group"), [
    (2101677, "angle_set", "vector_inverse_degrees"),
    (2101662, "degree_angle", "vector_degrees"),
    (2101690, "scalar", "vector_signed_radical"),
    (2101657, "scalar", "vector_pair"),
    (2101678, "true_false", None),
])
def test_verified_u09_keyboard_scope(monkeypatch, sid, checker, group):
    q = {"problem_type_id": f"m3a_u09_src_{sid}", "skill_id": "gh_VectorDotProduct",
         "textbook_example_id": sid, "answer_contract": {"parts": [{"checker": checker}]}}
    monkeypatch.setattr(runtime, "is_verified_question", lambda payload: payload is q)
    assert next(iter(keyboard_shortcut_groups(q)), None) == group
    assert keyboard_shortcut_groups(dict(q)) == []
    q["graded"] = False
    assert keyboard_shortcut_groups(q) == []


def test_u09_mixed_native_select_and_only_verified_student_png(monkeypatch):
    q = {"problem_type_id": "m3a_u09_src_2101657", "figure_media": [
        {"url": "https://unapproved.test/reference.png"},
        {"url": "data:image/png;base64,QQ==", "alt": "given", "answer": 14},
    ]}
    out = {"answer_contract": {"parts": [
        {"checker": "single_choice", "choices": [{"label": "1", "text": "first"}]},
        {"checker": "scalar"},
    ]}, "choices": [{"label": "1", "text": "first"}]}
    monkeypatch.setattr(runtime, "is_verified_question", lambda payload: payload is q)
    _u09_vector_product_fields(out, q)
    assert "choices" not in out
    assert out["answer_contract"]["parts"][0]["input_type"] == "select"
    assert out["figure_media"] == [{"url": "data:image/png;base64,QQ==", "alt": "given"}]
