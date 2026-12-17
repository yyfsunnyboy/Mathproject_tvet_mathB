r"""Regression: generated gh_ question text must not contain broken LaTeX.

Covers two display bugs seen on the live site:
- gh_AcuteAngleTrigonometricRatios labels rendered as raw \sinA / \cosA / \tanA
  (undefined macros because no space between the trig command and the angle).
- gh_CosineRule stem rendered a red literal \n between parts (1) and (2)
  (double-escaped "\\n" in an f-string).
"""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / "agent_skills_v3"
SEEDS = range(6)

# A backslash followed by n that is not the start of a LaTeX command such as \neq or \nabla.
LITERAL_BACKSLASH_N = re.compile(r"\\n(?![A-Za-z])")
# A trig command glued to a letter, e.g. \sinA, which MathJax treats as an undefined macro.
GLUED_TRIG = re.compile(r"\\(?:sin|cos|tan|cot|sec|csc)(?=[A-Za-z])")


def _load_skill(skill_dir: Path):
    name = f"_display_regression_{skill_dir.name}"
    spec = importlib.util.spec_from_file_location(
        name, skill_dir / "__init__.py", submodule_search_locations=[str(skill_dir)]
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _strings(item)


def _displayed_strings(payload: dict):
    keys = ("question_text", "question", "display_answer")
    for key in keys:
        yield from _strings(payload.get(key))
    contract = payload.get("answer_contract") or {}
    for part in contract.get("parts") or []:
        if isinstance(part, dict):
            yield from _strings(part.get("label"))


def _problems(text: str) -> list[str]:
    found = []
    if LITERAL_BACKSLASH_N.search(text):
        found.append("literal backslash-n")
    if GLUED_TRIG.search(text):
        found.append("glued trig macro")
    return found


GH_SKILLS = sorted(p for p in SKILLS_ROOT.glob("gh_*") if (p / "__init__.py").is_file())


def test_problem_detector_catches_known_bad_forms():
    assert _problems(r"\(\sinA\)") == ["glued trig macro"]
    assert _problems("(1) ...\\n(2) ...") == ["literal backslash-n"]
    assert _problems(r"\(\sin A\)") == []
    assert _problems(r"\(\sin \theta\neq 0\)") == []
    assert _problems("(1) ...\n(2) ...") == []


@pytest.mark.parametrize("skill_dir", GH_SKILLS, ids=lambda p: p.name)
def test_gh_generated_text_has_no_broken_latex(skill_dir):
    module = _load_skill(skill_dir)
    failures = []
    for component_id in getattr(module, "GENERATOR_KEYS", []):
        for seed in SEEDS:
            payload = module.generate(seed=seed, component_id=component_id)
            for text in _displayed_strings(payload):
                for problem in _problems(text):
                    failures.append(f"{component_id} seed={seed}: {problem}: {text[:120]!r}")
    assert not failures, "\n".join(failures[:20])


def test_acute_ratio_labels_and_cosine_rule_line_break():
    acute = _load_skill(SKILLS_ROOT / "gh_AcuteAngleTrigonometricRatios")
    payload = acute.generate(seed=1, component_id="src_2101215")
    labels = [p["label"] for p in payload["answer_contract"]["parts"]]
    assert labels == [r"\(\sin A\)", r"\(\cos A\)", r"\(\tan A\)"]
    assert [p["key"] for p in payload["answer_contract"]["parts"]] == ["sin", "cos", "tan"]

    cosine = _load_skill(SKILLS_ROOT / "gh_CosineRule")
    payload = cosine.generate(seed=1, component_id="src_2101313")
    assert "\n(2)" in payload["question_text"]
    assert "\\n" not in payload["question_text"]
