"""Student-runtime adaptations for the Math3A external QA fixes.

The promoted Domain packages stay at their reviewed hashes. Display, input,
and equivalent-answer handling that previously changed those packages is
applied here, on the delivered student payload and on grading results.

U5 and U10 candidate grading reads the pending revision under
reports/math3a_external_qa_candidate_revisions only when an isolated test
explicitly sets MATH3A_EXTERNAL_QA_CANDIDATE_GRADING=isolated-test.
That switch is off by default, so the default student runtime keeps the
grading result of the released checker and does not load the unapproved
revision. After human approval and promotion, the released promoted package
supplies the approved checker and this candidate path stays off.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REVISION_ROOT = ROOT / "reports" / "math3a_external_qa_candidate_revisions"
CANDIDATE_GRADING_ENV = "MATH3A_EXTERNAL_QA_CANDIDATE_GRADING"
ISOLATED_TEST_VALUE = "isolated-test"
_CANDIDATE_PACKAGES = {
    "u05": "math3a_u05_exponential_functions",
    "u10": "math3a_u10_linear_systems",
}

_U3_ANGLE_LABEL = "(2) 兩直線的夾角"
_U3_ANGLE_LABEL_EXPLICIT = "(2) 兩直線的夾角（兩個夾角，用逗號分隔）"
_U3_STEM_NOTE = "（請寫出兩個夾角，並用逗號分隔）"

_CANDIDATE_CHECKERS: dict[str, Any] = {}


def _unit(question: dict[str, Any]) -> str:
    type_id = str(question.get("problem_type_id") or question.get("operation") or "")
    component = str(question.get("component_id") or "")
    skill = str(question.get("skill_id") or question.get("skill") or "")
    match = re.match(r"m3a_u(\d+)_", type_id)
    if match:
        return f"u{int(match.group(1)):02d}"
    if component == "src_2101351" or skill == "gh_DefinitionOfRadianMeasure":
        return "u01"
    skill_units = {
        "u03": {
            "gh_SineAndCosineSumAndDifferenceFormulas",
            "gh_TangentSumAndDifferenceFormulas",
            "gh_DoubleAngleFormulas",
            "gh_HalfAngleFormulas",
        },
        "u04": {"gh_SineAndCosineFunctionSuperposition", "gh_UsingSuperpositionToFindExtrema"},
        "u05": {"gh_ExponentialFunctionsAndTheirGraphs", "gh_ApplicationsOfExponentialFunctions"},
        "u06": {
            "gh_DefinitionOfLogarithm",
            "gh_LogarithmicLaws",
            "gh_ChangeOfBaseFormula",
            "gh_CommonLogarithmsAndApplications",
        },
        "u10": {
            "gh_EliminationMethod",
            "gh_CramersRule",
            "gh_AreaAndDeterminants",
            "gh_GeometricMeaningOfLinearEquations",
            "gh_PropertiesOfSecondOrderDeterminants",
        },
    }
    for unit, skills in skill_units.items():
        if skill in skills:
            return unit
    return ""


def _clean_literal_escapes(text: str) -> str:
    text = text.replace("\t", " ")
    return re.sub(r"\\([tn])(?![A-Za-z])", lambda match: " " if match.group(1) == "t" else "\n", text)


def _clean_u05_display(text: str) -> str:
    text = _clean_literal_escapes(text)
    # A zero coefficient term is omitted: "+0\times 2^{x}" disappears.
    text = re.sub(r"\s*[+-]\s*0\\times\s*(\d+)\s*\^\s*\{\s*[^}]*\}", "", text)
    # A unit coefficient before the multiplication sign is omitted.
    text = re.sub(r"([+-])\s*1\\times\s*", r"\1 ", text)
    # Exponent coefficient 1 before x is omitted: "1x".
    text = re.sub(r"(?<=[\s{])1x(?=[\s}^])", "x", text)
    text = re.sub(r"(?<=[\s{])-1x(?=[\s}^])", "-x", text)
    return text


def _u10_display(text: str) -> str:
    return re.sub(r"(?<=。)[ \t]+(?=\([2-9]\d*\))", "\n", text)


def adapt_question(question: dict[str, Any]) -> dict[str, Any]:
    """Return a copy with the student-facing display and input adaptations."""
    if not isinstance(question, dict):
        return question
    unit = _unit(question)
    if unit not in {"u01", "u03", "u04", "u05", "u06", "u10"}:
        return question
    out = deepcopy(question)

    if unit == "u01" and str(out.get("component_id") or "") == "src_2101351":
        table = out.get("table_data")
        if isinstance(table, dict):
            rows = table.get("rows") or table.get("display_rows") or []
            for cell in table.get("blank_cells") or []:
                if not isinstance(cell, dict):
                    continue
                label = str(cell.get("label") or "")
                row_index = cell.get("row")
                row_label = ""
                if isinstance(rows, list) and isinstance(row_index, int) and 0 <= row_index < len(rows):
                    row = rows[row_index]
                    if isinstance(row, list) and row:
                        row_label = str(row[0])
                if "弧度" in label or row_label == "弧度" or row_index == 1:
                    cell["input_type"] = "math_expression"
                elif "度數" in label or row_label == "度" or row_index == 0:
                    cell["input_type"] = "number"
        contract = out.get("answer_contract")
        if isinstance(contract, dict):
            for cell in contract.get("blank_cells") or []:
                if isinstance(cell, dict) and cell.get("row") == 1:
                    cell["input_type"] = "math_expression"

    contract = out.get("answer_contract")
    parts = contract.get("parts") if isinstance(contract, dict) else None

    if unit == "u03":
        if isinstance(parts, list):
            for part in parts:
                if isinstance(part, dict) and part.get("key") == "angles" and part.get("label") == _U3_ANGLE_LABEL:
                    part["label"] = _U3_ANGLE_LABEL_EXPLICIT
                    if "display_label" in part:
                        part["display_label"] = _U3_ANGLE_LABEL_EXPLICIT
        is_b4 = (
            str(out.get("component_id") or "") == "src_2101441"
            or str(out.get("textbook_example_id") or "") == "2101441"
            or str(out.get("problem_type_id") or "") == "m3a_u03_worksheet_09_task"
            or str(out.get("candidate_source_key") or "") == "b4"
        )
        if is_b4:
            for field in ("question_text", "new_question_text"):
                text = out.get(field)
                if isinstance(text, str) and "兩個夾角" not in text and "兩個角" not in text:
                    out[field] = text + _U3_STEM_NOTE

    if unit == "u04" and isinstance(parts, list):
        extrema = [
            part for part in parts
            if isinstance(part, dict) and re.fullmatch(r"(?:max|min)\d+", str(part.get("key") or ""))
        ]
        pairs = {re.sub(r"^(?:max|min)", "", str(part.get("key"))) for part in extrema}
        if len(pairs) == 1:
            for part in extrema:
                label = str(part.get("label") or "")
                part["label"] = re.sub(r"^\(\d+\)\s*", "", label)

    for field in ("question_text", "new_question_text"):
        text = out.get(field)
        if not isinstance(text, str):
            continue
        if unit == "u05":
            out[field] = _clean_u05_display(text)
        elif unit == "u06":
            out[field] = _clean_literal_escapes(text)
        elif unit == "u10":
            out[field] = _u10_display(text)
    return out


def candidate_grading_enabled() -> bool:
    """Return whether isolated testing explicitly enabled pending candidate grading."""
    return os.environ.get(CANDIDATE_GRADING_ENV, "") == ISOLATED_TEST_VALUE


def _candidate_files_match_bundle(folder: Path, bundle: dict[str, Any]) -> bool:
    files = bundle.get("files")
    if not isinstance(files, dict) or not files:
        return False
    for relative, digest in files.items():
        path = folder / "package" / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            return False
    return True


def _candidate_checker(unit: str, *, inspection: bool = False):
    """Load a pending candidate checker for explicit isolated testing.

    Runtime grading calls this only when the isolated-test switch is enabled.
    Tests that inspect candidate checker behavior pass inspection=True.
    The candidate files must match the hashes recorded in the pending bundle.
    """
    if unit not in _CANDIDATE_PACKAGES:
        raise KeyError(unit)
    if not inspection and not candidate_grading_enabled():
        raise RuntimeError("pending candidate grading is disabled")
    if unit in _CANDIDATE_CHECKERS:
        return _CANDIDATE_CHECKERS[unit]
    package = _CANDIDATE_PACKAGES[unit]
    folder = REVISION_ROOT / package / "revision_0002"
    bundle_path = folder / "promotion_bundle.json"
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    if bundle.get("promotion_status") != "not_promoted" or not _candidate_files_match_bundle(folder, bundle):
        raise RuntimeError(f"pending candidate revision does not match its bundle: {folder}")
    path = folder / "package" / "candidates" / "checkers.py"
    module_name = f"_math3a_external_qa_candidate_{unit}_checkers"
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"candidate checker unavailable: {path}")
    module = importlib.util.module_from_spec(spec)
    module.__package__ = f"core.domain.promoted.{package}.candidates"
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    _CANDIDATE_CHECKERS[unit] = module
    return module


def adapt_grade(unit: str, question: dict[str, Any], submitted: Any, result: dict[str, Any] | None):
    """Apply pending candidate grading only for explicitly enabled isolated tests.

    A missing result means the released runtime rejected the question before
    grading, including provenance failures. That rejection is preserved.
    When candidate grading is disabled, the released checker result is returned
    unchanged and the pending revision is not loaded.
    """
    if result is None or unit not in {"u05", "u10"} or not candidate_grading_enabled():
        return result
    try:
        checker = _candidate_checker(unit)
    except (OSError, ValueError, ImportError, RuntimeError, KeyError):
        return result
    rubric = dict(question)
    if "correct_answer" in question:
        rubric["answer"] = question["correct_answer"]
    contract = dict(question.get("answer_contract") or {})
    if contract.get("source_checker"):
        contract["checker"] = contract["source_checker"]
    rubric["answer_contract"] = contract
    try:
        verdict, parts = checker.grade_details(rubric, submitted)
    except (OSError, TypeError, LookupError, ValueError, KeyError, AttributeError):
        return result
    updated = dict(result)
    updated["correct"] = bool(verdict)
    if parts:
        updated["per_part_results"] = parts
    updated["result"] = "答對了！" if verdict else "還不對，可以再試一次。"
    return updated
