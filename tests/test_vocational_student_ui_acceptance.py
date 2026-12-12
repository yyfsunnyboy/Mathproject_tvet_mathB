"""Focused regressions for the student acceptance fixes shared by B1/B2."""
import json
from pathlib import Path
import shutil
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_math_keyboard_empty_set_round_trip_is_still_a_valid_no_solution():
    from core.checkers.solution_set_checker import EXACT_RATIONAL_MEMBERS, check_solution_set_answer

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is required for the production MathLive converter")
    runtime = ROOT / "static/js/mathlive_input.js"
    script = """
    const m = require(process.argv[1]);
    console.log(JSON.stringify([
      m.mathliveLatexToPlain('\\\\emptyset'),
      m.mathliveLatexToPlain('\\\\varnothing'),
      m.mathliveLatexToPlain(m.plainToMathliveLatex('∅')),
    ]));
    """
    values = json.loads(subprocess.check_output([node, "-e", script, str(runtime)], text=True))
    assert values == ["∅", "∅", "∅"]
    contract = {"solution_members": EXACT_RATIONAL_MEMBERS, "expected_variable": "x"}
    assert all(check_solution_set_answer(value, "無解", answer_contract=contract) for value in values)
    assert not check_solution_set_answer("", "無解", answer_contract=contract)


def test_mobile_menu_and_keyboard_reserve_own_layout_space():
    menu = (ROOT / "templates/_student_navbar.html").read_text(encoding="utf-8")
    runtime = (ROOT / "static/js/mathlive_input.js").read_text(encoding="utf-8")
    page = (ROOT / "templates/index.html").read_text(encoding="utf-8")
    phone = (ROOT / "static/css/practice_answer_layout.css").read_text(encoding="utf-8")
    assert 'aria-controls="student-navbar-menu"' in menu
    assert '[aria-expanded="true"] + .student-navbar__menu' in menu
    assert "event.key === 'Escape'" in menu
    assert "label: '∅'" in runtime and "plain: '∅'" in runtime
    assert "setProperty('--ml-drawer-space'" in runtime
    assert "removeProperty('--ml-drawer-space'" in runtime
    assert "var(--ml-drawer-space, 0px)" in page
    assert "@media (max-width: 640px)" in phone and "flex: 1 1 100%" in phone
