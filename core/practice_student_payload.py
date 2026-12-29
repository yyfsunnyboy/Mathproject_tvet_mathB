"""Student-facing view of a served practice question.

The full question (canonical answer, semantic answer, worked solution, checker data) stays in the server-side question store,
where /check_answer, the AI tutor and handwriting analysis read it by question_uid.  The browser only receives what it needs to
show the question and collect an answer: top-level, metadata, answer_contract and answer part fields are allow-listed,
answer-like keys are removed at any depth, and the source rows of a fill-in table lose the values of the cells the student has to fill.
"""
from __future__ import annotations

import re
from typing import Any

from core.practice_keyboard_shortcuts import keyboard_shortcut_groups

PUBLIC_TOP_LEVEL = frozenset({
    "skill_id", "question_uid", "question_text_hash", "question_id", "question_text", "new_question_text", "message",
    "context_string", "inequality_string", "consecutive_correct", "pass_target",
    "progress_mode", "mastered_types", "total_types", "skill_complete", "skill_just_completed",
    "chapter_just_completed", "volume_just_completed", "celebration_kind",
    "progress_display", "next_skill_id", "next_skill_name", "next_skill_url",
    "next_nav_kind", "next_button_label", "next_target_url", "dashboard_url",
    "current_level", "mode", "practice_stage", "mastery_problem_type_id",
    "choices", "choices_display", "subquestions", "table", "table_title", "table_data", "table_question",
    "image_base64", "image_assets", "visual_spec", "diagram_spec", "visual_aids", "visual_backed", "visual_asset_type",
    "answer_type", "answer_input_type", "answer_contract", "answer_shape", "presentation_mode", "interaction_type",
    "response_mode", "ui_contract", "drawing_check", "question_type", "checker", "checker_type", "equivalence",
    "check_mode", "grading_mode", "graded", "problem_type_id", "component_id", "generator_key", "textbook_example_id",
    "source", "source_kind", "question_source", "reuse_textbook_image", "metadata",
    "route_source", "route_mode", "route_reason", "wrapper_path", "module_file", "wrapper_loaded",
    "legacy_fallback_used", "legacy_fallback_reason", "generator_mode", "runtime_mode",
    "scenario_id", "scenario_family", "parameter_signature", "variant", "n",
    "requires_handwriting", "requires_listing_or_tree", "requires_teacher_review", "practice_type_rotation",
    "fixed_textbook_practice", "practice_scaffold", "manual_review_unavailable", "reason", "future_path",
    "reviewed_practice_adaptation", "practice_reflection_reference", "junior_reviewed_reference_only",
})

PUBLIC_METADATA = frozenset({
    "stem_structure", "visual_spec", "diagram_spec", "ui_contract", "presentation_mode", "answer_type", "problem_type_id",
    "component_id", "textbook_example_id", "skill_id", "source_kind", "source_description",
})

PUBLIC_CONTRACT = frozenset({
    "answer_type", "answer_shape", "presentation_mode", "response_mode", "ui_contract", "checker", "checker_key",
    "answer_equivalence", "equivalence", "equivalence_type", "parts", "choices", "blank_cells", "drawing_check",
    "drawing_parts", "required_form", "allow_decimal", "decimal_places", "significant_digits",
})

PUBLIC_PART = frozenset({
    "key", "field_key", "label", "display_label", "group_label", "math_label", "aria_label", "prompt", "unit",
    "input_type", "choices", "canvas", "answer_order", "answer_type", "answer_shape", "checker", "checker_key",
    "equivalence_type", "answer_equivalence", "required_form", "allow_decimal", "significant_digits", "precision",
    "drawing_required", "text_answer_enabled", "ai_check_required",
    "role", "matrix_group", "matrix_label", "matrix_rows", "matrix_cols", "matrix_row", "matrix_col",
    "availability_group", "hidden_when_unavailable",
})

PUBLIC_DRAWING_CHECK = frozenset({"enabled", "mode"})

_PRIVATE_EXACT = frozenset({
    "answer", "answers", "correct_answer", "correct_answers", "display_answer", "canonical_answer", "semantic_answer",
    "accepted_answers", "answer_value", "answer_key", "solution", "solutions", "detailed_solution", "reference_solution",
    "worked_solution", "solution_steps", "work", "explanation",
    "reference_parts", "boundary_notes", "proof_reference", "chapter_reference_solution",
})
_PRIVATE_PREFIXES = ("expected_", "correct_", "canonical_", "semantic_")
_TABLE_KEYS = ("table_data", "table_question")
# practice progress state (counts such as passed / correct per type), not question content
_PROGRESS_KEYS = ("practice_type_rotation",)


def is_private_key(key: Any) -> bool:
    name = str(key).strip().lower()
    return name in _PRIVATE_EXACT or name.startswith(_PRIVATE_PREFIXES)


def _scrub(node: Any) -> Any:
    if isinstance(node, dict):
        return {k: _scrub(v) for k, v in node.items() if not is_private_key(k)}
    if isinstance(node, list):
        return [_scrub(v) for v in node]
    return node


def _blank_table_rows(table: dict[str, Any]) -> None:
    """Blank the cells the student must fill in the source ``rows`` (``display_rows`` / ``visible_table`` already are)."""
    rows, cells = table.get("rows"), table.get("blank_cells")
    if not isinstance(rows, list) or not isinstance(cells, list):
        return
    visible = table.get("visible_table") or table.get("display_rows")
    for cell in cells:
        if not isinstance(cell, dict):
            continue
        r, c = cell.get("row"), cell.get("col")
        if not isinstance(r, int) or not isinstance(c, int) or not (0 <= r < len(rows)) or not isinstance(rows[r], list) or not (0 <= c < len(rows[r])):
            continue
        shown = ""
        if isinstance(visible, list) and r < len(visible) and isinstance(visible[r], list) and c < len(visible[r]):
            shown = visible[r][c]
        rows[r][c] = shown


def _without_choice_flags(choices: Any) -> Any:
    if not isinstance(choices, list):
        return choices
    return [{k: v for k, v in c.items() if k not in ("correct", "is_correct")} if isinstance(c, dict) else c for c in choices]


def _public_drawing_check(check: Any) -> Any:
    return {k: v for k, v in check.items() if k in PUBLIC_DRAWING_CHECK} if isinstance(check, dict) else check


def _public_contract(contract: Any) -> Any:
    if not isinstance(contract, dict):
        return contract
    out = {k: v for k, v in contract.items() if k in PUBLIC_CONTRACT}
    if isinstance(out.get("parts"), list):
        out["parts"] = [
            {k: (_without_choice_flags(v) if k == "choices" else v) for k, v in part.items() if k in PUBLIC_PART}
            if isinstance(part, dict) else part
            for part in out["parts"]
        ]
    if "choices" in out:
        out["choices"] = _without_choice_flags(out["choices"])
    if "drawing_check" in out:
        out["drawing_check"] = _public_drawing_check(out["drawing_check"])
    return out


_U06_READABLE_TABLE = re.compile(
    r"\\\(\s*\\begin\{array\}\{[^\n{}]{1,50}\}(.*?)\\end\{array\}\s*\\\)", re.DOTALL,
)
_U06_CHOICE_GLYPHS = "\u2460\u2461\u2462\u2463\u2464"


def _u06_logarithm_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    """Project literal choices and the exact E10/S10 writing controls."""
    from core.math3a_u06_candidate_runtime import is_verified_question

    if not is_verified_question(source):
        return
    sid = source.get("textbook_example_id")
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "single_choice"} and parts[0].get("choices"):
        # Preserve the checker tokens; A/B are not truth values for this unit.
        out["choices"] = parts[0]["choices"]
    if sid not in {2101553, 2101556, 2101557}:
        return
    for part in parts:
        if part.get("checker") == "line":
            part["input_type"] = "math_expression"
    if sid != 2101553:
        return
    stem = out.get("question_text") or out.get("new_question_text") or ""
    given = _U06_READABLE_TABLE.search(stem)
    if given:
        # Read the issued question's values, never a seed0 hardcoded row or a
        # grading key. Unsupported syntax simply keeps the original TeX table.
        rows = []
        for row in re.split(r"\\\\", given.group(1)):
            row = re.sub(r"\\hline\b", "", row).strip()
            if row:
                rows.append([cell.strip() for cell in row.split("&")])
        if (len(rows) == 2 and all(len(row) == 6 and all(row) for row in rows)
                and all(len(cell) <= 90 for row in rows for cell in row)):
            if not out.get("table_data"):
                out["table_data"] = {"type": "table", "interaction_mode": "readonly", "rows": rows,
                                     "title": "\u5be6\u9a57\u8cc7\u6599", "show_caption": True}
            for key in ("question_text", "new_question_text"):
                if isinstance(out.get(key), str):
                    out[key] = _U06_READABLE_TABLE.sub("", out[key], count=1)
            stem = _U06_READABLE_TABLE.sub("", stem, count=1)
    choice = next((p for p in parts if p.get("checker") == "single_choice"), None)
    options = (choice or {}).get("choices") or []
    if not (len(parts) == 2 and len(options) == 5 and all(isinstance(item, dict) and item.get("text") for item in options)):
        return
    has_printed_options = all(mark in stem for mark in _U06_CHOICE_GLYPHS)
    if not has_printed_options:
        appended = "\n" + "\n".join(f"{mark} {item['text']}" for mark,item in zip(_U06_CHOICE_GLYPHS, options))
        for key in ("question_text", "new_question_text"):
            if isinstance(out.get(key), str):
                out[key] += appended
    # Native HTML select labels cannot render MathJax; retain the formulas in
    # the stem and put only their visible labels in the compact tap control.
    choice["input_type"] = "select"
    choice["choices"] = [{"label": str(i), "value": str(i), "text": mark}
                         for i, mark in enumerate(_U06_CHOICE_GLYPHS, 1)]
    out.pop("choices", None)
    out.pop("choices_display", None)


def _u07_logarithmic_graph_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    """Keep logged sources in their reviewed native answer modes."""
    from core.math3a_u07_candidate_runtime import is_verified_question

    if not is_verified_question(source):
        return
    sid = source.get("textbook_example_id")
    stem_figures = {2101563, 2101568, 2101574, 2101575}
    writable_figures = {2101578, 2101583}
    if sid in stem_figures | writable_figures and (out.get("image_base64") or out.get("image_assets")):
        # Placement only; the source-bound package supplies and verifies bytes.
        # An ordinary choice graph remains visible next to its inputs, while
        # the two given application figures allow marking on the scratchpad.
        writable = sid in writable_figures
        out["visual_spec"] = dict(out.get("visual_spec") or {}, kind="image",
                                  placement="stem_with_handwriting" if writable else "stem",
                                  handwriting_allowed=writable)
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "single_choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if sid in {2101563, 2101568, 2101575}:
            # The fixed textbook version includes the same choices inline;
            # their formulas already appear on the tappable choice buttons.
            for key in ("question_text", "new_question_text"):
                if isinstance(out.get(key), str):
                    out[key] = re.split(r"\n\s*[（(]1[）)]", out[key], maxsplit=1)[0].rstrip()
    if len(parts) > 1:
        # A mixed problem still has each written field; only the eligible
        # choice subfield gets a native dropdown.
        for part in parts:
            if sid == 2101565 and part.get("checker") == "yes_no" and not part.get("choices"):
                part["choices"] = [{"label": label, "text": label} for label in ("\u662f", "\u5426")]
            if part.get("choices") and part.get("checker") in {"true_false", "single_choice", "yes_no"}:
                part["input_type"] = "select"
        out.pop("choices", None)
        out.pop("choices_display", None)


def _u08_vector_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("m3a_u08_"):
        return
    from core.math3a_u08_candidate_runtime import is_verified_question

    if not is_verified_question(source):
        return
    sid = source.get("textbook_example_id")
    if sid in {2101621, 2101629}:
        out["u08_partial_original"] = True
    figures = source.get("figure_media")
    if isinstance(figures, list) and figures:
        # Only trusted PNG bytes emitted by the verified binder, without extra fields.
        out["figure_media"] = [
            {"url": figure["url"], "alt": str(figure.get("alt") or "")}
            for figure in figures if isinstance(figure, dict) and isinstance(figure.get("url"), str)
            and re.fullmatch(r"data:image/png;base64,[A-Za-z0-9+/]+={0,2}", figure["url"])
        ]
    contract = out.get("answer_contract") or {}
    parts = contract.get("parts") or []
    if len(parts) > 1:
        for part in parts:
            if part.get("checker") == "yes_no" and not part.get("choices"):
                part["choices"] = [{"label": label, "text": label} for label in ("\u662f", "\u5426")]
            if part.get("choices") and part.get("checker") in {"true_false", "single_choice", "yes_no"}:
                part["input_type"] = "select"
        out.pop("choices", None)
        out.pop("choices_display", None)


def _u09_vector_product_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("m3a_u09_"):
        return
    from core.math3a_u09_candidate_runtime import is_verified_question

    if not is_verified_question(source):
        return
    figures = source.get("figure_media")
    if isinstance(figures, list):
        out["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in figures if isinstance(f, dict) and isinstance(f.get("url"), str)
            and re.fullmatch(r"data:image/png;base64,[A-Za-z0-9+/]+={0,2}", f["url"])
        ]
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {"true_false", "single_choice", "yes_no"}:
                part["input_type"] = "select"
        out.pop("choices", None)
        out.pop("choices_display", None)


def _m4a_u04_determinant_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("m4a_u04_"):
        return
    from core.math4a_u04_candidate_runtime import is_verified_question

    if not is_verified_question(source):
        return
    figures = source.get("figure_media")
    if isinstance(figures, list):
        out["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in figures if isinstance(f, dict) and isinstance(f.get("url"), str)
            and re.fullmatch(r"data:image/png;base64,[A-Za-z0-9+/]+={0,2}", f["url"])
        ]
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    _m4a_circled_option_text(out)
    for key in ("question_text", "new_question_text"):
        if isinstance(out.get(key), str):
            # A line-break command immediately before the closing delimiter is invalid inline LaTeX.
            out[key] = out[key].replace(r",\\)", r",\)")
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) == 1 and parts[0].get("checker") == "classification":
        choices = [
            {"label": name, "value": name, "text": name}
            for name in ("等腰三角形", "直角三角形", "正三角形", "鈍角三角形")
        ]
        parts[0]["choices"] = choices
        parts[0]["input_type"] = "single_choice"
        out["choices"] = choices
        out["answer_type"] = "single_choice"
        out["presentation_mode"] = "single_choice"
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
            # The textbook stem lists the same options that the selectable buttons show.
            # Keep the source text intact and hide the inline copy only in the student view.
            for key in ("question_text", "new_question_text"):
                if isinstance(out.get(key), str):
                    out[key] = re.split(r"\n\s*[（(]1[）)]", out[key], maxsplit=1)[0].rstrip()
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {"true_false", "single_choice", "yes_no", "choice"}:
                part["input_type"] = "select"
        out.pop("choices", None)
        out.pop("choices_display", None)


def _m4a_u05_plane_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("m4a_u05_"):
        return
    from core.math4a_u05_candidate_runtime import is_verified_question

    if not is_verified_question(source):
        return
    figures = source.get("figure_media")
    if isinstance(figures, list):
        out["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in figures if isinstance(f, dict) and isinstance(f.get("url"), str)
            and re.fullmatch(r"data:image/png;base64,[A-Za-z0-9+/]+={0,2}", f["url"])
        ]
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    if isinstance(source.get("table_data"), dict) and source["table_data"]:
        out["table_data"] = source["table_data"]
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) == 1 and parts[0].get("checker") == "true_false" and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
    for key in ("question_text", "new_question_text"):
        if isinstance(out.get(key), str):
            # Word spacing commands between inline formulas are not rendered as math.
            out[key] = re.sub(r"\\\)\s*,\s*\\\s+(?=\\\()", r"\\), ", out[key])
    _m4a_angle_rounding_instruction(out, parts, str(source.get("problem_type_id") or ""))


def _m4a_u06_plane_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("m4a_u06_"):
        return
    from core.math4a_u06_candidate_runtime import is_verified_question

    if not is_verified_question(source):
        return
    figures = source.get("figure_media")
    if isinstance(figures, list):
        out["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in figures if isinstance(f, dict) and isinstance(f.get("url"), str)
            and re.fullmatch(r"data:image/png;base64,[A-Za-z0-9+/]+={0,2}", f["url"])
        ]
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    if isinstance(source.get("visual_spec"), dict):
        spec = source["visual_spec"]
        out["visual_spec"] = {
            key: spec[key] for key in ("kind", "placement", "handwriting_allowed") if key in spec
        }
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("generator_mode") in {"original_fallback", "generated"}:
        out["generator_mode"] = source["generator_mode"]
    if isinstance(source.get("table_data"), dict) and source["table_data"]:
        out["table_data"] = source["table_data"]
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) == 1 and parts[0].get("checker") == "true_false" and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]



def _m4a_u07_probability_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("m4a_u07_"):
        return
    from core.math4a_u07_candidate_runtime import is_verified_question

    if not is_verified_question(source):
        return
    for key in ("question_text", "new_question_text"):
        if isinstance(out.get(key), str) and "人兩者都會" in out[key]:
            text = out[key]
            # Match the verb used by each activity; ability questions keep 「兩者都會」.
            phrase = "兩者都會"
            for marker, replacement in (
                ("訂購", "兩者都訂購"),
                ("購買", "兩者都購買"),
                ("參加", "兩者都參加"),
                ("選修", "兩者都選修"),
                ("搭公車", "兩者都搭乘"),
                ("喜歡", "兩者都喜歡"),
            ):
                if marker in text:
                    phrase = replacement
                    break
            out[key] = text.replace("人兩者都會", "人" + phrase)
    figures = source.get("figure_media")
    if isinstance(figures, list):
        out["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in figures if isinstance(f, dict) and isinstance(f.get("url"), str)
            and re.fullmatch(r"data:image/png;base64,[A-Za-z0-9+/]+={0,2}", f["url"])
        ]
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    if isinstance(source.get("visual_spec"), dict):
        spec = source["visual_spec"]
        out["visual_spec"] = {
            key: spec[key] for key in ("kind", "placement", "handwriting_allowed") if key in spec
        }
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("generator_mode") in {"original_fallback", "generated"}:
        out["generator_mode"] = source["generator_mode"]
    if isinstance(source.get("table_data"), dict) and source["table_data"]:
        out["table_data"] = source["table_data"]
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {"true_false", "single_choice", "yes_no", "choice"}:
                part["input_type"] = "select"



def _m4a_u08_system_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("m4a_u08_"):
        return
    from core.math4a_u08_candidate_runtime import is_verified_question

    if not is_verified_question(source):
        return
    figures = source.get("figure_media")
    if isinstance(figures, list):
        out["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in figures if isinstance(f, dict) and isinstance(f.get("url"), str)
            and re.fullmatch(r"data:image/png;base64,[A-Za-z0-9+/]+={0,2}", f["url"])
        ]
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    if isinstance(source.get("answer_instruction"), str):
        out["answer_instruction"] = source["answer_instruction"]
    if isinstance(source.get("visual_spec"), dict):
        spec = source["visual_spec"]
        out["visual_spec"] = {
            key: spec[key] for key in ("kind", "placement", "handwriting_allowed") if key in spec
        }
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("generator_mode") in {"original_fallback", "generated"}:
        out["generator_mode"] = source["generator_mode"]
    if isinstance(source.get("table_data"), dict) and source["table_data"]:
        out["table_data"] = source["table_data"]
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {"true_false", "single_choice", "yes_no", "choice"}:
                part["input_type"] = "select"
            if part.get("checker") == "case_text" and part.get("key") == "other":
                # Chinese solution cases are selected from a menu instead of typed in a math field.
                part["choices"] = [
                    {"label": name, "value": name, "text": name}
                    for name in ("無解", "沒有解", "恰有一組解", "無限多組解")
                ]
                part["input_type"] = "select"

def _elective_a1_u01_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("elective_a1_u01_"):
        return
    from core.elective_a1_u01_candidate_runtime import is_verified_question

    from core.elective_promoted_display import restore_promoted_elective_display_contract
    if not (is_verified_question(source) or restore_promoted_elective_display_contract(source, 'elective_a1_u01')):
        return
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    out["keyboard_groups"] = ["elective_a1_u01_limit"]
    out["figure_media"] = [
        {"url": item["url"], "alt": str(item.get("alt") or "")}
        for item in source.get("figure_media") or []
        if isinstance(item, dict) and isinstance(item.get("url"), str)
    ]
    if isinstance(source.get("visual_spec"), dict):
        out["visual_spec"] = dict(source["visual_spec"])
    if isinstance(source.get("image_base64"), str) and source["image_base64"]:
        out["image_base64"] = source["image_base64"]
    for field in ("answer_instruction", "source_anchor_id", "source_kind"):
        if isinstance(source.get(field), str):
            out[field] = source[field]
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "single_choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {"true_false", "single_choice", "status"}:
                part["input_type"] = "select"

def _elective_a1_u02_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("elective_a1_u02_"):
        return
    from core.elective_a1_u02_candidate_runtime import is_verified_question

    from core.elective_promoted_display import restore_promoted_elective_display_contract
    if not (is_verified_question(source) or restore_promoted_elective_display_contract(source, 'elective_a1_u02')):
        return
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    out["keyboard_groups"] = ["elective_a1_u02_function"]
    out["figure_media"] = [
        {"url": item["url"], "alt": str(item.get("alt") or "")}
        for item in source.get("figure_media") or []
        if isinstance(item, dict) and isinstance(item.get("url"), str)
    ]
    if isinstance(source.get("visual_spec"), dict):
        out["visual_spec"] = dict(source["visual_spec"])
    if isinstance(source.get("image_base64"), str) and source["image_base64"]:
        out["image_base64"] = source["image_base64"]
    for field in ("answer_instruction", "source_anchor_id", "source_anchor_key", "source_kind"):
        if isinstance(source.get(field), str):
            out[field] = source[field]
    for field in ("drawing_question", "drawing_graded"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("graded") is False:
        out["graded"] = False
        out["auto_graded"] = False
        out["check_mode"] = "ungraded_self_study"
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "single_choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {"true_false", "single_choice", "status"}:
                part["input_type"] = "select"



def _elective_a1_u03_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("elective_a1_u03_"):
        return
    from core.elective_a1_u03_candidate_runtime import is_verified_question

    from core.elective_promoted_display import restore_promoted_elective_display_contract
    if not (is_verified_question(source) or restore_promoted_elective_display_contract(source, 'elective_a1_u03')):
        return
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    out["keyboard_groups"] = ["elective_a1_u03_derivative"]
    out["figure_media"] = [
        {"url": item["url"], "alt": str(item.get("alt") or "")}
        for item in source.get("figure_media") or []
        if isinstance(item, dict) and isinstance(item.get("url"), str)
    ]
    if isinstance(source.get("visual_spec"), dict):
        out["visual_spec"] = dict(source["visual_spec"])
    if isinstance(source.get("image_base64"), str) and source["image_base64"]:
        out["image_base64"] = source["image_base64"]
    for field in ("answer_instruction", "source_anchor_id", "source_anchor_key", "source_kind"):
        if isinstance(source.get(field), str):
            out[field] = source[field]
    for field in ("drawing_question", "drawing_graded"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("graded") is False:
        out["graded"] = False
        out["auto_graded"] = False
        out["check_mode"] = "ungraded_self_study"
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "single_choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {
                "true_false", "single_choice", "status",
                *(("existence", "differentiability") if str(source.get("problem_type_id") or "").startswith("elective_a1_u03_") else ()),
            }:
                part["input_type"] = "select"


def _elective_a1_u04_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("elective_a1_u04_"):
        return
    from core.elective_a1_u04_candidate_runtime import is_verified_question

    from core.elective_promoted_display import restore_promoted_elective_display_contract
    if not (is_verified_question(source) or restore_promoted_elective_display_contract(source, 'elective_a1_u04')):
        return
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    out["keyboard_groups"] = ["elective_a1_u04_function_properties"]
    out["figure_media"] = [
        {"url": item["url"], "alt": str(item.get("alt") or "")}
        for item in source.get("figure_media") or []
        if isinstance(item, dict) and isinstance(item.get("url"), str)
    ]
    if isinstance(source.get("visual_spec"), dict):
        out["visual_spec"] = dict(source["visual_spec"])
    if isinstance(source.get("image_base64"), str) and source["image_base64"]:
        out["image_base64"] = source["image_base64"]
    for field in ("answer_instruction", "source_anchor_id", "source_anchor_key", "source_kind"):
        if isinstance(source.get(field), str):
            out[field] = source[field]
    for field in ("drawing_question", "drawing_graded"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("graded") is False:
        out["graded"] = False
        out["auto_graded"] = False
        out["check_mode"] = "ungraded_self_study"
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    parts = [part for part in (out.get("answer_contract") or {}).get("parts") or [] if part.get("scored", True)]
    if isinstance(out.get("answer_contract"), dict):
        out["answer_contract"] = dict(out["answer_contract"], parts=parts)
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "single_choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {
                "true_false", "single_choice", "status",
                *(("existence", "differentiability") if str(source.get("problem_type_id") or "").startswith("elective_a1_u04_") else ()),
            }:
                part["input_type"] = "select"


def _elective_a1_u05_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("elective_a1_u05_"):
        return
    from core.elective_a1_u05_candidate_runtime import is_verified_question

    from core.elective_promoted_display import restore_promoted_elective_display_contract
    if not (is_verified_question(source) or restore_promoted_elective_display_contract(source, 'elective_a1_u05')):
        return
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    out["keyboard_groups"] = ["elective_a1_u05_integration"]
    out["figure_media"] = [
        {"url": item["url"], "alt": str(item.get("alt") or "")}
        for item in source.get("figure_media") or []
        if isinstance(item, dict) and isinstance(item.get("url"), str)
    ]
    if isinstance(source.get("visual_spec"), dict):
        out["visual_spec"] = dict(source["visual_spec"])
    if isinstance(source.get("image_base64"), str) and source["image_base64"]:
        out["image_base64"] = source["image_base64"]
    for field in ("answer_instruction", "source_anchor_id", "source_anchor_key", "source_kind"):
        if isinstance(source.get(field), str):
            out[field] = source[field]
    for field in ("drawing_question", "drawing_graded"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("graded") is False:
        out["graded"] = False
        out["auto_graded"] = False
        out["check_mode"] = "ungraded_self_study"
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    parts = [part for part in (out.get("answer_contract") or {}).get("parts") or [] if part.get("scored", True)]
    if isinstance(out.get("answer_contract"), dict):
        out["answer_contract"] = dict(out["answer_contract"], parts=parts)
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "single_choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {
                "true_false", "single_choice", "status",
                *(("existence", "differentiability") if str(source.get("problem_type_id") or "").startswith("elective_a1_u05_") else ()),
            }:
                part["input_type"] = "select"


def _elective_a1_u06_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("elective_a1_u06_"):
        return
    from core.elective_a1_u06_candidate_runtime import is_verified_question

    from core.elective_promoted_display import restore_promoted_elective_display_contract
    if not (is_verified_question(source) or restore_promoted_elective_display_contract(source, 'elective_a1_u06')):
        return
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    out["keyboard_groups"] = ["elective_a1_u06_integral_applications"]
    out["figure_media"] = [
        {"url": item["url"], "alt": str(item.get("alt") or "")}
        for item in source.get("figure_media") or []
        if isinstance(item, dict) and isinstance(item.get("url"), str)
    ]
    if isinstance(source.get("visual_spec"), dict):
        out["visual_spec"] = dict(source["visual_spec"])
    if isinstance(source.get("image_base64"), str) and source["image_base64"]:
        out["image_base64"] = source["image_base64"]
    for field in ("answer_instruction", "source_anchor_id", "source_anchor_key", "source_kind"):
        if isinstance(source.get(field), str):
            out[field] = source[field]
    for field in ("drawing_question", "drawing_graded"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("graded") is False:
        out["graded"] = False
        out["auto_graded"] = False
        out["check_mode"] = "ungraded_self_study"
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    parts = [part for part in (out.get("answer_contract") or {}).get("parts") or [] if part.get("scored", True)]
    if isinstance(out.get("answer_contract"), dict):
        out["answer_contract"] = dict(out["answer_contract"], parts=parts)
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "single_choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {
                "true_false", "single_choice", "choice", "status",
                *(("existence", "differentiability") if str(source.get("problem_type_id") or "").startswith("elective_a1_u06_") else ()),
            }:
                part["input_type"] = "select"


def _elective_a2_u01_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("elective_a2_u01_"):
        return
    from core.elective_a2_u01_candidate_runtime import is_verified_question

    from core.elective_promoted_display import restore_promoted_elective_display_contract
    if not (is_verified_question(source) or restore_promoted_elective_display_contract(source, 'elective_a2_u01')):
        return
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    out["keyboard_groups"] = ["elective_a2_u01_discrete_random_variables"]
    out["figure_media"] = [
        {"url": item["url"], "alt": str(item.get("alt") or "")}
        for item in source.get("figure_media") or []
        if isinstance(item, dict) and isinstance(item.get("url"), str)
    ]
    if isinstance(source.get("visual_spec"), dict):
        out["visual_spec"] = dict(source["visual_spec"])
    if isinstance(source.get("image_base64"), str) and source["image_base64"]:
        out["image_base64"] = source["image_base64"]
    for field in ("answer_instruction", "source_anchor_id", "source_anchor_key", "source_kind"):
        if isinstance(source.get(field), str):
            out[field] = source[field]
    for field in ("drawing_question", "drawing_graded"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("graded") is False:
        out["graded"] = False
        out["auto_graded"] = False
        out["check_mode"] = "ungraded_self_study"
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    parts = [part for part in (out.get("answer_contract") or {}).get("parts") or [] if part.get("scored", True)]
    if isinstance(out.get("answer_contract"), dict):
        out["answer_contract"] = dict(out["answer_contract"], parts=parts)
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "single_choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {
                "true_false", "single_choice", "choice", "status",
                *(("existence", "differentiability") if str(source.get("problem_type_id") or "").startswith("elective_a2_u01_") else ()),
            }:
                part["input_type"] = "select"


def _elective_a2_u02_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("elective_a2_u02_"):
        return
    from core.elective_a2_u02_candidate_runtime import is_verified_question

    from core.elective_promoted_display import restore_promoted_elective_display_contract
    if not (is_verified_question(source) or restore_promoted_elective_display_contract(source, 'elective_a2_u02')):
        return
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    out["keyboard_groups"] = ["elective_a2_u02_binomial_geometric"]
    out["figure_media"] = [
        {"url": item["url"], "alt": str(item.get("alt") or "")}
        for item in source.get("figure_media") or []
        if isinstance(item, dict) and isinstance(item.get("url"), str)
    ]
    if isinstance(source.get("visual_spec"), dict):
        out["visual_spec"] = dict(source["visual_spec"])
    if isinstance(source.get("image_base64"), str) and source["image_base64"]:
        out["image_base64"] = source["image_base64"]
    for field in ("answer_instruction", "source_anchor_id", "source_anchor_key", "source_kind"):
        if isinstance(source.get(field), str):
            out[field] = source[field]
    for field in ("drawing_question", "drawing_graded"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("graded") is False:
        out["graded"] = False
        out["auto_graded"] = False
        out["check_mode"] = "ungraded_self_study"
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    parts = [part for part in (out.get("answer_contract") or {}).get("parts") or [] if part.get("scored", True)]
    if isinstance(out.get("answer_contract"), dict):
        out["answer_contract"] = dict(out["answer_contract"], parts=parts)
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "single_choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {
                "true_false", "single_choice", "choice", "status",
                *(("existence", "differentiability") if str(source.get("problem_type_id") or "").startswith("elective_a2_u02_") else ()),
            }:
                part["input_type"] = "select"


def _elective_a2_u03_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("elective_a2_u03_"):
        return
    from core.elective_a2_u03_candidate_runtime import is_verified_question

    from core.elective_promoted_display import restore_promoted_elective_display_contract
    if not (is_verified_question(source) or restore_promoted_elective_display_contract(source, 'elective_a2_u03')):
        return
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    out["keyboard_groups"] = ["elective_a2_u03_complex_polynomial_roots"]
    out["figure_media"] = [
        {"url": item["url"], "alt": str(item.get("alt") or "")}
        for item in source.get("figure_media") or []
        if isinstance(item, dict) and isinstance(item.get("url"), str)
    ]
    if isinstance(source.get("visual_spec"), dict):
        out["visual_spec"] = dict(source["visual_spec"])
    if isinstance(source.get("image_base64"), str) and source["image_base64"]:
        out["image_base64"] = source["image_base64"]
    for field in ("answer_instruction", "source_anchor_id", "source_anchor_key", "source_kind"):
        if isinstance(source.get(field), str):
            out[field] = source[field]
    for field in ("drawing_question", "drawing_graded"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("graded") is False:
        out["graded"] = False
        out["auto_graded"] = False
        out["check_mode"] = "ungraded_self_study"
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    parts = [part for part in (out.get("answer_contract") or {}).get("parts") or [] if part.get("scored", True)]
    if isinstance(out.get("answer_contract"), dict):
        out["answer_contract"] = dict(out["answer_contract"], parts=parts)
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "single_choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {
                "true_false", "single_choice", "choice", "status",
                *(("existence", "differentiability") if str(source.get("problem_type_id") or "").startswith("elective_a2_u03_") else ()),
            }:
                part["input_type"] = "select"


def _elective_a2_u04_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("elective_a2_u04_"):
        return
    from core.elective_a2_u04_candidate_runtime import is_verified_question

    from core.elective_promoted_display import restore_promoted_elective_display_contract
    if not (is_verified_question(source) or restore_promoted_elective_display_contract(source, 'elective_a2_u04')):
        return
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    out["keyboard_groups"] = ["elective_a2_u04_complex_geometry"]
    out["figure_media"] = [
        {"url": item["url"], "alt": str(item.get("alt") or "")}
        for item in source.get("figure_media") or []
        if isinstance(item, dict) and isinstance(item.get("url"), str)
    ]
    if isinstance(source.get("visual_spec"), dict):
        out["visual_spec"] = dict(source["visual_spec"])
    if isinstance(source.get("image_base64"), str) and source["image_base64"]:
        out["image_base64"] = source["image_base64"]
    for field in ("answer_instruction", "source_anchor_id", "source_anchor_key", "source_kind"):
        if isinstance(source.get(field), str):
            out[field] = source[field]
    for field in ("drawing_question", "drawing_graded"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("graded") is False:
        out["graded"] = False
        out["auto_graded"] = False
        out["check_mode"] = "ungraded_self_study"
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    parts = [part for part in (out.get("answer_contract") or {}).get("parts") or [] if part.get("scored", True)]
    if isinstance(out.get("answer_contract"), dict):
        out["answer_contract"] = dict(out["answer_contract"], parts=parts)
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "single_choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {
                "true_false", "single_choice", "choice", "status",
                *(("existence", "differentiability") if str(source.get("problem_type_id") or "").startswith("elective_a2_u04_") else ()),
            }:
                part["input_type"] = "select"


def _elective_a2_u05_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("elective_a2_u05_"):
        return
    from core.elective_a2_u05_candidate_runtime import is_verified_question

    from core.elective_promoted_display import restore_promoted_elective_display_contract
    if not (is_verified_question(source) or restore_promoted_elective_display_contract(source, 'elective_a2_u05')):
        return
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    out["keyboard_groups"] = ["elective_a2_u05_parabola"]
    out["figure_media"] = [
        {"url": item["url"], "alt": str(item.get("alt") or "")}
        for item in source.get("figure_media") or []
        if isinstance(item, dict) and isinstance(item.get("url"), str)
    ]
    if isinstance(source.get("visual_spec"), dict):
        out["visual_spec"] = dict(source["visual_spec"])
    if isinstance(source.get("image_base64"), str) and source["image_base64"]:
        out["image_base64"] = source["image_base64"]
    for field in ("answer_instruction", "source_anchor_id", "source_anchor_key", "source_kind"):
        if isinstance(source.get(field), str):
            out[field] = source[field]
    for field in ("drawing_question", "drawing_graded"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("graded") is False:
        out["graded"] = False
        out["auto_graded"] = False
        out["check_mode"] = "ungraded_self_study"
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    parts = [part for part in (out.get("answer_contract") or {}).get("parts") or [] if part.get("scored", True)]
    if isinstance(out.get("answer_contract"), dict):
        out["answer_contract"] = dict(out["answer_contract"], parts=parts)
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "single_choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {
                "true_false", "single_choice", "choice", "status",
                *(("existence", "differentiability") if str(source.get("problem_type_id") or "").startswith("elective_a2_u05_") else ()),
            }:
                part["input_type"] = "select"


def _elective_a2_u06_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("elective_a2_u06_"):
        return
    from core.elective_a2_u06_candidate_runtime import is_verified_question

    from core.elective_promoted_display import restore_promoted_elective_display_contract
    if not (is_verified_question(source) or restore_promoted_elective_display_contract(source, 'elective_a2_u06')):
        return
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    out["keyboard_groups"] = ["elective_a2_u06_ellipse"]
    out["figure_media"] = [
        {"url": item["url"], "alt": str(item.get("alt") or "")}
        for item in source.get("figure_media") or []
        if isinstance(item, dict) and isinstance(item.get("url"), str)
    ]
    if isinstance(source.get("visual_spec"), dict):
        out["visual_spec"] = dict(source["visual_spec"])
    if isinstance(source.get("image_base64"), str) and source["image_base64"]:
        out["image_base64"] = source["image_base64"]
    for field in ("answer_instruction", "source_anchor_id", "source_anchor_key", "source_kind"):
        if isinstance(source.get(field), str):
            out[field] = source[field]
    for field in ("drawing_question", "drawing_graded"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("graded") is False:
        out["graded"] = False
        out["auto_graded"] = False
        out["check_mode"] = "ungraded_self_study"
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    parts = [part for part in (out.get("answer_contract") or {}).get("parts") or [] if part.get("scored", True)]
    if isinstance(out.get("answer_contract"), dict):
        out["answer_contract"] = dict(out["answer_contract"], parts=parts)
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "single_choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {
                "true_false", "single_choice", "choice", "status",
                *(("existence", "differentiability") if str(source.get("problem_type_id") or "").startswith("elective_a2_u06_") else ()),
            }:
                part["input_type"] = "select"


def _elective_a2_u07_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("elective_a2_u07_"):
        return
    from core.elective_a2_u07_candidate_runtime import is_verified_question

    from core.elective_promoted_display import restore_promoted_elective_display_contract
    if not (is_verified_question(source) or restore_promoted_elective_display_contract(source, 'elective_a2_u07')):
        return
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    out["keyboard_groups"] = ["elective_a2_u07_hyperbola"]
    out["figure_media"] = [
        {"url": item["url"], "alt": str(item.get("alt") or "")}
        for item in source.get("figure_media") or []
        if isinstance(item, dict) and isinstance(item.get("url"), str)
    ]
    if isinstance(source.get("visual_spec"), dict):
        out["visual_spec"] = dict(source["visual_spec"])
    if isinstance(source.get("image_base64"), str) and source["image_base64"]:
        out["image_base64"] = source["image_base64"]
    for field in ("answer_instruction", "source_anchor_id", "source_anchor_key", "source_kind"):
        if isinstance(source.get(field), str):
            out[field] = source[field]
    for field in ("drawing_question", "drawing_graded"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("graded") is False:
        out["graded"] = False
        out["auto_graded"] = False
        out["check_mode"] = "ungraded_self_study"
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    parts = [part for part in (out.get("answer_contract") or {}).get("parts") or [] if part.get("scored", True)]
    if isinstance(out.get("answer_contract"), dict):
        out["answer_contract"] = dict(out["answer_contract"], parts=parts)
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "single_choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {
                "true_false", "single_choice", "choice", "status",
                *(("existence", "differentiability") if str(source.get("problem_type_id") or "").startswith("elective_a2_u07_") else ()),
            }:
                part["input_type"] = "select"


def _m4a_u10_transform_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("m4a_u10_"):
        return
    from core.math4a_u10_candidate_runtime import is_verified_question

    if not is_verified_question(source):
        return
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    out["figure_media"] = [
        {"url": item["url"], "alt": str(item.get("alt") or "")}
        for item in source.get("figure_media") or []
        if isinstance(item, dict) and isinstance(item.get("url"), str)
    ]
    if isinstance(source.get("visual_spec"), dict):
        out["visual_spec"] = dict(source["visual_spec"])
    if isinstance(source.get("image_base64"), str) and source["image_base64"]:
        out["image_base64"] = source["image_base64"]
    for field in ("answer_instruction", "reference_note", "matrix_input"):
        if isinstance(source.get(field), str):
            out[field] = source[field]
    for field in ("fixed_original", "variation_available", "drawing_auto_graded"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("generator_mode") in {"original_fallback", "generated"}:
        out["generator_mode"] = source["generator_mode"]
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {"true_false", "single_choice", "yes_no", "choice"}:
                part["input_type"] = "select"
    _m4a_matrix_display(out)


def _m4a_u09_matrix_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("m4a_u09_"):
        return
    from core.math4a_u09_candidate_runtime import is_verified_question

    if not is_verified_question(source):
        return
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    out["figure_media"] = []
    if isinstance(source.get("answer_instruction"), str):
        out["answer_instruction"] = source["answer_instruction"]
    if isinstance(source.get("reference_note"), str):
        out["reference_note"] = source["reference_note"]
    if isinstance(source.get("matrix_input"), str):
        out["matrix_input"] = source["matrix_input"]
    for field in ("fixed_original", "variation_available"):
        if isinstance(source.get(field), bool):
            out[field] = source[field]
    if source.get("generator_mode") in {"original_fallback", "generated"}:
        out["generator_mode"] = source["generator_mode"]
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) == 1 and parts[0].get("checker") in {"true_false", "choice", "multi_choice"} and parts[0].get("choices"):
        out["choices"] = parts[0]["choices"]
        if parts[0].get("checker") == "multi_choice":
            out["presentation_mode"] = "multi_choice"
            out["answer_type"] = "multi_choice"
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {"true_false", "single_choice", "yes_no", "choice"}:
                part["input_type"] = "select"
    _m4a_matrix_display(out)


def _m4a_unwrap_nested_math(text: str) -> str:
    """Drop inline math delimiters that occur inside another inline math span."""
    result: list[str] = []
    depth = 0
    index = 0
    while index < len(text):
        if text.startswith(r"\(", index):
            if depth == 0:
                result.append(r"\(")
            depth += 1
            index += 2
            continue
        if text.startswith(r"\)", index) and depth > 0:
            depth -= 1
            if depth == 0:
                result.append(r"\)")
            index += 2
            continue
        result.append(text[index])
        index += 1
    return "".join(result)


def _m4a_matrix_display(out: dict[str, Any]) -> None:
    """Student-facing text and labels for Math4A matrix questions. Grading keys stay unchanged."""
    for key in ("question_text", "new_question_text"):
        if isinstance(out.get(key), str):
            text = _m4a_unwrap_nested_math(out[key])
            # A coefficient of 1 is written implicitly, as in the textbook.
            text = re.sub(r"(?<![\d.])1(?=[A-Z](?![a-zA-Z]))", "", text)
            out[key] = text
    parts = (out.get("answer_contract") or {}).get("parts") or []
    for part in parts:
        if not isinstance(part, dict):
            continue
        group = str(part.get("group_label") or "").strip()
        label = str(part.get("label") or "")
        if group and label:
            group_name = re.sub(r"^\(\d+\)\s*", "", group).strip()
            marker = re.match(r"^\((\d+)\)\s*", group)
            label_marker = re.match(r"^\((\d+)\)\s*", label)
            if marker and label_marker and marker.group(1) == label_marker.group(1):
                label = label[label_marker.end():]
            if group_name and label.startswith(group_name):
                rest = label[len(group_name):]
                if rest == "" or rest[0].isspace() or rest.lstrip().startswith(("的", "=")):
                    label = rest.lstrip()
            if group:
                # "u 的 x 坐標" under the group "u" reads as "x 坐標".
                label = re.sub(r"^的\s*", "", label)
            part["label"] = re.sub(r"(?<![\d.])1(?=[A-Z](?![a-zA-Z]))", "", label)
        choices = part.get("choices")
        if isinstance(choices, list):
            numbered = []
            for choice in choices:
                if isinstance(choice, dict) and re.fullmatch(r"[①②③④⑤⑥⑦⑧⑨⑩]", str(choice.get("label") or "")):
                    choice = dict(choice)
                    text = str(choice.get("text") or choice.get("value") or "")
                    # Native dropdown options cannot display rendered math, so
                    # fractions must remain readable as plain text.
                    text = re.sub(r"\\frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}", lambda m: f"{m.group(1)}\u2215{m.group(2)}", text)
                    text = text.replace(r"\(", "").replace(r"\)", "")
                    text = re.sub(r"\\(?:left|right)\s*", "", text)
                    text = re.sub(r"\\[,;:! ]", " ", text)
                    text = text.replace("{", "").replace("}", "")
                    text = re.sub(r"\s+", " ", text).strip()
                    if not text.startswith(str(choice["label"])):
                        text = f"{choice['label']} {text}"
                    choice["text"] = text
                numbered.append(choice)
            part["choices"] = numbered
    for part in parts:
        if isinstance(part, dict) and part.get("matrix_label"):
            part["matrix_label"] = re.sub(r"(?<![\d.])1(?=[A-Z](?![a-zA-Z]))", "", str(part["matrix_label"]))
        if isinstance(part, dict) and part.get("group_label"):
            part["group_label"] = re.sub(r"(?<![\d.])1(?=[A-Z](?![a-zA-Z]))", "", str(part["group_label"]))


def _m4a_circled_option_text(out: dict[str, Any]) -> None:
    """Render Word's circled-number overlay as the textbook's circled numeral."""
    circled = "①②③④⑤⑥⑦⑧⑨"
    pattern = re.compile(r"\\\(\s*\\o\\ac\(\s*[○◯〇]\s*,\s*([1-9])\s*\)\s*\\\)")
    for key in ("question_text", "new_question_text"):
        if isinstance(out.get(key), str):
            out[key] = pattern.sub(lambda match: circled[int(match.group(1)) - 1], out[key])


def _m4a_u03_space_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("m4a_u03_"):
        return
    from core.math4a_u03_candidate_runtime import is_verified_question

    if not is_verified_question(source):
        return
    figures = source.get("figure_media")
    if isinstance(figures, list):
        out["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in figures if isinstance(f, dict) and isinstance(f.get("url"), str)
            and re.fullmatch(r"data:image/png;base64,[A-Za-z0-9+/]+={0,2}", f["url"])
        ]
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    if source.get("graded") is False:
        out["graded"] = False
        out["check_mode"] = "ungraded_self_study"
    _m4a_circled_option_text(out)
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {"true_false", "single_choice", "yes_no", "choice"}:
                part["input_type"] = "select"
        out.pop("choices", None)
        out.pop("choices_display", None)
    _m4a_angle_rounding_instruction(out, parts, str(source.get("problem_type_id") or ""))


def _m4a_angle_rounding_instruction(out: dict[str, Any], parts: list[Any], source_type: str = "") -> None:
    """State the calculator and rounding requirement used by the textbook solution."""
    approximate = any(
        isinstance(part, dict)
        and "四捨五入" in str(part.get("label") or "")
        and "度" in str(part.get("label") or "")
        for part in parts
    ) or any(
        isinstance(part, dict) and part.get("checker") == "degree"
        and str(source_type).startswith("m4a_u01_")
        for part in parts
    )
    if not approximate:
        return
    notice = "角度可使用計算機計算，並請四捨五入到整數位。"
    for key in ("question_text", "new_question_text"):
        text = out.get(key)
        if not isinstance(text, str) or not text.strip() or notice in text or "計算機" in text:
            continue
        if "四捨五入" in text:
            out[key] = text.rstrip() + "\n角度可使用計算機計算。"
        else:
            out[key] = text.rstrip() + "\n" + notice


def _m4a_u02_space_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("m4a_u02_"):
        return
    from core.math4a_u02_candidate_runtime import is_verified_question

    if not is_verified_question(source):
        return
    figures = source.get("figure_media")
    if isinstance(figures, list):
        out["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in figures if isinstance(f, dict) and isinstance(f.get("url"), str)
            and re.fullmatch(r"data:image/png;base64,[A-Za-z0-9+/]+={0,2}", f["url"])
        ]
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    out["handwriting_allowed"] = True
    if source.get("graded") is False:
        out["graded"] = False
        out["check_mode"] = "ungraded_self_study"
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {"true_false", "single_choice", "yes_no"}:
                part["input_type"] = "select"
        out.pop("choices", None)
        out.pop("choices_display", None)


def _m4a_u01_space_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("m4a_u01_"):
        return
    from core.math4a_u01_candidate_runtime import is_verified_question

    if not is_verified_question(source):
        return
    figures = source.get("figure_media")
    if isinstance(figures, list):
        out["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in figures if isinstance(f, dict) and isinstance(f.get("url"), str)
            and re.fullmatch(r"data:image/png;base64,[A-Za-z0-9+/]+={0,2}", f["url"])
        ]
    out["tutor_hints"] = [str(item) for item in list(source.get("tutor_hints") or [])[:3]]
    out["handwriting_hints"] = [str(item) for item in list(source.get("handwriting_hints") or [])[:3]]
    if source.get("graded") is False:
        out["graded"] = False
        out["check_mode"] = "ungraded_self_study"
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {"true_false", "single_choice", "yes_no"}:
                part["input_type"] = "select"
        out.pop("choices", None)
        out.pop("choices_display", None)
    _m4a_angle_rounding_instruction(out, parts, str(source.get("problem_type_id") or ""))


def _u10_linear_system_fields(out: dict[str, Any], source: dict[str, Any]) -> None:
    if not str(source.get("problem_type_id") or "").startswith("m3a_u10_"):
        return
    from core.math3a_u10_candidate_runtime import is_verified_question

    if not is_verified_question(source):
        return
    figures = source.get("figure_media")
    if isinstance(figures, list):
        out["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in figures if isinstance(f, dict) and isinstance(f.get("url"), str)
            and re.fullmatch(r"data:image/png;base64,[A-Za-z0-9+/]+={0,2}", f["url"])
        ]
    parts = (out.get("answer_contract") or {}).get("parts") or []
    if len(parts) > 1:
        for part in parts:
            if part.get("choices") and part.get("checker") in {"true_false", "single_choice", "yes_no"}:
                part["input_type"] = "select"
        out.pop("choices", None)
        out.pop("choices_display", None)



def _junior_given_number_classification(source):
    """Presentation only: extract all visible givens from the fixed src06 grammar.
    Never select a correct answer or touch the promoted generator bundle.
    """
    if source.get("problem_type_id")!="junior_kx_11_src06":
        return None
    from fractions import Fraction
    stem=str(source.get("question_text") or source.get("question") or "")
    start,sep,_=stem.partition(" \u9078\u51fa\u8ca0\u6578")
    if not sep or not start.startswith("\u5f9e "):
        return None
    labels=start[2:].split("\u3001")
    if len(labels)!=7:
        return None
    result=[]
    for label in labels:
        label=label.strip()
        token=label.replace("\u2212","-")
        mixed=re.fullmatch(r"([+-]?\d+)\\\(\\frac\{(\d+)\}\{(\d+)\}\\\)",token)
        try:
            if mixed:
                whole,num,den=mixed.groups()
                f=(Fraction(abs(int(whole)))+Fraction(int(num),int(den)))*(-1 if whole.startswith("-") else 1)
            else:
                f=Fraction(token)
        except (ValueError,ZeroDivisionError):
            return None
        result.append({"value":str(f),"label":label})
    return result if len({x["value"] for x in result})==7 else None

def student_question_payload(
    payload: dict[str, Any], *, keyboard_source: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Return a new dict safe to send before the student submits; ``payload`` and its nested objects are not modified."""
    source = payload or {}
    out = _scrub({k: v for k, v in source.items() if k in PUBLIC_TOP_LEVEL and k not in _PROGRESS_KEYS})
    out.update({k: source[k] for k in _PROGRESS_KEYS if k in source})
    skill_id = str(source.get("skill_id") or "")
    if skill_id.startswith("jh_數學1下_") and source.get("problem_type_id") in {
        "junior_kx_1down_21_src25", "junior_kx_1down_22_src01", "junior_kx_1down_22_src02",
        "junior_kx_1down_22_src16", "junior_kx_1down_22_src17", "junior_kx_1down_22_src18",
        "junior_kx_1down_22_src19", "junior_kx_1down_22_src29",
    } and isinstance(source.get("visual_spec"), dict):
        notice = ("作圖請在下方第 (2) 圖完成；自動評分只檢查填答欄。" if source["problem_type_id"] == "junior_kx_1down_21_src25"
                  else "作圖請在下方坐標格完成；自動評分只檢查填答欄。")
        for stem_key in ("question_text", "new_question_text"):
            if isinstance(out.get(stem_key), str) and out[stem_key].strip():
                out[stem_key] += "\n" + notice
    if skill_id.startswith("jh_數學1下_") and source.get("problem_type_id") in {
        "junior_kx_1down_22_src03", "junior_kx_1down_22_src06", "junior_kx_1down_22_src07",
    } and any(p.get("input_type")=="canvas" for p in (source.get("answer_contract") or {}).get("parts", [])):
        for stem_key in ("question_text", "new_question_text"):
            if isinstance(out.get(stem_key), str) and out[stem_key].strip():
                out[stem_key] += "\n填答欄與作圖格都要完成，再按提交。"
    if skill_id.startswith("jh_數學1下_") and source.get("problem_type_id") == "junior_kx_1down_22_src30":
        for stem_key in ("question_text", "new_question_text"):
            if isinstance(out.get(stem_key), str) and out[stem_key].strip():
                out[stem_key] += "\n理由請寫在下方計算紙；自動評分只檢查填答欄。"
    if skill_id.startswith("gh_"):
        from core.general_high_practice_policy import _profiles

        if any(u["volume"] == "數學1" and skill_id in u["skills"] for u in _profiles()):
            out["question_layout"] = "general_high_math1"

    if (skill_id == "gh_PointDivisionFormulaOnNumberLine"
            and source.get("component_id") in {"src_1029", "src_12323"}
            and source.get("problem_type_id") == "select_extreme_weighted_point"
            and source.get("choices")):
        notice = "本題只評分課本第 (2) 小題的排序；第 (1) 小題可在手寫區自行標點，不自動評分。"
        for stem_key in ("question_text", "new_question_text"):
            if isinstance(out.get(stem_key), str) and out[stem_key].strip():
                out[stem_key] += "\n" + notice

    if (source.get("skill_id") == "gh_ExponentialFunctionsAndTheirGraphs"
            and source.get("textbook_example_id") in {2101493, 2101497, 2101504}
            and source.get("choices")):
        from core.math3a_u05_candidate_runtime import is_verified_question as is_u05

        if is_u05(source):
            # The exact scanned source kept each choice as a stem line. The
            # same options are supplied as tap controls; don't show both copies.
            for key in ("question_text", "new_question_text"):
                if isinstance(out.get(key), str):
                    out[key] = re.split(r"\n\s*[（(]1[）)]", out[key], maxsplit=1)[0].rstrip()

    _u06_logarithm_fields(out, source)
    _u07_logarithmic_graph_fields(out, source)
    _u08_vector_fields(out, {**source, **(keyboard_source or {}), **({"figure_media": source["figure_media"]} if source.get("figure_media") else {})})

    exact_source = {**source, **(keyboard_source or {})}
    if source.get("figure_media"):
        exact_source["figure_media"] = source["figure_media"]
    _u09_vector_product_fields(out, exact_source)
    _u10_linear_system_fields(out, exact_source)
    _m4a_u01_space_fields(out, exact_source)
    _m4a_u02_space_fields(out, exact_source)
    _m4a_u03_space_fields(out, exact_source)
    _m4a_u04_determinant_fields(out, exact_source)
    _m4a_u05_plane_fields(out, exact_source)
    _m4a_u06_plane_fields(out, exact_source)
    _m4a_u07_probability_fields(out, exact_source)
    _m4a_u08_system_fields(out, exact_source)
    _m4a_u09_matrix_fields(out, exact_source)
    _m4a_u10_transform_fields(out, exact_source)
    _elective_a1_u01_fields(out, exact_source)
    _elective_a1_u02_fields(out, exact_source)
    _elective_a1_u03_fields(out, exact_source)
    _elective_a1_u04_fields(out, exact_source)
    _elective_a1_u05_fields(out, exact_source)
    _elective_a1_u06_fields(out, exact_source)
    _elective_a2_u01_fields(out, exact_source)
    _elective_a2_u02_fields(out, exact_source)
    _elective_a2_u03_fields(out, exact_source)
    _elective_a2_u04_fields(out, exact_source)
    _elective_a2_u05_fields(out, exact_source)
    _elective_a2_u06_fields(out, exact_source)
    _elective_a2_u07_fields(out, exact_source)

    if (str(source.get("skill_id") or "").startswith("jh_")
            and source.get("problem_type_id") in {"junior_kx_23_src38", "junior_kx_31_src43"}
            and isinstance(source.get("stem_structure"), dict)
            and source["stem_structure"].get("layout") == "lines"):
        out["stem_structure"] = _scrub(source["stem_structure"])
    # Keep reviewed geometry unchanged; move only the rendered label F to the
    # exterior of its corner so it does not touch the rectangle edge.
    if (source.get("problem_type_id") == "junior_kx_33_src09"
            and skill_id == "jh_數學1上_GeometryProblems"
            and isinstance(out.get("visual_spec"), dict)):
        for point in out["visual_spec"].get("points", []):
            if isinstance(point, dict) and point.get("label") == "F" and not point.get("label_only"):
                point["label_offset_px"] = [-7, 4]
    meta = out.get("metadata")
    if isinstance(meta, dict):
        out["metadata"] = {k: v for k, v in meta.items() if k in PUBLIC_METADATA}
    for key in ("choices", "choices_display"):
        if key in out:
            out[key] = _without_choice_flags(out[key])
    if "answer_contract" in out:
        out["answer_contract"] = _public_contract(out["answer_contract"])
    if "drawing_check" in out:
        out["drawing_check"] = _public_drawing_check(out["drawing_check"])
    for key in _TABLE_KEYS:
        if isinstance(out.get(key), dict):
            _blank_table_rows(out[key])
    groups = keyboard_shortcut_groups({**source, **(keyboard_source or {}), 'skill_id': source.get('skill_id')})
    if groups is not None:
        out['keyboard_groups'] = groups
    from core.math3a_external_qa_runtime_adapter import adapt_question

    identity = {
        key: source.get(key) or out.get(key)
        for key in ("skill_id", "problem_type_id", "component_id", "textbook_example_id")
    }
    adapted = adapt_question({**out, **{key: value for key, value in identity.items() if value is not None}})
    for key in identity:
        if key not in out:
            adapted.pop(key, None)
    options=_junior_given_number_classification(source)
    if options:
        adapted["ui_contract"]=dict(adapted.get("ui_contract") or {},classification_options=options)
    return adapted
