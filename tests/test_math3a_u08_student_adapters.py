import pytest

from core import math3a_u08_candidate_runtime as runtime
from core.practice_keyboard_shortcuts import keyboard_shortcut_groups


@pytest.mark.parametrize(("checker", "expected"), [
    ("coordinate", "vector_pair"),
    ("ratio", "vector_basis"),
    ("interval", "vector_interval"),
    ("point_set", "vector_points"),
    ("true_false", None),
])
def test_verified_vector_keyboard_groups(monkeypatch, checker, expected):
    q = {
        "skill_id": "gh_VectorRepresentation",
        "problem_type_id": "m3a_u08_src_2101596",
        "component_id": "src_2101596",
        "answer_contract": {"parts": [{"key": "p1", "checker": checker}]},
    }
    monkeypatch.setattr(runtime, "is_verified_question", lambda question: question is q)
    assert next(iter(keyboard_shortcut_groups(q)), None) == expected
    assert keyboard_shortcut_groups(dict(q)) == []
    q["graded"] = False
    assert keyboard_shortcut_groups(q) == []


def test_verified_partial_two_media_only_and_no_leak(monkeypatch):
    from core.practice_student_payload import _u08_vector_fields

    source = {
        "problem_type_id": "m3a_u08_src_2101629",
        "textbook_example_id": 2101629,
        "figure_media": [
            {"url": "data:image/png;base64,QQ==", "alt": "first", "reference_solution": "never"},
            {"url": "data:image/png;base64,Qg==", "alt": "second"},
            {"url": "https://unapproved.test/solution.png"},
        ],
    }
    monkeypatch.setattr(runtime, "is_verified_question", lambda question: question is source)
    out = {}
    _u08_vector_fields(out, dict(source))
    assert out == {}
    _u08_vector_fields(out, source)
    assert out["u08_partial_original"] is True
    assert [f["alt"] for f in out["figure_media"]] == ["first", "second"]
    assert all(set(f) == {"url", "alt"} for f in out["figure_media"])
