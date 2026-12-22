import pytest

from core import math3a_u10_candidate_runtime as runtime
from core.practice_keyboard_shortcuts import keyboard_shortcut_groups
from core.practice_student_payload import _u10_linear_system_fields


@pytest.mark.parametrize(("checker", "groups"), [
    ("parametric_family", ["linear_u10_first", "linear_system", "vector_pair"]),
    ("no_solution", ["linear_u10_first", "vector_pair", "linear_param"]),
    ("unordered_set", ["linear_u10_first", "linear_exclusion", "vector_pair"]),
    ("rational_expression", ["linear_u10_first", "linear_param", "vector_pair"]),
    ("scalar", ["linear_u10_first", "vector_pair", "linear_param"]),
    ("true_false", []),
])
def test_verified_u10_keyboard_scope(monkeypatch, checker, groups):
    q = {"problem_type_id": "m3a_u10_src_1", "skill_id": "gh_EliminationMethod",
         "answer_contract": {"parts": [{"checker": checker}]}}
    monkeypatch.setattr(runtime, "is_verified_question", lambda payload: payload is q)
    actual = keyboard_shortcut_groups(q)
    assert actual == groups
    if groups:
        assert actual[0] == "linear_u10_first"
        assert set(groups[1:]).issubset(actual)
    assert keyboard_shortcut_groups(dict(q)) == []
    assert keyboard_shortcut_groups({**q, "graded": False}) == []


def test_u10_first_shortcut_page_keeps_required_and_checker_specific_keys():
    import json
    import shutil
    import subprocess
    from pathlib import Path

    node = shutil.which("node")
    if not node:
        candidates = sorted(
            (Path.home() / ".cache" / "codex-runtimes").glob("*/dependencies/node/bin/node.exe")
        )
        node = str(candidates[0]) if candidates else None
    if not node:
        pytest.skip("Node.js runtime is required to inspect keyboard shortcut pages")
    script = r"""
const fs = require('fs');
const source = fs.readFileSync(process.argv[1], 'utf8');
const start = source.indexOf('const QUESTION_GROUPS');
const end = source.indexOf('function getKeyboardProfile');
const symbolKey = label => ({ label, latex: label, plain: label });
const literalKeys = (...values) => values.map(symbolKey);
const namedKey = (label, latex, plain) => ({ label, latex, plain });
const trigKey = label => ({ label, latex: '\\' + label, plain: label });
const powerKey = (base, n) => ({ label: base + '^' + n, latex: base + '^{' + n + '}', plain: base + '^' + n });
const inequalityKeys = ['<', '>', '≤', '≥'].map(symbolKey);
const squareGroup = { label: '²', latex: '^{2}', plain: '^2' };
const KEYBOARD_SHORTCUTS = { trig: ['sin', 'cos', 'tan', 'cot', 'π'].map(symbolKey), circle: [], polynomial: [] };
eval(source.slice(start, end) + `
const cases = ${process.argv[2]};
const out = {};
for (const [name, groups] of Object.entries(cases)) {
  const [primary, extra] = splitQuestionShortcuts('gh_EliminationMethod', groups);
  const paren = primary.find(key => key.label === '(');
  out[name] = {
    primary: primary.map(key => key.label),
    extra: extra.map(key => key.label),
    parenthesis: paren ? {latex: paren.latex, plain: paren.plain, plainCaret: paren.plainCaret} : null,
  };
}
process.stdout.write(JSON.stringify(out));
`);
"""
    cases = {
        "linear_system": ["linear_u10_first", "linear_system", "vector_pair"],
        "linear_exclusion": ["linear_u10_first", "linear_exclusion", "vector_pair"],
        "linear_param": ["linear_u10_first", "linear_param", "vector_pair"],
        "scalar": ["linear_u10_first", "vector_pair", "linear_param"],
    }
    source = Path(__file__).resolve().parents[1] / "static/js/mathlive_input.js"
    completed = subprocess.run(
        [node, "-e", script, str(source), json.dumps(cases)],
        check=True, capture_output=True, text=True, encoding="utf-8",
    )
    pages = json.loads(completed.stdout)
    expected_extra = {
        "linear_system": {"x", "y", "s", "=", "+"},
        "linear_exclusion": {"{", "}", "≠", "k"},
        "linear_param": {"k", "x", "y", "+"},
        "scalar": {"k", "x", "y", "+"},
    }
    for name, page in pages.items():
        assert {"(", ")", "t", "∅", "/", "-", ","}.issubset(page["primary"]), (name, page)
        assert expected_extra[name].issubset(set(page["primary"]) | set(page["extra"])), (name, page)
        assert page["parenthesis"] == {
            "latex": r"\left(#0\right)", "plain": "()", "plainCaret": 1,
        }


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
