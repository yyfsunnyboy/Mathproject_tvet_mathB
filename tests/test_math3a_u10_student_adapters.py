import pytest

from core import math3a_u10_candidate_runtime as runtime
from core.practice_keyboard_shortcuts import keyboard_shortcut_groups
from core.practice_student_payload import _u10_linear_system_fields


@pytest.mark.parametrize(("checker", "group"), [
    ("parametric_family", "linear_system"),
    ("no_solution", "vector_pair"),
    ("unordered_set", "linear_exclusion"),
    ("rational_expression", "linear_param"),
    ("scalar", "vector_pair"),
    ("true_false", None),
])
def test_verified_u10_keyboard_scope(monkeypatch, checker, group):
    q = {"problem_type_id": "m3a_u10_src_1", "skill_id": "gh_EliminationMethod",
         "answer_contract": {"parts": [{"checker": checker}]}}
    monkeypatch.setattr(runtime, "is_verified_question", lambda payload: payload is q)
    assert next(iter(keyboard_shortcut_groups(q)), None) == group
    assert keyboard_shortcut_groups(dict(q)) == []


def test_only_verified_u10_student_png_and_exact_literal_native_control(monkeypatch):
    q = {"problem_type_id": "m3a_u10_src_1", "figure_media": [
        {"url": "data:image/png;base64,QQ==", "alt": "given", "answer": 14},
        {"url": "https://unapproved.test/reference.png"},
    ]}
    out = {"answer_contract": {"parts": [{"checker": "single_choice", "choices": [{"label": "1"}]},
                                        {"checker": "scalar"}]}, "choices": []}
    monkeypatch.setattr(runtime, "is_verified_question", lambda payload: payload is q)
    _u10_linear_system_fields(out, q)
    assert "choices" not in out
    assert out["answer_contract"]["parts"][0]["input_type"] == "select"
    assert out["figure_media"] == [{"url": "data:image/png;base64,QQ==", "alt": "given"}]


def test_exact_u10_private_rubric_storage_preserves_only_verified_limited_shapes(monkeypatch):
    from core.practice_question_store import slim_payload_for_store
    from core.practice_student_payload import PUBLIC_TOP_LEVEL

    monkeypatch.setattr(runtime, "is_verified_question",
                        lambda data: data["textbook_example_id"] == 2101697)
    q = {"problem_type_id": "m3a_u10_elimination_classification", "textbook_example_id": 2101697,
         "auto_graded": True, "parameters": {"families": {
             "p2": {"equations": [["1", "2", "3/2"], ["-2", "-4", "-3"]]},
             "p3": {"equations": [["1", "2", "x"], ["2", "4", "5"]]},
         }, "excluded": ["-1", "2"], "solution": "never"}}
    good = slim_payload_for_store(q, skill_id="gh_EliminationMethod", question_uid="verified")
    assert good["auto_graded"] is True
    assert good["parameters"] == {"families": {"p2": q["parameters"]["families"]["p2"]},
                                  "excluded": ["-1", "2"]}
    wrong = slim_payload_for_store({**q, "textbook_example_id": 0}, skill_id="gh_EliminationMethod", question_uid="wrong")
    assert "parameters" not in wrong and "auto_graded" not in wrong
    assert not ({"parameters", "auto_graded"} & PUBLIC_TOP_LEVEL)
