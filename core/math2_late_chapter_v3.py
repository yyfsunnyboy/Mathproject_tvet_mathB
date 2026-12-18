"""Exact V3 textbook-row identities for the existing late Math2 workbook positions."""
from __future__ import annotations

from functools import lru_cache
import json
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_CONFIG = _ROOT / "configs/general_high_math2_late_chapter_v3.json"
_POSITION_COUNTS = {
    "單元10 直角三角形的三角比": 14,
    "單元11 廣義角三角比與極坐標": 19,
    "單元12 三角比的性質": 22,
}


@lru_cache(maxsize=1)
def _profiles():
    data = json.loads(_CONFIG.read_text(encoding="utf8"))
    if (data.get("schema") != 1 or len(data["units"]) != 3
            or {u["unit"]: len(u["worksheet"]) for u in data["units"]} != _POSITION_COUNTS):
        raise ValueError("Invalid late Math 2 V3 workbook inventory")
    return {u["unit"]: u["worksheet"] for u in data["units"]}


def updated_chapter_profile(unit, rows):
    """Join reviewed positions to assessment sources, never to legacy IDs."""
    if (unit.get("curriculum"), unit.get("volume")) != ("general", "數學2"):
        return None
    chapter = unit.get("unit")
    if chapter not in _POSITION_COUNTS:
        return None
    from core.general_high_practice_policy import _late_stage_profiles, _math2_late_stage_enabled

    if not _math2_late_stage_enabled():
        raise ValueError("Late Math 2 assessment unavailable")
    slots = _profiles()[chapter]
    profiles = _late_stage_profiles()
    declared = {r["example"]: r for u, _, entries in profiles.values()
                if u["unit"] == chapter for r in entries}

    def bind(part):
        row = declared.pop(part["example"], None)
        if not row or row["skill"] != part["skill"]:
            raise ValueError("Missing or mismatched late assessment")
        source = profiles[row["skill"]][1]["sources"][str(row["example"])]
        if any(source[k] != part[k] for k in ("source_label", "source_sha256")):
            raise ValueError("Assessment and worksheet source differ")
        return {**part, "type": row["type"], "mastery_type": row["mastery_type"]}

    bound = []
    for slot in slots:
        if not slot.get("assessment") or slot.get("aliases"):
            raise ValueError("Unreviewed late assessment")
        entry = bind(slot)
        bound.append({**entry, "late_math2_assessment": True})
    if declared:
        raise ValueError("Incomplete late assessment inventory")
    return {**unit, "worksheet": bound, "reference_only": []}


def _generate_part(entry, seed):
    from importlib import import_module
    from core.general_high_practice_policy import general_high_stage_routes

    skill, number = entry["skill"], entry["example"]
    component = f"src_{number}"
    stage = general_high_stage_routes(skill).get(entry["mastery_type"])
    if not stage or stage[0] != "assessment" or component not in stage[1]:
        raise ValueError("Assessment route unavailable")
    question = import_module(f"skills.{skill}").generate(component_id=component, seed=seed)
    if (question.get("component_id") != component or question.get("skill_id") != skill
            or question.get("textbook_example_id") != number
            or question.get("problem_type_id") != entry["type"]
            or not question.get("question_text") or not question.get("explanation_steps")
            or question.get("correct_answer") is None or not question.get("answer_contract")):
        raise ValueError("Unexpected assessment variant")
    return question


def _clock_diagram(question):
    from math import cos, radians, sin

    # Keep the dial schematic but align the hand with the issued signed angle.
    _, _, angle, direction = question["math_core"]["givens"]
    theta = radians(angle * direction)
    diagram = question["diagram_spec"]
    return {**diagram, "points": {
        **diagram["points"], "B": [3.3 * sin(theta), 3.3 * cos(theta)]}}


def _prepare_reference(question):
    """Format issued values for the solution only. Leave checker inputs untouched."""
    from core.gencode.choice_math_display import format_choice_math_display

    def show(value):
        text = format_choice_math_display(value)
        # The numeric formatter leaves symbolic k expressions untouched.
        return text.replace("**2", "²").replace("sqrt(", "√(").replace("*", "·")

    answer = question["correct_answer"]
    steps = list(question["explanation_steps"])
    if isinstance(answer, dict):
        display = "；".join(
            f"{part['label']}：{show(answer[part['key']])}" for part in question["answer_contract"]["parts"])
    elif isinstance(answer, list):
        display = "、".join(answer)
    else:
        display = show(answer)
    # Avoid repeating the raw canonical values above the labelled answer.
    if len(steps) > 1 and steps[-1] == "答案：" + str(question.get("display_answer", "")):
        steps.pop()
    if question["component_id"] == "src_2101243":
        for value in answer.values():
            if "sqrt(" in str(value):
                steps = [step.replace(str(value), show(value)) for step in steps]
    if question["component_id"] == "src_2101333":
        steps = [step.replace("sqrt(s(s−a)(s−b)(s−c))", r"\(\sqrt{s(s-a)(s-b)(s-c)}\)") for step in steps]
    question.update(display_answer=display, reference_solution=steps)


def generate_assessment(slot, seed):
    question = _generate_part(slot, seed)
    if slot["example"] == 2101225:
        # Only the projection statements vary. Draw the common altitude, never scanned options.
        question["diagram_spec"] = {
            "version": 1, "type": "gh_u10_point_segments",
            "panels": [{"points": {"A": [3, 5], "B": [0, 0], "C": [7, 0], "D": [3, 0]},
                        "segments": [["A", "B"], ["A", "C"], ["B", "C"], ["A", "D"]],
                        "right_angles": [["A", "D", "C"]]}],
        }
    elif slot["example"] == 2101342:
        question["diagram_spec"] = _clock_diagram(question)
        stem = question["question_text"].replace("如手寫區示意圖", "如圖")
        question.update(question_text=stem, question=stem, new_question_text=stem)
    _prepare_reference(question)
    question.update(graded=True, _verified_figure_only=True)
    return question
