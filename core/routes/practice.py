# -*- coding: utf-8 -*-
"""
=============================================================================
璅∠??迂 (Module Name): core/routes/practice.py
?隤芣? (Description): 摮貊?蝺渡???詨?頝舐璅∠?嚗????桃???(Generator)??獢??(Checker) ??Matplotlib 蝜芸?頛嚗蒂蝞∠?蝺渡? Session??
?瑁?隤? (Usage): ?梁頂蝯梯矽??
?鞈? (Version): V2.0
?湔?交? (Date): 2026-01-13
蝬剛風?? (Maintainer): Math AI Project Team
=============================================================================
"""

from flask import Blueprint, request, jsonify, current_app, render_template, session, url_for, redirect, flash, has_app_context, abort, send_from_directory
from urllib.parse import unquote as _url_unquote
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import importlib
import sys # [靽格迤 2] 撠 sys 隞乩噶瑼Ｘ璅∠????
import numpy as np
import matplotlib
# [CRITICAL] 閮剖? Matplotlib ?粹?鈭?璅∪?嚗??Server 蝡?GUI ?航炊
matplotlib.use('Agg') 
import matplotlib.pyplot as plt
import re
import uuid
import os
import random
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Any

# 撘 Blueprint
from . import practice_bp

# 鞈?摨急芋??
from models import db, SkillInfo, SkillPrerequisites, SkillCurriculum, Progress
from core.utils import get_skill_info
from core.session import get_current, set_current
from core.practice_question_store import (
    clear_practice_display_state_for_skill_switch,
    clear_practice_state,
    estimate_session_cookie_bytes,
    get_question_by_uid,
    mark_question_answered,
    prune_practice_session,
    resolve_check_context,
    preview_question_text,
)
from core.practice_student_payload import student_question_payload
from core import adaptive_pilot_runtime as _pilot
from core.adaptive_engine import recommend_question, update_student_ability, apply_error_penalty, get_all_prerequisites
from core.ai_analyzer import diagnose_error
from core.irt_engine import update_node_competencies
from core.ai_settings import get_effective_model_config
from config import Config

from core.vocational_math_b4.adaptive.b4_chapter1_deterministic_allowlist import (
    allowlisted_b4_candidates,
    B4_CHAPTER_1_ADAPTIVE_SKILL_ALLOWLIST,
    filter_skill_pool_for_b4_chapter1_deterministic_adaptive,
    format_adaptive_question_audit_dict,
    get_b4_chapter1_curriculum_progression,
    is_pure_b4_allowlisted_adaptive_pool,
    starter_b4_candidates,
    validate_b4_deterministic_adaptive_generator_payload,
)

# Phase 6C-1R: Chap2 deterministic probability integration
from core.vocational_math_b4.adaptive.b4_chapter2_phase6c1_allowlist import (
    is_b4_chapter2_phase6c1_deterministic_skill,
    is_b4_chapter2_skill_not_enabled_in_phase6c1,
    is_b4_chapter2_excluded_problem_type,
    validate_b4_chap2_phase6c1_generator_payload,
)
# Phase 7B: Chap3 deterministic integration
from core.vocational_math_b4.adaptive.b4_chapter3_phase7b_allowlist import (
    is_b4_chapter3_phase7b_deterministic_skill,
    is_b4_chapter3_phase7b_runtime_skill,
    is_b4_chapter3_skill_not_enabled,
    validate_b4_chap3_phase7b_generator_payload,
)
from core.vocational_math_b4.services.question_router import (
    chap2_problem_type_specs,
    generate_for_chap2_skill,
    generate_for_chap3_skill,
)
from core.vocational_math_b4.services.b4_chap2_visibility_audit import (
    persist_b4_chap2_deterministic_answer_event,
    persist_b4_chap2_gated_event,
)
from core.practice_attempt_service import SOURCE_CHAPTER_REVIEW, persist_practice_attempt
from core.mistake_notebook_service import (
    active_review_mistake,
    create_active_mistake,
    record_active_review_verdict,
)
from core.database_runtime import release_db_session_before_external_call
from core.guest_demo import is_guest_demo
# Phase 6N: Chap2 chapter mode integration
from core.vocational_math_b4.services.b4_chap2_chapter_mode import (
    B4_CHAP2_CHAPTER_SKILL_IDS,
    B4_CHAP2_CHAPTER_DIAGNOSTIC_TOTAL_STEPS,
)
from core.vocational_math_b4.domain.b4_validators import (
    check_rational_answer,
    check_integer_answer,
    check_expected_value_answer,
)

# A textbook example without a reference answer is served for self-study only (see _build_textbook_example_practice_response).
UNGRADED_SELF_STUDY_MODE = "ungraded_self_study"
# Opted-in skills whose textbook rows have no verified reference answer yet (no published generator); they are not proofs, so the
# self-study notice must not call them proof / figure-pattern questions.
UNGRADED_NO_VERIFIED_ANSWER_SKILLS = frozenset({
    "gh_Mean", "gh_MedianAndPercentiles", "gh_VarianceAndStandardDeviation", "gh_DataScalingAndShifting",
    # Unit 9: no fixed_textbook_practice / verified answers yet; original Fallback must stay ungraded.
    "gh_ScatterPlot", "gh_CorrelationCoefficient", "gh_LeastSquaresMethodAndRegressionLine",
})
# Explicit opt-in per skill (proof / figure-pattern units with no checker); other legacy skills keep their existing behaviour.
UNGRADED_SELF_STUDY_SKILLS = frozenset({"gh_MathematicalInduction"}) | UNGRADED_NO_VERIFIED_ANSWER_SKILLS
_UNGRADED_PROOF_NOTICE = "本題為證明／圖形規律題，系統不自動判定對錯，也不會計入答題紀錄。請對照下方參考解法自行檢查，再按「下一題」。"
_UNGRADED_NO_ANSWER_NOTICE = "本題目前沒有經驗證的標準答案，系統不自動判定對錯，也不會計入答題紀錄。請自行檢查作答後，再按「下一題」。"

# Phase 6G-0: Chap2 skill / problem-type gates ??user-facing messages (SOP 禮8.1).
# JSON `error` must not expose internal phase codes, legacy import traces, or URL-encoded skill_id.
B4_CHAP2_SKILL_NOT_ENABLED_PUBLIC_ERROR = (
    "This Chap2 skill is not enabled in the current deterministic runtime."
)
B4_CHAP2_RESERVED_PROBLEM_TYPE_PUBLIC_ERROR = (
    "This problem type is reserved for handwriting/free-response review."
)

# Phase 7B: Chap3 skill gate
B4_CHAP3_SKILL_NOT_ENABLED_PUBLIC_ERROR = (
    "This Chap3 skill is not enabled in the current deterministic runtime."
)
B4_CHAP3_REQUIRES_EXPLICIT_PROBLEM_TYPE_SKILLS = set()


@practice_bp.after_request
def _auto_prune_practice_session(response):
    """Keep client-side practice cookies small on practice runtime endpoints."""
    try:
        if request.path in {"/practice", "/get_next_question", "/check_answer"} or request.path.startswith("/practice/"):
            prune_practice_session()
    except Exception:
        try:
            current_app.logger.exception("[PRACTICE session prune] after_request_failed")
        except Exception:
            pass
    return response


def _b4_chap2_public_payload_validation_message(deny_reason: str | None) -> str:
    """Map internal Chap2 allowlist validator codes to student-safe error text."""
    dr = str(deny_reason or "").strip()
    if dr.startswith("excluded_handwriting_problem_type:"):
        return B4_CHAP2_RESERVED_PROBLEM_TYPE_PUBLIC_ERROR
    if dr.startswith("not_in_phase6c1_allowlist:"):
        return (
            "This problem type is not enabled in the current deterministic runtime."
        )
    if dr.startswith("skill_not_in_phase6c1_allowlist:"):
        return (
            "This skill/problem combination is not enabled in the current deterministic runtime."
        )
    if dr == "missing_or_invalid_problem_type_id":
        return "Question type metadata is incomplete."
    if dr == "payload_not_dict":
        return "Invalid question payload."
    return (
        "This question does not match the current deterministic runtime scope."
    )

def _b4_chap3_public_payload_validation_message(deny_reason: str | None) -> str:
    """Map internal Chap3 allowlist validator codes to student-safe error text."""
    dr = str(deny_reason or "").strip()
    if dr == "missing_or_invalid_problem_type_id":
        return "Question type metadata is incomplete."
    if dr == "payload_not_dict":
        return "Invalid question payload."
    return (
        "This question does not match the current deterministic runtime scope."
    )


MANUAL_REVIEW_SKILLS = {
    "vh_數學B4_PascalTriangle": {
        "display_name": "巴斯卡三角形",
        "reason": "Pascal triangle items require handwriting/free-response review and are excluded from deterministic int-answer runtime.",
        "future_path": "future_ai_judged / teacher review / structured derivation",
    },
}

B4_TREE_DIAGRAM_FREE_RESPONSE_SKILL_ID = "vh_數學B4_TreeDiagramCounting"
B4_TREE_DIAGRAM_PROBLEM_TYPE = "tree_diagram_listing"
B4_TREE_DIAGRAM_DEFAULT_VARIANT = "early_stopping_game"
B4_TREE_DIAGRAM_VARIANTS = ("early_stopping_game", "fixed_stage_binary_tree")
B4_PASCAL_TRIANGLE_FREE_RESPONSE_SKILL_ID = "vh_數學B4_PascalTriangle"
B4_PASCAL_TRIANGLE_PROBLEM_TYPE = "pascal_triangle_handwriting"
B4_PASCAL_TRIANGLE_VARIANTS = ("pascal_row_listing", "pascal_binomial_expansion")

# ==========================================
# Helper Functions (頛?賢?)
# ==========================================

def get_skill(skill_id, *, reload_module: bool = False):
    """??頛??賣芋蝯?(skills/xxx.py)"""
    if skill_id in {"vh_數學B4_TreeDiagramCounting", "vh_數學B4_PascalTriangle"}:
        return None
    try:
        module_path = f"skills.{skill_id}"
        skill_path = Path(__file__).resolve().parents[2] / "skills" / f"{skill_id}.py"
        if skill_path.is_file() and module_path in sys.modules:
            current_mtime = skill_path.stat().st_mtime_ns
            cached = sys.modules[module_path]
            if getattr(cached, "__runtime_mtime_ns__", None) != current_mtime:
                reload_module = True
        if reload_module and module_path in sys.modules:
            mod = importlib.reload(sys.modules[module_path])
        else:
            mod = importlib.import_module(module_path)
        if skill_path.is_file():
            mod.__runtime_mtime_ns__ = skill_path.stat().st_mtime_ns
        return mod
    except Exception:
        return None

def _has_runtime_skill_module(skill_id):
    """Return True when a runtime skill module can be imported from skills/<skill_id>.py."""
    return get_skill(skill_id) is not None


def _normalize_gencode_runtime_payload(data: dict, *, skill_id: str = "") -> dict:
    """Ensure coordinate_pair answers stay string pairs for practice grading feedback."""
    if not isinstance(data, dict):
        return data
    from core.gencode.answer_payload import refresh_runtime_question_session

    return refresh_runtime_question_session(data, skill_id=skill_id)


QUESTION_DELIVERY_FAILED_MESSAGE = "題目載入失敗，請通知教師檢查此技能。"
_RETRY_SEED_STRIDE = 7919


def _canonicalize_route_payload(data: Any) -> Any:
    """Fold supported legacy stem/answer aliases into canonical fields."""
    if not isinstance(data, dict):
        return data
    from core.gencode.question_delivery_contract import canonicalize_question_text

    out = canonicalize_question_text(data)
    if "answer" in out and "correct_answer" not in out:
        out["correct_answer"] = out["answer"]
    return out


def _prepare_runtime_session_payload(data: dict, skill_id: str, prereq_skills: list) -> dict:
    data["context_string"] = data.get("context_string", data.get("inequality_string", ""))
    data["prereq_skills"] = prereq_skills
    return _normalize_gencode_runtime_payload(data.copy(), skill_id=skill_id)


def _question_delivery_errors(payload: Any) -> list[str]:
    from core.gencode.question_delivery_contract import question_delivery_errors

    return question_delivery_errors(payload)


def _log_rejected_question(
    skill_id: str,
    payload: Any,
    reason: str,
    *,
    attempt: int,
    max_attempts: int,
    context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    payload = payload if isinstance(payload, dict) else {}
    meta = payload.get("metadata") if isinstance(payload.get("metadata"), dict) else {}
    ctx = context or {}
    entry = {
        "attempt": attempt,
        "component_id": payload.get("component_id") or meta.get("component_id") or ctx.get("component_id"),
        "problem_type_id": payload.get("problem_type_id") or meta.get("problem_type_id") or ctx.get("problem_type_id"),
        "question_uid": payload.get("question_uid") or "",
        "seed": ctx.get("seed"),
        "reason": str(reason)[:300],
    }
    current_app.logger.warning(
        "[QUESTION DELIVERY REJECTED] skill_id=%s attempt=%s/%s component_id=%s problem_type_id=%s "
        "question_uid=%s seed=%s reason=%s",
        skill_id,
        attempt,
        max_attempts,
        entry["component_id"],
        entry["problem_type_id"],
        entry["question_uid"],
        entry["seed"],
        entry["reason"],
    )
    return entry


def _question_delivery_failure_response(skill_id: str, rejected_count: int):
    return jsonify({
        "success": False,
        "error_code": "QUESTION_DELIVERY_FAILED",
        "skill_id": skill_id,
        "error": QUESTION_DELIVERY_FAILED_MESSAGE,
        "message": QUESTION_DELIVERY_FAILED_MESSAGE,
        "rejected_attempts": rejected_count,
    }), 503


def _extract_canonical_question_stem(data: dict[str, Any]) -> str:
    """Return the canonical question stem for API / frontend display."""
    if not isinstance(data, dict):
        return ""
    for key in ("question_text", "new_question_text", "question", "prompt"):
        val = str(data.get(key) or "").strip()
        if val:
            return val
    return ""


def _canonicalize_answer_contract_for_api(data: dict[str, Any]) -> dict[str, Any]:
    """Align top-level answer_contract with runtime checker; demote stale nested shapes."""
    ac = dict(data.get("answer_contract") or {}) if isinstance(data.get("answer_contract"), dict) else {}
    top_shape = str(
        ac.get("answer_shape")
        or data.get("answer_shape")
        or ac.get("answer_type")
        or data.get("answer_type")
        or ""
    ).strip()
    top_checker = str(
        ac.get("checker_key")
        or ac.get("checker")
        or data.get("checker")
        or data.get("checker_type")
        or ""
    ).strip()
    if top_shape:
        ac["answer_shape"] = top_shape
        ac.setdefault("answer_type", top_shape)
    if top_checker:
        ac["checker"] = top_checker
        ac["checker_key"] = top_checker
    is_drawing_contract = (
        top_checker == "free_response_drawing_checker"
        or str(ac.get("answer_type") or "").strip() == "drawing"
        or str(ac.get("answer_shape") or "").strip() == "drawing"
    )
    if is_drawing_contract and not isinstance(ac.get("ui_contract"), dict):
        ac["ui_contract"] = {
            "response_mode": "drawing",
            "text_input_enabled": False,
            "normal_submit_enabled": False,
            "ai_check_required": True,
            "canvas_required": True,
            "allow_image_upload": True,
            "allow_text_answer": False,
        }

    gc = ac.get("generator_contract")
    if isinstance(gc, dict):
        gc_copy = dict(gc)
        nested_shape = gc_copy.get("answer_shape")
        if nested_shape and top_shape and str(nested_shape).strip() != top_shape:
            gc_copy["raw_generator_answer_shape"] = nested_shape
            gc_copy["answer_shape"] = top_shape
        ac["generator_contract"] = gc_copy

    return ac


def _finalize_practice_question_api_fields(data: dict[str, Any], *, skill_id: str = "") -> dict[str, Any]:
    """Ensure question_text/new_question_text parity and canonical answer_contract for API consumers."""
    out = dict(data)
    if skill_id:
        out["skill_id"] = skill_id
    stem = _extract_canonical_question_stem(out)
    out["question_text"] = stem
    out["new_question_text"] = stem
    out["answer_contract"] = _canonicalize_answer_contract_for_api(out)
    from core.gencode.choice_math_display import normalize_choice_displays

    if isinstance(out.get("choices"), list) and out["choices"]:
        out["choices"] = normalize_choice_displays(out["choices"])
        out["choices_display"] = list(out["choices"])
    return _attach_student_image_assets(out)


def _resolve_textbook_example_id_for_images(payload: dict[str, Any]) -> int | None:
    meta = payload.get("metadata") if isinstance(payload.get("metadata"), dict) else {}
    for key in ("textbook_example_id",):
        raw = payload.get(key)
        if raw is None:
            raw = meta.get(key)
        if raw is None or raw == "" or raw == 0:
            continue
        try:
            return int(raw)
        except Exception:
            continue
    return None


def _may_reuse_textbook_image(payload: dict[str, Any]) -> bool:
    source_kind = str(payload.get("source_kind") or "").strip()
    question_source = str(payload.get("question_source") or payload.get("source") or "").strip()
    return bool(payload.get("reuse_textbook_image")) or (
        source_kind == "textbook_example"
        or question_source == "db_textbook_example"
    )


def _attach_student_image_assets(payload: dict[str, Any]) -> dict[str, Any]:
    """Attach notes.image_assets as browser-ready image_assets. Never raises."""
    from core.question_image_assets import normalize_production_question_asset_payload

    out = normalize_production_question_asset_payload(payload)
    try:
        from core.question_image_assets import list_student_image_assets_from_notes
        from models import TextbookExample

        if isinstance(out.get("image_assets"), list) and out["image_assets"]:
            # Already prepared (e.g. TE fallback); keep as-is if URLs present.
            normalized = []
            for item in out["image_assets"]:
                if not isinstance(item, dict):
                    continue
                url = str(item.get("url") or "").strip()
                if url:
                    normalized.append(item)
            if normalized:
                out["image_assets"] = normalized
                out["visual_backed"] = bool(out.get("visual_backed") or normalized)
                return out

        if out.get("_verified_figure_only"):
            out["image_assets"] = []
            out["visual_backed"] = False
            return out

        may_reuse_textbook_image = _may_reuse_textbook_image(out)
        notes = out.get("notes")
        assets: list[dict[str, Any]] = []
        if notes is not None and may_reuse_textbook_image:
            assets = list_student_image_assets_from_notes(notes)
        if not assets and may_reuse_textbook_image:
            te_id = _resolve_textbook_example_id_for_images(out)
            if te_id is not None:
                te = db.session.get(TextbookExample, te_id)
                if te is not None:
                    assets = list_student_image_assets_from_notes(getattr(te, "notes", None))
        out["image_assets"] = assets
        if assets:
            out["visual_backed"] = True
    except Exception as exc:
        if has_app_context():
            current_app.logger.warning("[PRACTICE image_assets] attach failed: %s", exc)
        out.setdefault("image_assets", [])
    return out


def _textbook_choice_allowed(skill_id: str, example_id: int) -> bool:
    """Do not reintroduce withdrawn/moved generators via the fixed-stem fallback."""
    if _is_withheld_b4_drawing(textbook_example_id=example_id):
        return False
    return (skill_id, example_id) not in {
        ("vh_數學B1_PolynomialFactoring", 4701),
        ("vh_數學B1_RationalEquation", 4690),
    }


def _select_textbook_example_for_skill(skill_id: str, example_id: int | None = None):
    """Pick a TextbookExample for skill practice. Read-only."""
    from models import TextbookExample

    if example_id is not None:
        if not _textbook_choice_allowed(skill_id, int(example_id)):
            return None
        te = db.session.get(TextbookExample, int(example_id))
        if te is not None and str(te.skill_id) == str(skill_id):
            return te
        return None
    from core.textbook_source_dependency import resolve_for_model_row, standalone_blocked

    from core.textbook_order_practice import sort_textbook_rows

    query = TextbookExample.query.filter_by(skill_id=skill_id)
    if skill_id.startswith("vh_數學B4_"):
        from core.b4_textbook_catalog import filter_active_b4_textbook_rows

        query = query.filter_by(source_curriculum="vocational", source_volume="數學B4")
        rows = sort_textbook_rows(
            filter_active_b4_textbook_rows(db.session, skill_id, query.all(), include_reviewed=not is_guest_demo()),
            skill_id=skill_id,
        )
    else:
        rows = query.order_by(TextbookExample.id.asc()).all()
    rows = [
        row for row in rows
        if _textbook_choice_allowed(skill_id, row.id)
        and not standalone_blocked(resolve_for_model_row(row))
    ]
    if not rows:
        return None
    seq_key = f"te_seq_{skill_id}"
    try:
        idx = int(session.get(seq_key, 0) or 0) % len(rows)
    except Exception:
        idx = 0
    # ``te_seq_*`` is not a kept practice key, so cookie pruning drops it and the rotation would restart at the first row on
    # every request.  ``current_textbook_example_id`` survives pruning: continue from the example served last.
    if str(session.get("current_skill_id", "")).strip() == str(skill_id):
        last_served = str(session.get("current_textbook_example_id", "")).strip()
        positions = {str(row.id): pos for pos, row in enumerate(rows)}
        if last_served in positions:
            idx = (positions[last_served] + 1) % len(rows)
    session[seq_key] = idx + 1
    session.modified = True
    return rows[idx]


def _build_textbook_example_practice_response(
    te,
    *,
    skill_id: str,
    difficulty_level: int,
    consecutive: int,
    skill_info: Any,
    b4_stage_context: dict[str, Any] | None = None,
):
    """Serve an existing TextbookExample stem + notes.image_assets (no generation)."""
    from core.question_image_assets import list_student_image_assets_from_notes
    from core.textbook_source_dependency import (
        STATUS_RESOLVED, compose_practice_stem, merge_image_assets, resolve_for_model_row, standalone_blocked,
    )

    if is_guest_demo() and skill_id.startswith("vh_數學B4_"):
        from core.b4_textbook_catalog import is_reviewed_b4_catalog_row

        if is_reviewed_b4_catalog_row(db.session, te.id):
            return jsonify(error="authentication_required", message="請登入後練習新版 B4。"), 401

    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    junior_entry=entry_for_junior_reviewed_row(te)
    if getattr(te,"source_curriculum",None)=="junior_high" and not junior_entry:
        try:junior_notes=json.loads(te.notes or "{}")
        except (ValueError,TypeError):junior_notes={}
        if junior_notes.get("junior_review_artifact_sha256"):
            return jsonify(error="JUNIOR_REVIEWED_ORIGINAL_NOT_AVAILABLE"),409
    # Reviewed parent scope contains all its dependent subparts; don't treat
    # "part 1" within the same parent as an unresolved external reference.
    dependency = {"status":"none"} if junior_entry else resolve_for_model_row(te)
    if standalone_blocked(dependency):
        current_app.logger.warning("[PRACTICE textbook_example] example_id=%s not standalone: %s", te.id, dependency.get("reason"))
        return jsonify({
            "success": False,
            "error_code": "TEXTBOOK_EXAMPLE_NOT_STANDALONE",
            "skill_id": skill_id,
            "textbook_example_id": te.id,
            "reason": dependency.get("reason"),
            "message": "本題需要引用其他例題的資料，目前無法單獨出題，請通知教師檢查。",
        }), 409
    depends = dependency.get("status") == STATUS_RESOLVED
    stem = compose_practice_stem(dependency, str(getattr(te, "problem_text", "") or ""))
    answer = getattr(te, "correct_answer", None)
    if answer is None:
        answer = ""
    assets = merge_image_assets(list_student_image_assets_from_notes(getattr(te, "notes", None)), dependency)
    input_type = "text"
    if isinstance(skill_info, dict):
        input_type = skill_info.get("input_type", "text") or "text"
    else:
        input_type = getattr(skill_info, "input_type", "text") or "text"

    # A textbook example without a reference answer (proofs, figure patterns) has nothing a checker can compare with: serve it
    # for self-study, never as a graded attempt (no right/wrong, no streak, no mastery or progress record).
    from core.fixed_textbook_practice import entry_for_row, math2_reviewed_reference_media

    fixed = entry_for_row(te)  # reviewed fixed practice (graded with an independent oracle, or ungraded with a reference solution)
    if fixed and (fixed.get("junior_reviewed_original") or fixed.get("u05_manual_plot") or fixed.get("u07_manual_plot") or fixed.get("u08_manual_original") or fixed.get("u09_manual_original")):
        answer = ""
    if fixed and fixed.get("math2_late_reference"):
        assets = assets + fixed.get("math2_source_media", [])
    if fixed and fixed.get("math2_requires_source_image") and not assets:
        assets = math2_reviewed_reference_media(fixed)
        if not assets:
            stem = "本題需要教材原圖；圖檔尚未接入，請先查看課本原題。"
    if fixed and fixed.get("verified_figure_only"):
        assets = list(fixed.get("figure_media") or [])
        if not assets:
            stem = fixed.get("missing_verified_figure_message") or stem
    fixed_graded = bool(fixed and fixed["mode"] == "graded")
    if fixed_graded:
        answer = fixed["answer"] if isinstance(fixed["answer"], dict) else str(fixed["answer"])  # multi_part: per-part keys
        input_type = str((fixed.get("answer_contract") or {}).get("answer_type") or input_type)
    ungraded = bool(fixed and fixed["mode"] == "ungraded") or (skill_id in UNGRADED_SELF_STUDY_SKILLS and not str(answer).strip())
    # A continuing row's stored answer was never checked against the example data it now shows: only a reviewed graded entry may grade it.
    # The B4 source rebuild stages textbook stems before their independently
    # reviewed answers. An explicit original-question request must not create
    # a graded wrong attempt just because that answer is still blank.
    b4_unanswered_source = (
        str(getattr(te, "source_curriculum", "") or "") == "vocational"
        and str(getattr(te, "source_volume", "") or "") == "數學B4"
        and not str(answer).strip()
    )
    from core.b4_reviewed_textbook_choice import resolve_reviewed_b4_choice

    b4_review_required, b4_choice = resolve_reviewed_b4_choice(te, stem)
    choice_fields: dict[str, Any] = {}
    if b4_choice is not None:
        stem = b4_choice["stem"]
        answer = b4_choice["correct_answer"]
        input_type = b4_choice["answer_type"]
        choice_fields = {
            "choices": b4_choice["choices"],
            "presentation_mode": input_type,
            "fixed_textbook_practice": "graded",
            "answer_contract": {
                "answer_type": input_type,
                "checker_key": b4_choice["checker_key"],
                "equivalence_type": b4_choice["equivalence_type"],
                "presentation_mode": input_type,
            },
        }
    no_verified_answer = b4_choice is None and (
        depends or b4_unanswered_source or b4_review_required
    ) and not fixed_graded
    ungraded = ungraded or no_verified_answer
    fixed_extra: dict[str, Any] = {}
    if fixed:
        fixed_extra = {"fixed_textbook_practice": fixed["mode"], "reference_solution": list(fixed.get("reference_solution") or []),
                       "practice_scaffold": list(fixed.get("practice_scaffold") or [])}
        if (fixed.get("junior_reviewed_original") is True and fixed.get("mode") == "ungraded"
                and getattr(te, "source_curriculum", None) == "junior_high"):
            fixed_extra["junior_reviewed_reference_only"] = True
        # Ungraded entries may request handwriting canvas (e.g. draw-a-scatter) without inventing a graded contract.
        preferred_input = str(fixed.get("answer_input_type") or (fixed.get("answer_contract") or {}).get("answer_type") or "").strip()
        if preferred_input and not fixed_graded:
            input_type = preferred_input
        if fixed_graded:
            fixed_extra["answer_contract"] = dict(fixed["answer_contract"])
            fixed_extra["presentation_mode"] = fixed.get("presentation_mode", "short_answer")
            if fixed.get("verified_figure_only") and fixed.get("choices"):
                fixed_extra["choices"] = list(fixed["choices"])
            if fixed.get("reviewed_practice_adaptation") is True:
                stem = fixed.get("practice_prompt_override") or stem
                appendix = fixed.get("practice_prompt_append") or ""
                if appendix:
                    stem += "\n" + appendix
                fixed_extra["reviewed_practice_adaptation"] = True
                reflection = fixed.get("practice_reflection_reference")
                if reflection:
                    fixed_extra["practice_reflection_reference"] = reflection
            if fixed.get("table_data"):
                fixed_extra["table_data"] = dict(fixed["table_data"])
                # The audited original image remains linked on the source;
                # only the fillable rendering is displayed in practice.
                assets = []
    # These tables came from trusted V3 rows whose Word extraction flattened the cells.
    from core.b4_textbook_display import reviewed_b4_table_display

    readonly_table = {}
    if b4_review_required or fixed:
        stem, readonly_table = reviewed_b4_table_display(skill_id, stem)
    if b4_stage_context and ungraded:
        return jsonify(error="B4_ORIGINAL_NOT_GRADABLE", message="本題目前無法判分。"), 409
    stage_context = b4_stage_context or {}
    data = {
        **stage_context,
        "question_text": stem,
        "new_question_text": stem,
        "correct_answer": answer,
        "answer": answer,
        "context_string": "",
        "answer_type": input_type,
        **({"check_mode": UNGRADED_SELF_STUDY_MODE, "grading_mode": UNGRADED_SELF_STUDY_MODE} if ungraded else {}),
        **({"ungraded_reason": "no_verified_answer"} if no_verified_answer else {}),
        **fixed_extra,
        **choice_fields,
        **({"table_data": readonly_table} if readonly_table else {}),
        "textbook_example_id": te.id,
        "question_id": te.id,
        "source_kind": "textbook_example",
        "question_source": "db_textbook_example",
        "source": "db_textbook_example",
        "image_assets": assets,
        "visual_backed": bool(assets),
        "metadata": {
            "textbook_example_id": te.id,
            "source_kind": "textbook_example",
            "source_description": getattr(te, "source_description", "") or "",
            **({"b4_verified_original_choices": True} if b4_choice is not None else {}),
            **({"b4_verified_original_written": True} if fixed_graded and fixed.get("b4_reviewed_original_written") is True else {}),
            **({"source_dependency": {k: dependency[k] for k in ("kind", "example_title", "example_id", "needs", "provenance")}}
               if depends else {}),
        },
    }
    session_data = _normalize_gencode_runtime_payload(dict(data), skill_id=skill_id)
    for k in ["image", "fig", "figure", "image_base64", "visuals"]:
        if k in session_data:
            del session_data[k]
    set_current(skill_id, session_data)
    stored = get_current()
    payload = _finalize_practice_question_api_fields(
        {
            **stage_context,
            "skill_id": skill_id,
            "question_uid": stored.get("question_uid", ""),
            "question_text_hash": stored.get("question_text_hash", ""),
            "question_text": stem,
            "new_question_text": stem,
            "correct_answer": "" if fixed_graded or b4_review_required else answer,  # reviewed answers stay server-side
            "answer": "" if fixed_graded or b4_review_required else answer,
            **choice_fields,
            **({"table_data": readonly_table} if readonly_table else {}),
            "context_string": "",
            "consecutive_correct": consecutive,
            "current_level": difficulty_level,
            "image_base64": "",
            "visual_aids": [],
            "image_assets": assets,
            "_verified_figure_only": bool(fixed and fixed.get("verified_figure_only")),
            "answer_type": input_type,
            "answer_input_type": input_type,
            "textbook_example_id": te.id,
            "question_id": te.id,
            "source": "db_textbook_example",
            "route_source": "db_textbook_example",
            "route_mode": "textbook_example",
            "route_reason": "no_generator_serve_textbook_example",
            **({"check_mode": UNGRADED_SELF_STUDY_MODE, "grading_mode": UNGRADED_SELF_STUDY_MODE, "graded": False} if ungraded else {}),
            **{k: v for k, v in fixed_extra.items() if k in ("fixed_textbook_practice", "practice_scaffold", "answer_contract", "presentation_mode",
                                  "reviewed_practice_adaptation", "practice_reflection_reference", "choices", "junior_reviewed_reference_only")},
            **({
                k: session_data[k]
                for k in ("table_data", "table_question", "ui_contract", "subquestions")
                if fixed.get("table_data") and k in session_data
            } if fixed else {}),
            "wrapper_loaded": False,
            "question_source": "db_textbook_example",
            "source_kind": "textbook_example",
            "visual_backed": bool(assets),
            "metadata": data["metadata"],
        },
        skill_id=skill_id,
    )
    current_app.logger.info(
        "[PRACTICE textbook_example] skill=%s example_id=%s image_assets=%s",
        skill_id,
        te.id,
        len(assets),
    )
    _log_get_next_question_response(payload)
    return jsonify(student_question_payload(payload, keyboard_source=data))


def _v3_runtime_contract_api_fields(data: dict[str, Any]) -> dict[str, Any]:
    """Expose V3 generator contract fields on practice API responses."""
    meta = data.get("metadata") if isinstance(data.get("metadata"), dict) else {}
    return {
        "presentation_mode": data.get("presentation_mode") or meta.get("presentation_mode"),
        "answer_type": data.get("answer_type") or meta.get("answer_type"),
        "problem_type_id": data.get("problem_type_id") or meta.get("problem_type_id"),
        "answer_contract": data.get("answer_contract", {}),
        "metadata": meta,
        "choices": data.get("choices", []),
        "choices_display": data.get("choices_display", data.get("choices", [])),
        "subquestions": data.get("subquestions", []),
        "table_data": data.get("table_data", {}),
        "table_question": data.get("table_question", {}),
        "semantic_answer": data.get("semantic_answer") or meta.get("semantic_answer"),
        "display_answer": data.get("display_answer"),
        "component_id": data.get("component_id") or meta.get("component_id"),
        "textbook_example_id": data.get("textbook_example_id") or meta.get("textbook_example_id"),
        "generator_key": data.get("generator_key") or data.get("component_id"),
        "source_kind": data.get("source_kind") or meta.get("source_kind"),
        "diagram_spec": data.get("diagram_spec") or meta.get("diagram_spec"),
        "reuse_textbook_image": bool(data.get("reuse_textbook_image")),
        "ui_contract": data.get("ui_contract") or (data.get("answer_contract") or {}).get("ui_contract", {}),
    }


def _log_get_next_question_response(payload: dict[str, Any]) -> None:
    stem = str(payload.get("question_text") or "")
    current_app.logger.info(
        "[PRACTICE get_next_question] question_text_preview=%s",
        preview_question_text(stem),
    )
    current_app.logger.info(
        "[PRACTICE get_next_question] response_fields includes question_text=%s new_question_text=%s",
        bool(payload.get("question_text")),
        bool(payload.get("new_question_text")),
    )


def _runtime_reload_skill_modules() -> bool:
    try:
        return bool(current_app.debug)
    except Exception:
        return False


def _prepare_skill_switch(skill_id: str) -> dict[str, Any]:
    """On cross-skill navigation, clear stale question display session keys."""
    info = clear_practice_display_state_for_skill_switch(skill_id)
    if info.get("did_clear"):
        current_app.logger.info(
            "[PRACTICE skill_switch] requested=%s previous_skill=%s previous_uid=%s cleared=%s",
            info.get("requested_skill_id"),
            info.get("previous_skill_id"),
            info.get("previous_question_uid"),
            info.get("cleared_keys"),
        )
    prune_practice_session()
    return info


def _log_practice_page_entry(skill_id: str, switch_info: dict[str, Any]) -> None:
    current_app.logger.info(
        "[PRACTICE page] frontend_requested_skill_id=%s session_skill_before=%s session_uid_before=%s",
        skill_id,
        switch_info.get("previous_skill_id"),
        switch_info.get("previous_question_uid"),
    )
    current_app.logger.info(
        "[PRACTICE page] session_skill_after=%s session_uid_after=%s cleared=%s",
        switch_info.get("current_skill_id_after"),
        switch_info.get("current_question_uid_after"),
        switch_info.get("cleared_keys"),
    )


def _build_attempt_context(
    user_answer: Any,
    current_question: dict[str, Any] | None,
    submission_meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    context = {
        "user_answer": user_answer,
        "current_question": current_question if isinstance(current_question, dict) else None,
    }
    if isinstance(current_question, dict):
        context["chapter_review_run_id"] = str(current_question.get("chapter_review_run_id") or "")
        context["chapter_review_type_key"] = str(current_question.get("chapter_review_type_key") or "")
    if isinstance(submission_meta, dict):
        context["handwriting_submission_id"] = str(submission_meta.get("handwriting_submission_id") or "")
        context["handwriting_image_sha256"] = str(submission_meta.get("handwriting_image_sha256") or "")
    return context


def _mistake_notebook_review_request(skill_id: str, problem_type: str, component_id: str | None):
    """Validate a review link before it can influence production generation."""
    raw_id = str(request.args.get("mistake_id") or "").strip()
    if not raw_id:
        session.pop("mistake_notebook_review", None)
        return None, None
    try:
        mistake_id = int(raw_id)
    except ValueError:
        return None, (jsonify({"error": "無效的錯題複習連結。"}), 400)
    entry = active_review_mistake(mistake_id=mistake_id, student_id=current_user.id)
    if entry is None:
        return None, (jsonify({"error": "找不到可複習的錯題。"}), 404)
    metadata = entry.generator_metadata if isinstance(entry.generator_metadata, dict) else {}
    expected_skill = str(entry.skill_id or "")
    expected_problem_type = str(entry.problem_type_id or metadata.get("problem_type_id") or metadata.get("problem_type") or "")
    expected_component_id = str(entry.component_id or metadata.get("component_id") or "")
    if skill_id != expected_skill or (expected_problem_type and problem_type and problem_type != expected_problem_type) or (
        expected_component_id and component_id and component_id != expected_component_id
    ):
        return None, (jsonify({"error": "錯題複習題型不符。"}), 403)
    return entry, None


def _is_incorrect_resubmit(stale: dict[str, Any] | None) -> bool:
    """An answered-but-incorrect standard item remains open for another attempt."""
    return bool(
        isinstance(stale, dict)
        and stale.get("duplicate_submission")
        and stale.get("correct") is False
    )


def _practice_type_rotation_pool(
    skill_id: str, mod: Any = None, *, chapter_review: bool = False
) -> dict[str, Any] | None:
    from core.practice_type_rotation import load_section_pool

    if chapter_review and skill_id.startswith("vh_數學B4_"):
        from core.b4_practice_policy import (
            B4_REFERENCE_ONLY_SKILLS, b4_staged_originals, b4_staged_route, b4_staged_types,
        )

        if skill_id in B4_REFERENCE_ONLY_SKILLS:
            return None
        from core.b4_curriculum_variants import is_variant

        mastery_types = b4_staged_types(skill_id)
        if mastery_types:
            specs = []
            originals = b4_staged_originals(skill_id)
            for mastery in mastery_types:
                if mastery in originals and not is_variant(skill_id, mastery):
                    ids = [f"original:{row_id}" for row_id in originals[mastery][1]]
                else:
                    _, components = b4_staged_route(skill_id, mastery)
                    ids = list(components) or [f"runtime:{mastery}"]
                specs.extend({"component_id": cid, "problem_type_id": mastery} for cid in ids)
            return load_section_pool(skill_id, specs=specs)
    if chapter_review and is_b4_chapter2_phase6c1_deterministic_skill(skill_id):
        return load_section_pool(skill_id, specs=chap2_problem_type_specs(skill_id))
    module = mod if mod is not None else get_skill(skill_id)
    if module is None:
        return None
    try:
        return load_section_pool(skill_id, module=module)
    except Exception:
        current_app.logger.exception("[PRACTICE type_rotation] pool build failed skill_id=%s", skill_id)
        return None


def _practice_type_rotation_next(
    skill_id: str, mod: Any, run: dict[str, Any] | None = None
) -> dict[str, Any] | None:
    """Pick the next (type, component) for the section.

    ``None`` when any component lacks reliable type metadata; the caller then keeps
    the per-component curriculum_sequence instead of guessing type identity.
    With a chapter review ``run`` the type statuses come from the run's persisted
    attempts; the cookie state only keeps the current round order.
    """
    from core import practice_type_rotation as ptr

    pool = _practice_type_rotation_pool(skill_id, mod, chapter_review=run is not None)
    if not pool or not pool["types"] or not pool["reliable"]:
        return None
    types = pool["types"]
    if run is not None:
        from core.chapter_review_run import section_statuses

        statuses = section_statuses(run["statuses"], skill_id, types)
        state = session.get(ptr.SESSION_KEY)
        if (
            ptr.matches(state, skill_id, types)
            and state.get("run") == run["run_id"]
            and len(str(state.get("st", ""))) == len(types)
        ):
            ptr.apply_statuses(state, types, statuses)
        else:
            state = ptr.restore_state(skill_id, types, statuses, seed=f"{run['run_id']}:{skill_id}")
            state["run"] = run["run_id"]
        pick = ptr.next_pick(state, types)
        if pick is None:
            return None
    else:
        state = ptr.ensure_state(session.get(ptr.SESSION_KEY), skill_id, types)
        # B1: prefer DB mastery so mastered types are not re-served as advancement work.
        try:
            from core.practice_type_mastery import (
                is_b1_type_mastery_skill,
                normalize_type_id,
                rotation_status_map,
            )
            from flask_login import current_user

            if (
                is_b1_type_mastery_skill(skill_id)
                and getattr(current_user, "is_authenticated", False)
                and getattr(current_user, "id", None)
            ):
                db_statuses = rotation_status_map(int(current_user.id), skill_id)
                if db_statuses:
                    mapped = {}
                    for key in types:
                        mapped[key] = db_statuses.get(
                            normalize_type_id(key),
                            db_statuses.get(key, ptr.STATUS_UNSEEN),
                        )
                    ptr.apply_statuses(state, types, mapped)
                    if not state.get("q"):
                        # Rebuild queue from remaining non-passed types.
                        state = ptr.restore_state(
                            skill_id,
                            types,
                            mapped,
                            seed=f"b1-mastery:{current_user.id}:{skill_id}",
                        )
        except Exception:
            current_app.logger.exception(
                "[PRACTICE type_rotation] B1 mastery sync failed skill_id=%s", skill_id
            )
        pick = ptr.next_pick(state, types)
        if pick is None:
            # Do not wipe mastery-backed statuses. When every type is passed
            # (skill complete), open a review cycle over all types; otherwise
            # rebuild from remaining non-passed types only.
            try:
                from core.practice_type_mastery import (
                    is_b1_type_mastery_skill,
                    normalize_type_id,
                    rotation_status_map,
                )
                from flask_login import current_user

                if (
                    is_b1_type_mastery_skill(skill_id)
                    and getattr(current_user, "is_authenticated", False)
                    and getattr(current_user, "id", None)
                ):
                    db_statuses = rotation_status_map(int(current_user.id), skill_id)
                    mapped = {}
                    for key in types:
                        mapped[key] = db_statuses.get(
                            normalize_type_id(key),
                            db_statuses.get(key, ptr.STATUS_UNSEEN),
                        )
                    remaining = [
                        k
                        for k, st in mapped.items()
                        if st != ptr.STATUS_PASSED
                    ]
                    if remaining:
                        state = ptr.restore_state(
                            skill_id,
                            types,
                            mapped,
                            seed=f"b1-mastery-remain:{current_user.id}:{skill_id}",
                        )
                    else:
                        # Review cycle after full mastery — all types eligible.
                        state = ptr.new_state(skill_id, types)
                else:
                    state = ptr.new_state(skill_id, types)
            except Exception:
                current_app.logger.exception(
                    "[PRACTICE type_rotation] mastery-aware reset failed skill_id=%s",
                    skill_id,
                )
                state = ptr.new_state(skill_id, types)
            pick = ptr.next_pick(state, types)
    session[ptr.SESSION_KEY] = state
    session.modified = True
    if pick is None:
        return None
    pick["candidate_count"] = len(types[pick["type_key"]])
    pick.update(ptr.summarize(state, types))
    if run is not None:
        pick["chapter_review"] = _chapter_review_snapshot(run)
    current_app.logger.info(
        "[PRACTICE type_rotation] skill_id=%s round=%s type_key=%s component_id=%s total_types=%s",
        skill_id,
        pick["round"],
        pick["type_key"],
        pick["component_id"],
        pick["total_types"],
    )
    return pick


def _practice_type_rotation_register(
    skill_id: str, mod: Any, question_uid: str, type_key: str, *, chapter_review: bool = False
) -> None:
    from core import practice_type_rotation as ptr

    state = session.get(ptr.SESSION_KEY)
    pool = _practice_type_rotation_pool(skill_id, mod, chapter_review=chapter_review)
    if not question_uid or not pool or not ptr.matches(state, skill_id, pool["types"]):
        return
    ptr.register_served_question(state, pool["types"], question_uid, type_key)
    session[ptr.SESSION_KEY] = state
    session.modified = True


def _practice_chapter_scope(skill_id: str) -> tuple[Any, list[Any]]:
    """``(anchor_row, rows_of_the_same_chapter)``; ``(None, [])`` without curriculum rows."""
    try:
        anchors = db.session.query(SkillCurriculum).filter_by(skill_id=skill_id).all()
        if not anchors:
            return None, []
        preferred = session.get("current_curriculum")
        anchor = next((a for a in anchors if a.curriculum == preferred), anchors[0])
        rows = db.session.query(SkillCurriculum).filter_by(
            curriculum=anchor.curriculum, volume=anchor.volume, chapter=anchor.chapter
        ).all()
        return anchor, rows
    except Exception:
        current_app.logger.exception("[PRACTICE type_rotation] chapter scope lookup failed skill_id=%s", skill_id)
        return None, []


def _practice_type_rotation_section_available(skill_id: str, *, chapter_review: bool = False) -> bool:
    pool = _practice_type_rotation_pool(skill_id, chapter_review=chapter_review)
    return bool(pool and pool["types"] and pool["reliable"])


@practice_bp.app_context_processor
def inject_chapter_self_practice_readiness():
    def chapter_self_practice_ready(curriculum, volume, chapter):
        from core.chapter_self_practice_legacy import read_chapter
        if curriculum == "junior_high":
            from core.junior_kangxuan_11_runtime import worksheet_scope
            return bool(worksheet_scope(volume, chapter)[1])
        if curriculum == "general":
            from core.general_high_practice_policy import general_high_chapter_preview
            return bool(general_high_chapter_preview(volume, chapter))
        return curriculum == "vocational" and (volume == "數學B4" or bool(read_chapter(volume, chapter)))
    def junior_section_self_practice_ready(curriculum, volume, chapter, section):
        if curriculum != "junior_high":
            return False
        from core.junior_kangxuan_11_runtime import worksheet_scope
        return bool(worksheet_scope(volume, chapter, section)[1])
    return {"chapter_self_practice_ready": chapter_self_practice_ready,
            "junior_section_self_practice_ready": junior_section_self_practice_ready,
            "adaptive_pilot_enabled": _pilot.enabled,
            "adaptive_chapter1_enabled": __import__("core.adaptive_chapter_runtime",fromlist=["enabled"]).enabled}


@practice_bp.get("/chapter-self-practice-image")
@login_required
def chapter_self_practice_image():
    from core.chapter_self_practice_legacy import bank_directory, read_chapter, read_chapter_exams
    volume, chapter = request.args.get("volume", ""), request.args.get("chapter", "")
    item = request.args.get("item", type=int)
    if current_app.config.get("CHAPTER_GENERATED_ASSESSMENT") and item is not None and item < 1000:
        abort(404)
    source_rows = read_chapter(volume, chapter) if item is not None and item < 1000 else (read_chapter_exams(volume, chapter) or [])
    row = next((r for r in source_rows if -r.id == item), None)
    if row is None:
        abort(404)
    return send_from_directory(bank_directory(), row.reviewed_image, mimetype="image/png", conditional=True)


@practice_bp.route("/chapter-self-practice", methods=["GET", "POST"])
@login_required
def chapter_self_practice():
    """A fixed source-ordered worksheet, with feedback but no grading records."""
    from core.b4_reviewed_textbook_choice import resolve_reviewed_b4_choice, reviewed_choice_set_matches
    from core.b4_textbook_catalog import active_b4_textbook_ids
    from core.chapter_self_practice import build_chapter_plan
    from core.chapter_assessment_generators import build_variant, legacy_source_by_number, variant_signature
    from core.checkers.math_input_normalization import parse_exact_number
    from core.gencode.v3_presentation_inference import split_question_stem_and_abcd_choices
    from core.question_image_assets import list_student_image_assets_from_notes
    from core.textbook_source_dependency import (
        compose_practice_stem, merge_image_assets, resolve_for_model_row, standalone_blocked,
    )
    from models import TextbookExample

    volume = request.args.get("volume", "")
    chapter = request.args.get("chapter", "")
    from core.general_high_practice_policy import general_high_chapter_preview

    from core.junior_kangxuan_11_runtime import worksheet_scope
    section, junior_slots = worksheet_scope(volume, chapter, request.args.get("section"))
    if junior_slots:
        return _junior_11_chapter_worksheet(volume, chapter, junior_slots, section)
    general_unit = general_high_chapter_preview(volume, chapter)
    if general_unit:
        return _general_high_chapter_worksheet(general_unit)
    if volume not in {"數學B1", "數學B2", "數學B3", "數學B4"} or not re.match(
        r"^(?:第\s*)?[1-4](?=\s|章|$)", chapter
    ):
        return "找不到本章", 404
    is_b4 = volume == "數學B4"
    from core.chapter_self_practice_legacy import read_chapter, read_chapter_exams

    legacy_originals = [] if is_b4 else read_chapter(volume, chapter)
    shared_page = bool(current_app.config.get("CHAPTER_GENERATED_ASSESSMENT"))
    if not is_b4 and not legacy_originals and not shared_page:
        return redirect(url_for("practice.adaptive_practice_page", mode="single", skill_ids=chapter,
                                curriculum="vocational", volume=volume))
    active = active_b4_textbook_ids(db.session) if is_b4 and not is_guest_demo() else None
    rows = TextbookExample.query.filter(
        TextbookExample.source_curriculum == "vocational", TextbookExample.source_volume == volume,
        TextbookExample.problem_type.in_(("self_assessment", "exam_practice")),
    ).all()
    legacy_rows = rows
    exam_slots = {}
    if legacy_originals:
        verified_exams = read_chapter_exams(volume, chapter)
        rows = [*legacy_originals, *(verified_exams if verified_exams is not None
                                      else [r for r in rows if r.problem_type == "exam_practice"])]
    skill_chapters: dict[str, set[str]] = {}
    for skill in SkillCurriculum.query.filter_by(curriculum="vocational", volume=volume).all():
        skill_chapters.setdefault(skill.skill_id, set()).add(skill.chapter)
    exam_chapters = {sid: next(iter(chapters)) for sid, chapters in skill_chapters.items() if len(chapters) == 1}
    plan = build_chapter_plan(rows, volume=volume, chapter=chapter, active_b4_ids=active,
                              exam_chapter_by_skill=exam_chapters)
    if shared_page:
        from dataclasses import replace
        from core.chapter_assessment_generators import resolve_exam_slots

        exam_slots = resolve_exam_slots(plan.questions, legacy_rows, volume)
        plan = replace(plan, questions=tuple(
            q for q in plan.questions if q.source == "textbook" or q.row.id in exam_slots
        ))
    pos = min(max(request.args.get("item", default=1, type=int), 1), max(1, plan.total))
    question = plan.questions[pos - 1] if plan.total else None
    from core.practice_breadcrumbs import chapter_breadcrumbs

    context = dict(volume=volume, chapter=chapter, total=plan.total, pos=pos,
                   source_label=question.label if question else "", notices=[], submitted=[],
                   practice_crumbs=chapter_breadcrumbs("vocational", volume, chapter, pos))
    if not any(q.source == "textbook" for q in plan.questions):
        context["notices"].append("本章尚無已核對的課本自我評量原題。")
    if plan.missing_textbook_numbers or plan.ambiguous_textbook_numbers:
        missing = sorted(set(plan.missing_textbook_numbers + plan.ambiguous_textbook_numbers))
        context["notices"].append("課本待補或待核對題號：" + "、".join(map(str, missing)))
    if not question:
        return render_template("chapter_self_practice.html", **context), 404
    row = question.row
    if shared_page:
        from secrets import token_hex
        from core.chapter_self_practice import _chapter

        chapter_key = f"{volume[-2:]}-{_chapter(chapter)}"
        rounds = dict(session.get("chapter_assessment_rounds") or {})
        current_url = url_for("practice.chapter_self_practice", volume=volume, chapter=chapter, item=pos)
        renew = request.method == "POST" and request.form.get("action") == "regenerate"
        if request.method == "POST" and not renew:
            return redirect(current_url, code=303)
        if not rounds.get(chapter_key):
            rounds[chapter_key] = token_hex(12)
            session["chapter_assessment_rounds"] = rounds
        slot, equivalent = exam_slots.get(row.id, (None, False)) if question.source == "exam" else (None, False)
        if question.source == "textbook" and not is_b4 and not getattr(row, "assessment", None):
            row = legacy_source_by_number(row, legacy_rows) or row
        if question.source == "textbook" or slot:
            revisions = dict(session.get("chapter_assessment_revisions") or {})
            # One printable character per position keeps the signed session compact.
            counters = (revisions.get(chapter_key) or "").ljust(plan.total, "0")
            alphabet = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
            revision = alphabet.index(counters[pos - 1])
            seed_args = dict(round_id=rounds[chapter_key], key=chapter_key, position=pos)
            prepared = build_variant(row, **seed_args, revision=revision, slot=slot)
            if renew:
                signature = variant_signature(prepared, ignore_choice_order=question.source == "exam")
                for offset in range(1, 9):
                    attempted = (revision + offset) % len(alphabet)
                    candidate = build_variant(row, **seed_args, revision=attempted, slot=slot)
                    if candidate and variant_signature(
                        candidate, ignore_choice_order=question.source == "exam",
                    ) != signature:
                        revisions[chapter_key] = counters[:pos - 1] + alphabet[attempted] + counters[pos:]
                        session["chapter_assessment_revisions"] = revisions
                        return redirect(current_url, code=303)
                context["renew_notice"] = "目前沒有不同版本，保留這一題。"
            context["assessment_can_regenerate"] = bool(prepared)
            label = (
                "評量變題" if question.source == "textbook" else
                f"評量變題｜{'參考' if equivalent else '同技能'} {question.label}"
            )
        return _render_chapter_practice_index(context, prepared, label)
    if getattr(row, "reviewed_image", None):
        feedback = solution = None
        # The teacher answer stays server-side until the student requests it.
        if request.method == "POST" and request.form.get("row") == str(row.id):
            choice = request.form.get("answer", "")
            context["submitted"] = [choice]
            if request.form.get("action") == "reference":
                solution = "參考答案：" + row.correct_answer
                if row.reference_solution:
                    solution += "\n" + row.reference_solution
            elif choice not in {"A", "B", "C", "D"}:
                feedback = "請先作答。"
            else:
                feedback = "答對了！" if choice == row.correct_answer else "還不對，可以再試一次。"
        image = url_for("practice.chapter_self_practice_image", volume=volume, chapter=chapter, item=-row.id)
        prior = row.context_number
        prior_image = url_for("practice.chapter_self_practice_image", volume=volume, chapter=chapter,
                              item=prior) if prior else None
        return render_template("chapter_self_practice.html", **context, row_id=row.id,
                               stem=row.problem_text, original_image=image, prior_image=prior_image,
                               choices=[{"key": key, "text": ""} for key in "ABCD"],
                               can_check=True, feedback=feedback, solution=solution)
    dependency = resolve_for_model_row(row)
    if not _textbook_choice_allowed(row.skill_id, row.id) or standalone_blocked(dependency):
        return render_template("chapter_self_practice.html", **context, unavailable=True)
    raw_stem = compose_practice_stem(dependency, row.problem_text)
    review_required, reviewed = resolve_reviewed_b4_choice(row, raw_stem)
    stem, choices, _ = split_question_stem_and_abcd_choices(raw_stem)
    correct = None
    multi = False
    can_check = False
    if reviewed:
        stem, choices = reviewed["stem"], reviewed["choices"]
        correct = reviewed["correct_answer"]
        multi = reviewed["answer_type"] == "multi_choice"
        can_check = True
    elif not review_required and not is_b4:
        raw_correct = str(row.correct_answer or "").strip()
        marker = re.fullmatch(r"[（(]?\s*([A-D])\s*[）)]?", raw_correct, re.I)
        if marker and choices and any(c.get("key") == marker[1].upper() for c in choices):
            correct, can_check = marker[1].upper(), True
        elif not choices and raw_correct and parse_exact_number(raw_correct) is not None:
            correct, can_check = raw_correct, True

    assets = merge_image_assets(list_student_image_assets_from_notes(row.notes), dependency)
    feedback = None
    solution = None
    if request.method == "POST" and request.form.get("row") == str(row.id):
        if request.form.get("action") == "reference":
            solution = str(row.detailed_solution or "").strip() or None
            if not solution and correct is not None:
                solution = "參考答案：" + str(correct)
            if not solution:
                feedback = "本題尚無已核對的參考解法。"
        elif can_check:
            submitted = request.form.getlist("answer")
            context["submitted"] = submitted
            if multi and submitted:
                okay = reviewed_choice_set_matches(",".join(submitted), correct)
            elif not multi and len(submitted) == 1 and submitted[0].strip():
                if choices:
                    okay = submitted[0] == correct
                else:
                    okay = parse_exact_number(submitted[0]) == parse_exact_number(correct)
            else:
                okay = None
            feedback = "請先作答。" if okay is None else ("答對了！" if okay else "還不對，可以再試一次。")

    return render_template("chapter_self_practice.html", **context, row_id=row.id,
                           stem=stem or raw_stem, assets=assets, choices=choices,
                           multi=multi, can_check=can_check, feedback=feedback, solution=solution)


def _junior_11_chapter_worksheet(volume, chapter, slots, section):
    from secrets import randbits
    from core.junior_kangxuan_11_runtime import variant,drawing_study_label
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    from core.question_image_assets import list_student_image_assets_from_notes
    from models import TextbookExample

    pos = min(max(request.args.get("item", 1, type=int),1),len(slots))
    slot = slots[pos-1]
    here = url_for("practice.chapter_self_practice",volume=volume,chapter=chapter,item=pos,section=section)
    if section is None:
        from core.junior_workbook_catalog import chapter_revision
        session_key = "junior_workbook_seeds_" + chapter_revision(slots)
        key = slot["source_anchor_id"]
    else:
        session_key = "junior_worksheet_seeds_" + section.split()[0]
        key = str(pos)
    seeds = dict(session.get(session_key) or {})
    generated_drawing = bool(not slot["graded"] and str(slot.get("operation") or "").startswith("junior_kx_1down_61_src")
                             and drawing_study_label(slot["skill_id"],slot["operation"]))
    if request.method=="POST":
        if (slot["graded"] or generated_drawing) and request.form.get("action")=="regenerate":
            old = variant(slot,seeds[key],allow_drawing_study=generated_drawing) if key in seeds else None
            for _ in range(8):
                candidate_seed = randbits(32)
                if old is None or variant(slot,candidate_seed,allow_drawing_study=generated_drawing) != old:
                    seeds[key]=candidate_seed
                    session[session_key]=seeds
                    break
        return redirect(here,code=303)
    context=dict(volume=volume,chapter=chapter,pos=pos,total=len(slots),curriculum="junior_high",section=section,assessment_can_regenerate=slot["graded"] or generated_drawing)
    if slot["graded"] or generated_drawing:
        if key not in seeds:
            seeds[key]=randbits(32)
            session[session_key]=seeds
        generated=variant(slot,seeds[key],allow_drawing_study=generated_drawing)
        generated["records_skill_mastery"]=False
        if generated_drawing:generated["fixed_textbook_practice"]="ungraded"
        return _render_chapter_practice_index(context,(slot["skill_id"],generated),"作圖練習｜不自動評分" if generated_drawing else "評量變題")
    row=db.session.get(TextbookExample,slot["textbook_example_id"])
    reference=entry_for_junior_reviewed_row(row)
    if not reference:
        return _render_chapter_practice_index(context,None,"教材原題")
    data=dict(question_text=row.problem_text,image_assets=list_student_image_assets_from_notes(row.notes),
              answer_type="text",correct_answer="",graded=False,check_mode=UNGRADED_SELF_STUDY_MODE,
              fixed_textbook_practice="ungraded",handwriting_allowed=True,
              reference_solution=reference["reference_solution"],textbook_example_id=row.id)
    return _render_chapter_practice_index(context,(slot["skill_id"],data),"教材原題｜不自動評分")


def _general_high_chapter_worksheet(unit):
    from hashlib import sha256
    from importlib import import_module
    from secrets import token_hex
    from core.chapter_assessment_generators import variant_signature
    from core.general_high_practice_policy import checked_general_high_worksheet

    try:
        slots = checked_general_high_worksheet(unit)
    except (ValueError, LookupError):
        current_app.logger.exception("General-high worksheet catalog failed validation")
        return "本章習作來源或對照有變動，暫不開放。", 503
    total = len(slots)
    if not total:
        abort(404)
    pos = min(max(request.args.get("item", default=1, type=int), 1), total)
    slot = slots[pos - 1]
    skill = slot["skill"]
    component = f"src_{slot['example']}"
    volume, chapter = unit["volume"], unit["unit"]
    here = url_for("practice.chapter_self_practice", volume=volume, chapter=chapter, item=pos)
    context = dict(volume=volume, chapter=chapter, pos=pos, total=total, curriculum="general")
    if unit.get("isolated_math3a_u02_candidate") is True:
        context["isolated_math3a_u02_candidate"] = True
    if slot.get("reference_only"):
        from models import TextbookExample
        from core.question_image_assets import list_student_image_assets_from_notes
        from core.textbook_source_dependency import (
            compose_practice_stem, merge_image_assets, resolve_for_model_row, standalone_blocked,
        )

        if request.method == "POST":
            return redirect(here, code=303)
        source = db.session.get(TextbookExample, slot["example"])
        dependency = resolve_for_model_row(source)
        if standalone_blocked(dependency):
            return _render_chapter_practice_index(context, None, "教材原題")
        question = compose_practice_stem(dependency, source.problem_text)
        if unit["volume"] == "數學2" and source.id == 1560:
            question = question.replace("*k*", r"\(k\)")
        assets = merge_image_assets(list_student_image_assets_from_notes(source.notes), dependency)
        from core.fixed_textbook_practice import (
            math2_preview_reference_for_row, math2_verified_scatter_original_for_chapter,
        )

        if exact := math2_verified_scatter_original_for_chapter(source):
            gradable = exact["mode"] == "graded"
            return _render_chapter_practice_index(context, (skill, {
                "question_text": exact.get("practice_prompt_override", question) if gradable else exact["missing_verified_figure_message"],
                "textbook_example_id": source.id,
                "image_assets": exact["figure_media"],
                "_verified_figure_only": True,
                "answer_type": exact["answer_contract"]["answer_type"] if gradable else "text",
                "answer_contract": exact["answer_contract"] if gradable else {},
                "presentation_mode": exact["presentation_mode"] if gradable else "short_answer",
                "choices": exact.get("choices", []) if gradable else [],
                "correct_answer": exact["answer"] if gradable else "",
                "fixed_textbook_practice": exact["mode"],
                "graded": gradable,
                **({"check_mode": UNGRADED_SELF_STUDY_MODE} if not gradable else {}),
                "chapter_reference_solution": exact.get("reference_solution", []),
            }), "教材原題｜固定題" if gradable else "教材原題｜不自動評分")

        reference = math2_preview_reference_for_row(source) or {}
        steps = reference.get("reference_solution") or source.detailed_solution or ""
        if slot["reference_only"] == "late_unit_textbook_review_only":
            # Chapter policy separately verifies every primary/alias stem against the
            # source manifest; alias parts never consume a second chapter position.
            if slot.get("aliases"):
                stems = [source.problem_text]
                for alias in slot["aliases"]:
                    part = db.session.get(TextbookExample, alias["example"])
                    stems.append(part.problem_text)
                    assets = assets + list_student_image_assets_from_notes(part.notes)
                question = "\n".join(f"({i}) {stem}" for i, stem in enumerate(stems, 1))
                if slot.get("group_prompt"):
                    question = slot["group_prompt"] + "\n" + question
            from core.math2_late_chapter_figures import chapter_source_figure

            figure = chapter_source_figure(source, pos)
            if figure:
                assets = figure["image_assets"]
                if figure.get("aligned_prompt"):
                    question = figure["aligned_prompt"]
            if (slot.get("requires_source_image") or source.id == 1618) and not assets:
                question = "本題需要教材原圖；圖檔尚未接入，請先查看課本原題。"
            from core.math2_verified_solutions import verified_chapter_steps

            aligned_prompt = figure.get("aligned_prompt") if figure else None
            checked_steps = verified_chapter_steps(source, displayed_stem=aligned_prompt)
            if slot.get("aliases"):
                merged_steps = [f"(1) {line}" for line in checked_steps]
                for i, alias in enumerate(slot["aliases"], 2):
                    part = db.session.get(TextbookExample, alias["example"])
                    merged_steps.extend(f"({i}) {line}" for line in verified_chapter_steps(part))
                checked_steps = merged_steps
            if checked_steps:
                steps = checked_steps
            elif aligned_prompt or not str(steps).strip() or str(steps).strip() in {"-", "無", "0", "略", "解略", "詳解略"}:
                steps = "本題尚無已核對的參考解法，請參閱課本或請教老師。"
        if slot["reference_only"] == "fixed_statement_no_verified_variant" and source.id == 12491:
            steps = "過圓上一點的直線不一定是切線；在該點與半徑垂直的直線才是切線。"
        return _render_chapter_practice_index(context, (skill, {
            "question_text": question,
            "new_question_text": question,
            "textbook_example_id": source.id,
            "image_assets": assets,
            "answer_type": "text",
            "correct_answer": "",
            "graded": False,
            "check_mode": UNGRADED_SELF_STUDY_MODE,
            "reference_solution": steps,
            "math2_grouped_statements": bool(slot.get("group_prompt")),
        }), "教材原題｜不自動評分")

    fixed_tiling = volume == "數學2" and skill == "gh_CountingPrinciples" and slot["example"] == 12773
    if fixed_tiling and request.method == "POST":
        return redirect(here, code=303)
    key = f"gh:{volume}:{chapter}"
    rounds = dict(session.get("chapter_assessment_rounds") or {})
    if key not in rounds:
        rounds[key] = token_hex(12)
        session["chapter_assessment_rounds"] = rounds
    alphabet = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    revisions = dict(session.get("chapter_assessment_revisions") or {})
    counters = (revisions.get(key) or "").ljust(total, "0")
    previous = alphabet.index(counters[pos - 1])
    generator_skill = slot.get("generator_skill", skill) if unit.get("chapter_only") else skill
    isolated_u02 = unit.get("isolated_math3a_u02_candidate") is True
    isolated_u03 = unit.get("isolated_math3a_u03_candidate") is True
    isolated_u04 = unit.get("isolated_math3a_u04_candidate") is True
    isolated_u05 = unit.get("isolated_math3a_u05_candidate") is True
    isolated_u06 = unit.get("isolated_math3a_u06_candidate") is True
    isolated_u07 = unit.get("isolated_math3a_u07_candidate") is True
    isolated_u10 = unit.get("isolated_math3a_u10_candidate") is True
    isolated_u09 = unit.get("isolated_math3a_u09_candidate") is True
    isolated_u08 = unit.get("isolated_math3a_u08_candidate") is True
    isolated_m4a_u01 = unit.get("isolated_math4a_u01_candidate") is True
    isolated_m4a_u02 = unit.get("isolated_math4a_u02_candidate") is True
    isolated_m4a_u03 = unit.get("isolated_math4a_u03_candidate") is True
    isolated_m4a_u04 = unit.get("isolated_math4a_u04_candidate") is True
    isolated_m4a_u05 = unit.get("isolated_math4a_u05_candidate") is True
    isolated_m4a_u06 = unit.get("isolated_math4a_u06_candidate") is True
    isolated_m4a_u07 = unit.get("isolated_math4a_u07_candidate") is True
    isolated_m4a_u08 = unit.get("isolated_math4a_u08_candidate") is True
    isolated_m4a_u09 = unit.get("isolated_math4a_u09_candidate") is True
    isolated_m4a_u10 = unit.get("isolated_math4a_u10_candidate") is True
    isolated_elective_a1_u01 = unit.get("isolated_elective_a1_u01_candidate") is True
    isolated_elective_a1_u02 = unit.get("isolated_elective_a1_u02_candidate") is True
    isolated_elective_a1_u03 = unit.get("isolated_elective_a1_u03_candidate") is True
    isolated_elective_a1_u04 = unit.get("isolated_elective_a1_u04_candidate") is True
    isolated_elective_a1_u05 = unit.get("isolated_elective_a1_u05_candidate") is True
    isolated_elective_a1_u06 = unit.get("isolated_elective_a1_u06_candidate") is True
    isolated_elective_a2_u01 = unit.get("isolated_elective_a2_u01_candidate") is True
    isolated_elective_a2_u02 = unit.get("isolated_elective_a2_u02_candidate") is True
    isolated_elective_a2_u03 = unit.get("isolated_elective_a2_u03_candidate") is True
    isolated_elective_a2_u04 = unit.get("isolated_elective_a2_u04_candidate") is True
    isolated_elective_a2_u05 = unit.get("isolated_elective_a2_u05_candidate") is True
    isolated_elective_a2_u06 = unit.get("isolated_elective_a2_u06_candidate") is True
    isolated_elective_a2_u07 = unit.get("isolated_elective_a2_u07_candidate") is True
    module = None if (isolated_u02 or isolated_u03 or isolated_u04 or isolated_u05 or isolated_u06 or isolated_u07 or isolated_u08 or isolated_u09 or isolated_u10 or isolated_m4a_u01 or isolated_m4a_u02 or isolated_m4a_u03 or isolated_m4a_u04 or isolated_m4a_u05 or isolated_m4a_u06 or isolated_m4a_u07 or isolated_m4a_u08 or isolated_m4a_u09 or isolated_m4a_u10 or isolated_elective_a1_u01 or isolated_elective_a1_u02 or isolated_elective_a1_u03 or isolated_elective_a1_u04 or isolated_elective_a1_u05 or isolated_elective_a1_u06 or isolated_elective_a2_u01 or isolated_elective_a2_u02 or isolated_elective_a2_u03 or isolated_elective_a2_u04 or isolated_elective_a2_u05 or isolated_elective_a2_u06 or isolated_elective_a2_u07) else import_module(f"skills.{generator_skill}")

    def generate(revision):
        token = f"{rounds[key]}:{key}:{pos}:{revision}".encode()
        seed = int.from_bytes(sha256(token).digest()[:4], "big")
        if slot.get("late_math2_assessment"):
            from core.math2_late_chapter_v3 import generate_assessment
            return skill, generate_assessment(slot, seed)
        if isolated_m4a_u01:
            from core.math4a_u01_candidate_runtime import generate as generate_m4a_u01
            return skill, generate_m4a_u01(skill, component, seed, operation=slot["type"])
        if isolated_m4a_u02:
            from core.math4a_u02_candidate_runtime import generate as generate_m4a_u02
            return skill, generate_m4a_u02(skill, component, seed, operation=slot["type"])
        if isolated_m4a_u03:
            from core.math4a_u03_candidate_runtime import generate as generate_m4a_u03
            return skill, generate_m4a_u03(skill, component, seed, operation=slot["type"])
        if isolated_m4a_u04:
            from core.math4a_u04_candidate_runtime import generate as generate_m4a_u04
            return skill, generate_m4a_u04(skill, component, seed, operation=slot["type"])
        if isolated_m4a_u05:
            from core.math4a_u05_candidate_runtime import generate as generate_m4a_u05
            return skill, generate_m4a_u05(skill, component, seed, operation=slot["type"])
        if isolated_m4a_u06:
            from core.math4a_u06_candidate_runtime import generate as generate_m4a_u06
            return skill, generate_m4a_u06(skill, component, seed, operation=slot["type"])
        if isolated_m4a_u07:
            from core.math4a_u07_candidate_runtime import generate as generate_m4a_u07
            return skill, generate_m4a_u07(skill, component, seed, operation=slot["type"])
        if isolated_m4a_u08:
            from core.math4a_u08_candidate_runtime import generate as generate_m4a_u08
            return skill, generate_m4a_u08(skill, component, seed, operation=slot["type"])
        if isolated_m4a_u09:
            from core.math4a_u09_candidate_runtime import generate as generate_m4a_u09
            return skill, generate_m4a_u09(skill, component, seed, operation=slot["type"])
        if isolated_m4a_u10:
            from core.math4a_u10_candidate_runtime import generate as generate_m4a_u10
            return skill, generate_m4a_u10(skill, component, seed, operation=slot["type"])
        if isolated_elective_a1_u01:
            from core.elective_a1_u01_candidate_runtime import generate as generate_elective_a1_u01
            return skill, generate_elective_a1_u01(skill, component, seed, operation=slot["type"])
        if isolated_elective_a1_u02:
            from core.elective_a1_u02_candidate_runtime import generate as generate_elective_a1_u02
            return skill, generate_elective_a1_u02(skill, component, seed, operation=slot["type"])
        if isolated_elective_a1_u03:
            from core.elective_a1_u03_candidate_runtime import generate as generate_elective_a1_u03
            return skill, generate_elective_a1_u03(skill, component, seed, operation=slot["type"])
        if isolated_elective_a1_u04:
            from core.elective_a1_u04_candidate_runtime import generate as generate_elective_a1_u04
            return skill, generate_elective_a1_u04(skill, component, seed, operation=slot["type"])
        if isolated_elective_a1_u05:
            from core.elective_a1_u05_candidate_runtime import generate as generate_elective_a1_u05
            return skill, generate_elective_a1_u05(skill, component, seed, operation=slot["type"])
        if isolated_elective_a1_u06:
            from core.elective_a1_u06_candidate_runtime import generate as generate_elective_a1_u06
            return skill, generate_elective_a1_u06(skill, component, seed, operation=slot["type"])
        if isolated_elective_a2_u01:
            from core.elective_a2_u01_candidate_runtime import generate as generate_elective_a2_u01
            return skill, generate_elective_a2_u01(skill, component, seed, operation=slot["type"])
        if isolated_elective_a2_u02:
            from core.elective_a2_u02_candidate_runtime import generate as generate_elective_a2_u02
            return skill, generate_elective_a2_u02(skill, component, seed, operation=slot["type"])
        if isolated_elective_a2_u03:
            from core.elective_a2_u03_candidate_runtime import generate as generate_elective_a2_u03
            return skill, generate_elective_a2_u03(skill, component, seed, operation=slot["type"])
        if isolated_elective_a2_u04:
            from core.elective_a2_u04_candidate_runtime import generate as generate_elective_a2_u04
            return skill, generate_elective_a2_u04(skill, component, seed, operation=slot["type"])
        if isolated_elective_a2_u05:
            from core.elective_a2_u05_candidate_runtime import generate as generate_elective_a2_u05
            return skill, generate_elective_a2_u05(skill, component, seed, operation=slot["type"])
        if isolated_elective_a2_u06:
            from core.elective_a2_u06_candidate_runtime import generate as generate_elective_a2_u06
            return skill, generate_elective_a2_u06(skill, component, seed, operation=slot["type"])
        if isolated_elective_a2_u07:
            from core.elective_a2_u07_candidate_runtime import generate as generate_elective_a2_u07
            return skill, generate_elective_a2_u07(skill, component, seed, operation=slot["type"])
        if isolated_u10:
            from core.math3a_u10_candidate_runtime import generate as generate_u10
            return skill, generate_u10(skill, component, seed, operation=slot["type"])
        if isolated_u09:
            from core.math3a_u09_candidate_runtime import generate as generate_u09
            return skill, generate_u09(skill, component, seed, operation=slot["type"])
        if isolated_u08:
            from core.math3a_u08_candidate_runtime import generate as generate_u08
            return skill, generate_u08(skill, component, seed, operation=slot["type"])
        if isolated_u07:
            from core.math3a_u07_candidate_runtime import generate as generate_u07
            return skill, generate_u07(skill, component, seed, operation=slot["type"])
        if isolated_u06:
            from core.math3a_u06_candidate_runtime import generate as generate_u06
            return skill, generate_u06(skill, component, seed, operation=slot["type"])
        if isolated_u05:
            from core.math3a_u05_candidate_runtime import generate as generate_u05
            return skill, generate_u05(skill, component, seed, operation=slot["type"])
        if isolated_u04:
            from core.math3a_u04_candidate_runtime import generate as generate_u04
            return skill, generate_u04(skill, component, seed, operation=slot["type"])
        if isolated_u03:
            from core.math3a_u03_candidate_runtime import generate as generate_u03
            candidate = generate_u03(skill, component, seed, operation=slot["type"])
            if (pos == 9 and skill == "gh_TangentSumAndDifferenceFormulas"
                    and candidate.get("component_id") == "src_2101441"
                    and candidate.get("problem_type_id") == "m3a_u03_worksheet_09_task"):
                # The textbook's singular request omits how to enter both
                # supplementary angles expected by this worksheet checker.
                candidate["question_text"] += (
                    "\n請填兩直線相交所形成的銳角與鈍角，以度數作答。兩個角用逗號隔開，順序不限。"
                )
            return skill, candidate
        if isolated_u02:
            from core.math3a_u02_candidate_runtime import generate as generate_u02
            return skill, generate_u02(skill, component, seed, operation=slot["type"])
        candidate = module.generate(component_id=component, seed=seed)
        if (candidate.get("component_id") != component
                or candidate.get("problem_type_id") != slot["type"]
                or not candidate.get("question_text") or candidate.get("answer_type") in {"drawing", "ungraded"}):
            raise ValueError("Unexpected workbook variant")
        if generator_skill != skill:
            candidate["skill_id"] = skill

        if fixed_tiling:
            from models import TextbookExample
            from core.question_image_assets import list_student_image_assets_from_notes

            source = db.session.get(TextbookExample, 12773)
            if source is not None:
                candidate["image_assets"] = list_student_image_assets_from_notes(source.notes)
        steps = candidate.get("explanation_steps")
        if isinstance(steps, (list, tuple)) and steps:
            candidate["reference_solution"] = list(steps)
        return skill, candidate

    fixed_math3a = False
    try:
        prepared = generate(previous)
        fixed_math3a = (isolated_u03 or isolated_u04 or isolated_u05 or isolated_u07 or isolated_u08 or isolated_u09 or isolated_u10 or isolated_m4a_u01 or isolated_m4a_u02 or isolated_m4a_u03 or isolated_m4a_u04 or isolated_m4a_u05 or isolated_m4a_u06 or isolated_m4a_u07 or isolated_m4a_u08 or isolated_m4a_u09 or isolated_m4a_u10) and prepared[1].get("generator_mode") == "original_fallback"
        if request.method == "POST":
            if request.form.get("action") != "regenerate" or fixed_math3a or (
                isolated_u02 and prepared[1].get("graded") is False
            ):
                return redirect(here, code=303)
            limit = len(alphabet) if slot.get("late_math2_assessment") else 9
            for offset in range(1, limit):
                attempted = (previous + offset) % len(alphabet)
                if variant_signature(generate(attempted), ignore_choice_order=True) != variant_signature(prepared, ignore_choice_order=True):
                    revisions[key] = counters[:pos - 1] + alphabet[attempted] + counters[pos:]
                    session["chapter_assessment_revisions"] = revisions
                    return redirect(here, code=303)
            context["renew_notice"] = "目前沒有不同版本，保留這一題。"
        context["assessment_can_regenerate"] = not fixed_tiling and not fixed_math3a and not (
            isolated_u02 and prepared[1].get("graded") is False
        )
    except (TypeError, ValueError, RuntimeError, LookupError):
        current_app.logger.exception("General-high worksheet variant failed delivery")
        prepared = None
    return _render_chapter_practice_index(
        context, prepared, "教材原題｜可自動評分" if fixed_tiling or ((isolated_u04 or isolated_u05 or isolated_u07 or isolated_u08 or isolated_u09 or isolated_u10 or isolated_m4a_u01 or isolated_m4a_u02 or isolated_m4a_u03 or isolated_m4a_u04 or isolated_m4a_u05 or isolated_m4a_u06 or isolated_m4a_u07 or isolated_m4a_u08 or isolated_m4a_u09 or isolated_m4a_u10) and fixed_math3a) else "課本習作變題")


def _render_chapter_practice_index(context, prepared, label):
    from core.practice_student_payload import student_question_payload

    from core.practice_breadcrumbs import chapter_breadcrumbs

    volume, chapter, pos, total = (context[key] for key in ("volume", "chapter", "pos", "total"))
    curriculum = context.get("curriculum", "vocational")
    practice_crumbs = context.get("practice_crumbs") or chapter_breadcrumbs(curriculum, volume, chapter, pos, section=context.get("section"))
    args = {"volume": volume, "chapter": chapter}
    if context.get("section"):
        args["section"] = context["section"]
    chapter_mode = {
        "label": label, "pos": pos, "total": total,
        "section_layout": bool(context.get("section")),
        "junior_layout": curriculum == "junior_high",
        "math2_layout": volume == "數學2" and context.get("curriculum") == "general",
        "elective_layout": volume in ("選修數學甲(上)", "選修數學甲(下)") and context.get("curriculum") == "general",
        "regenerate_url": (
            url_for("practice.chapter_self_practice", **args, item=pos) if context.get("assessment_can_regenerate") else ""
        ),
        "renew_notice": context.get("renew_notice", ""),
        "previous_url": url_for("practice.chapter_self_practice", **args, item=pos - 1) if pos > 1 else "",
        "next_url": url_for("practice.chapter_self_practice", **args, item=pos + 1) if pos < total else "",
        "dashboard_url": url_for("dashboard", view="curriculum", curriculum=context.get("curriculum", "vocational"), volume=volume),
    }
    if context.get("isolated_math3a_u02_candidate") is True:
        chapter_mode["isolated_math3a_u02_candidate"] = True
    if not prepared:
        return render_template("index.html", chapter_assessment=chapter_mode, practice_crumbs=practice_crumbs,
                               chapter_question={"error": "本題暫時無法載入，請重新整理或前往下一題。"},
                               prereq_skills=[], practice_mode="chapter_assessment"), 503
    skill_id, candidate = prepared
    if chapter_mode["math2_layout"] and candidate.get("math2_grouped_statements"):
        chapter_mode["grouped_statements"] = True
    candidate = _finalize_practice_question_api_fields(candidate, skill_id=skill_id)
    # This mode is trusted only when set by the server on the stored question.
    candidate["chapter_assessment"] = True
    candidate["practice_stage_review"] = True
    set_current(skill_id, candidate)
    saved = get_current()
    candidate.update(question_uid=saved["question_uid"], question_text_hash=saved["question_text_hash"])
    if chapter_mode["math2_layout"]:
        from hashlib import sha256
        from hmac import new as hmac_digest
        from core.chapter_assessment_generators import variant_signature

        scope = repr((current_user.get_id(), volume, chapter, pos, variant_signature((skill_id, candidate))))
        secret = current_app.secret_key
        if secret:
            key_bytes = secret.encode() if isinstance(secret, str) else secret
            chapter_mode["ink_draft_key"] = hmac_digest(key_bytes, scope.encode(), sha256).hexdigest()
    response = current_app.make_response(render_template(
        "index.html", chapter_assessment=chapter_mode, chapter_question=student_question_payload(candidate),
        practice_crumbs=practice_crumbs,
        skill_id=skill_id, skill_ch_name="本節自我評量" if context.get("section") else "本章自我評量", prereq_skills=[],
        tutor_model_name=get_effective_model_config("tutor").get("model", "unknown"),
        practice_mode="chapter_assessment",
    ))
    response.cache_control.no_store = True
    return response


def _math3a_u03_chapter_reference_answer(question, fallback):
    """Render trusted solution values, not the checker container representation."""
    contract = question["answer_contract"]
    answer = question.get("correct_answer")

    def math_span(value):
        text = str(value).strip()
        if text.startswith(r"\(") and text.endswith(r"\)"):
            return text
        return rf"\({text}\)"

    def value_text(value, checker, kind):
        if kind == "multi_choice":
            return "\u3001".join(f"({label})" for label in value)
        if checker == "choice_label_checker":
            return f"({value})"
        if checker == "angle_set_checker":
            values = value if isinstance(value, (list, tuple)) else (value,)
            return "\u3001".join(
                v if v.endswith("\u00b0") else v + "\u00b0"
                for item in values if (v := str(item).strip())
            )
        return math_span(value)

    kind = contract.get("answer_type")
    if kind == "single_choice":
        return fallback
    if kind != "multi_part":
        return value_text(answer, contract.get("source_checker") or contract.get("checker"), kind)
    if not isinstance(answer, dict):
        return fallback
    parts = []
    for part in contract.get("parts") or ():
        label = part.get("display_label") or part.get("label")
        key = part.get("key")
        if label and key in answer:
            parts.append(f"{label} {value_text(answer[key], part.get('checker'), part.get('answer_type'))}")
    return "\uff1b".join(parts) if parts else fallback


def _math3a_u10_part_feedback(verdict):
    fallback=verdict.get("result") or "還不對，可以再試一次。"
    parts=verdict.get("per_part_results") or []
    if verdict.get("correct") is True or len(parts)<=1:
        return fallback
    status={
        "correct":"正確", "missing_part":"尚未填寫", "incorrect":"請再檢查",
        "pending_family":"補齊另一欄後再判斷", "incorrect_family":"請把兩欄一起檢查",
    }
    return fallback+" "+"　".join(
        f"{part.get('label') or '(' + str(index) + ')'}：{status.get(part.get('reason'),status['incorrect'])}"
        for index,part in enumerate(parts,1)
    )


def _grade_chapter_practice(current, student_answer, reference_only):
    """Provide per-question feedback without any practice, mastery or mistake records."""
    from core.gencode.answer_grading import grade_answer_for_current_question

    solution = current.get("chapter_reference_solution", [])
    answer = current.get("correct_answer")
    options = current.get("choices") or []
    display = _choice_display_label_and_text(answer, options)
    if current["skill_id"].startswith("jh_"):
        from core.junior_kangxuan_11_runtime import chapter_slot, verified_kx14_multiselect
        slot = chapter_slot(current)
        if slot is None or (slot["graded"] and slot["operation"] != current.get("problem_type_id")):
            return jsonify(correct=None, graded=False, error_code="JUNIOR_CHAPTER_ITEM_NOT_AVAILABLE"), 409
        if not slot["graded"]:
            if str(slot.get("operation") or "").startswith("junior_kx_1down_61_src"):
                from core.junior_kangxuan_11_runtime import is_coordinate_drawing_study
                if not is_coordinate_drawing_study(current):return jsonify(correct=None,graded=False,error_code="JUNIOR_CHAPTER_ITEM_NOT_AVAILABLE"),409
                extra={}
                ref=current.get("reference_image")
                if reference_only and isinstance(ref,str) and len(ref)<500000 and ref.startswith("data:image/svg+xml;base64,"):extra["reference_image"]=ref
                return jsonify(correct=None,graded=False,result="本題為作圖練習，不自動評分。",reference_solution=(solution or current.get("reference_solution") or []) if reference_only else [],**extra)
            return jsonify(correct=None, graded=False, result="教材原題不自動評分。",
                           reference_solution=(solution or current.get("reference_solution") or []) if reference_only else [])
        if reference_only:
            return jsonify(correct=None, graded=True, error_code="REFERENCE_NOT_AVAILABLE"), 403
        if verified_kx14_multiselect(current):
            from core.checkers.exact_multi_choice import exact_choice_set_matches
            correct = exact_choice_set_matches(student_answer, answer, options)
            return jsonify(correct=correct, is_correct=correct, graded=True, question_uid=current["question_uid"],
                           result="答對了！" if correct else "請再確認勾選的所有選項。")
        verdict = grade_answer_for_current_question(student_answer, current, current["skill_id"]) or {}
        okay = verdict.get("correct") is True
        extra={}
        if okay and current.get("problem_type_id") in {"junior_kx_1down_51_src35","junior_kx_1down_61_src33","junior_kx_1down_61_src37"} and current["skill_id"].startswith("jh_數學1下_"):
            ref=current.get("reference_image")
            if isinstance(ref,str) and len(ref)<500000 and ref.startswith("data:image/svg+xml;base64,"):extra["reference_image"]=ref
            if str(current.get("problem_type_id") or "").startswith("junior_kx_1down_61_src"):extra["geometry_reference_solution"]=solution or current.get("reference_solution") or []
        if okay and current["skill_id"].startswith("jh_數學2上_") and current.get("problem_type_id") in {"junior_kx_2up_31_src35","junior_kx_2up_32_src19","junior_kx_2up_41_src11","junior_kx_2up_41_src18","junior_kx_2up_41_src31","junior_kx_2up_42_src30","junior_kx_2up_51_src21"}:
            extra["junior_reference_solution"]=solution or current.get("reference_solution") or []
        if okay and current["skill_id"].startswith("jh_數學2下_") and current.get("problem_type_id") in {'junior_kx_2down_11_src29','junior_kx_2down_12_src27','junior_kx_2down_13_src08','junior_kx_2down_13_src17','junior_kx_2down_13_src26','junior_kx_2down_21_src18','junior_kx_2down_21_src19','junior_kx_2down_21_src20','junior_kx_2down_21_src21','junior_kx_2down_21_src37','junior_kx_2down_21_src40','junior_kx_2down_31_src05','junior_kx_2down_31_src14','junior_kx_2down_31_src16','junior_kx_2down_31_src19','junior_kx_2down_31_src36'}:
            extra["junior_reference_solution"]=solution or current.get("reference_solution") or []
        if okay and ((current["skill_id"].startswith("jh_數學3上_") and str(current.get("problem_type_id") or "").startswith("junior_kx_3up_")) or (current["skill_id"].startswith("jh_數學3下_") and str(current.get("problem_type_id") or "").startswith("junior_kx_3down_"))):
            extra["junior_reference_solution"]=solution or current.get("reference_solution") or []
        return jsonify(correct=okay, is_correct=okay, graded=True, question_uid=current["question_uid"],
                       per_part_results=[{k: p[k] for k in ("key", "label", "correct", "reason") if k in p}
                                         for p in verdict.get("per_part_results") or []],
                       result=verdict.get("result") or ("答對了！" if okay else "再試一次。"),**extra)
    general_question = current["skill_id"].startswith("gh_")
    if str(current.get("problem_type_id") or "").startswith("elective_a1_u02_") and current.get("graded") is False:
        from core.elective_a1_u02_candidate_runtime import is_verified_question as is_verified_elective_u02_chapter

        if is_verified_elective_u02_chapter(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            completed = session.get("elective_a1_u02_self_study_completed")
            completed = list(completed) if isinstance(completed, list) else []
            problem_type = str(current.get("mastery_problem_type_id") or current.get("problem_type_id") or "")
            if problem_type and problem_type not in completed:
                completed.append(problem_type)
                session["elective_a1_u02_self_study_completed"] = completed
                session.modified = True
            return jsonify(
                graded=False,
                correct=None,
                check_mode=UNGRADED_SELF_STUDY_MODE,
                result="本題不自動評分，請查看參考解法自行比對，再按「下一題」繼續。",
                reference_solution=steps,
            )
    if general_question and (current.get("check_mode") or current.get("grading_mode")) == UNGRADED_SELF_STUDY_MODE:
        return jsonify(graded=False, correct=None, result="教材原題，不自動評分。",
                       reference_solution=solution if reference_only else [])
    if (general_question and isinstance(answer, dict) and len(answer) == 1
            and str(current.get("problem_type_id") or "").startswith(("m4a_u01_", "m4a_u02_", "m4a_u03_", "m4a_u04_"))):
        only = next(iter(answer.values()))
        display = "、".join(map(str, only)) if isinstance(only, (list, tuple)) else str(only)
    elif general_question and not options:
        if isinstance(answer, dict):
            display = "；".join(f"{field}：{value}" for field, value in answer.items())
        elif isinstance(answer, list):
            display = "、".join(map(str, answer))
        else:
            display = str(answer)
    if reference_only:
        from core.general_high_practice_policy import is_late_math2_candidate_component
        from core.math3a_u03_candidate_runtime import is_verified_question as is_verified_u03

        from core.math3a_u04_candidate_runtime import is_verified_question as is_verified_u04

        from core.math3a_u10_candidate_runtime import is_verified_question as is_verified_u10

        if is_verified_u10(current):
            return jsonify(graded=False, correct=None, result="參考解法", reference_solution=solution)
        from core.math3a_u09_candidate_runtime import is_verified_question as is_verified_u09

        if is_verified_u09(current):
            return jsonify(graded=False, correct=None, result="參考解法", reference_solution=solution)
        from core.math4a_u03_candidate_runtime import is_verified_question as is_verified_m4a_u03

        from core.math4a_u04_candidate_runtime import is_verified_question as is_verified_m4a_u04
        from core.math4a_u05_candidate_runtime import is_verified_question as is_verified_m4a_u05
        from core.math4a_u06_candidate_runtime import is_verified_question as is_verified_m4a_u06
        from core.math4a_u07_candidate_runtime import is_verified_question as is_verified_m4a_u07
        from core.math4a_u08_candidate_runtime import is_verified_question as is_verified_m4a_u08
        from core.math4a_u09_candidate_runtime import is_verified_question as is_verified_m4a_u09
        from core.math4a_u10_candidate_runtime import is_verified_question as is_verified_m4a_u10
        from core.elective_a1_u01_candidate_runtime import is_verified_question as is_verified_elective_a1_u01
        from core.elective_a1_u02_candidate_runtime import is_verified_question as is_verified_elective_a1_u02
        from core.elective_a1_u03_candidate_runtime import is_verified_question as is_verified_elective_a1_u03
        from core.elective_a1_u04_candidate_runtime import is_verified_question as is_verified_elective_a1_u04
        from core.elective_a1_u05_candidate_runtime import is_verified_question as is_verified_elective_a1_u05
        from core.elective_a1_u06_candidate_runtime import is_verified_question as is_verified_elective_a1_u06
        from core.elective_a2_u01_candidate_runtime import is_verified_question as is_verified_elective_a2_u01
        from core.elective_a2_u02_candidate_runtime import is_verified_question as is_verified_elective_a2_u02
        from core.elective_a2_u03_candidate_runtime import is_verified_question as is_verified_elective_a2_u03
        from core.elective_a2_u04_candidate_runtime import is_verified_question as is_verified_elective_a2_u04
        from core.elective_a2_u05_candidate_runtime import is_verified_question as is_verified_elective_a2_u05
        from core.elective_a2_u06_candidate_runtime import is_verified_question as is_verified_elective_a2_u06
        from core.elective_a2_u07_candidate_runtime import is_verified_question as is_verified_elective_a2_u07

        if (is_verified_m4a_u04(current) or is_verified_m4a_u05(current) or is_verified_m4a_u06(current) or is_verified_m4a_u07(current) or is_verified_m4a_u08(current) or is_verified_m4a_u09(current) or is_verified_m4a_u10(current) or is_verified_elective_a1_u01(current) or is_verified_elective_a1_u02(current) or is_verified_elective_a1_u03(current) or is_verified_elective_a1_u04(current) or is_verified_elective_a1_u05(current) or is_verified_elective_a1_u06(current) or is_verified_elective_a2_u01(current) or is_verified_elective_a2_u02(current) or is_verified_elective_a2_u03(current) or is_verified_elective_a2_u04(current) or is_verified_elective_a2_u05(current) or is_verified_elective_a2_u06(current) or is_verified_elective_a2_u07(current)) and current.get("display_answer"):
            display = str(current["display_answer"])
        if is_verified_m4a_u03(current) or is_verified_m4a_u04(current) or is_verified_m4a_u05(current) or is_verified_m4a_u06(current) or is_verified_m4a_u07(current) or is_verified_m4a_u08(current) or is_verified_m4a_u09(current) or is_verified_m4a_u10(current) or is_verified_elective_a1_u01(current) or is_verified_elective_a1_u02(current) or is_verified_elective_a1_u03(current) or is_verified_elective_a1_u04(current) or is_verified_elective_a1_u05(current) or is_verified_elective_a1_u06(current) or is_verified_elective_a2_u01(current) or is_verified_elective_a2_u02(current) or is_verified_elective_a2_u03(current) or is_verified_elective_a2_u04(current) or is_verified_elective_a2_u05(current) or is_verified_elective_a2_u06(current) or is_verified_elective_a2_u07(current):
            steps = list(solution)
            if not steps and current.get("reference_solution"):
                reference = current["reference_solution"]
                steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            return jsonify(graded=False, correct=None, result="參考解法",
                           reference_solution=[*steps, f"參考答案：{display}"])
        from core.math3a_u08_candidate_runtime import is_verified_question as is_verified_u08

        if is_verified_u08(current):
            return jsonify(graded=False, correct=None, result="參考解法", reference_solution=solution)
        from core.math3a_u07_candidate_runtime import is_verified_question as is_verified_u07

        if is_verified_u07(current):
            return jsonify(graded=False, correct=None, result="參考解法", reference_solution=solution)
        from core.math3a_u06_candidate_runtime import is_verified_question as is_verified_u06

        if is_verified_u06(current):
            return jsonify(graded=False, correct=None, result="參考解法", reference_solution=solution)
        from core.math3a_u05_candidate_runtime import is_verified_question as is_verified_u05

        if is_verified_u05(current):
            return jsonify(graded=False, correct=None, result="參考解法", reference_solution=solution)
        if is_verified_u04(current):
            return jsonify(graded=False, correct=None, result="參考解法", reference_solution=solution)
        if is_verified_u03(current):
            display = _math3a_u03_chapter_reference_answer(current, display)
        elif (is_late_math2_candidate_component(current["skill_id"], current.get("component_id"))
                and current.get("answer_type") != "single_choice" and current.get("display_answer")):
            display = current["display_answer"]
        return jsonify(graded=False, correct=None, result="參考解法",
                       reference_solution=[*solution, f"參考答案：{display}"])
    if general_question:
        from core.math3a_u02_candidate_runtime import grade as grade_u02, is_question as is_u02

        from core.math3a_u03_candidate_runtime import grade as grade_u03, is_question as is_u03

        from core.math3a_u04_candidate_runtime import grade as grade_u04, is_question as is_u04

        from core.math3a_u06_candidate_runtime import grade as grade_u06, is_question as is_u06
        from core.math3a_u07_candidate_runtime import grade as grade_u07, is_question as is_u07
        from core.math3a_u08_candidate_runtime import grade as grade_u08, is_question as is_u08

        from core.math3a_u05_candidate_runtime import grade as grade_u05, is_question as is_u05

        from core.math3a_u09_candidate_runtime import grade as grade_u09, is_question as is_u09

        from core.math3a_u10_candidate_runtime import grade as grade_u10, is_question as is_u10

        from core.math4a_u01_candidate_runtime import grade as grade_m4a_u01, is_question as is_m4a_u01

        from core.math4a_u02_candidate_runtime import grade as grade_m4a_u02, is_question as is_m4a_u02

        from core.math4a_u03_candidate_runtime import grade as grade_m4a_u03, is_question as is_m4a_u03

        from core.math4a_u04_candidate_runtime import grade as grade_m4a_u04, is_question as is_m4a_u04

        from core.math4a_u05_candidate_runtime import grade as grade_m4a_u05, is_question as is_m4a_u05
        from core.math4a_u06_candidate_runtime import grade as grade_m4a_u06, is_question as is_m4a_u06
        from core.math4a_u07_candidate_runtime import grade as grade_m4a_u07, is_question as is_m4a_u07
        from core.math4a_u08_candidate_runtime import grade as grade_m4a_u08, is_question as is_m4a_u08
        from core.math4a_u09_candidate_runtime import grade as grade_m4a_u09, is_question as is_m4a_u09
        from core.math4a_u10_candidate_runtime import grade as grade_m4a_u10, is_question as is_m4a_u10
        from core.elective_a1_u01_candidate_runtime import grade as grade_elective_a1_u01, is_question as is_elective_a1_u01
        from core.elective_a1_u02_candidate_runtime import grade as grade_elective_a1_u02, is_question as is_elective_a1_u02
        from core.elective_a1_u03_candidate_runtime import grade as grade_elective_a1_u03, is_question as is_elective_a1_u03
        from core.elective_a1_u04_candidate_runtime import grade as grade_elective_a1_u04, is_question as is_elective_a1_u04
        from core.elective_a1_u05_candidate_runtime import grade as grade_elective_a1_u05, is_question as is_elective_a1_u05
        from core.elective_a1_u06_candidate_runtime import grade as grade_elective_a1_u06, is_question as is_elective_a1_u06
        from core.elective_a2_u01_candidate_runtime import grade as grade_elective_a2_u01, is_question as is_elective_a2_u01
        from core.elective_a2_u02_candidate_runtime import grade as grade_elective_a2_u02, is_question as is_elective_a2_u02
        from core.elective_a2_u03_candidate_runtime import grade as grade_elective_a2_u03, is_question as is_elective_a2_u03
        from core.elective_a2_u04_candidate_runtime import grade as grade_elective_a2_u04, is_question as is_elective_a2_u04
        from core.elective_a2_u05_candidate_runtime import grade as grade_elective_a2_u05, is_question as is_elective_a2_u05
        from core.elective_a2_u06_candidate_runtime import grade as grade_elective_a2_u06, is_question as is_elective_a2_u06
        from core.elective_a2_u07_candidate_runtime import grade as grade_elective_a2_u07, is_question as is_elective_a2_u07

        if is_elective_a1_u02(current):
            if reference_only:
                reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
                steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
            verdict = grade_elective_a1_u02(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="ELECTIVE_A1_U02_CANDIDATE_NOT_AVAILABLE"), 409
            if verdict.get("graded") is False:
                payload = {"correct": None, "graded": False, "result": verdict["result"]}
                reference = current.get("reference_solution") or ""
                payload["reference_solution"] = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
        elif is_elective_a1_u03(current):
            if reference_only:
                reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
                steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
            verdict = grade_elective_a1_u03(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="ELECTIVE_A1_U03_CANDIDATE_NOT_AVAILABLE"), 409
            if verdict.get("graded") is False:
                payload = {"correct": None, "graded": False, "result": verdict["result"]}
                reference = current.get("reference_solution") or ""
                payload["reference_solution"] = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
        elif is_elective_a1_u04(current):
            if reference_only:
                reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
                steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
            verdict = grade_elective_a1_u04(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="ELECTIVE_A1_U04_CANDIDATE_NOT_AVAILABLE"), 409
            if verdict.get("graded") is False:
                payload = {"correct": None, "graded": False, "result": verdict["result"]}
                reference = current.get("reference_solution") or ""
                payload["reference_solution"] = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
        elif is_elective_a1_u05(current):
            if reference_only:
                reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
                steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
            verdict = grade_elective_a1_u05(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="ELECTIVE_A1_U05_CANDIDATE_NOT_AVAILABLE"), 409
            if verdict.get("graded") is False:
                payload = {"correct": None, "graded": False, "result": verdict["result"]}
                reference = current.get("reference_solution") or ""
                payload["reference_solution"] = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
        elif is_elective_a1_u06(current):
            if reference_only:
                reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
                steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
            verdict = grade_elective_a1_u06(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="ELECTIVE_A1_U06_CANDIDATE_NOT_AVAILABLE"), 409
            if verdict.get("graded") is False:
                payload = {"correct": None, "graded": False, "result": verdict["result"]}
                reference = current.get("reference_solution") or ""
                payload["reference_solution"] = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
        elif is_elective_a2_u01(current):
            if reference_only:
                reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
                steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
            verdict = grade_elective_a2_u01(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="ELECTIVE_A2_U01_CANDIDATE_NOT_AVAILABLE"), 409
            if verdict.get("graded") is False:
                payload = {"correct": None, "graded": False, "result": verdict["result"]}
                reference = current.get("reference_solution") or ""
                payload["reference_solution"] = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
        elif is_elective_a2_u02(current):
            if reference_only:
                reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
                steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
            verdict = grade_elective_a2_u02(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="ELECTIVE_A2_U02_CANDIDATE_NOT_AVAILABLE"), 409
            if verdict.get("graded") is False:
                payload = {"correct": None, "graded": False, "result": verdict["result"]}
                reference = current.get("reference_solution") or ""
                payload["reference_solution"] = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
        elif is_elective_a2_u03(current):
            if reference_only:
                reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
                steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
            verdict = grade_elective_a2_u03(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="ELECTIVE_A2_U03_CANDIDATE_NOT_AVAILABLE"), 409
            if verdict.get("graded") is False:
                payload = {"correct": None, "graded": False, "result": verdict["result"]}
                reference = current.get("reference_solution") or ""
                payload["reference_solution"] = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
        elif is_elective_a2_u04(current):
            if reference_only:
                reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
                steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
            verdict = grade_elective_a2_u04(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="ELECTIVE_A2_U04_CANDIDATE_NOT_AVAILABLE"), 409
            if verdict.get("graded") is False:
                payload = {"correct": None, "graded": False, "result": verdict["result"]}
                reference = current.get("reference_solution") or ""
                payload["reference_solution"] = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
        elif is_elective_a2_u05(current):
            if reference_only:
                reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
                steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
            verdict = grade_elective_a2_u05(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="ELECTIVE_A2_U05_CANDIDATE_NOT_AVAILABLE"), 409
            if verdict.get("graded") is False:
                payload = {"correct": None, "graded": False, "result": verdict["result"]}
                reference = current.get("reference_solution") or ""
                payload["reference_solution"] = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
        elif is_elective_a2_u06(current):
            if reference_only:
                reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
                steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
            verdict = grade_elective_a2_u06(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="ELECTIVE_A2_U06_CANDIDATE_NOT_AVAILABLE"), 409
            if verdict.get("graded") is False:
                payload = {"correct": None, "graded": False, "result": verdict["result"]}
                reference = current.get("reference_solution") or ""
                payload["reference_solution"] = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
        elif is_elective_a2_u07(current):
            if reference_only:
                reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
                steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
            verdict = grade_elective_a2_u07(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="ELECTIVE_A2_U07_CANDIDATE_NOT_AVAILABLE"), 409
            if verdict.get("graded") is False:
                payload = {"correct": None, "graded": False, "result": verdict["result"]}
                reference = current.get("reference_solution") or ""
                payload["reference_solution"] = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
                if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                    payload["reference_image"] = current["reference_image"]
                return jsonify(payload)
        elif is_elective_a1_u01(current):
            verdict = grade_elective_a1_u01(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="ELECTIVE_A1_U01_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_m4a_u01(current):
            verdict = grade_m4a_u01(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH4A_U01_CANDIDATE_NOT_AVAILABLE"), 409
            if verdict.get("graded") is False:
                return jsonify(correct=None, graded=False, result=verdict["result"])
        elif is_m4a_u02(current):
            verdict = grade_m4a_u02(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH4A_U02_CANDIDATE_NOT_AVAILABLE"), 409
            if verdict.get("graded") is False:
                return jsonify(correct=None, graded=False, result=verdict["result"])
        elif is_m4a_u03(current):
            verdict = grade_m4a_u03(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH4A_U03_CANDIDATE_NOT_AVAILABLE"), 409
            if verdict.get("graded") is False:
                return jsonify(correct=None, graded=False, result=verdict["result"])
        elif is_m4a_u04(current):
            verdict = grade_m4a_u04(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH4A_U04_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_m4a_u05(current):
            verdict = grade_m4a_u05(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH4A_U05_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_m4a_u06(current):
            verdict = grade_m4a_u06(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH4A_U06_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_m4a_u07(current):
            verdict = grade_m4a_u07(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH4A_U07_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_m4a_u08(current):
            verdict = grade_m4a_u08(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH4A_U08_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_m4a_u09(current):
            verdict = grade_m4a_u09(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH4A_U09_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_m4a_u10(current):
            verdict = grade_m4a_u10(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH4A_U10_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_u10(current):
            verdict = grade_u10(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH3A_U10_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_u09(current):
            verdict = grade_u09(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH3A_U09_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_u08(current):
            verdict = grade_u08(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH3A_U08_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_u07(current):
            verdict = grade_u07(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH3A_U07_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_u06(current):
            verdict = grade_u06(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH3A_U06_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_u05(current):
            verdict = grade_u05(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH3A_U05_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_u04(current):
            verdict = grade_u04(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH3A_U04_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_u03(current):
            verdict = grade_u03(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH3A_U03_CANDIDATE_NOT_AVAILABLE"), 409
        elif is_u02(current):
            verdict = grade_u02(current, student_answer)
            if verdict is None:
                return jsonify(correct=False, graded=False, error_code="MATH3A_U02_CANDIDATE_NOT_AVAILABLE"), 409
        elif (current.get("component_id") == "src_2101225"
                and current.get("problem_type_id") == "gh_math2_trig_altitude_projection_select"
                and current.get("answer_type") == "multi_choice"):
            from core.checkers.exact_multi_choice import exact_choice_set_matches
            verdict = {"correct": exact_choice_set_matches(student_answer, answer, options)}
        else:
            verdict = grade_answer_for_current_question(student_answer, current, current["skill_id"]) or {}
        okay = bool(verdict.get("correct", verdict.get("status") == "correct"))
        per_part = [
            {field: row[field] for field in ("key", "label", "display_label", "correct", "reason") if field in row}
            for row in verdict.get("per_part_results") or []
        ]
        message=(_math3a_u10_part_feedback(verdict) if is_u10(current)
                 else verdict.get("result") if (is_m4a_u01(current) or is_m4a_u02(current) or is_m4a_u03(current) or is_m4a_u04(current) or is_m4a_u05(current) or is_m4a_u06(current) or is_m4a_u07(current) or is_m4a_u08(current) or is_m4a_u09(current) or is_m4a_u10(current) or is_elective_a1_u01(current) or is_elective_a1_u02(current) or is_elective_a1_u03(current) or is_elective_a1_u04(current) or is_elective_a1_u05(current) or is_elective_a1_u06(current) or is_elective_a2_u01(current) or is_elective_a2_u02(current) or is_elective_a2_u03(current) or is_elective_a2_u04(current) or is_elective_a2_u05(current) or is_elective_a2_u06(current) or is_elective_a2_u07(current)) and verdict.get("result")
                 else "答對了！" if okay else "還不對，可以再試一次。")
        return jsonify(correct=okay, is_correct=okay, graded=True, question_uid=current["question_uid"],
                       per_part_results=per_part, result=message)
    if isinstance(student_answer, list):
        student_answer = ",".join(map(str, student_answer))
    if not isinstance(student_answer, str) or not re.fullmatch(r"[A-D](?:[,，\\s]+[A-D])*", student_answer, re.I):
        return jsonify(correct=False, result="請選擇畫面上的選項。", question_uid=current["question_uid"])
    if current.get("presentation_mode") == "multi_choice" or current.get("answer_type") == "multi_choice":
        from core.b4_reviewed_textbook_choice import reviewed_choice_set_matches

        okay = reviewed_choice_set_matches(student_answer, answer)
    elif current.get("chapter_historical"):
        # A historical question can intentionally have options of different types.
        # Its checked label is authoritative; do not reorder or repair the original.
        okay = student_answer.upper() == str(answer).strip().upper()
    else:
        result = grade_answer_for_current_question(student_answer, current, current["skill_id"]) or {}
        okay = result.get("status") == "correct"
    return jsonify(correct=okay, is_correct=okay, graded=True, question_uid=current["question_uid"],
                   result="答對了！" if okay else "還不對，可以再試一次。")


CHAPTER_REVIEW_NAME = "本章總複習"


def _chapter_review_label(chapter: str) -> str:
    """``第N章 章名`` from a curriculum chapter value such as ``1 坐標系與函數圖形`` or ``第1章 三角函數``."""
    text = re.sub(r"\s+", " ", str(chapter or "")).strip()
    match = re.match(r"^第\s*(\d+)\s*章\s*(.*)$", text) or re.match(r"^(\d+)[\s.、]+(.+)$", text)
    if not match:
        return re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", text)
    title = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", match.group(2).strip())
    return f"第{int(match.group(1))}章 {title}".strip()


def _chapter_review_ordered_sections(rows: list[Any]) -> list[str]:
    """Section skill ids of one chapter in textbook order (same order as resolve_next_section)."""
    def _numbers(text: Any) -> tuple[int, ...]:
        return tuple(int(n) for n in re.findall(r"\d+", str(text or ""))[:3])

    ordered: list[str] = []
    for row in sorted(rows, key=lambda r: (_numbers(r.section), int(r.display_order or 0), str(r.skill_id))):
        if row.skill_id not in ordered:
            ordered.append(row.skill_id)
    return ordered


def _chapter_review_entry(chapter: str, curriculum: str = "", volume: str = "") -> dict[str, Any] | None:
    """Resolve a chapter entry to its canonical label and first rotation-ready section."""
    chapter = str(chapter or "").strip()
    if not chapter or "," in chapter:
        return None
    query = db.session.query(SkillCurriculum).filter(SkillCurriculum.chapter == chapter)
    if curriculum:
        query = query.filter(SkillCurriculum.curriculum == curriculum)
    if volume:
        query = query.filter(SkillCurriculum.volume == volume)
    rows = query.all()
    groups = {(r.curriculum, r.volume) for r in rows}
    if len(groups) > 1:
        preferred = session.get("current_curriculum")
        rows = [r for r in rows if r.curriculum == preferred]
        groups = {(r.curriculum, r.volume) for r in rows}
    if len(groups) != 1:
        return None
    active = {
        s.skill_id for s in db.session.query(SkillInfo.skill_id).filter(
            SkillInfo.skill_id.in_([r.skill_id for r in rows]), SkillInfo.is_active.is_(True)
        ).all()
    }
    first = next(
        (sid for sid in _chapter_review_ordered_sections(rows)
         if sid in active and _practice_type_rotation_section_available(sid, chapter_review=True)),
        "",
    )
    return {"label": _chapter_review_label(chapter), "first_section": first}


def _chapter_review_context(
    skill_id: str, skill_ch_name: str, run: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Server-side state for the chapter review header and progress panel.

    With a saved ``run`` every metric comes from the run's attempts; without one
    (Guest Demo) the cookie counters are shown as before.
    """
    from core import practice_type_rotation as ptr

    anchor, chapter_rows = _practice_chapter_scope(skill_id)
    label = _chapter_review_label(anchor.chapter) if anchor is not None else ""
    if run is not None:
        rotation = _chapter_review_rotation_summary(run, skill_id)
        snap = rotation["chapter_review"]
        next_section = rotation["next_section_skill_id"]
        return {
            "name": CHAPTER_REVIEW_NAME,
            "title": f"{label}｜{CHAPTER_REVIEW_NAME}" if label else CHAPTER_REVIEW_NAME,
            "chapter_label": label,
            "section_name": skill_ch_name,
            "section_types_total": rotation["total_types"],
            "section_types_passed": rotation["status_counts"][ptr.STATUS_PASSED],
            "weak_types": len(rotation["weak_types"]),
            "next_section_skill_id": next_section,
            "next_section_name": _chapter_review_section_name(next_section),
            "chapter_summary": rotation["chapter_summary"],
            "progress_passed": snap["types_passed"],
            "progress_total": snap["types_total"],
            "streak": snap["streak"],
            "saved": True,
        }
    pool = _practice_type_rotation_pool(skill_id)
    types = pool["types"] if pool and pool["reliable"] else {}
    state = session.get(ptr.SESSION_KEY)
    if types and ptr.matches(state, skill_id, types):
        section = ptr.summarize(state, types)
    else:
        section = {"total_types": len(types), "status_counts": {ptr.STATUS_PASSED: 0}, "weak_types": []}
    chapter = None
    if anchor is not None:
        progress = session.get(ptr.CHAPTER_SESSION_KEY)
        key = ptr.chapter_key(anchor.curriculum, anchor.volume, anchor.chapter)
        if isinstance(progress, dict) and progress.get("ch") == key and not progress.get("done"):
            chapter = ptr.chapter_summary(progress)
    next_section = _practice_type_rotation_next_section(skill_id, chapter_rows) if chapter_rows else ""
    next_info = db.session.get(SkillInfo, next_section) if next_section else None
    return {
        "name": CHAPTER_REVIEW_NAME,
        "title": f"{label}｜{CHAPTER_REVIEW_NAME}" if label else CHAPTER_REVIEW_NAME,
        "chapter_label": label,
        "section_name": skill_ch_name,
        "section_types_total": int(section.get("total_types") or 0),
        "section_types_passed": int((section.get("status_counts") or {}).get(ptr.STATUS_PASSED, 0)),
        "weak_types": len(section.get("weak_types") or []),
        "next_section_skill_id": next_section,
        "next_section_name": (next_info.skill_ch_name if next_info else next_section) if next_section else "",
        "chapter_summary": chapter,
    }


def _practice_type_rotation_next_section(skill_id: str, chapter_rows: list[Any]) -> str:
    from core.practice_type_rotation import resolve_next_section

    return resolve_next_section(skill_id, chapter_rows, is_available=_practice_type_rotation_section_available)


def _practice_chapter_completed_summary(skill_id: str) -> dict[str, Any] | None:
    """Summary when this section finished its chapter run; no further questions are served."""
    from core import practice_type_rotation as ptr

    progress = session.get(ptr.CHAPTER_SESSION_KEY)
    if isinstance(progress, dict) and progress.get("done") and progress.get("last") == ptr.section_token(skill_id):
        return ptr.chapter_summary(progress)
    return None


def _practice_type_rotation_apply_verdict(uid: str, skill_id: str, out: dict[str, Any]) -> None:
    from core import practice_type_rotation as ptr

    state = session.get(ptr.SESSION_KEY)
    if not uid or not isinstance(state, dict):
        return
    pool = _practice_type_rotation_pool(skill_id)
    if not pool or not ptr.matches(state, skill_id, pool["types"]):
        return
    types = pool["types"]
    is_correct = bool(out.get("correct", False))
    type_key = ptr.record_result(state, types, uid, is_correct)
    if type_key is None:
        return
    session[ptr.SESSION_KEY] = state
    summary = ptr.summarize(state, types)
    summary["type_key"] = type_key
    summary["type_status"] = ptr.type_status(state, types)[type_key]

    anchor, chapter_rows = _practice_chapter_scope(skill_id)
    key = (
        ptr.chapter_key(anchor.curriculum, anchor.volume, anchor.chapter)
        if anchor is not None
        else ptr.chapter_key("", "", skill_id)
    )
    progress = ptr.ensure_chapter_progress(session.get(ptr.CHAPTER_SESSION_KEY), key)
    ptr.record_chapter_verdict(progress, is_correct, section_completed=summary["section_completed"])
    next_section = ""
    if summary["section_completed"]:
        next_section = _practice_type_rotation_next_section(skill_id, chapter_rows) if chapter_rows else ""
        if not next_section:
            ptr.mark_chapter_completed(progress, skill_id)
    session[ptr.CHAPTER_SESSION_KEY] = progress
    session.modified = True

    summary["next_section_skill_id"] = next_section
    summary["chapter_completed"] = bool(progress.get("done"))
    summary["chapter_summary"] = ptr.chapter_summary(progress)
    out["practice_type_rotation"] = summary


def _chapter_review_student_id() -> int | None:
    """Chapter review runs are saved only for signed-in students (Guest Demo stays read-only)."""
    if is_guest_demo() or not getattr(current_user, "is_authenticated", False):
        return None
    return int(current_user.id)


def _chapter_review_sections(skill_id: str) -> tuple[str, list[tuple[str, list[str]]]]:
    """``(chapter_key, [(section_skill_id, type_keys), ...])`` in textbook order."""
    from core import practice_type_rotation as ptr

    anchor, rows = _practice_chapter_scope(skill_id)
    if anchor is None:
        key, ordered = ptr.chapter_key("", "", skill_id), [skill_id]
    else:
        key = ptr.chapter_key(anchor.curriculum, anchor.volume, anchor.chapter)
        ordered = _chapter_review_ordered_sections(rows) or [skill_id]
    sections: list[tuple[str, list[str]]] = []
    for sid in ordered:
        pool = _practice_type_rotation_pool(sid, chapter_review=True)
        if pool and pool["types"] and pool["reliable"]:
            sections.append((sid, sorted(pool["types"])))
    return key, sections


def _chapter_review_load(
    skill_id: str,
    run_id: str,
    student_id: int,
    scope: tuple[str, list[tuple[str, list[str]]]] | None = None,
) -> dict[str, Any] | None:
    """Rebuild a run from its persisted attempts; ``None`` when the skill is not a review section."""
    from core import chapter_review_run as crr

    chapter, sections = scope or _chapter_review_sections(skill_id)
    if not any(sid == skill_id for sid, _ in sections):
        return None
    verdicts = crr.load_first_verdicts(student_id, run_id)
    return {
        "run_id": run_id,
        "chapter": chapter,
        "sections": sections,
        "statuses": crr.type_statuses(verdicts),
        "snapshot": crr.summarize_run(verdicts, sections),
    }


def _chapter_review_run(skill_id: str, mode: str = "") -> dict[str, Any] | None:
    """Active run for this chapter.

    ``mode=""`` reuses the session pointer, else the latest run in the DB, else a new
    run.  ``"resume"`` uses the latest DB run.  ``"restart"`` always opens a new run;
    earlier runs keep their attempts untouched.
    """
    from core import chapter_review_run as crr

    student_id = _chapter_review_student_id()
    if student_id is None:
        return None
    chapter, sections = _chapter_review_sections(skill_id)
    if not any(sid == skill_id for sid, _ in sections):
        return None
    run_id = ""
    if mode == "":
        pointer = session.get(crr.SESSION_POINTER_KEY)
        if isinstance(pointer, dict) and pointer.get("ch") == chapter:
            run_id = str(pointer.get("id") or "")
    if not run_id and mode != "restart":
        run_id = crr.latest_run_id(student_id, [sid for sid, _ in sections])
    if not run_id:
        run_id = crr.new_run_id()
    session[crr.SESSION_POINTER_KEY] = {"id": run_id, "ch": chapter}
    session.modified = True
    return _chapter_review_load(skill_id, run_id, student_id, (chapter, sections))


def _chapter_review_start(skill_id: str) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """``(run, resume_offer)`` for the start screen.

    An unfinished run with answers is offered for resume (the student chooses
    continue or restart); otherwise a fresh run becomes the session's active run.
    """
    from core import chapter_review_run as crr

    student_id = _chapter_review_student_id()
    if student_id is None:
        return None, None
    scope = _chapter_review_sections(skill_id)
    chapter, sections = scope
    if not any(sid == skill_id for sid, _ in sections):
        return None, None
    latest = crr.latest_run_id(student_id, [sid for sid, _ in sections])
    if latest:
        previous = _chapter_review_load(skill_id, latest, student_id, scope)
        snap = previous["snapshot"] if previous else {}
        if previous and snap["answered"] and not snap["completed"]:
            return previous, _chapter_review_snapshot(previous)
    run_id = crr.new_run_id()
    session[crr.SESSION_POINTER_KEY] = {"id": run_id, "ch": chapter}
    session.modified = True
    return _chapter_review_load(skill_id, run_id, student_id, scope), None


def _chapter_review_section_name(skill_id: str) -> str:
    if not skill_id:
        return ""
    info = db.session.get(SkillInfo, skill_id)
    return info.skill_ch_name if info else skill_id


def _chapter_review_snapshot(run: dict[str, Any]) -> dict[str, Any]:
    """Header metrics of a run: progress, first-attempt accuracy, run streak, current section."""
    snap = dict(run["snapshot"])
    snap["run_id"] = run["run_id"]
    snap["current_section_name"] = _chapter_review_section_name(snap.get("current_section", ""))
    return snap


def _chapter_review_summary(run: dict[str, Any]) -> dict[str, Any]:
    """Completion summary in the same shape as the cookie ``chapter_summary``."""
    snap = run["snapshot"]
    answered = int(snap["answered"])
    return {
        "total_answered": answered,
        "correct": int(snap["correct"]),
        "wrong": int(snap["wrong"]),
        "accuracy": round(snap["correct"] * 100.0 / answered, 1) if answered else 0.0,
        "types_completed": int(snap["types_passed"]),
        "sections_completed": int(snap["sections_completed"]),
        "chapter_completed": bool(snap["completed"]),
    }


def _chapter_review_rotation_summary(run: dict[str, Any], skill_id: str) -> dict[str, Any]:
    """Section + chapter state for the review header, derived only from the run's attempts."""
    from core import practice_type_rotation as ptr
    from core.chapter_review_run import section_statuses

    keys = next((k for sid, k in run["sections"] if sid == skill_id), [])
    statuses = section_statuses(run["statuses"], skill_id, keys)
    state = session.get(ptr.SESSION_KEY)
    counts = {
        s: sum(1 for v in statuses.values() if v == s)
        for s in (ptr.STATUS_UNSEEN, ptr.STATUS_PASSED, ptr.STATUS_WEAK)
    }
    section_completed = bool(keys) and counts[ptr.STATUS_PASSED] == len(keys)
    snap = run["snapshot"]
    next_section = snap["current_section"] if section_completed and not snap["completed"] else ""
    return {
        "round": int(state.get("r", 1)) if isinstance(state, dict) and state.get("run") == run["run_id"] else 1,
        "total_types": len(keys),
        "status_counts": counts,
        "weak_types": sorted(k for k, v in statuses.items() if v == ptr.STATUS_WEAK),
        "section_completed": section_completed,
        "next_section_skill_id": next_section,
        "chapter_completed": bool(snap["completed"]),
        "chapter_summary": _chapter_review_summary(run),
        "chapter_review": _chapter_review_snapshot(run),
    }


def _chapter_review_apply_verdict(skill_id: str, run_id: str, type_key: str, out: dict[str, Any]) -> None:
    """Refresh review state after the attempt row is committed (the attempt is the checkpoint)."""
    from core import practice_type_rotation as ptr
    from core.chapter_review_run import section_statuses

    student_id = _chapter_review_student_id()
    run = _chapter_review_load(skill_id, run_id, student_id) if student_id is not None else None
    if run is None:
        return
    pool = _practice_type_rotation_pool(skill_id, chapter_review=True)
    state = session.get(ptr.SESSION_KEY)
    if pool and ptr.matches(state, skill_id, pool["types"]) and state.get("run") == run_id:
        ptr.apply_statuses(state, pool["types"], section_statuses(run["statuses"], skill_id, pool["types"]))
        session[ptr.SESSION_KEY] = state
        session.modified = True
    summary = _chapter_review_rotation_summary(run, skill_id)
    if type_key:
        summary["type_key"] = type_key
        summary["type_status"] = run["statuses"].get((skill_id, type_key), ptr.STATUS_UNSEEN)
    out["practice_type_rotation"] = summary


def _fixed_row_already_credited(skill_id: str, current_question: Any) -> bool:
    """True when this student already has a correct, recorded answer to the same graded fixed textbook question."""
    if not isinstance(current_question, dict) or is_guest_demo() or not getattr(current_user, "is_authenticated", False):
        return False
    try:
        from core.fixed_textbook_practice import load_entries
        from models import PracticeAttempt

        entry = load_entries().get(int(current_question.get("textbook_example_id") or 0))
        if not entry or entry.get("mode") != "graded" or str(entry.get("skill_id")) != str(skill_id):
            return False
        stem = str(current_question.get("question_text") or "").strip()
        return bool(stem) and db.session.query(PracticeAttempt.id).filter_by(
            student_id=current_user.id, skill_id=skill_id, question_text=stem, is_correct=True).first() is not None
    except Exception:  # noqa: BLE001 - never block a verdict because of the credit lookup
        return False


def _emit_check_result(
    question_uid: str,
    skill_id: str,
    result: dict[str, Any],
    *,
    record_progress: bool = True,
    attempt_context: dict[str, Any] | None = None,
    skip_practice_attempt: bool = False,
    reveal_incorrect_answer: bool = True,
) -> Any:
    uid = str(question_uid or session.get("current_question_uid", "")).strip()
    out = dict(result)
    ctx = attempt_context if isinstance(attempt_context, dict) else {}
    cr_run_id = "" if is_guest_demo() else str(ctx.get("chapter_review_run_id") or "")
    cr_type_key = str(ctx.get("chapter_review_type_key") or "")
    current_question = ctx.get("current_question")
    chapter1_assisted = True
    # Snapshot before ordinary mastery code clears any tutoring marker.
    if isinstance(current_question,dict) and skill_id.startswith("jh_數學1上_"):
        from core.adaptive_chapter_runtime import enabled as chapter1_enabled
        if chapter1_enabled():
            from core.practice_type_mastery import question_was_assisted
            chapter1_assisted=question_was_assisted(session,uid)
    if isinstance(current_question, dict):
        from core.gencode.answer_grading import attach_correct_answer_feedback

        kx51_op = str(current_question.get("problem_type_id") or "") if skill_id.startswith("jh_數學1下_") else ""
        kx2up_table=(skill_id.startswith("jh_數學2上_") and current_question.get("problem_type_id") in {"junior_kx_2up_12_src01","junior_kx_2up_12_src21"})
        kx2up_stats=(skill_id.startswith("jh_數學2上_") and str(current_question.get("problem_type_id") or "").startswith("junior_kx_2up_51_src"))
        kx2down = (skill_id.startswith("jh_數學2下_") and str(current_question.get("problem_type_id") or "").startswith("junior_kx_2down_"))
        kx3up = (skill_id.startswith("jh_數學3上_") and str(current_question.get("problem_type_id") or "").startswith("junior_kx_3up_"))
        kx3down = (skill_id.startswith("jh_數學3下_") and str(current_question.get("problem_type_id") or "").startswith("junior_kx_3down_"))
        if (kx51_op == "junior_kx_1down_51_src07" or (skill_id.startswith("jh_數學2上_") and str(current_question.get("problem_type_id") or "").startswith("junior_kx_2up_")) or kx2down or kx3up or kx3down) and out.get("correct") is False:
            reveal_incorrect_answer = False
        if reveal_incorrect_answer:
            out = attach_correct_answer_feedback(out, current_question)
        else:
            # Correct/incorrect status and diagnostic fields are public; the
            # shared answer display would expose the solution before a retry.
            out.setdefault("all_correct", out.get("correct") is True)
            if (skill_id.startswith("jh_數學2上_") or kx2down or kx3up or kx3down) and out.get("correct") is False:
                out.pop("expected_answer", None)
                out["per_part_results"] = [
                    {k: p[k] for k in ("key", "label", "correct", "reason") if k in p}
                    for p in out.get("per_part_results") or [] if isinstance(p, dict)
                ]
        if kx51_op in {"junior_kx_1down_51_src06", "junior_kx_1down_51_src35", *[f"junior_kx_1down_61_src{n:02d}" for n in (5,12,13,14,15,33,37)]} and out.get("correct") is True:
            ref=current_question.get("reference_image")
            if isinstance(ref,str) and len(ref)<500000 and ref.startswith("data:image/svg+xml;base64,"):
                out["reference_image"]=ref
            if kx51_op.startswith("junior_kx_1down_61_src"):out["geometry_reference_solution"]=current_question.get("reference_solution") or []
        if kx2up_stats and current_question.get("problem_type_id") in {f"junior_kx_2up_51_src{n:02d}" for n in (3,7,9,10)} and out.get("correct") is True:
            ref=current_question.get("reference_image")
            if isinstance(ref,str) and len(ref)<500000 and ref.startswith("data:image/svg+xml;base64,"):out["reference_image"]=ref
        if out.get("correct") is True and skill_id.startswith("jh_數學2上_") and current_question.get("problem_type_id") in {"junior_kx_2up_31_src35","junior_kx_2up_32_src19","junior_kx_2up_41_src11","junior_kx_2up_41_src18","junior_kx_2up_41_src31","junior_kx_2up_42_src30","junior_kx_2up_51_src21"}:
            out["junior_reference_solution"]=current_question.get("reference_solution") or []
        if out.get("correct") is True and kx2down and current_question.get("problem_type_id") in {'junior_kx_2down_11_src29','junior_kx_2down_12_src27','junior_kx_2down_13_src08','junior_kx_2down_13_src17','junior_kx_2down_13_src26','junior_kx_2down_21_src18','junior_kx_2down_21_src19','junior_kx_2down_21_src20','junior_kx_2down_21_src21','junior_kx_2down_21_src37','junior_kx_2down_21_src40','junior_kx_2down_31_src05','junior_kx_2down_31_src14','junior_kx_2down_31_src16','junior_kx_2down_31_src19','junior_kx_2down_31_src36'}:
            out["junior_reference_solution"]=current_question.get("reference_solution") or []
        if out.get("correct") is True and (kx3up or kx3down):
            out["junior_reference_solution"]=current_question.get("reference_solution") or []
        worked = current_question.get("worked_solution") or {}
        if worked.get("kind") == "b1_remainder_factor":
            if (type(out.get("correct")) is bool and not out.get("system_error")
                    and not out.get("invalid_input") and out.get("graded") is not False
                    and out.get("status", "") in {"", "correct", "incorrect"}):
                out["worked_solution"] = dict(worked)
                if out["correct"] is False:
                    errors = [part for part in (out.get("per_part_results") or [])
                              if isinstance(part, dict) and part.get("correct") is False]
                    if errors and len(out.get("per_part_results") or []) > 1:
                        labels = "、".join(str(part.get("label") or part.get("key")) for part in errors)
                        out["worked_solution"]["diagnostic"] = f"{labels} 尚未正確。請對照對應步驟重算。"
                    else:
                        out["worked_solution"]["diagnostic"] = "請先確認代入的是除式等於 0 的根，再比對以下各步。"
        elif out.get("correct") is True and worked:
            out["worked_solution"] = worked
    if uid:
        out["question_uid"] = uid
    _verdict_status = str(out.get("status", "")).strip()
    if record_progress and out.get("correct") is not None and (
        _verdict_status in ("correct", "incorrect")
        or (_verdict_status == "" and not out.get("system_error") and not out.get("invalid_input"))
    ) and not cr_run_id:
        _practice_type_rotation_apply_verdict(uid, skill_id, out)
    # Guest Demo is interactive but read-only.  The checker has already run by
    # the time this helper is called, so return the normal grading payload
    # before touching question history, streak/mastery state, or any DB-backed
    # persistence that requires a real student id.
    if is_guest_demo():
        return jsonify(out)
    # Only mark the question as answered in the store when the result carries a
    # definitive verdict (correct / incorrect). parse_error and system_error are
    # not genuine student answers and must not pollute the question store.
    _status = str(out.get("status", "")).strip()
    _is_gradable = _status in ("correct", "incorrect") or (
        _status == "" and not out.get("system_error") and not out.get("invalid_input")
    )
    if record_progress and _is_gradable and out.get("correct") is True and _fixed_row_already_credited(skill_id, current_question):
        # A fixed textbook question can be opened again at will: it counts towards streak / mastery / ability once per student, so repeating
        # it with the same correct answer cannot push them up.  The verdict is still shown.
        record_progress = False
        try:
            progress_row = db.session.query(Progress).filter_by(user_id=current_user.id, skill_id=skill_id).first()
            out["consecutive_correct"] = int(progress_row.consecutive_correct if progress_row else 0)
        except Exception:  # noqa: BLE001 - display only
            pass
    submission_id = str(ctx.get("handwriting_submission_id") or "")
    image_sha256 = str(ctx.get("handwriting_image_sha256") or "")
    if submission_id:
        out["handwriting_submission_id"] = submission_id
        out["handwriting_image_sha256"] = image_sha256
        out["checker_input"] = ctx.get("user_answer")
        out["checker_result"] = "correct" if bool(out.get("correct", False)) else "incorrect"
        if skill_id.startswith("gh_"):
            # Parse/missing-field feedback does not produce a trusted checker
            # verdict. The tutor can still help without linking to one.
            out["handwriting_tutor_can_link_grade"] = bool(uid and _is_gradable)
    if uid and _is_gradable:
        mark_question_answered(
            uid,
            out,
            handwriting_submission_id=submission_id,
        )
        # Preserve the checker verdict for chat tutoring.  The browser and the
        # tutor model are not authorities and therefore cannot set this state.
        authoritative_result = {
            "question_uid": uid,
            "correct": bool(out.get("correct", False)),
            "status": "correct" if bool(out.get("correct", False)) else "incorrect",
        }
        if submission_id:
            authoritative_result["handwriting_submission_id"] = submission_id
        session["chat_tutor_authoritative_result"] = authoritative_result
        session.modified = True
    if submission_id:
        current_app.logger.info(
            "[HANDWRITING SUBMISSION] submission_id=%s question_uid=%s image_sha256=%s "
            "checker_input=%r checker_result=%s",
            submission_id,
            uid,
            image_sha256,
            ctx.get("user_answer"),
            out["checker_result"],
        )
    pending_write = False
    practice_attempt = None
    b1_was_complete_before = None
    b1_mastery_write_attempted = False
    assisted_correct_without_mastery = False
    if record_progress and _is_gradable and not is_guest_demo():
        try:
            update_progress(current_user.id, skill_id, bool(out.get("correct", False)), commit=False)
            pending_write = True
        except Exception:
            db.session.rollback()
            current_app.logger.exception(
                "[PRACTICE] update_progress failed student_id=%s skill_id=%s",
                getattr(current_user, "id", None),
                skill_id,
            )
    if (
        record_progress
        and _is_gradable
        and not is_guest_demo()
        and out.get("correct") is not None
    ):
        chapter_review_fields = (
            {"source": SOURCE_CHAPTER_REVIEW, "session_id": cr_run_id, "problem_type_id": cr_type_key or None}
            if cr_run_id
            else {}
        )
        practice_attempt = persist_practice_attempt(
            skill_id=skill_id,
            is_correct=bool(out.get("correct", False)),
            user_answer=ctx.get("user_answer"),
            current_question=ctx.get("current_question"),
            question_uid=uid or None,
            commit=False,
            **chapter_review_fields,
        )
        pending_write = pending_write or practice_attempt is not None
    # The notebook is derived from the same authoritative checker verdict and
    # canonical attempt transaction.  It never trusts a browser-supplied
    # `correct` flag or a naked mistake id.
    review_context = session.get("mistake_notebook_review")
    active_review = (
        review_context if isinstance(review_context, dict)
        and str(review_context.get("question_uid") or "") == uid
        and str(review_context.get("skill_id") or "") == skill_id
        else None
    )
    if practice_attempt is not None:
        try:
            db.session.flush()
            if active_review:
                recorded, resolved = record_active_review_verdict(
                    mistake_id=int(active_review["mistake_id"]),
                    student_id=current_user.id,
                    retry_attempt=practice_attempt,
                    current_question=ctx.get("current_question"),
                    is_correct=bool(out.get("correct", False)),
                )
                if not recorded:
                    current_app.logger.warning(
                        "[MistakeNotebook] rejected review verdict due to context mismatch student_id=%s mistake_id=%s",
                        current_user.id, active_review.get("mistake_id"),
                    )
                elif resolved:
                    out["mistake_notebook_review_completed"] = True
                    out["mistake_notebook_message"] = "這題已從錯題本完成複習 ✓"
                    session.pop("mistake_notebook_review", None)
                    session.modified = True
            elif not bool(out.get("correct", False)):
                create_active_mistake(
                    student_id=current_user.id,
                    attempt=practice_attempt,
                    question=ctx.get("current_question") or {},
                    user_answer=ctx.get("user_answer"),
                )
            # B1: persist Generator problem-type mastery (does not revoke other mastered types).
            try:
                from core.practice_type_mastery import (
                    clear_question_assisted,
                    get_skill_type_progress,
                    is_b1_type_mastery_skill,
                    question_was_assisted,
                    record_type_attempt,
                )

                cq = ctx.get("current_question") if isinstance(ctx.get("current_question"), dict) else {}
                if is_b1_type_mastery_skill(skill_id) and not (cq.get("practice_stage_review") or cq.get("remainder_stage_review")):
                    meta = cq.get("metadata") if isinstance(cq.get("metadata"), dict) else {}
                    pt = str(
                        cq.get("mastery_problem_type_id") or ""
                    ) if skill_id.startswith("vh_數學B4_") or (
                        skill_id.startswith(("gh_", "jh_")) and cq.get("mastery_problem_type_id")
                    ) else str(
                        cq.get("problem_type_id")
                        or meta.get("problem_type_id")
                        or cr_type_key
                        or ""
                    ).strip()
                    assisted = question_was_assisted(session, uid)
                    if b1_was_complete_before is None:
                        b1_was_complete_before = bool(
                            get_skill_type_progress(int(current_user.id), skill_id).get("complete")
                        )
                    record_type_attempt(
                        user_id=int(current_user.id),
                        skill_id=skill_id,
                        problem_type_id=pt,
                        is_correct=bool(out.get("correct", False)),
                        question_uid=uid or None,
                        practice_attempt_id=int(getattr(practice_attempt, "id", 0) or 0) or None,
                        assisted=assisted,
                        commit=False,
                    )
                    b1_mastery_write_attempted = True
                    if (bool(out.get("correct", False)) and assisted
                            and str(cq.get("problem_type_id") or "").startswith(
                                ("m4a_u05_", "m4a_u06_", "m4a_u07_", "m4a_u08_", "elective_a1_u01_", "elective_a1_u02_", "elective_a1_u03_", "elective_a1_u04_", "elective_a1_u05_", "elective_a1_u06_", "elective_a2_u01_", "elective_a2_u02_", "elective_a2_u03_", "elective_a2_u04_", "elective_a2_u05_", "elective_a2_u06_", "elective_a2_u07_"))):
                        assisted_correct_without_mastery = True
                    if bool(out.get("correct", False)) and not assisted:
                        clear_question_assisted(session, uid)
            except Exception:
                current_app.logger.exception(
                    "[B1 type mastery] record failed student_id=%s skill_id=%s",
                    getattr(current_user, "id", None),
                    skill_id,
                )
        except Exception:
            db.session.rollback()
            pending_write = False
            current_app.logger.exception(
                "[MistakeNotebook] answer persistence failed student_id=%s skill_id=%s",
                getattr(current_user, "id", None), skill_id,
            )
    answer_persisted = False
    if pending_write:
        try:
            db.session.commit()
            answer_persisted = True
        except Exception:
            db.session.rollback()
            current_app.logger.exception(
                "[PRACTICE] answer transaction failed student_id=%s skill_id=%s",
                getattr(current_user, "id", None),
                skill_id,
            )
    if answer_persisted and record_progress and _is_gradable and isinstance(current_question,dict) and skill_id.startswith("jh_數學1上_"):
        # Add separate adaptive evidence only after standard commit succeeded.
        try:
            from core.adaptive_chapter_runtime import record_ordinary_observation
            nav_offer=record_ordinary_observation(current_question,ctx.get("user_answer"),out,
                assisted=chapter1_assisted,handwriting=bool(submission_id))
            if nav_offer:out["chapter1_navigation_offer"]=nav_offer
        except Exception:
            db.session.rollback()
            current_app.logger.warning("[adaptive chapter1] ordinary evidence unavailable",exc_info=True)
    if assisted_correct_without_mastery and out.get("correct") is True:
        notice = "本次答對使用過 AI 助教，不計入掌握。請在下一題同題型的變化題獨立答對。"
        current_result = str(out.get("result") or "答對了！")
        if notice not in current_result:
            out["result"] = current_result.rstrip() + " " + notice
        out["assisted_mastery_notice"] = notice
    if cr_run_id and record_progress and _is_gradable:
        _chapter_review_apply_verdict(skill_id, cr_run_id, cr_type_key, out)
    if record_progress and _is_gradable and not is_guest_demo():
        progress = db.session.query(Progress).filter_by(
            user_id=current_user.id,
            skill_id=skill_id,
        ).first()
        from core.skill_card_mastery import get_pass_target

        out["consecutive_correct"] = int(progress.consecutive_correct if progress else 0)
        out["pass_target"] = get_pass_target(skill_id)
        try:
            from core.practice_type_mastery import (
                build_skill_completion_payload,
                is_b1_type_mastery_skill,
            )
            from flask import url_for

            if is_b1_type_mastery_skill(skill_id):
                completion = build_skill_completion_payload(
                    user_id=int(current_user.id),
                    skill_id=skill_id,
                    was_complete_before=bool(b1_was_complete_before),
                    persisted=bool(answer_persisted and b1_mastery_write_attempted),
                )
                mp = completion["progress"]
                out["progress_mode"] = "problem_type_mastery"
                out["consecutive_correct"] = int(mp.get("mastered_count") or 0)
                out["pass_target"] = int(mp.get("total_types") or 0)
                out["mastered_types"] = int(mp.get("mastered_count") or 0)
                out["total_types"] = int(mp.get("total_types") or 0)
                out["skill_complete"] = bool(completion.get("skill_complete"))
                out["skill_just_completed"] = bool(completion.get("skill_just_completed"))
                out["chapter_just_completed"] = bool(completion.get("chapter_just_completed"))
                out["volume_just_completed"] = bool(completion.get("volume_just_completed"))
                out["celebration_kind"] = str(completion.get("celebration_kind") or "skill")
                out["progress_display"] = str(mp.get("display_label") or "")
                if mp.get("stages"):
                    out["practice_stages"] = mp["stages"]
                next_skill = completion.get("next_nav") or completion.get("next_skill")
                out["dashboard_url"] = url_for("dashboard")
                if isinstance(next_skill, dict):
                    out["next_nav_kind"] = str(next_skill.get("nav_kind") or "")
                    out["next_button_label"] = str(
                        next_skill.get("button_label") or "返回學習儀表板"
                    )
                    out["celebration_kind"] = str(
                        next_skill.get("celebration_kind")
                        or out["celebration_kind"]
                        or "skill"
                    )
                    if next_skill.get("skill_id") and next_skill.get("target") == "practice":
                        out["next_skill_id"] = str(next_skill["skill_id"])
                        out["next_skill_name"] = str(
                            next_skill.get("skill_ch_name") or next_skill["skill_id"]
                        )
                        out["next_skill_url"] = url_for(
                            "practice.practice", skill_id=str(next_skill["skill_id"])
                        )
                        out["next_target_url"] = out["next_skill_url"]
                    else:
                        out["next_skill_id"] = None
                        out["next_skill_name"] = None
                        out["next_skill_url"] = None
                        out["next_target_url"] = out["dashboard_url"]
                else:
                    out["next_nav_kind"] = None
                    out["next_button_label"] = None
                    out["next_skill_id"] = None
                    out["next_skill_name"] = None
                    out["next_skill_url"] = None
                    out["next_target_url"] = None
        except Exception:
            current_app.logger.exception(
                "[B1 type mastery] progress read failed student_id=%s skill_id=%s",
                getattr(current_user, "id", None),
                skill_id,
            )
    return jsonify(out)


def _record_compact_practice_progress(skill_id: str, is_correct: bool) -> None:
    """Keep adaptive review hints small enough for Flask's cookie session."""
    if is_guest_demo():
        return
    import time

    sid = str(skill_id or "").strip()
    if not sid:
        return
    history = session.get("review_history")
    if not isinstance(history, list):
        history = []
    history.append({"skill_id": sid[:80], "correct": bool(is_correct), "timestamp": int(time.time())})
    session["review_history"] = history[-3:]

    stats = session.get("skill_stats")
    if not isinstance(stats, dict):
        stats = {}
    st = stats.get(sid)
    if not isinstance(st, dict):
        st = {"attempts": 0, "correct": 0, "wrong": 0, "fail_streak": 0}
    st = {
        "attempts": int(st.get("attempts", st.get("a", 0)) or 0) + 1,
        "correct": int(st.get("correct", st.get("c", 0)) or 0),
        "wrong": int(st.get("wrong", st.get("w", 0)) or 0),
        "fail_streak": int(st.get("fail_streak", st.get("f", 0)) or 0),
    }
    if is_correct:
        st["correct"] += 1
        st["fail_streak"] = 0
    else:
        st["wrong"] += 1
        st["fail_streak"] += 1
    stats[sid] = st
    if len(stats) > 8:
        keep = set(x.get("skill_id") for x in session["review_history"] if isinstance(x, dict))
        for key in list(stats.keys()):
            if len(stats) <= 8:
                break
            if key not in keep:
                stats.pop(key, None)
    session["skill_stats"] = stats
    for key in ("current_data", "current_question", "correct_answer"):
        session.pop(key, None)
    session.modified = True


def _log_runtime_generate_payload(skill_id: str, payload: dict[str, Any], *, module_file: str = "") -> None:
    from flask import session as flask_session

    meta = payload.get("metadata") if isinstance(payload.get("metadata"), dict) else {}
    ac = payload.get("answer_contract") if isinstance(payload.get("answer_contract"), dict) else {}
    cookie_ref = flask_session.get("practice_ref") if isinstance(flask_session.get("practice_ref"), dict) else {}
    current_app.logger.info("[PRACTICE RUNTIME generate] response.skill_id=%s", skill_id)
    current_app.logger.info("[PRACTICE RUNTIME generate] response.question_uid=%s", payload.get("question_uid"))
    current_app.logger.info("[PRACTICE RUNTIME generate] stored.skill_id=%s", cookie_ref.get("skill_id"))
    current_app.logger.info("[PRACTICE RUNTIME generate] stored.question_uid=%s", cookie_ref.get("question_uid"))
    current_app.logger.info(
        "[PRACTICE RUNTIME generate] cookie_session_size_estimate=%s",
        estimate_session_cookie_bytes(),
    )
    current_app.logger.info("[PRACTICE RUNTIME generate] skill_id=%s", skill_id)
    current_app.logger.info("[PRACTICE RUNTIME generate] module_file=%s", module_file or "")
    current_app.logger.info("[PRACTICE RUNTIME generate] problem_type_id=%s", payload.get("problem_type_id"))
    current_app.logger.info("[PRACTICE RUNTIME generate] question_text=%s", payload.get("question_text"))
    current_app.logger.info("[PRACTICE RUNTIME generate] answer=%r type=%s", payload.get("answer"), type(payload.get("answer")).__name__)
    current_app.logger.info(
        "[PRACTICE RUNTIME generate] correct_answer=%r type=%s",
        payload.get("correct_answer"),
        type(payload.get("correct_answer")).__name__,
    )
    current_app.logger.info("[PRACTICE RUNTIME generate] display_answer=%s", payload.get("display_answer"))
    current_app.logger.info("[PRACTICE RUNTIME generate] answer_contract=%s", ac)
    current_app.logger.info("[PRACTICE RUNTIME generate] checker=%s equivalence=%s", payload.get("checker"), payload.get("equivalence"))
    current_app.logger.info(
        "[PRACTICE RUNTIME generate] metadata.presentation_mode=%s metadata.semantic_answer=%s",
        meta.get("presentation_mode"),
        meta.get("semantic_answer"),
    )


def _log_runtime_check_session(
    skill_id: str,
    user_answer: Any,
    current: dict[str, Any],
    *,
    selected_checker: str = "",
    checker_result: bool | None = None,
    feedback_display: str = "",
) -> None:
    meta = current.get("metadata") if isinstance(current.get("metadata"), dict) else {}
    ac = current.get("answer_contract") if isinstance(current.get("answer_contract"), dict) else {}
    current_app.logger.info("[PRACTICE RUNTIME check] skill_id=%s", skill_id)
    current_app.logger.info("[PRACTICE RUNTIME check] user_answer=%r", user_answer)
    current_app.logger.info("[PRACTICE RUNTIME check] question_text=%s", current.get("question_text"))
    current_app.logger.info("[PRACTICE RUNTIME check] answer=%r type=%s", current.get("answer"), type(current.get("answer")).__name__)
    current_app.logger.info(
        "[PRACTICE RUNTIME check] correct_answer=%r type=%s",
        current.get("correct_answer"),
        type(current.get("correct_answer")).__name__,
    )
    current_app.logger.info("[PRACTICE RUNTIME check] display_answer=%s", current.get("display_answer"))
    current_app.logger.info("[PRACTICE RUNTIME check] answer_contract=%s", ac)
    current_app.logger.info("[PRACTICE RUNTIME check] checker=%s equivalence=%s", current.get("checker"), current.get("equivalence"))
    current_app.logger.info(
        "[PRACTICE RUNTIME check] metadata.presentation_mode=%s metadata.semantic_answer=%s",
        meta.get("presentation_mode"),
        meta.get("semantic_answer"),
    )
    current_app.logger.info(
        "[PRACTICE RUNTIME check] selected_checker=%s checker_result=%s feedback_display_answer=%s",
        selected_checker,
        checker_result,
        feedback_display,
    )


_ADAPTIVE_UNIT_METADATA = {
    "jh_數學1上_FourArithmeticOperationsOfIntegers": "整數四則運算",
    "jh_數學1上_FourArithmeticOperationsOfNumbers": "數的四則運算",
    "jh_數學2上_FourOperationsOfRadicals": "根式的四則運算",
    "jh_數學1上_OperationsOnLinearExpressions": "一元一次式的運算",
    "jh_數學2上_FourArithmeticOperationsOfPolynomial": "多項式的四則運算",
}


def _resolve_adaptive_unit_name(skill_id, requested_unit_name=""):
    """Resolve display metadata from the canonical skill identity, not query text."""
    canonical_name = _ADAPTIVE_UNIT_METADATA.get(str(skill_id or "").strip())
    if canonical_name:
        return canonical_name
    requested = str(requested_unit_name or "").strip()
    return requested or "未指定單元"


def _resolve_b4_chapter_adaptive_entry(
    *,
    mode: str,
    curriculum: str,
    volume: str,
    chapter_id: str,
    skill_ids: str,
) -> tuple[dict[str, object], bool]:
    """
    Phase 5B-Fix-A bridge (extended in Phase 6N for Chap2):
    Resolve B4 Chapter 1/2 chapter-mode entry to deterministic adaptive pool.
    """
    normalized_mode = str(mode or "").strip().lower()
    normalized_curriculum = str(curriculum or "").strip().lower()
    normalized_volume = str(volume or "").strip()
    normalized_chapter_id = str(chapter_id or "").strip()
    normalized_skill_ids = str(skill_ids or "").strip()

    # --- B4 Chapter 1 (??蝯?) ---
    legacy_hit = normalized_mode == "single" and normalized_skill_ids == "1 排列組合"
    chapter1_hit = (
        normalized_mode == "chapter"
        and normalized_curriculum == "vocational"
        and normalized_volume == "數學B4"
        and normalized_chapter_id == "1"
    )
    if legacy_hit or chapter1_hit:
        unit_skill_ids = get_b4_chapter1_curriculum_progression(include_free_response=False)
        starter_pool = starter_b4_candidates(unit_skill_ids) or unit_skill_ids
        starter_skill_id = starter_pool[0] if starter_pool else ""
        return (
            {
                "entry_mode": "chapter",
                "compat_path_used": legacy_hit,
                "unit_name": "技高數學：排列組合",
                "unit_skill_ids": unit_skill_ids,
                "bootstrap_unit_skill_ids": starter_pool,
                "starter_skill_id": starter_skill_id,
                "chapter_id": "1",
                "volume": "數學B4",
                "curriculum": "vocational",
            },
            True,
        )

    # --- B4 Chapter 2 (璈?) ??Phase 6N ---
    chapter2_hit = (
        normalized_mode == "chapter"
        and normalized_curriculum == "vocational"
        and normalized_volume == "數學B4"
        and normalized_chapter_id == "2"
    )
    if chapter2_hit:
        unit_skill_ids = list(B4_CHAP2_CHAPTER_SKILL_IDS)
        starter_skill_id = unit_skill_ids[0] if unit_skill_ids else ""
        return (
            {
                "entry_mode": "chapter",
                "compat_path_used": False,
                "unit_name": "技高數學：機率",
                "unit_skill_ids": unit_skill_ids,
                "bootstrap_unit_skill_ids": unit_skill_ids,
                "starter_skill_id": starter_skill_id,
                "chapter_id": "2",
                "volume": "數學B4",
                "curriculum": "vocational",
                "b4_chap2_chapter_mode": True,
                "diagnostic_total_steps": B4_CHAP2_CHAPTER_DIAGNOSTIC_TOTAL_STEPS,
            },
            True,
        )

    return {}, False


def _stable_b4_inner_seed(skill_id: str, gen_seed: int) -> int:
    """Derive a deterministic inner seed for B4 router selection."""
    raw = f"b4-router::{skill_id}::{int(gen_seed)}"
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    # Keep seed bounded to avoid pathological long sampling loops in some generators.
    return (int(digest[:8], 16) % 1_000_000) + 1


def _is_b4_tree_diagram_request(skill_id: str | None = None, problem_type: str | None = None) -> bool:
    return (
        str(skill_id or "").strip() == B4_TREE_DIAGRAM_FREE_RESPONSE_SKILL_ID
        or str(problem_type or "").strip() == B4_TREE_DIAGRAM_PROBLEM_TYPE
    )


def _is_b4_pascal_triangle_request(skill_id: str | None = None, problem_type: str | None = None) -> bool:
    return (
        str(skill_id or "").strip() == B4_PASCAL_TRIANGLE_FREE_RESPONSE_SKILL_ID
        or str(problem_type or "").strip() == B4_PASCAL_TRIANGLE_PROBLEM_TYPE
    )


def _resolve_b4_tree_diagram_variant(variant: str | None = None, tree_diagram_index: int | None = None) -> str:
    if tree_diagram_index is not None:
        return B4_TREE_DIAGRAM_VARIANTS[tree_diagram_index % len(B4_TREE_DIAGRAM_VARIANTS)]
    selected_variant = (variant or B4_TREE_DIAGRAM_DEFAULT_VARIANT).strip() or B4_TREE_DIAGRAM_DEFAULT_VARIANT
    return selected_variant


def _resolve_b4_pascal_triangle_variant(pascal_triangle_index: int | None = None) -> str:
    idx = int(pascal_triangle_index or 0)
    return B4_PASCAL_TRIANGLE_VARIANTS[idx % len(B4_PASCAL_TRIANGLE_VARIANTS)]


def _build_b4_tree_diagram_runtime_payload(
    variant: str | None = None,
    tree_diagram_index: int | None = None,
) -> dict:
    from core.vocational_math_b4.free_response.tree_diagram_judge import build_tree_diagram_listing_payload

    selected_variant = _resolve_b4_tree_diagram_variant(variant, tree_diagram_index)
    payload_index = tree_diagram_index // len(B4_TREE_DIAGRAM_VARIANTS) if tree_diagram_index is not None else None
    if payload_index is None:
        previous_current = get_current() or {}
        previous_question_text = str(previous_current.get("question_text") or "")
        previous_scenario_id = str(previous_current.get("scenario_id") or "")
        previous_family = str(previous_current.get("scenario_family") or "")
        previous_param_sig = str(previous_current.get("parameter_signature") or "")
        previous_outcome_sig = str(previous_current.get("outcome_set_signature") or "")
        retry_count = 0
        retry_limit = 3
        payload = build_tree_diagram_listing_payload(
            selected_variant,
            index=random.randint(0, 199),
        )
        while retry_count < retry_limit:
            duplicate_hit = (
                (str(payload.get("question_text") or "") and str(payload.get("question_text") or "") == previous_question_text)
                or (str(payload.get("scenario_id") or "") and str(payload.get("scenario_id") or "") == previous_scenario_id)
                or (str(payload.get("scenario_family") or "") and str(payload.get("scenario_family") or "") == previous_family)
                or (str(payload.get("parameter_signature") or "") and str(payload.get("parameter_signature") or "") == previous_param_sig)
                or (str(payload.get("outcome_set_signature") or "") and str(payload.get("outcome_set_signature") or "") == previous_outcome_sig)
            )
            if not duplicate_hit:
                break
            retry_count += 1
            payload = build_tree_diagram_listing_payload(
                selected_variant,
                index=random.randint(0, 199),
            )
    else:
        payload = build_tree_diagram_listing_payload(selected_variant, index=payload_index)
    return {
        "question_text": payload["question_text"],
        "correct_answer": "",
        "answer_type": "handwriting",
        "answer_input_type": "handwriting",
        "answer": "",
        "problem_type": payload["problem_type_id"],
        "problem_type_id": payload["problem_type_id"],
        "runtime_mode": "visual_or_handwriting_ai_checked",
        "check_mode": "handwriting_ai_checked",
        "grading_mode": "ai_judged_free_response",
        "variant": payload["variant"],
        "expected_count": payload["expected_count"],
        "expected_paths": payload["expected_paths"],
        "path_labels": payload.get("path_labels", []),
        "requires_listing_or_tree": payload.get("requires_listing_or_tree", True),
        "requires_handwriting": True,
        "scenario_family": payload.get("scenario_family", "tree_diagram_counting"),
        "scenario_id": payload.get("scenario_id", ""),
        "parameter_signature": payload.get("parameter_signature", ""),
        "outcome_set_signature": payload.get("outcome_set_signature", ""),
        "tree_depth": payload.get("tree_depth"),
        "branch_counts": payload.get("branch_counts", []),
        "context_signature": payload.get("context_signature", ""),
        "expected_answer_schema": payload.get("expected_answer_schema", {}),
        "rubric": payload.get("rubric", []),
        "textbook_alignment_note": payload.get("textbook_alignment_note", ""),
        "visual_backed": True,
        "visual_asset_type": "tree_diagram_template",
        "context_string": "",
    }


def _build_b4_pascal_triangle_runtime_payload(
    pascal_triangle_index: int | None = None,
) -> dict:
    from core.vocational_math_b4.free_response.pascal_triangle_judge import build_pascal_triangle_payload

    idx = int(pascal_triangle_index or 0)
    selected_variant = _resolve_b4_pascal_triangle_variant(idx)
    payload_index = idx // len(B4_PASCAL_TRIANGLE_VARIANTS)
    payload = build_pascal_triangle_payload(selected_variant, index=payload_index)
    return {
        "question_text": payload["question_text"],
        "correct_answer": "",
        "answer_type": "handwriting",
        "answer_input_type": "handwriting",
        "answer": "",
        "problem_type": payload["problem_type_id"],
        "problem_type_id": payload["problem_type_id"],
        "runtime_mode": "visual_or_handwriting_ai_checked",
        "check_mode": "handwriting_ai_checked",
        "grading_mode": "ai_assisted_review",
        "variant": payload["variant"],
        "n": payload.get("n"),
        "expected_row": payload.get("expected_row", []),
        "expected_terms": payload.get("expected_terms", []),
        "expected_expansion": payload.get("expected_expansion", ""),
        "requires_handwriting": True,
        "requires_teacher_review": True,
        "visual_backed": True,
        "visual_asset_type": "pascal_triangle_template",
        "context_string": "",
    }

def _is_choice_question(current_question: dict) -> bool:
    answer_input_type = str(current_question.get("answer_input_type", "")).strip().lower()
    answer_type = str(current_question.get("answer_type", "")).strip().lower()
    checker_type = str(current_question.get("checker_type", "")).strip().lower()
    question_type = str(current_question.get("question_type", "")).strip().lower()
    choices = current_question.get("choices") or current_question.get("options") or []
    return bool(choices) or answer_input_type == "choice" or answer_type == "choice" or ("choice" in checker_type) or question_type == "multiple_choice"


def _strip_choice_leading_label(text: str) -> str:
    s = str(text or "").strip()
    s = s.replace("（", "(").replace("）", ")")
    s = re.sub(r"^\s*\(\s*([A-Za-z])\s*\)\s*", "", s)
    s = re.sub(r"^\s*([A-Za-z])\s*[.)]\s*", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def _choice_item_label_text(choice: object, index: int) -> tuple[str, str]:
    if isinstance(choice, dict):
        label = str(choice.get("label", "")).strip().upper() or chr(ord("A") + index)
        text = str(choice.get("text") or choice.get("content") or choice.get("value") or "").strip()
        return label, text
    return chr(ord("A") + index), str(choice or "").strip()


def _choice_alias_to_index(token: str) -> int | None:
    t = str(token or "").strip()
    if not t:
        return None
    t = t.replace("（", "(").replace("）", ")")
    m = re.match(r"^\(?\s*([A-Za-z])\s*\)?[.)]?$", t)
    if m:
        idx = ord(m.group(1).upper()) - ord("A")
        return idx if 0 <= idx <= 25 else None
    m = re.match(r"^([1-9]\d*)$", t)
    if m:
        return int(m.group(1)) - 1
    return None


def _normalize_choice_for_compare(value: object, choices: list) -> str:
    raw = str(value or "").strip()
    if not raw:
        return ""
    idx = _choice_alias_to_index(raw)
    if idx is not None and 0 <= idx < len(choices):
        _, choice_text = _choice_item_label_text(choices[idx], idx)
        return _strip_choice_leading_label(choice_text)
    raw_no_label = _strip_choice_leading_label(raw)
    for i, ch in enumerate(choices):
        _, choice_text = _choice_item_label_text(ch, i)
        ch_text = _strip_choice_leading_label(choice_text)
        if raw_no_label == ch_text:
            return ch_text
        label, _ = _choice_item_label_text(ch, i)
        if raw_no_label.upper() == label:
            return ch_text
        if raw_no_label == str(i + 1):
            return ch_text
    return raw_no_label


def _choice_value_to_label(value: object, choices: list) -> str:
    raw = str(value or "").strip()
    if not raw:
        return ""
    idx = _choice_alias_to_index(raw)
    if idx is not None and 0 <= idx < len(choices):
        label, _ = _choice_item_label_text(choices[idx], idx)
        return label
    normalized = _normalize_choice_for_compare(raw, choices)
    for i, ch in enumerate(choices):
        label, choice_text = _choice_item_label_text(ch, i)
        if _strip_choice_leading_label(choice_text) == normalized:
            return label
    return ""


def _normalize_choice_alias_answer(value: str, current_question: dict) -> str:
    raw = str(value or "").strip()
    if not raw:
        return ""
    choices = current_question.get("choices") or current_question.get("options") or []
    label = _choice_value_to_label(raw, choices if isinstance(choices, list) else [])
    return label or raw


def _choice_display_label_and_text(correct_value: object, choices: list) -> str:
    label = _choice_value_to_label(correct_value, choices)
    if label:
        for i, ch in enumerate(choices):
            ch_label, ch_text_raw = _choice_item_label_text(ch, i)
            if ch_label == label:
                ch_text = _strip_choice_leading_label(ch_text_raw)
                return f"({label}) {ch_text}"
    return str(correct_value or "").strip()

def update_progress(user_id, skill_id, is_correct, *, commit=True):
    """
    ?湔?冽?脣漲 (Progress)
    V2.0 ?湔嚗????矽?渡?蝝??????蝑?/?舀活?貉?蝺渡???
    """
    progress = db.session.query(Progress).filter_by(user_id=user_id, skill_id=skill_id).first()
    now_time = datetime.now()

    if not progress:
        progress = Progress(
            user_id=user_id,
            skill_id=skill_id,
            consecutive_correct=1 if is_correct else 0,
            consecutive_wrong=0 if is_correct else 1,
            questions_solved=1,
            current_level=1,
            last_practiced=now_time
        )
        db.session.add(progress)
    else:
        progress.questions_solved += 1
        progress.last_practiced = now_time
        if is_correct:
            progress.consecutive_correct += 1
            progress.consecutive_wrong = 0
        else:
            progress.consecutive_correct = 0
            progress.consecutive_wrong += 1
    
    if commit:
        db.session.commit()

# ==========================================
# Routes (頝舐)
# ==========================================

@practice_bp.route('/adaptive_selection')
@login_required
def adaptive_selection_page():
    """Adaptive selection page."""
    from core.utils import format_vocational_b_section_display

    curriculum = request.args.get('curriculum', 'general')
    curriculum_map = {
        'general': '普通型高中',
        'vocational': '技術型高中',
        'junior_high': '國民中學',
    }

    rows = (
        db.session.query(SkillCurriculum.chapter, SkillCurriculum.display_order)
        .filter_by(curriculum=curriculum)
        .order_by(SkillCurriculum.display_order.asc(), SkillCurriculum.chapter.asc())
        .all()
    )
    chapter_list: list[str] = []
    seen: set[str] = set()
    for chapter, _order in rows:
        raw = str(chapter or "").strip()
        if not raw:
            continue
        # Display-only: collapse "向 量" style spacing without rewriting DB.
        label = format_vocational_b_section_display(raw, "") or raw
        label = " ".join(label.split())
        if label in seen:
            continue
        seen.add(label)
        chapter_list.append(label)

    return render_template(
        'adaptive_selection.html',
        chapters=chapter_list,
        curriculum=curriculum,
        curriculum_name=curriculum_map.get(curriculum, curriculum),
    )

@practice_bp.route('/adaptive_practice')
@login_required
def adaptive_practice_page():
    """Adaptive practice page."""
    mode = request.args.get('mode', 'single')
    skill_ids = request.args.get('skill_ids', '')
    skill_id = request.args.get('skill_id') or skill_ids
    curriculum = request.args.get('curriculum', '')
    volume = request.args.get('volume', '')
    chapter_id = request.args.get('chapter_id', '')
    learning_mode = request.args.get('learning_mode', '')
    practice_kind = request.args.get('practice_kind', '')

    if mode == "single" and curriculum == "vocational" and volume == "數學B4" and practice_kind == "chapter_review":
        entry = _chapter_review_entry(skill_ids, curriculum, volume)
        if entry and entry["first_section"]:
            return redirect(url_for("practice.practice", skill_id=entry["first_section"], chapter_review="start"))

    chapter_bridge, chapter_bridge_hit = _resolve_b4_chapter_adaptive_entry(
        mode=mode,
        curriculum=curriculum,
        volume=volume,
        chapter_id=chapter_id,
        skill_ids=skill_ids,
    )
    if chapter_bridge_hit:
        mode = str(chapter_bridge.get("entry_mode") or mode)
        curriculum = str(chapter_bridge.get("curriculum") or curriculum)
        volume = str(chapter_bridge.get("volume") or volume)
        chapter_id = str(chapter_bridge.get("chapter_id") or chapter_id)
        skill_id = str(chapter_bridge.get("starter_skill_id") or skill_id)
        if not learning_mode:
            learning_mode = "teaching"
        if not practice_kind:
            practice_kind = "unit_practice"

    chapter_review = None
    if mode == 'single' and not chapter_bridge_hit:
        chapter_review = _chapter_review_entry(skill_ids, curriculum, volume)
        if chapter_review and chapter_review["first_section"]:
            return redirect(url_for(
                'practice.practice', skill_id=chapter_review["first_section"], chapter_review='start'
            ))
    
    unit_name = "?芷?毀蝧?"
    if mode == 'single':
        unit_name = chapter_review["label"] if chapter_review else "單元練習"
    elif mode == 'chapter':
        unit_name = str(chapter_bridge.get("unit_name") or "蝡??芷?毀蝧?")
    elif mode == 'multiple':
        unit_name = "?芷蝯?蝺渡?"
    elif mode == 'review' and curriculum == 'general':
        unit_name = "普高總複習"
    elif mode == 'review':
        curriculum_map = {'general': '?桅?', 'vocational': '?擃?', 'junior_high': '?葉'}
        unit_name = f"{curriculum_map.get(curriculum, '')} 蝮質?蝧?"

    current_app.logger.info(
        "[Phase5B-FixA][adaptive_practice_entry] raw_params=%s detected_mode=%s curriculum=%s volume=%s chapter_id=%s compat_used=%s resolved_target_skill_count=%s starter_skill=%s",
        dict(request.args),
        mode,
        curriculum,
        volume,
        chapter_id,
        bool(chapter_bridge.get("compat_path_used", False)),
        len(chapter_bridge.get("unit_skill_ids", [])) if chapter_bridge_hit else 0,
        chapter_bridge.get("starter_skill_id", "") if chapter_bridge_hit else "",
    )

    from core.practice_breadcrumbs import catalog_scope, practice_breadcrumbs, skill_scope

    breadcrumb_chapter = (chapter_id or skill_ids) if mode in ("single", "chapter") else ""
    scope = catalog_scope(curriculum or session.get("current_curriculum"), volume, breadcrumb_chapter)
    if mode == "single" and not chapter_bridge_hit and skill_id and not scope[2]:
        resolved_skill_scope = skill_scope(skill_id)
        if resolved_skill_scope[0]:
            scope = resolved_skill_scope
    return render_template('adaptive_practice_v2.html',
                           practice_crumbs=practice_breadcrumbs(scope, "適性練習", request.full_path.rstrip("?")),
                           unit_name=unit_name,
                           mode=mode,
                           skill_ids=skill_ids,
                           skill_id=skill_id,
                           starter_skill_id=str(chapter_bridge.get("starter_skill_id") or "") if chapter_bridge_hit else "",
                           curriculum=curriculum,
                           chapter_id=chapter_id,
                           volume=volume,
                           learning_mode=learning_mode,
                           practice_kind=practice_kind,
                           unit_skill_ids=chapter_bridge.get("unit_skill_ids", []) if chapter_bridge_hit else [],
                           bootstrap_unit_skill_ids=chapter_bridge.get("bootstrap_unit_skill_ids", []) if chapter_bridge_hit else [],
                           chapter_bridge_compat_used=bool(chapter_bridge.get("compat_path_used", False)) if chapter_bridge_hit else False)


@practice_bp.route('/adaptive_summative')
@login_required
def adaptive_summative_page():
    """
    v1.1 PoC entrance for paper-aligned summative adaptive diagnosis.
    """
    skill_id = request.args.get('skill_id', '').strip()
    mode = request.args.get('mode', 'teaching').strip().lower()
    if mode not in {'assessment', 'teaching'}:
        mode = 'teaching'
    unit_name = _resolve_adaptive_unit_name(
        skill_id,
        request.args.get('unit_name', '').strip(),
    )
    adaptive_error = "" if skill_id in _ADAPTIVE_UNIT_METADATA else "找不到指定的自適應單元，請回到單元選擇頁重新選擇。"
    return render_template(
        'adaptive_practice_v2.html',
        unit_name=unit_name,
        skill_id=skill_id,
        mode=mode,
        student_id=current_user.id,
        adaptive_error=adaptive_error,
    )


@practice_bp.route('/adaptive_learning_entry')
@login_required
def adaptive_learning_entry_page():
    """Adaptive learning entry page."""
    units = [
        {"label": label, "skill_id": skill_id}
        for skill_id, label in _ADAPTIVE_UNIT_METADATA.items()
    ]
    return render_template('adaptive_learning_entry.html', units=units)


@practice_bp.route('/practice')
def practice_query_entry():
    # Phase 6C-1R: URL-decode skill_id so that
    # vh_%E6%95%B8%E5%AD%B8B4_ProbabilityDefinition ??vh_數學B4_ProbabilityDefinition
    # Already-decoded IDs pass through unchanged (unquote is idempotent).
    skill_id = _url_unquote((request.args.get("skill") or "").strip())
    if not skill_id:
        return redirect(url_for("dashboard"))
    return practice(skill_id)


@practice_bp.get("/adaptive/kg-pilot")
@login_required
def adaptive_kg_pilot_entry():
    scope=tuple(request.args.get(k,"") for k in ("curriculum","volume","chapter"))
    if not _pilot.enabled(*scope):abort(404)
    skill=db.session.get(SkillInfo,_pilot.SKILL)
    binding=SkillCurriculum.query.filter_by(skill_id=_pilot.SKILL,curriculum=scope[0],volume=scope[1],chapter=scope[2]).first()
    if not skill or not skill.is_active or not binding:abort(404)
    _pilot.start()
    return redirect(url_for("practice.practice",skill_id=_pilot.SKILL,adaptive_kg_pilot="1",nav_curriculum=scope[0],nav_volume=scope[1],nav_chapter=scope[2]))


@practice_bp.post("/adaptive/kg-pilot/event")
def adaptive_kg_pilot_event():
    return _pilot.api()


@practice_bp.post("/adaptive/kg-navigation/start")
def adaptive_kg_navigation_start():
    from core.adaptive_navigation import enter
    return enter()


@practice_bp.get("/adaptive/chapter1")
@login_required
def adaptive_chapter1_entry():
    from core.adaptive_chapter_runtime import chapter_entry
    return chapter_entry()

@practice_bp.post("/adaptive/chapter1/ordinary")
def adaptive_chapter1_ordinary():
    from core.adaptive_chapter_runtime import ordinary_entry
    return ordinary_entry()

@practice_bp.post("/adaptive/chapter1/event")
def adaptive_chapter1_event():
    from core.adaptive_chapter_runtime import event
    return event()

@practice_bp.route('/practice/<path:skill_id>')
def practice(skill_id):
    # Phase 6C-1R: URL-decode path segment (Flask may or may not decode it
    # depending on the URL_MAP_STRICT_SLASHES setting; be explicit).
    skill_id = _url_unquote(skill_id)
    adaptive_kg_pilot = request.args.get("adaptive_kg_pilot") == "1"
    pilot_token = None
    navigation_token = None
    navigation_mode = False
    chapter1_mode=request.args.get("adaptive_chapter1","")
    chapter1_nav=False
    chapter1_return_url=None
    from core import adaptive_navigation as _navigation
    from core import adaptive_chapter_runtime as _chapter1
    if chapter1_mode:
        if skill_id!=_chapter1.SHELL or chapter1_mode not in ("chapter","ordinary") or adaptive_kg_pilot or any(request.args.get(k) for k in ("mistake_id","chapter_review","component_id","review_stage")):abort(404)
        pilot_token,chapter1_return_url=_chapter1.token_for_page(chapter1_mode)
    elif not adaptive_kg_pilot and not any(request.args.get(k) for k in ("mistake_id","chapter_review","review_stage")):
        navigation_token=_chapter1.page_token(skill_id)
        chapter1_nav=bool(navigation_token)
    if not chapter1_mode and not chapter1_nav and not adaptive_kg_pilot and skill_id == _pilot.SKILL and not any(request.args.get(k) for k in ("mistake_id","chapter_review","review_stage")):
        navigation_token = _navigation.page_token()
    if adaptive_kg_pilot:
        pilot_token = _pilot.token()
        navigation_mode = _navigation.is_navigation()
        expected_skill = _navigation.SKILL if navigation_mode else _pilot.SKILL
        if skill_id != expected_skill or any(request.args.get(k) for k in ("mistake_id","chapter_review","component_id","review_stage")):abort(404)
        if navigation_mode != (request.args.get("navigation") == "1"):abort(404)
    """?脣?孵???賜?蝺渡??"""
    try:
        from core.skill_card_mastery import is_known_empty_shell_skill

        if is_known_empty_shell_skill(skill_id):
            flash(
                "本單元尚無可練習題型（空殼）。請改練習同節「分式的四則運算」或「分式方程式」。",
                "warning",
            )
            return redirect(url_for("dashboard"))
    except Exception:
        current_app.logger.exception("[PRACTICE page] empty-shell gate failed skill_id=%s", skill_id)
    from core.b2_practice_ownership import b2_moved_component

    if not request.args.get("mistake_id") and not request.args.get("chapter_review"):
        moved = b2_moved_component(
            skill_id, request.args.get("component_id") or request.args.get("component"),
            request.args.get("textbook_example_id", type=int),
        )
        if moved and moved[0] != skill_id:
            query = {key: request.args[key] for key in ("level", "gen_seed", "variant")
                     if key in request.args}
            query["component_id"] = moved[1]
            return redirect(url_for("practice.practice", skill_id=moved[0], **query))
    switch_info = _prepare_skill_switch(skill_id)
    _log_practice_page_entry(skill_id, switch_info)
    requested_problem_type = (request.args.get("problem_type") or "").strip()
    is_pascal_runtime_request = _is_b4_pascal_triangle_request(skill_id, requested_problem_type)
    manual_review_info = None if is_pascal_runtime_request else MANUAL_REVIEW_SKILLS.get(skill_id)
    skill_info = db.session.get(SkillInfo, skill_id)
    if skill_id == B4_TREE_DIAGRAM_FREE_RESPONSE_SKILL_ID:
        skill_ch_name = skill_info.skill_ch_name if skill_info else "璅寧???"
    elif manual_review_info:
        skill_ch_name = manual_review_info["display_name"]
    else:
        skill_ch_name = skill_info.skill_ch_name if skill_info else "?芰???"

    # ?亥岷?蔭???
    prerequisites = db.session.query(SkillInfo).join(
        SkillPrerequisites, SkillInfo.skill_id == SkillPrerequisites.prerequisite_id
    ).filter(
        SkillPrerequisites.skill_id == skill_id,
        SkillInfo.is_active.is_(True)
    ).order_by(SkillInfo.skill_ch_name).all()

    prereq_skills = [{'skill_id': p.skill_id, 'skill_ch_name': p.skill_ch_name} for p in prerequisites]
    tutor_config = get_effective_model_config('tutor')
    tutor_model_name = tutor_config.get('model', 'unknown')

    progress = db.session.query(Progress).filter_by(
        user_id=current_user.id,
        skill_id=skill_id,
    ).first() if current_user.is_authenticated else None
    from core.skill_card_mastery import get_pass_target

    consecutive_correct = int(progress.consecutive_correct if progress else 0)
    pass_target = get_pass_target(skill_id)
    progress_mode = "streak"
    skill_complete = False
    practice_template_count = 0
    review_next_skill_url = None
    review_next_skill_label = None
    try:
        from core.practice_type_mastery import (
            get_skill_type_progress,
            is_b1_type_mastery_skill,
            list_required_problem_types,
            resolve_next_b1_practice_skill,
        )

        # Mode follows allowlist even before login so student UI cannot silently
        # fall back to legacy streak after an allowlist deploy without reload.
        if is_b1_type_mastery_skill(skill_id):
            progress_mode = "problem_type_mastery"
            if current_user.is_authenticated:
                mp = get_skill_type_progress(int(current_user.id), skill_id)
                consecutive_correct = int(mp.get("mastered_count") or 0)
                pass_target = int(mp.get("total_types") or 0)
                if str(skill_id).startswith("vh_數學B1_"):
                    practice_template_count = int(mp.get("template_count") or 0)
                skill_complete = bool(mp.get("complete"))
                if skill_complete:
                    review_nav = resolve_next_b1_practice_skill(
                        skill_id, user_id=int(current_user.id), exclude_current=True
                    )
                    if isinstance(review_nav, dict) and review_nav.get("skill_id"):
                        review_next_skill_url = url_for(
                            "practice.practice", skill_id=str(review_nav["skill_id"])
                        )
                        review_next_skill_label = str(
                            review_nav.get("button_label")
                            or f"前往下一個未完成技能"
                        )
                    elif isinstance(review_nav, dict) and review_nav.get("nav_kind") == "volume_complete":
                        review_next_skill_url = url_for("dashboard")
                        review_next_skill_label = "返回學習儀表板"
            else:
                consecutive_correct = 0
                pass_target = len(list_required_problem_types(skill_id))
    except Exception:
        current_app.logger.exception(
            "[B1 type mastery] page progress failed skill_id=%s", skill_id
        )

    chapter_review_arg = (request.args.get("chapter_review") or "").strip()
    chapter_review = None
    if chapter_review_arg in {"start", "1", "resume", "restart"} and not manual_review_info:
        run = None
        resume_offer = None
        if chapter_review_arg in {"resume", "restart"}:
            run = _chapter_review_run(skill_id, chapter_review_arg)
            if run is not None:
                target = run["snapshot"]["current_section"] or run["sections"][0][0]
                return redirect(url_for("practice.practice", skill_id=target, chapter_review="1"))
            chapter_review_arg = "start"
        elif chapter_review_arg == "start":
            run, resume_offer = _chapter_review_start(skill_id)
        else:
            run = _chapter_review_run(skill_id)
        chapter_review = _chapter_review_context(skill_id, skill_ch_name, run)
        chapter_review["await_start"] = chapter_review_arg == "start"
        if resume_offer is not None:
            chapter_review["resume"] = resume_offer
            chapter_review["resume_url"] = url_for("practice.practice", skill_id=skill_id, chapter_review="resume")
            chapter_review["restart_url"] = url_for("practice.practice", skill_id=skill_id, chapter_review="restart")

    from core.fixed_textbook_practice import math2_classroom_links, skill_has_selfcheck_rows
    from models import TextbookExample

    from core.b4_practice_policy import B4_REFERENCE_ONLY_SKILLS

    reference_only = skill_id in B4_REFERENCE_ONLY_SKILLS
    textbook_rows = TextbookExample.query.filter_by(skill_id=skill_id).all()
    streak_without_target = not reference_only and skill_has_selfcheck_rows(textbook_rows)
    math2_original_links = (
        math2_classroom_links(skill_id, textbook_rows)
        if skill_id.startswith("gh_") and not is_guest_demo() and not chapter_review
        else []
    )
    # Junior-high students practice Gencode variants through the established staged route.
    # Source originals remain available for teacher-side review; do not list them here.
    selected_math2_original = request.args.get("textbook_example_id", type=int) if math2_original_links else None
    from core.b1_practice_stages import is_staged_skill, pick_stage

    stages = []
    selected_review = ""
    active_stage = None
    if is_staged_skill(skill_id) and not chapter_review:
        from core.practice_type_mastery import get_skill_type_progress

        user_id = int(current_user.id) if current_user.is_authenticated and not is_guest_demo() else 0
        stages = get_skill_type_progress(user_id, skill_id)["stages"]
        desired_review = request.args.get("review_stage", "").strip()
        if desired_review and not pick_stage(stages, desired_review):
            return redirect(url_for("practice.practice", skill_id=skill_id))
        from core.b4_practice_policy import b4_default_completed_review_stage

        # An explicitly selected B4 original must not be overwritten by
        # automatic "複習：基礎" when the student already completed the card.
        b4_original_link = skill_id.startswith("vh_數學B4_") and request.args.get("textbook_example_id", type=int) is not None
        selected_review = "" if b4_original_link else (
            desired_review or b4_default_completed_review_stage(skill_id, stages)
        )
        active_stage = pick_stage(stages, selected_review)
    from core.practice_breadcrumbs import skill_breadcrumbs

    original_row = next((row for row in textbook_rows if row.id == selected_math2_original), None)
    practice_crumbs = skill_breadcrumbs(skill_id, skill_ch_name, original_row)
    math4a_u01_self_study_url = None
    if skill_id == "gh_ThreePerpendicularsTheorem":
        from core.math4a_u01_candidate_runtime import catalog as math4a_u01_catalog

        if math4a_u01_catalog():
            math4a_u01_self_study_url = url_for(
                "practice.practice", skill_id=skill_id, component_id="src_2101750"
            )
    math4a_u02_self_study_url = None
    if skill_id == "gh_LinearCombinationAndDivisionFormulaOfSpaceVectors":
        from core.math4a_u02_candidate_runtime import catalog as math4a_u02_catalog

        if math4a_u02_catalog():
            math4a_u02_self_study_url = url_for(
                "practice.practice", skill_id=skill_id, component_id="src_2101784"
            )
    math4a_u03_self_study_url = None
    if skill_id == "gh_CrossProductOfSpaceVectors":
        from core.math4a_u03_candidate_runtime import catalog as math4a_u03_catalog

        if math4a_u03_catalog():
            math4a_u03_self_study_url = url_for(
                "practice.practice", skill_id=skill_id, component_id="src_2101832"
            )
    elective_a1_u02_self_study_urls = []
    if skill_id in {"gh_FunctionConcept", "gh_ContinuousFunctions"}:
        from core.elective_a1_u02_candidate_runtime import self_study_sources
        labels = {"pr2": "隨堂練習2：作圖", "ex17": "例題17：介值定理證明",
                  "pr18": "隨堂練習18：介值定理證明", "basic12": "習題12：證明"}
        for sid, key in self_study_sources(skill_id):
            elective_a1_u02_self_study_urls.append({
                "label": labels[key],
                "url": url_for("practice.practice", skill_id=skill_id, component_id=f"src_{sid}"),
            })
    elective_a1_u06_self_study_urls = []
    if skill_id == "gh_VolumeOfSolids":
        from core.elective_a1_u06_candidate_runtime import self_study_sources
        for sid, order in sorted(self_study_sources(), key=lambda p: p[1]):
            elective_a1_u06_self_study_urls.append({
                "label": "例題7：球體體積證明" if order == 14 else "隨堂練習8：圓錐體積證明",
                "url": url_for("practice.practice", skill_id=skill_id, component_id=f"src_{sid}"),
            })
    elective_a2_u04_self_study_urls = []
    if skill_id == "gh_ComplexPlane":
        from core.elective_a2_u04_candidate_runtime import self_study_sources
        for sid, order in sorted(self_study_sources(), key=lambda p: p[1]):
            elective_a2_u04_self_study_urls.append({
                "label": "例題1：複數平面作圖",
                "url": url_for("practice.practice", skill_id=skill_id, component_id=f"src_{sid}"),
            })
    return render_template('index.html',
                           adaptive_kg_pilot=adaptive_kg_pilot or bool(chapter1_mode),pilot_token=pilot_token,
                           chapter1_mode=chapter1_mode,chapter1_nav=chapter1_nav,chapter1_return_url=chapter1_return_url,
                           navigation_token=navigation_token,navigation_mode=navigation_mode,
                           navigation_return_url=_navigation.navigation_return_url() if navigation_mode else None,
                           navigation_ops=sorted(i.operation for i in _chapter1.Graph.load().by_skill.get(skill_id,[])) if chapter1_nav else sorted(_navigation.TARGET_OPS) if navigation_token else [],
                           elective_a1_u02_self_study_urls=elective_a1_u02_self_study_urls,
                           elective_a1_u06_self_study_urls=elective_a1_u06_self_study_urls,
                           elective_a2_u04_self_study_urls=elective_a2_u04_self_study_urls,
                           math4a_u01_self_study_url=math4a_u01_self_study_url,
                           math4a_u02_self_study_url=math4a_u02_self_study_url,
                           math4a_u03_self_study_url=math4a_u03_self_study_url,
                           practice_crumbs=practice_crumbs,
                           b1_stages=stages,
                           b1_active_stage=active_stage,
                           b1_review_stage=selected_review,
                           streak_without_target=streak_without_target,
                           reference_only=reference_only,
                           chapter_review=chapter_review,
                           skill_id=skill_id,
                           skill_ch_name=skill_ch_name,
                           prereq_skills=prereq_skills,
                           tutor_model_name=tutor_model_name,
                           consecutive_correct=consecutive_correct,
                           pass_target=pass_target,
                           progress_mode=progress_mode,
                           practice_template_count=practice_template_count,
                           skill_complete=skill_complete,
                           review_next_skill_url=review_next_skill_url,
                           review_next_skill_label=review_next_skill_label,
                           practice_mode='standard',
                           manual_review_unavailable=manual_review_info,
                           math2_original_links=math2_original_links,
                           selected_math2_original=selected_math2_original)


@practice_bp.route('/practice/similar_questions')
@login_required
def similar_questions():
    """Render similar questions practice page."""
    tutor_config = get_effective_model_config('tutor')
    tutor_model_name = tutor_config.get('model', 'unknown')

    return render_template(
        'index.html',
        skill_id='similar_questions',
        skill_ch_name='類題練習',
        prereq_skills=[],
        tutor_model_name=tutor_model_name,
        practice_mode='similar_practice',
    )

@practice_bp.route('/api/runtime_ai_status', methods=['GET'])
@login_required
def runtime_ai_status():
    """
    API: ??撖阡? runtime tutor model ????
    """
    from core.ai_settings import get_ai_settings_snapshot, get_google_model_label
    
    tutor_config = get_effective_model_config('tutor')
    architect_config = get_effective_model_config('architect')
    vision_config = get_effective_model_config('vision_analyzer')
    provider = tutor_config.get('provider', 'unknown')
    tutor_model = tutor_config.get('model', 'unknown')
    architect_model = architect_config.get('model', 'unknown')
    vision_model = vision_config.get('model', 'unknown')
    
    settings = get_ai_settings_snapshot()
    ai_mode_raw = settings.get("ai_global_strategy", "unknown")
    
    mode_map = {
        "cloud_first": "cloud",
        "local_first": "edge",
        "hybrid_balanced": "hybrid"
    }
    ai_mode = mode_map.get(ai_mode_raw, ai_mode_raw)
    
    display_name = get_google_model_label(tutor_model) if provider == "google" else tutor_model
    if tutor_model == 'unknown':
        display_name = 'unknown'
    
    # 蝪⊥? log
    current_app.logger.info(
        f"[RUNTIME AI STATUS] mode={ai_mode} provider={provider} "
        f"tutor_model={tutor_model} architect_model={architect_model} vision_analyzer_model={vision_model}"
    )
    
    return jsonify({
        "success": True,
        "ai_mode": ai_mode,
        "tutor_provider": provider,
        "tutor_model": tutor_model,
        "tutor_display_name": display_name,
        "architect_model": architect_model,
        "vision_analyzer_model": vision_model
    })

@practice_bp.route('/get_adaptive_question', methods=['GET'])
@login_required
def get_adaptive_question():
    """Return adaptive question payload for single/multiple/review modes."""
    mode = request.args.get('mode', 'single')
    
    # ?寞?銝?璅∪??脣???賢?銵?
    target_skill_ids = []
    # Review 璅∪?銝?weakness routing ?? target_skill_ids 蝮格??桐???踝?B4 generator fallback 隞?靘??蝧??? allowlisted B4??
    filtered_review_pool_for_generator_fallback = None
    
    # 隤輯岫靽⊥
    current_app.logger.info(f"[Adaptive Question] Mode: {mode}")
    current_app.logger.info(f"[Adaptive Question] Request args: {request.args}")
    
    try:
        if mode == 'review':
            # Phase 8: 蝮質?蝧芋撘?撘梢??芸????臬???RAG Skill Routing
            curriculum = request.args.get('curriculum')
            if not curriculum:
                return jsonify({"error": "蝮質?蝧芋撘?閬?curriculum ?"}), 400
            
            if 'review_skill_pool' not in session or not session['review_skill_pool']:
                current_app.logger.info(f"[Review Mode] Initializing skill pool for Curriculum: {curriculum}")
                from models import SkillCurriculum
                skills = db.session.query(SkillCurriculum.skill_id).filter_by(
                    curriculum=curriculum
                ).distinct().all()
                session['review_skill_pool'] = [s.skill_id for s in skills]
                session.modified = True

            pool = session.get('review_skill_pool', [])
            pool, review_audits = filter_skill_pool_for_b4_chapter1_deterministic_adaptive(pool)
            filtered_review_pool_for_generator_fallback = pool
            if review_audits:
                current_app.logger.info("[B4 Adaptive Preflight] review_pool_audit=%s", review_audits)

            stats = session.get('skill_stats', {})
            history = session.get('review_history', [])
            last_skill = history[-1]['skill_id'] if history else None

            from core.adaptive_engine import select_review_skill
            selected_skill = select_review_skill(pool, stats, last_skill)
            
            target_skill_ids = [selected_skill] if selected_skill else pool
            current_app.logger.info(f"[Review Mode] Selected Skill via Weakness Routing: {selected_skill}")
            
        elif mode in ['single', 'multiple']:
            # ?桐???蝡?璅∪?嚗??蝭?迂?脣????
            skill_ids_param = request.args.get('skill_ids', '')
            if not skill_ids_param:
                return jsonify({"error": f"{mode} 璅∪??閬?skill_ids ?"}), 400
            
            # skill_ids ?航?臬銝蝡?????????蝭?”
            chapter_names = [ch.strip() for ch in skill_ids_param.split(',')]
            current_app.logger.info(f"[{mode.upper()} Mode] Chapter names: {chapter_names}")
            
            from models import SkillCurriculum
            skills = db.session.query(SkillCurriculum.skill_id).filter(
                SkillCurriculum.chapter.in_(chapter_names)
            ).distinct().all()
            target_skill_ids = [s.skill_id for s in skills]
            current_app.logger.info(f"[{mode.upper()} Mode] Found {len(target_skill_ids)} skills: {target_skill_ids[:5]}")
        
        else:
            return jsonify({"error": f"銝?渡?璅∪?: {mode}"}), 400

        target_skill_ids, adaptive_audits = filter_skill_pool_for_b4_chapter1_deterministic_adaptive(target_skill_ids)
        if adaptive_audits:
            current_app.logger.info("[B4 Adaptive Preflight] adaptive_target_skill_audit=%s", adaptive_audits)

        if not target_skill_ids:
            current_app.logger.error(f"[Adaptive Question] No skills found for mode={mode}")
            return jsonify({"error": "?曆??啁泵??隞嗥???賢??"}), 404

        # --- Phase 4F-Main-A: B4 Chapter 1 generator-first / generator fallback ---
        # Pure allowlisted B4 pools skip DB TextbookExample entirely (generator-first).
        # Mixed pools keep DB-first (RS recommend_question); empty DB falls back to allowlisted B4 generators.
        # Review mode: fallback candidates come from the full filtered review_skill_pool (not the weakness-narrowed singleton).
        gen_seed = request.args.get("gen_seed", type=int)
        pick_rng = random.Random(gen_seed) if gen_seed is not None else random.Random()

        pure_b4 = is_pure_b4_allowlisted_adaptive_pool(target_skill_ids)
        candidate_pool_for_b4_fallback = (
            filtered_review_pool_for_generator_fallback
            if mode == "review" and filtered_review_pool_for_generator_fallback is not None
            else target_skill_ids
        )
        b4_only_candidates = allowlisted_b4_candidates(candidate_pool_for_b4_fallback)

        question_template = None
        skill_id_for_generate: str | None = None
        difficulty_level = request.args.get("level", type=int) or 1
        source_type: str | None = None

        if pure_b4:
            skill_id_for_generate = pick_rng.choice(target_skill_ids)
            source_type = "generator_first"
            current_app.logger.info(
                "[B4 Adaptive Main-A] generator-first pool=%s skill=%s",
                target_skill_ids,
                skill_id_for_generate,
            )
        else:
            question_template = recommend_question(current_user.id, target_skill_ids)
            if question_template is None and b4_only_candidates:
                skill_id_for_generate = pick_rng.choice(b4_only_candidates)
                source_type = "generator_fallback"
                current_app.logger.info(
                    "[B4 Adaptive Main-A] generator-fallback after empty DB pool skill=%s",
                    skill_id_for_generate,
                )
            elif question_template is not None:
                skill_id_for_generate = question_template.skill_id
                if getattr(question_template, "difficulty_level", None) is not None:
                    difficulty_level = question_template.difficulty_level
                source_type = "db_textbook_example"
            else:
                return jsonify({"error": "憿澈銝剖歇?∪??拍?憿?臭??刻??"}), 404

        if is_b4_chapter2_skill_not_enabled_in_phase6c1(skill_id_for_generate):
            if not is_guest_demo():
                persist_b4_chap2_gated_event(
                    gated_event_type="not_enabled_skill",
                    skill_id=str(skill_id_for_generate),
                    problem_type_id=None,
                    public_message=B4_CHAP2_SKILL_NOT_ENABLED_PUBLIC_ERROR,
                )
            return jsonify({"error": B4_CHAP2_SKILL_NOT_ENABLED_PUBLIC_ERROR}), 422

        inner_router_seed = gen_seed
        seed_derivation = "identity"
        if pure_b4 and gen_seed is not None:
            inner_router_seed = _stable_b4_inner_seed(skill_id_for_generate, gen_seed)
            seed_derivation = "b4_stable_inner_seed"

        gen_kwargs: dict = {"level": difficulty_level}
        if gen_seed is not None:
            gen_kwargs["seed"] = inner_router_seed

        if is_b4_chapter2_phase6c1_deterministic_skill(skill_id_for_generate):
            chap2_seed = inner_router_seed if gen_seed is not None else None
            chap2_payload = generate_for_chap2_skill(
                skill_id=skill_id_for_generate,
                level=difficulty_level,
                seed=chap2_seed,
                problem_type_id=None,
            )
            ok_p2, deny_p2 = validate_b4_chap2_phase6c1_generator_payload(
                skill_id_for_generate,
                chap2_payload,
            )
            if not ok_p2:
                return jsonify(
                    {"error": _b4_chap2_public_payload_validation_message(deny_p2)}
                ), 422
            data = chap2_payload
            if "correct_answer" not in data and "answer" in data:
                data["correct_answer"] = data["answer"]
        else:
            mod = get_skill(skill_id_for_generate)
            if not mod:
                return jsonify({
                    "success": False,
                    "error_code": "SKILL_MODULE_NOT_FOUND",
                    "skill_id": skill_id_for_generate,
                    "message": "題目載入失敗，請通知教師檢查此技能。"
                }), 404
            from core.legacy_generator_adapter import invoke_skill_generate, normalize_runtime_value
            data = invoke_skill_generate(
                mod,
                level=difficulty_level,
                seed=inner_router_seed if gen_seed is not None else None,
                skill_id=skill_id_for_generate
            )
            data = normalize_runtime_value(data)

        ok_payload, deny_reason = validate_b4_deterministic_adaptive_generator_payload(
            skill_id_for_generate,
            data,
        )
        if not ok_payload:
            audit_blob = format_adaptive_question_audit_dict(
                skill_id_for_generate,
                data,
                source_type="rejected_excluded_problem_type",
            )
            if gen_seed is not None:
                audit_blob["outer_gen_seed"] = gen_seed
                audit_blob["inner_router_seed"] = inner_router_seed
                audit_blob["seed_derivation"] = seed_derivation
            audit_blob["reject_detail"] = deny_reason
            current_app.logger.error(
                "[B4 Adaptive Preflight] blocked_generated_payload skill=%s reason=%s",
                skill_id_for_generate,
                deny_reason,
            )
            body = {
                "error": "Generated question is outside deterministic adaptive scope.",
                "detail": deny_reason,
            }
            if request.args.get("adaptive_audit") == "1":
                body["adaptive_audit"] = audit_blob
            return jsonify(body), 422

        audit_blob = format_adaptive_question_audit_dict(
            skill_id_for_generate,
            data,
            source_type=source_type,
        )
        if gen_seed is not None:
            audit_blob["outer_gen_seed"] = gen_seed
            audit_blob["inner_router_seed"] = inner_router_seed
            audit_blob["seed_derivation"] = seed_derivation
        current_app.logger.info("[B4 Adaptive Preflight] question_audit=%s", audit_blob)

        # 皞? Session 鞈? (??next_question ?摩憿撮)
        session_data = _normalize_gencode_runtime_payload(data.copy(), skill_id=skill_id_for_generate)
        for k in ['image', 'fig', 'figure', 'image_base64', 'visuals']:
            if k in session_data: del session_data[k]

        set_current(skill_id_for_generate, session_data)
        stored_adaptive = get_current()

        question_db_id = question_template.id if question_template else 0

        payload_out = _finalize_practice_question_api_fields(
            {
                "question_id": question_db_id,
                "skill_id": skill_id_for_generate,
                "question_uid": stored_adaptive.get("question_uid", ""),
                "question_text_hash": stored_adaptive.get("question_text_hash", ""),
                "mode": "adaptive",
                "new_question_text": data.get("question_text"),
                "correct_answer": data.get("correct_answer"),
                "context_string": data.get("context_string", ""),
                "image_base64": data.get("image_base64", ""),
                "visual_spec": data.get("visual_spec", {}),
                "diagram_spec": data.get("diagram_spec"),
                "visual_aids": data.get("visual_aids", []),
                "answer_type": data.get("answer_type", "text"),
                "problem_type_id": data.get("problem_type_id") or data.get("problem_type"),
                "scenario_id": data.get("scenario_id", ""),
                "scenario_family": data.get("scenario_family", ""),
            },
            skill_id=skill_id_for_generate,
        )
        if request.args.get("adaptive_audit") == "1":
            payload_out["adaptive_audit"] = audit_blob
        return jsonify(payload_out)
    except Exception as e:
        current_app.logger.error(f"???芷???桀仃?? {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"???芷???格??潛??折?航炊: {str(e)}"}), 500


def _materialize_question_image(raw_image: str) -> str:
    if not raw_image or not isinstance(raw_image, str):
        return raw_image
    
    val = raw_image.strip()
    if not val:
        return raw_image
        
    if val.startswith("/") or val.startswith("http://") or val.startswith("https://"):
        return raw_image
        
    b64_data = val
    if b64_data.startswith("data:"):
        parts = b64_data.split(",", 1)
        if len(parts) == 2:
            b64_data = parts[1]
        else:
            return raw_image
            
    try:
        import base64
        import hashlib
        import os
        from flask import current_app
        
        decoded_bytes = base64.b64decode(b64_data)
        if not decoded_bytes:
            return raw_image
            
        sha256_hash = hashlib.sha256(decoded_bytes).hexdigest()
        filename = f"{sha256_hash}.png"
        
        rel_dir = "uploads/question_assets/generated_cache"
        abs_dir = os.path.join(current_app.root_path, rel_dir)
        os.makedirs(abs_dir, exist_ok=True)
        
        file_path = os.path.join(abs_dir, filename)
        if not os.path.exists(file_path):
            with open(file_path, "wb") as f:
                f.write(decoded_bytes)
                
        return f"/{rel_dir}/{filename}"
    except Exception:
        return raw_image


def _omit_duplicate_primary_image_aids(aids, primary):
    """Do not send an inline copy alongside its generated-cache URL."""
    if not isinstance(aids, list) or not isinstance(primary, str) or not primary:
        return aids

    def inline_image(value):
        if not isinstance(value, str):
            return None
        value = value.strip()
        if value.startswith("data:image/") and ";base64," in value:
            return "".join(value.split(",", 1)[1].split())
        if value.startswith(("iVBORw0KGgo", "/9j/", "R0lGOD", "UklGR")):
            return "".join(value.split())
        return None

    primary_inline = inline_image(primary)
    if primary_inline is None:
        return aids
    return [
        aid for aid in aids
        if not (
            isinstance(aid, dict)
            and str(aid.get("type", "")).startswith("image/")
            and inline_image(aid.get("value")) == primary_inline
        )
    ]


# B4 #3829 is withheld from student practice: vision falsely accepted an omitted bar.
def _is_withheld_b4_drawing(component_id=None, textbook_example_id=None, problem_type=None):
    return (
        str(component_id or "").strip() == "src_3829"
        or str(textbook_example_id or "").strip() == "3829"
        or str(problem_type or "").strip() == "histogram_distribution_update"
    )


def _withheld_b4_drawing_response():
    message = "這題目前不開放練習，請改選其他題目。"
    return jsonify({
        "success": False,
        "error_code": "B4_ITEM_UNAVAILABLE",
        "error": message,
        "message": message,
        "result": message,
    }), 422



def _math4a_u03_component_request(skill_id, requested_component_id, problem_type):
    """Route a Math4A unit 3 request without taking Math3A unit 9 components."""
    from core.domain.promoted.math4a_u03_space_vector_operations.domain import PINS
    from core.general_high_practice_policy import math4a_u03_request_scope
    from core.math3a_u09_candidate_runtime import SKILLS as U09_SKILLS

    scope = math4a_u03_request_scope()
    if skill_id not in U09_SKILLS:
        return True
    component = str(requested_component_id or "")
    operation = str(problem_type or "")
    pin = PINS["sources"].get(component.removeprefix("src_")) if component.startswith("src_") else None
    unit3_component = pin is not None and component == f"src_{pin['id']}"
    unit3_operation = operation.startswith("m4a_u03_")
    # A request that names another volume or chapter keeps the Math3A unit 9 default,
    # unless it explicitly asks for a unit 3 component or operation. Those requests
    # go to the unit 3 generator, which rejects the conflicting unit.
    if scope is False:
        return unit3_component or unit3_operation
    if operation.startswith("m3a_u09_"):
        return scope is True
    if component.startswith("src_"):
        if unit3_component:
            # A unit 3 component requested under the wrong Skill or operation is sent to
            # the unit 3 generator, which rejects the ownership mismatch.
            return True
        # An unknown source inside the unit 3 navigation is rejected by unit 3.
        return scope is True
    return scope is True


def _generated_skill_assessment_response(skill_id, generated):
    from core.elective_promoted_display import restore_promoted_elective_display_contract
    data = _prepare_runtime_session_payload(_canonicalize_route_payload(generated), skill_id, [])
    if skill_id.startswith("jh_") and generated.get("source_anchor_id"):
        from core.junior_kangxuan_11_runtime import card_catalog,drawing_study_label
        slot=card_catalog(skill_id).get(generated["source_anchor_id"]) or {}
        drawing_study=(slot.get("graded") is False and generated.get("graded") is False
                       and generated.get("check_mode")=="ungraded_self_study" and drawing_study_label(skill_id,slot.get("operation")))
        if (slot.get("graded") or drawing_study) and slot.get("skill_id") == skill_id and slot.get("operation") == generated.get("problem_type_id"):
            if drawing_study:
                data.update(graded=False, check_mode="ungraded_self_study", records_skill_mastery=False,
                            junior_reviewed_reference_only=True, variation_available=True,
                            reference_solution=generated.get("reference_solution") or [])
            # The trusted catalog determines ownership. Without skill_id the
            # student payload cannot select the correct per-question keyboard.
            data["skill_id"] = skill_id
            for field in ("practice_stage", "practice_stage_review", "mastery_problem_type_id",
                          "source_anchor_id", "visual_spec", "handwriting_allowed", "answer_instruction"):
                if field in generated:
                    data[field] = generated[field]
            if slot["operation"] in {"junior_kx_23_src38", "junior_kx_31_src43"} and generated.get("stem_structure"):
                data["stem_structure"] = generated["stem_structure"]
    from core.math3a_u10_candidate_runtime import is_verified_question as is_verified_u10

    if is_verified_u10(generated):
        data["source_kind"] = generated["source_kind"]
        if generated.get("figure_media"):
            data["figure_media"] = generated["figure_media"]
    from core.math4a_u01_candidate_runtime import is_verified_question as is_verified_m4a_u01

    if is_verified_m4a_u01(generated):
        data["source_kind"] = generated["source_kind"]
        if generated.get("figure_media"):
            data["figure_media"] = generated["figure_media"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        if generated.get("graded") is False:
            data["graded"] = False
            data["check_mode"] = "ungraded_self_study"
    from core.math4a_u02_candidate_runtime import is_verified_question as is_verified_m4a_u02

    if is_verified_m4a_u02(generated):
        data["source_kind"] = generated["source_kind"]
        if generated.get("figure_media"):
            data["figure_media"] = generated["figure_media"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        if generated.get("graded") is False:
            data["graded"] = False
            data["check_mode"] = "ungraded_self_study"
    from core.math4a_u03_candidate_runtime import is_verified_question as is_verified_m4a_u03

    if is_verified_m4a_u03(generated):
        data["source_kind"] = generated["source_kind"]
        if generated.get("figure_media"):
            data["figure_media"] = generated["figure_media"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")
        if generated.get("graded") is False:
            data["graded"] = False
            data["auto_graded"] = False
            data["check_mode"] = "ungraded_self_study"
            data["ungraded_explanation"] = generated.get("ungraded_explanation", "")
            data.pop("proof_reference", None)
    from core.math4a_u04_candidate_runtime import is_verified_question as is_verified_m4a_u04

    if is_verified_m4a_u04(generated):
        data["source_kind"] = generated["source_kind"]
        if generated.get("figure_media"):
            data["figure_media"] = generated["figure_media"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")
    from core.math4a_u05_candidate_runtime import is_verified_question as is_verified_m4a_u05

    if is_verified_m4a_u05(generated):
        data["source_kind"] = generated["source_kind"]
        if generated.get("figure_media"):
            data["figure_media"] = generated["figure_media"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("table_data", "visual_spec", "generator_mode", "part_hints"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")
    from core.math4a_u06_candidate_runtime import is_verified_question as is_verified_m4a_u06

    if is_verified_m4a_u06(generated):
        data["source_kind"] = generated["source_kind"]
        if generated.get("figure_media"):
            data["figure_media"] = generated["figure_media"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("table_data", "visual_spec", "generator_mode", "part_hints"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")
    from core.math4a_u09_candidate_runtime import is_verified_question as is_verified_m4a_u09
    from core.math4a_u10_candidate_runtime import is_verified_question as is_verified_m4a_u10
    from core.elective_a1_u01_candidate_runtime import is_verified_question as is_verified_elective_a1_u01

    if is_verified_elective_a1_u01(generated) or restore_promoted_elective_display_contract(generated, 'elective_a1_u01'):
        data["source_kind"] = generated["source_kind"]
        data["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in generated.get("figure_media") or [] if isinstance(f, dict) and isinstance(f.get("url"), str)
        ]
        if isinstance(generated.get("visual_spec"), dict):
            data["visual_spec"] = dict(generated["visual_spec"])
        if isinstance(generated.get("image_base64"), str):
            data["image_base64"] = generated["image_base64"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("generator_mode", "part_hints", "answer_instruction", "chapter_assessment",
                      "assessment_total_score", "records_skill_mastery", "keyboard_groups"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")

    from core.elective_a1_u02_candidate_runtime import is_verified_question as is_verified_elective_a1_u02

    if is_verified_elective_a1_u02(generated) or restore_promoted_elective_display_contract(generated, 'elective_a1_u02'):
        data["source_kind"] = generated["source_kind"]
        data["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in generated.get("figure_media") or [] if isinstance(f, dict) and isinstance(f.get("url"), str)
        ]
        if isinstance(generated.get("visual_spec"), dict):
            data["visual_spec"] = dict(generated["visual_spec"])
        if isinstance(generated.get("image_base64"), str):
            data["image_base64"] = generated["image_base64"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("generator_mode", "part_hints", "answer_instruction", "chapter_assessment",
                      "assessment_total_score", "records_skill_mastery", "keyboard_groups",
                      "source_anchor_id", "drawing_question", "drawing_graded"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("graded") is False:
            data["graded"] = False
            data["auto_graded"] = False
            data["check_mode"] = "ungraded_self_study"
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")

    from core.elective_a1_u03_candidate_runtime import is_verified_question as is_verified_elective_a1_u03

    if is_verified_elective_a1_u03(generated) or restore_promoted_elective_display_contract(generated, 'elective_a1_u03'):
        data["source_kind"] = generated["source_kind"]
        data["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in generated.get("figure_media") or [] if isinstance(f, dict) and isinstance(f.get("url"), str)
        ]
        if isinstance(generated.get("visual_spec"), dict):
            data["visual_spec"] = dict(generated["visual_spec"])
        if isinstance(generated.get("image_base64"), str):
            data["image_base64"] = generated["image_base64"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("generator_mode", "part_hints", "answer_instruction", "chapter_assessment",
                      "assessment_total_score", "records_skill_mastery", "keyboard_groups",
                      "source_anchor_id", "drawing_question", "drawing_graded"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("graded") is False:
            data["graded"] = False
            data["auto_graded"] = False
            data["check_mode"] = "ungraded_self_study"
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")

    from core.elective_a1_u04_candidate_runtime import is_verified_question as is_verified_elective_a1_u04
    from core.elective_a1_u05_candidate_runtime import is_verified_question as is_verified_elective_a1_u05
    from core.elective_a1_u06_candidate_runtime import is_verified_question as is_verified_elective_a1_u06
    from core.elective_a2_u01_candidate_runtime import is_verified_question as is_verified_elective_a2_u01
    from core.elective_a2_u02_candidate_runtime import is_verified_question as is_verified_elective_a2_u02
    from core.elective_a2_u03_candidate_runtime import is_verified_question as is_verified_elective_a2_u03
    from core.elective_a2_u04_candidate_runtime import is_verified_question as is_verified_elective_a2_u04
    from core.elective_a2_u05_candidate_runtime import is_verified_question as is_verified_elective_a2_u05
    from core.elective_a2_u06_candidate_runtime import is_verified_question as is_verified_elective_a2_u06
    from core.elective_a2_u07_candidate_runtime import is_verified_question as is_verified_elective_a2_u07

    if is_verified_elective_a1_u04(generated) or restore_promoted_elective_display_contract(generated, 'elective_a1_u04'):
        data["source_kind"] = generated["source_kind"]
        data["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in generated.get("figure_media") or [] if isinstance(f, dict) and isinstance(f.get("url"), str)
        ]
        if isinstance(generated.get("visual_spec"), dict):
            data["visual_spec"] = dict(generated["visual_spec"])
        if isinstance(generated.get("image_base64"), str):
            data["image_base64"] = generated["image_base64"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("generator_mode", "part_hints", "answer_instruction", "chapter_assessment",
                      "assessment_total_score", "records_skill_mastery", "keyboard_groups",
                      "source_anchor_id", "drawing_question", "drawing_graded"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("graded") is False:
            data["graded"] = False
            data["auto_graded"] = False
            data["check_mode"] = "ungraded_self_study"
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")

    if is_verified_elective_a1_u05(generated) or restore_promoted_elective_display_contract(generated, 'elective_a1_u05'):
        data["source_kind"] = generated["source_kind"]
        data["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in generated.get("figure_media") or [] if isinstance(f, dict) and isinstance(f.get("url"), str)
        ]
        if isinstance(generated.get("visual_spec"), dict):
            data["visual_spec"] = dict(generated["visual_spec"])
        if isinstance(generated.get("image_base64"), str):
            data["image_base64"] = generated["image_base64"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("generator_mode", "part_hints", "answer_instruction", "chapter_assessment",
                      "assessment_total_score", "records_skill_mastery", "keyboard_groups",
                      "source_anchor_id", "drawing_question", "drawing_graded"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("graded") is False:
            data["graded"] = False
            data["auto_graded"] = False
            data["check_mode"] = "ungraded_self_study"
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")

    if is_verified_elective_a1_u06(generated) or restore_promoted_elective_display_contract(generated, 'elective_a1_u06'):
        data["source_kind"] = generated["source_kind"]
        data["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in generated.get("figure_media") or [] if isinstance(f, dict) and isinstance(f.get("url"), str)
        ]
        if isinstance(generated.get("visual_spec"), dict):
            data["visual_spec"] = dict(generated["visual_spec"])
        if isinstance(generated.get("image_base64"), str):
            data["image_base64"] = generated["image_base64"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("generator_mode", "part_hints", "answer_instruction", "chapter_assessment",
                      "assessment_total_score", "records_skill_mastery", "keyboard_groups",
                      "source_anchor_id", "drawing_question", "drawing_graded"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("graded") is False:
            data["graded"] = False
            data["auto_graded"] = False
            data["check_mode"] = "ungraded_self_study"
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")

    if is_verified_elective_a2_u01(generated) or restore_promoted_elective_display_contract(generated, 'elective_a2_u01'):
        data["source_kind"] = generated["source_kind"]
        data["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in generated.get("figure_media") or [] if isinstance(f, dict) and isinstance(f.get("url"), str)
        ]
        if isinstance(generated.get("visual_spec"), dict):
            data["visual_spec"] = dict(generated["visual_spec"])
        if isinstance(generated.get("image_base64"), str):
            data["image_base64"] = generated["image_base64"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("generator_mode", "part_hints", "answer_instruction", "chapter_assessment",
                      "assessment_total_score", "records_skill_mastery", "keyboard_groups",
                      "source_anchor_id", "drawing_question", "drawing_graded"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("graded") is False:
            data["graded"] = False
            data["auto_graded"] = False
            data["check_mode"] = "ungraded_self_study"
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")

    if is_verified_elective_a2_u02(generated) or restore_promoted_elective_display_contract(generated, 'elective_a2_u02'):
        data["source_kind"] = generated["source_kind"]
        data["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in generated.get("figure_media") or [] if isinstance(f, dict) and isinstance(f.get("url"), str)
        ]
        if isinstance(generated.get("visual_spec"), dict):
            data["visual_spec"] = dict(generated["visual_spec"])
        if isinstance(generated.get("image_base64"), str):
            data["image_base64"] = generated["image_base64"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("generator_mode", "part_hints", "answer_instruction", "chapter_assessment",
                      "assessment_total_score", "records_skill_mastery", "keyboard_groups",
                      "source_anchor_id", "drawing_question", "drawing_graded"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("graded") is False:
            data["graded"] = False
            data["auto_graded"] = False
            data["check_mode"] = "ungraded_self_study"
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")

    if is_verified_elective_a2_u03(generated) or restore_promoted_elective_display_contract(generated, 'elective_a2_u03'):
        data["source_kind"] = generated["source_kind"]
        data["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in generated.get("figure_media") or [] if isinstance(f, dict) and isinstance(f.get("url"), str)
        ]
        if isinstance(generated.get("visual_spec"), dict):
            data["visual_spec"] = dict(generated["visual_spec"])
        if isinstance(generated.get("image_base64"), str):
            data["image_base64"] = generated["image_base64"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("generator_mode", "part_hints", "answer_instruction", "chapter_assessment",
                      "assessment_total_score", "records_skill_mastery", "keyboard_groups",
                      "source_anchor_id", "drawing_question", "drawing_graded"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("graded") is False:
            data["graded"] = False
            data["auto_graded"] = False
            data["check_mode"] = "ungraded_self_study"
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")

    if is_verified_elective_a2_u04(generated) or restore_promoted_elective_display_contract(generated, 'elective_a2_u04'):
        data["source_kind"] = generated["source_kind"]
        data["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in generated.get("figure_media") or [] if isinstance(f, dict) and isinstance(f.get("url"), str)
        ]
        if isinstance(generated.get("visual_spec"), dict):
            data["visual_spec"] = dict(generated["visual_spec"])
        if isinstance(generated.get("image_base64"), str):
            data["image_base64"] = generated["image_base64"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("generator_mode", "part_hints", "answer_instruction", "chapter_assessment",
                      "assessment_total_score", "records_skill_mastery", "keyboard_groups",
                      "source_anchor_id", "drawing_question", "drawing_graded"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("graded") is False:
            data["graded"] = False
            data["auto_graded"] = False
            data["check_mode"] = "ungraded_self_study"
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")

    if is_verified_elective_a2_u05(generated) or restore_promoted_elective_display_contract(generated, 'elective_a2_u05'):
        data["source_kind"] = generated["source_kind"]
        data["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in generated.get("figure_media") or [] if isinstance(f, dict) and isinstance(f.get("url"), str)
        ]
        if isinstance(generated.get("visual_spec"), dict):
            data["visual_spec"] = dict(generated["visual_spec"])
        if isinstance(generated.get("image_base64"), str):
            data["image_base64"] = generated["image_base64"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("generator_mode", "part_hints", "answer_instruction", "chapter_assessment",
                      "assessment_total_score", "records_skill_mastery", "keyboard_groups",
                      "source_anchor_id", "drawing_question", "drawing_graded"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("graded") is False:
            data["graded"] = False
            data["auto_graded"] = False
            data["check_mode"] = "ungraded_self_study"
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")

    if is_verified_elective_a2_u06(generated) or restore_promoted_elective_display_contract(generated, 'elective_a2_u06'):
        data["source_kind"] = generated["source_kind"]
        data["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in generated.get("figure_media") or [] if isinstance(f, dict) and isinstance(f.get("url"), str)
        ]
        if isinstance(generated.get("visual_spec"), dict):
            data["visual_spec"] = dict(generated["visual_spec"])
        if isinstance(generated.get("image_base64"), str):
            data["image_base64"] = generated["image_base64"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("generator_mode", "part_hints", "answer_instruction", "chapter_assessment",
                      "assessment_total_score", "records_skill_mastery", "keyboard_groups",
                      "source_anchor_id", "drawing_question", "drawing_graded"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("graded") is False:
            data["graded"] = False
            data["auto_graded"] = False
            data["check_mode"] = "ungraded_self_study"
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")

    if is_verified_elective_a2_u07(generated) or restore_promoted_elective_display_contract(generated, 'elective_a2_u07'):
        data["source_kind"] = generated["source_kind"]
        data["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in generated.get("figure_media") or [] if isinstance(f, dict) and isinstance(f.get("url"), str)
        ]
        if isinstance(generated.get("visual_spec"), dict):
            data["visual_spec"] = dict(generated["visual_spec"])
        if isinstance(generated.get("image_base64"), str):
            data["image_base64"] = generated["image_base64"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("generator_mode", "part_hints", "answer_instruction", "chapter_assessment",
                      "assessment_total_score", "records_skill_mastery", "keyboard_groups",
                      "source_anchor_id", "drawing_question", "drawing_graded"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("graded") is False:
            data["graded"] = False
            data["auto_graded"] = False
            data["check_mode"] = "ungraded_self_study"
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")

    if is_verified_m4a_u09(generated):
        data["source_kind"] = generated["source_kind"]
        data["figure_media"] = []
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("table_data", "visual_spec", "generator_mode", "part_hints", "answer_instruction",
                      "matrix_input", "reference_note", "chapter_assessment", "assessment_total_score",
                      "records_skill_mastery"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")
    if is_verified_m4a_u10(generated):
        data["source_kind"] = generated["source_kind"]
        data["figure_media"] = [
            {"url": f["url"], "alt": str(f.get("alt") or "")}
            for f in generated.get("figure_media") or [] if isinstance(f, dict) and isinstance(f.get("url"), str)
        ]
        if isinstance(generated.get("visual_spec"), dict):
            data["visual_spec"] = dict(generated["visual_spec"])
        if isinstance(generated.get("image_base64"), str):
            data["image_base64"] = generated["image_base64"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("table_data", "generator_mode", "part_hints", "answer_instruction",
                      "matrix_input", "reference_note", "chapter_assessment", "assessment_total_score",
                      "records_skill_mastery", "drawing_auto_graded"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")
    from core.math4a_u08_candidate_runtime import is_verified_question as is_verified_m4a_u08

    if is_verified_m4a_u08(generated):
        data["source_kind"] = generated["source_kind"]
        if generated.get("figure_media"):
            data["figure_media"] = generated["figure_media"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("table_data", "visual_spec", "generator_mode", "part_hints", "answer_instruction"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")
    from core.math4a_u07_candidate_runtime import is_verified_question as is_verified_m4a_u07

    if is_verified_m4a_u07(generated):
        data["source_kind"] = generated["source_kind"]
        if generated.get("figure_media"):
            data["figure_media"] = generated["figure_media"]
        data["tutor_hints"] = list(generated.get("tutor_hints") or [])[:3]
        data["handwriting_hints"] = list(generated.get("handwriting_hints") or [])[:3]
        data["handwriting_allowed"] = True
        for field in ("table_data", "visual_spec", "generator_mode", "part_hints"):
            if field in generated:
                data[field] = generated[field]
        if generated.get("fixed_original"):
            data["fixed_original"] = True
            data["variation_available"] = False
            data["original_retention_reason"] = generated.get("original_retention_reason", "")
    from core.math3a_u09_candidate_runtime import is_verified_question as is_verified_u09

    if is_verified_u09(generated):
        # Only preserve trusted source context through the normal staged student path.
        data["source_kind"] = generated["source_kind"]
        if generated.get("figure_media"):
            data["figure_media"] = generated["figure_media"]
    from core.math3a_u08_candidate_runtime import is_verified_question as is_verified_u08

    if is_verified_u08(generated):
        # Only preserve trusted source context through the normal staged student path.
        data["source_kind"] = generated["source_kind"]
        if generated.get("figure_media"):
            data["figure_media"] = generated["figure_media"]
        if generated.get("u08_partial_original") is True:
            data["u08_partial_original"] = True
    if _question_delivery_errors(data):
        return None
    set_current(skill_id, data)
    stored = get_current() or {}
    from core.practice_type_mastery import get_skill_type_progress
    progress = get_skill_type_progress(0 if is_guest_demo() else int(current_user.id), skill_id)
    data.update(question_uid=stored.get("question_uid"), question_text_hash=stored.get("question_text_hash"),
                new_question_text=data.get("question_text"), progress_mode="problem_type_mastery",
                current_level=1, pass_target=progress["total_types"], total_types=progress["total_types"],
                consecutive_correct=progress["mastered_count"], mastered_types=progress["mastered_count"])
    return jsonify(student_question_payload(data, keyboard_source=data))


@practice_bp.route('/get_next_question')
@login_required
def next_question():
    """API: ??銝?憿?
    
    ?舀 mode ?嚗?
    - ?芸葆 mode ??mode?nit嚗窒?刻?銵嚗kill ???桐? skill_id ?粹?
    - mode=unit嚗誑?桀??粹?嚗? (curriculum, volume, chapter) ?豢? pattern skill 敺憿?
      ???chapter嚗??volume?urriculum嚗撩?? curriculum ??session嚗olume ?舐蝛箏?銝脩 selector ?冽??
    """
    prune_practice_session()
    mode = request.args.get('mode', '')
    # Phase 6C-1R: URL-decode so encoded CJK skill_ids are resolved correctly.
    skill_id = _url_unquote(request.args.get('skill', 'remainder'))
    switch_info = _prepare_skill_switch(skill_id)
    current_app.logger.info(
        "[PRACTICE get_next_question] frontend_requested_skill_id=%s session_uid_before=%s cleared=%s",
        skill_id,
        switch_info.get("previous_question_uid"),
        switch_info.get("cleared_keys"),
    )
    current_app.logger.info("[GENCODE WEB RUNTIME] skill_id=%s", request.args.get('skill', ''))
    current_app.logger.info("[GENCODE WEB RUNTIME] decoded_skill_id=%s", skill_id)
    problem_type = request.args.get('problem_type', '')
    requested_component_id = (
        request.args.get('component_id') or request.args.get('component') or ''
    ).strip() or None
    requested_original = request.args.get("textbook_example_id", type=int)
    if request.args.get("chapter1_return")=="1":
        from core.adaptive_chapter_runtime import return_question
        generated=return_question(skill_id)
        result=_generated_skill_assessment_response(skill_id,generated)
        return result if result is not None else _question_delivery_failure_response(skill_id,0)
    if request.args.get("navigation_return")=="1":
        from core.adaptive_navigation import return_question
        generated=return_question(skill_id)
        result=_generated_skill_assessment_response(skill_id,generated)
        return result if result is not None else _question_delivery_failure_response(skill_id,0)
    if requested_component_id and skill_id.startswith("jh_數學1下_"):
        from core.junior_kangxuan_11_runtime import card_catalog,variant,drawing_study_label
        slot=card_catalog(skill_id).get(requested_component_id) or {}
        if slot.get("skill_id")==skill_id and slot.get("graded") is False and drawing_study_label(skill_id,slot.get("operation")):
            try:
                generated = variant(slot, random.randrange(1_000_000_000), allow_drawing_study=True)
                visible = _generated_skill_assessment_response(skill_id, generated)
                return visible if visible is not None else _question_delivery_failure_response(skill_id, 0)
            except (ValueError, RuntimeError, LookupError, TypeError):
                return _question_delivery_failure_response(skill_id, 0)
    if requested_original and skill_id.startswith("jh_") and not is_guest_demo():
        from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
        from models import TextbookExample
        original=db.session.get(TextbookExample,requested_original)
        if original is not None and getattr(original,"source_curriculum",None)=="junior_high":
            entry=entry_for_junior_reviewed_row(original)
            if entry and original.skill_id==skill_id:
                return _build_textbook_example_practice_response(original,skill_id=skill_id,difficulty_level=1,consecutive=0,skill_info={"input_type":"text"})
            # Only intercept reviewed scratch originals; old legacy junior
            # rows retain their original delivery behaviour.
            try:notes=json.loads(original.notes or "{}")
            except (ValueError,TypeError):notes={}
            if notes.get("junior_review_artifact_sha256"):
                return jsonify(error="JUNIOR_REVIEWED_ORIGINAL_NOT_AVAILABLE"),409
    if skill_id == "gh_VolumeOfSolids":
        from core.elective_a1_u06_candidate_runtime import self_study_sources, generate as generate_u06_study
        from core.general_high_practice_policy import elective_a1_u06_request_scope
        if elective_a1_u06_request_scope() is not False:
            for sid, _ in self_study_sources():
                if requested_component_id == f"src_{sid}" or requested_original == sid:
                    visible = _generated_skill_assessment_response(skill_id, generate_u06_study(skill_id, f"src_{sid}", 0))
                    if visible is not None:
                        return visible
    if skill_id == "gh_ComplexPlane":
        from core.elective_a2_u04_candidate_runtime import self_study_sources, generate as generate_u04_study
        from core.general_high_practice_policy import elective_a2_u04_request_scope
        if elective_a2_u04_request_scope() is not False:
            for sid, _ in self_study_sources():
                if requested_component_id == f"src_{sid}" or requested_original == sid:
                    visible = _generated_skill_assessment_response(skill_id, generate_u04_study(skill_id, f"src_{sid}", 0))
                    if visible is not None:
                        return visible
    if skill_id == "gh_CrossProductOfSpaceVectors" and (
        requested_component_id == "src_2101832" or requested_original == 2101832
    ):
        from core.general_high_practice_policy import math4a_u03_request_scope
        from core.math4a_u03_candidate_runtime import catalog as m4a_u03_catalog, self_study_question as m4a_u03_self_study

        if math4a_u03_request_scope() is False:
            return _question_delivery_failure_response(skill_id, 0)
        if m4a_u03_catalog():
            visible = _generated_skill_assessment_response(skill_id, m4a_u03_self_study(0))
            if visible is not None:
                return visible
    if skill_id == "gh_LinearCombinationAndDivisionFormulaOfSpaceVectors" and (
        requested_component_id == "src_2101784" or requested_original == 2101784
    ):
        from core.math4a_u02_candidate_runtime import catalog as m4a_u02_catalog, self_study_question as m4a_u02_self_study

        if m4a_u02_catalog():
            visible = _generated_skill_assessment_response(skill_id, m4a_u02_self_study(0))
            if visible is not None:
                return visible
    if skill_id == "gh_ThreePerpendicularsTheorem" and (
        requested_component_id == "src_2101750" or requested_original == 2101750
    ):
        from core.math4a_u01_candidate_runtime import catalog as m4a_u01_catalog, self_study_question

        if m4a_u01_catalog():
            visible = _generated_skill_assessment_response(skill_id, self_study_question(0))
            if visible is not None:
                return visible
    if requested_original in (2101654, 2101669):
        from core.math3a_u09_manual_originals import entry_for_original, skill_for_original
        from models import TextbookExample

        original = db.session.get(TextbookExample, requested_original) if skill_id == skill_for_original(requested_original) else None
        entry = entry_for_original(original) if not is_guest_demo() else None
        if not entry:
            return jsonify(error="MATH3A_U09_ORIGINAL_NOT_AVAILABLE", message="\u672c\u984c\u76ee\u524d\u7121\u6cd5\u8f09\u5165\u3002"), 409
        return _build_textbook_example_practice_response(original, skill_id=skill_id,
                    difficulty_level=1, consecutive=0, skill_info={"input_type":entry["answer_input_type"]})

    if requested_original in (2101605, 2101613, 2101617, 2101633):
        from core.math3a_u08_manual_originals import entry_for_original, skill_for_original
        from models import TextbookExample

        original = db.session.get(TextbookExample, requested_original) if skill_id == skill_for_original(requested_original) else None
        entry = entry_for_original(original) if not is_guest_demo() else None
        if not entry:
            return jsonify(error="MATH3A_U08_ORIGINAL_NOT_AVAILABLE", message="\u672c\u984c\u76ee\u524d\u7121\u6cd5\u8f09\u5165\u3002"), 409
        return _build_textbook_example_practice_response(original, skill_id=skill_id,
                    difficulty_level=1, consecutive=0, skill_info={"input_type":entry["answer_input_type"]})

    if requested_original in (2101561, 2101562, 2101564, 2101566):
        from core.math3a_u07_manual_plotting import SKILL as plot_skill, entry_for_plot
        from models import TextbookExample

        original = db.session.get(TextbookExample, requested_original) if skill_id == plot_skill else None
        if is_guest_demo() or not entry_for_plot(original):
            return jsonify(error="MATH3A_U07_ORIGINAL_NOT_AVAILABLE", message="本題目前無法載入。"), 409
        return _build_textbook_example_practice_response(original, skill_id=skill_id,
                    difficulty_level=1, consecutive=0, skill_info={"input_type":"manual_drawing"})

    if requested_original in (2101491, 2101492, 2101494, 2101495):
        from core.math3a_u05_manual_plotting import SKILL as plot_skill, entry_for_plot
        from models import TextbookExample

        original = db.session.get(TextbookExample, requested_original) if skill_id == plot_skill else None
        if is_guest_demo() or not entry_for_plot(original):
            return jsonify(error="MATH3A_U05_ORIGINAL_NOT_AVAILABLE", message="本題目前無法載入。"), 409
        return _build_textbook_example_practice_response(original, skill_id=skill_id,
                    difficulty_level=1, consecutive=0, skill_info={"input_type":"manual_drawing"})

    from core.b1_practice_stages import is_staged_skill, pick_stage
    from core.b2_practice_ownership import b2_moved_component
    from core.b4_curriculum_variants import generate as generate_curriculum_variant
    from core.b4_curriculum_variants import is_assessment_variant, is_variant as is_curriculum_variant

    moved = None
    if not request.args.get("mistake_id") and not request.args.get("chapter_review"):
        moved = b2_moved_component(
            skill_id, requested_component_id, request.args.get("textbook_example_id", type=int),
        )
        if moved and moved[0] != skill_id:
            return jsonify({
                "error": "這道題已移到正確的技能，請從新連結開啟。",
                "error_code": "B2_COMPONENT_MOVED",
                "practice_url": url_for("practice.practice", skill_id=moved[0], component_id=moved[1]),
            }), 409
        if moved:
            requested_component_id = moved[1]

    review_stage = request.args.get("review_stage", "").strip()
    explicit_request = (
        problem_type or requested_component_id or request.args.get("textbook_example_id")
        or request.args.get("mistake_id") or request.args.get("chapter_review")
    )
    if review_stage and (not is_staged_skill(skill_id) or explicit_request):
        return jsonify({"error": "這個複習段落目前無法使用。"}), 400
    selected_stage = None
    general_high_mastery_type = ""
    b4_mastery_type = ""
    b4_completed_basic_review = False
    b4_approved_components: dict[str, str] = {}
    b4_original_rows: tuple[int, ...] = ()
    b4_review_original_id = None
    if is_staged_skill(skill_id) and not explicit_request and (mode == "type_rotation" or review_stage):
        from core.practice_type_mastery import get_skill_type_progress

        user_id = 0 if is_guest_demo() else int(current_user.id)
        stages = get_skill_type_progress(user_id, skill_id)["stages"]
        from core.b4_practice_policy import b4_default_completed_review_stage, b4_next_completed_review_component

        completed_review_stage = b4_default_completed_review_stage(skill_id, stages)
        review_stage = review_stage or completed_review_stage
        b4_completed_basic_review = bool(completed_review_stage and review_stage == completed_review_stage)
        selected_stage = pick_stage(stages, review_stage)
        if not selected_stage and review_stage:
            return jsonify({"error": "這個複習段落目前無法使用。"}), 400
        if selected_stage is not None:
            review_source = None
            if b4_completed_basic_review:
                previous = get_current() or {}
                previous_component = ""
                if previous.get("skill_id") == skill_id:
                    previous_component = previous.get("component_id") or ""
                    from core.b4_practice_policy import b4_staged_originals

                    previous_mastery = previous.get("mastery_problem_type_id")
                    if previous_mastery in b4_staged_originals(skill_id) and previous.get("textbook_example_id"):
                        previous_component = f"original:{previous['textbook_example_id']}"
                    elif previous_mastery and not previous_component:
                        previous_component = f"runtime:{previous_mastery}"
                review_source = b4_next_completed_review_component(skill_id, selected_stage["types"], previous_component)
            if review_source:
                problem_type = review_source[0]
            elif review_stage or selected_stage["complete"]:
                problem_type = random.choice(selected_stage["types"])
            else:
                pending_types = selected_stage["pending"]
                previous = get_current() or {}
                previous_type = (
                    previous.get("mastery_problem_type_id") or previous.get("problem_type_id")
                ) if previous.get("skill_id") == skill_id else None
                if previous_type not in pending_types or previous.get("practice_stage_review"):
                    problem_type = pending_types[0]
                elif request.args.get("resume") == "1":
                    problem_type = previous_type
                else:
                    problem_type = pending_types[(pending_types.index(previous_type) + 1) % len(pending_types)]
            if skill_id.startswith("jh_"):
                from core.junior_kangxuan_11_runtime import stages_for_card_variant
                try:
                    generated=stages_for_card_variant(skill_id,problem_type,random.randrange(1_000_000_000))
                except (ValueError,RuntimeError,LookupError,TypeError):
                    return _question_delivery_failure_response(skill_id,0)
                generated.update(practice_stage=selected_stage["id"],practice_stage_review=bool(review_stage),
                    mastery_problem_type_id=problem_type)
                result=_generated_skill_assessment_response(skill_id,generated)
                return result if result is not None else _question_delivery_failure_response(skill_id,0)
            if skill_id.startswith("gh_"):
                from core.general_high_practice_policy import general_high_stage_generator_type, general_high_stage_routes

                general_high_mastery_type = problem_type
                selected = general_high_stage_routes(skill_id).get(problem_type)
                if not selected or selected[0] != selected_stage["id"]:
                    return _question_delivery_failure_response(skill_id, 0)
                previous_component = (get_current() or {}).get("component_id")
                options = [cid for cid in selected[1] if cid != previous_component]
                if (
                    mode == "type_rotation" and not review_stage
                    and skill_id == "gh_DefinitionOfRadianMeasure" and selected_stage["id"] == "basic"
                    and general_high_mastery_type == "m3a_u01_radian_to_degree"
                    and general_high_mastery_type in selected_stage["pending"]
                    and "src_2101344" in selected[1]
                ):
                    # The required pass must include both pi and non-pi radians.
                    # The pi-only component stays available in review and explicit practice.
                    requested_component_id = "src_2101344"
                else:
                    requested_component_id = random.choice(options or list(selected[1]))
                problem_type = general_high_stage_generator_type(skill_id, general_high_mastery_type)
            if selected_stage["id"] == "assessment" and not skill_id.startswith("gh_"):
                from core.b4_practice_policy import b4_staged_originals
                from core.chapter_assessment_registry import generate_card_assessment

                # Existing reviewed B4 originals, including historical exams,
                # remain available from the deliberate Review Assessment mode.
                keep_review_original = bool(review_stage and skill_id.startswith("vh_數學B4_")
                                            and problem_type in b4_staged_originals(skill_id))
                if not keep_review_original:
                    seed = request.args.get("gen_seed", type=int)
                    if seed is None:
                        seed = random.randrange(1_000_000_000)
                    for attempt in range(5):
                        try:
                            generated = generate_card_assessment(skill_id, problem_type, seed + 7919 * attempt)
                            if not generated:
                                break
                            generated.update(practice_stage="assessment", practice_stage_review=bool(review_stage),
                                             mastery_problem_type_id=problem_type)
                            visible = _generated_skill_assessment_response(skill_id, generated)
                        except (ValueError, RuntimeError, LookupError, TypeError):
                            continue
                        if visible is not None:
                            return visible
                    else:
                        return _question_delivery_failure_response(skill_id, 5)
            if skill_id.startswith("vh_數學B4_"):
                from core.b4_practice_policy import b4_staged_originals, b4_staged_route

                b4_mastery_type = problem_type
                original = b4_staged_originals(skill_id).get(b4_mastery_type)
                original_or_variant = is_curriculum_variant(skill_id, b4_mastery_type) or (
                    not review_stage and is_assessment_variant(skill_id, b4_mastery_type)
                )
                if original and not original_or_variant:
                    b4_original_rows = original[1]
                    if review_source and review_source[1].startswith("original:"):
                        b4_review_original_id = int(review_source[1].split(":", 1)[1])
                else:
                    problem_type, b4_approved_components = b4_staged_route(skill_id, b4_mastery_type)
                if b4_approved_components:
                    previous_component = (get_current() or {}).get("component_id")
                    options = [cid for cid in b4_approved_components if cid != previous_component]
                    requested_component_id = review_source[1] if review_source else random.choice(options or list(b4_approved_components))
                    problem_type = b4_approved_components[requested_component_id]
    from core.math3a_u02_candidate_runtime import SKILLS as U02_SKILLS, catalog as u02_catalog, generate as generate_u02

    from core.math3a_u03_candidate_runtime import SKILLS as U03_SKILLS, catalog as u03_catalog, generate as generate_u03

    from core.math3a_u04_candidate_runtime import SKILLS as U04_SKILLS, catalog as u04_catalog, generate as generate_u04

    from core.math3a_u05_candidate_runtime import SKILLS as U05_SKILLS, catalog as u05_catalog, generate as generate_u05

    from core.math3a_u06_candidate_runtime import SKILLS as U06_SKILLS, catalog as u06_catalog, generate as generate_u06

    from core.math3a_u07_candidate_runtime import SKILLS as U07_SKILLS, catalog as u07_catalog, generate as generate_u07

    from core.math3a_u10_candidate_runtime import SKILLS as U10_SKILLS, catalog as u10_catalog, generate as generate_u10
    from core.math4a_u01_candidate_runtime import SKILLS as M4A_U01_SKILLS, catalog as m4a_u01_catalog, generate as generate_m4a_u01
    from core.math4a_u02_candidate_runtime import SKILLS as M4A_U02_SKILLS, catalog as m4a_u02_catalog, generate as generate_m4a_u02
    from core.math4a_u03_candidate_runtime import SKILLS as M4A_U03_SKILLS, catalog as m4a_u03_catalog, generate as generate_m4a_u03
    from core.math4a_u04_candidate_runtime import SKILLS as M4A_U04_SKILLS, catalog as m4a_u04_catalog, generate as generate_m4a_u04
    from core.general_high_practice_policy import math4a_u04_request_scope
    from core.math4a_u05_candidate_runtime import SKILLS as M4A_U05_SKILLS, catalog as m4a_u05_catalog, generate as generate_m4a_u05
    from core.general_high_practice_policy import math4a_u05_request_scope
    from core.math4a_u06_candidate_runtime import SKILLS as M4A_U06_SKILLS, catalog as m4a_u06_catalog, generate as generate_m4a_u06
    from core.general_high_practice_policy import math4a_u06_request_scope
    from core.math4a_u07_candidate_runtime import SKILLS as M4A_U07_SKILLS, catalog as m4a_u07_catalog, generate as generate_m4a_u07
    from core.general_high_practice_policy import math4a_u07_request_scope
    from core.math4a_u08_candidate_runtime import SKILLS as M4A_U08_SKILLS, catalog as m4a_u08_catalog, generate as generate_m4a_u08
    from core.general_high_practice_policy import math4a_u08_request_scope
    from core.math4a_u09_candidate_runtime import SKILLS as M4A_U09_SKILLS, catalog as m4a_u09_catalog, generate as generate_m4a_u09
    from core.math4a_u10_candidate_runtime import SKILLS as M4A_U10_SKILLS, catalog as m4a_u10_catalog, generate as generate_m4a_u10
    from core.elective_a1_u01_candidate_runtime import SKILLS as ELECTIVE_A1_U01_SKILLS, catalog as elective_a1_u01_catalog, generate as generate_elective_a1_u01
    from core.elective_a1_u02_candidate_runtime import SKILLS as ELECTIVE_A1_U02_SKILLS, catalog as elective_a1_u02_catalog, generate as generate_elective_a1_u02
    from core.elective_a1_u03_candidate_runtime import SKILLS as ELECTIVE_A1_U03_SKILLS, catalog as elective_a1_u03_catalog, generate as generate_elective_a1_u03
    from core.elective_a1_u04_candidate_runtime import SKILLS as ELECTIVE_A1_U04_SKILLS, catalog as elective_a1_u04_catalog, generate as generate_elective_a1_u04
    from core.elective_a1_u05_candidate_runtime import SKILLS as ELECTIVE_A1_U05_SKILLS, catalog as elective_a1_u05_catalog, generate as generate_elective_a1_u05
    from core.elective_a1_u06_candidate_runtime import SKILLS as ELECTIVE_A1_U06_SKILLS, catalog as elective_a1_u06_catalog, generate as generate_elective_a1_u06
    from core.elective_a2_u01_candidate_runtime import SKILLS as ELECTIVE_A2_U01_SKILLS, catalog as elective_a2_u01_catalog, generate as generate_elective_a2_u01
    from core.elective_a2_u02_candidate_runtime import SKILLS as ELECTIVE_A2_U02_SKILLS, catalog as elective_a2_u02_catalog, generate as generate_elective_a2_u02
    from core.elective_a2_u03_candidate_runtime import SKILLS as ELECTIVE_A2_U03_SKILLS, catalog as elective_a2_u03_catalog, generate as generate_elective_a2_u03
    from core.elective_a2_u04_candidate_runtime import SKILLS as ELECTIVE_A2_U04_SKILLS, catalog as elective_a2_u04_catalog, generate as generate_elective_a2_u04
    from core.elective_a2_u05_candidate_runtime import SKILLS as ELECTIVE_A2_U05_SKILLS, catalog as elective_a2_u05_catalog, generate as generate_elective_a2_u05
    from core.elective_a2_u06_candidate_runtime import SKILLS as ELECTIVE_A2_U06_SKILLS, catalog as elective_a2_u06_catalog, generate as generate_elective_a2_u06
    from core.elective_a2_u07_candidate_runtime import SKILLS as ELECTIVE_A2_U07_SKILLS, catalog as elective_a2_u07_catalog, generate as generate_elective_a2_u07
    from core.general_high_practice_policy import math4a_u09_request_scope
    from core.general_high_practice_policy import math4a_u10_request_scope
    from core.general_high_practice_policy import elective_a1_u01_request_scope
    from core.general_high_practice_policy import elective_a1_u02_request_scope
    from core.general_high_practice_policy import elective_a1_u03_request_scope
    from core.general_high_practice_policy import elective_a1_u04_request_scope
    from core.general_high_practice_policy import elective_a1_u05_request_scope
    from core.general_high_practice_policy import elective_a1_u06_request_scope
    from core.general_high_practice_policy import elective_a2_u01_request_scope
    from core.general_high_practice_policy import elective_a2_u02_request_scope
    from core.general_high_practice_policy import elective_a2_u03_request_scope
    from core.general_high_practice_policy import elective_a2_u04_request_scope
    from core.general_high_practice_policy import elective_a2_u05_request_scope
    from core.general_high_practice_policy import elective_a2_u06_request_scope
    from core.general_high_practice_policy import elective_a2_u07_request_scope
    from core.math3a_u09_candidate_runtime import SKILLS as U09_SKILLS, catalog as u09_catalog, generate as generate_u09
    from core.math3a_u08_candidate_runtime import SKILLS as U08_SKILLS, catalog as u08_catalog, generate as generate_u08

    staged_math3a_generator = (
        generate_u02 if skill_id in U02_SKILLS and u02_catalog()
        else generate_u03 if skill_id in U03_SKILLS and u03_catalog()
        else generate_u04 if skill_id in U04_SKILLS and u04_catalog()
        else generate_u05 if skill_id in U05_SKILLS and u05_catalog()
        else generate_u06 if skill_id in U06_SKILLS and u06_catalog()
        else generate_u07 if skill_id in U07_SKILLS and u07_catalog()
        else generate_u10 if skill_id in U10_SKILLS and u10_catalog()
        else generate_m4a_u01 if skill_id in M4A_U01_SKILLS and m4a_u01_catalog()
        else generate_m4a_u02 if skill_id in M4A_U02_SKILLS and m4a_u02_catalog()
        else generate_m4a_u03 if skill_id in M4A_U03_SKILLS and m4a_u03_catalog() and _math4a_u03_component_request(skill_id, requested_component_id, problem_type)
        else generate_m4a_u04 if skill_id in M4A_U04_SKILLS and m4a_u04_catalog() and math4a_u04_request_scope() is not False
        else generate_m4a_u05 if skill_id in M4A_U05_SKILLS and m4a_u05_catalog() and math4a_u05_request_scope() is not False
        else generate_m4a_u06 if skill_id in M4A_U06_SKILLS and m4a_u06_catalog() and math4a_u06_request_scope() is not False
        else generate_m4a_u07 if skill_id in M4A_U07_SKILLS and m4a_u07_catalog() and math4a_u07_request_scope() is not False
        else generate_m4a_u08 if skill_id in M4A_U08_SKILLS and m4a_u08_catalog() and math4a_u08_request_scope() is not False
        else generate_m4a_u09 if skill_id in M4A_U09_SKILLS and m4a_u09_catalog() and math4a_u09_request_scope() is not False
        else generate_m4a_u10 if skill_id in M4A_U10_SKILLS and m4a_u10_catalog() and math4a_u10_request_scope() is not False
        else generate_elective_a1_u01 if skill_id in ELECTIVE_A1_U01_SKILLS and elective_a1_u01_catalog() and elective_a1_u01_request_scope() is not False
        else generate_elective_a1_u02 if skill_id in ELECTIVE_A1_U02_SKILLS and elective_a1_u02_catalog() and elective_a1_u02_request_scope() is not False
        else generate_elective_a1_u03 if skill_id in ELECTIVE_A1_U03_SKILLS and elective_a1_u03_catalog() and elective_a1_u03_request_scope() is not False
        else generate_elective_a1_u04 if skill_id in ELECTIVE_A1_U04_SKILLS and elective_a1_u04_catalog() and elective_a1_u04_request_scope() is not False
        else generate_elective_a1_u05 if skill_id in ELECTIVE_A1_U05_SKILLS and elective_a1_u05_catalog() and elective_a1_u05_request_scope() is not False
        else generate_elective_a1_u06 if skill_id in ELECTIVE_A1_U06_SKILLS and elective_a1_u06_catalog() and elective_a1_u06_request_scope() is not False
        else generate_elective_a2_u01 if skill_id in ELECTIVE_A2_U01_SKILLS and elective_a2_u01_catalog() and elective_a2_u01_request_scope() is not False
        else generate_elective_a2_u02 if skill_id in ELECTIVE_A2_U02_SKILLS and elective_a2_u02_catalog() and elective_a2_u02_request_scope() is not False
        else generate_elective_a2_u03 if skill_id in ELECTIVE_A2_U03_SKILLS and elective_a2_u03_catalog() and elective_a2_u03_request_scope() is not False
        else generate_elective_a2_u04 if skill_id in ELECTIVE_A2_U04_SKILLS and elective_a2_u04_catalog() and elective_a2_u04_request_scope() is not False
        else generate_elective_a2_u05 if skill_id in ELECTIVE_A2_U05_SKILLS and elective_a2_u05_catalog() and elective_a2_u05_request_scope() is not False
        else generate_elective_a2_u06 if skill_id in ELECTIVE_A2_U06_SKILLS and elective_a2_u06_catalog() and elective_a2_u06_request_scope() is not False
        else generate_elective_a2_u07 if skill_id in ELECTIVE_A2_U07_SKILLS and elective_a2_u07_catalog() and elective_a2_u07_request_scope() is not False
        else generate_u09 if skill_id in U09_SKILLS and u09_catalog()
        else generate_u08 if skill_id in U08_SKILLS and u08_catalog()
        else None
    )
    if staged_math3a_generator and not (request.args.get("chapter_review") or request.args.get("mistake_id")):
        if not requested_component_id and not problem_type:
            return _question_delivery_failure_response(skill_id, 0)
        if not requested_component_id:
            return _question_delivery_failure_response(skill_id, 0)
        seed = request.args.get("gen_seed", type=int)
        if seed is None:
            seed = random.randrange(1_000_000_000)
        try:
            generated = staged_math3a_generator(skill_id, requested_component_id, seed, operation=problem_type or None)
            if general_high_mastery_type:
                generated.update(mastery_problem_type_id=general_high_mastery_type,
                                 practice_stage=selected_stage["id"], practice_stage_review=bool(review_stage))
            visible = _generated_skill_assessment_response(skill_id, generated)
            if visible is not None:
                return visible
        except (ValueError, TypeError, RuntimeError, LookupError):
            current_app.logger.exception("Math3A staged candidate failed delivery")
        return _question_delivery_failure_response(skill_id, 1)
    if problem_type and not request.args.get("chapter_review") and not request.args.get("mistake_id"):
        from core.chapter_self_practice_legacy import assessment_candidates
        recovered = assessment_candidates(skill_id).get(str(problem_type))
        if recovered:
            from core.gencode.services.generator_problem_type_inventory import inventory_skill_generator_problem_types
            from core.practice_type_mastery import normalize_type_id

            # A native component with this type ID takes precedence. Recovered
            # originals must not replace an established generator or change its stage.
            legacy_types = inventory_skill_generator_problem_types(skill_id).get("usable_problem_type_ids") or []
            if normalize_type_id(problem_type) not in {normalize_type_id(t) for t in legacy_types}:
                if current_app.config.get("CHAPTER_GENERATED_ASSESSMENT"):
                    from core.recovered_chapter_assessment_variants import generate as generate_recovered

                    seed = request.args.get("gen_seed", type=int)
                    if seed is None:
                        seed = random.randrange(1_000_000_000)
                    response = generate_recovered(skill_id, str(problem_type), seed)
                    if not response:
                        return jsonify(error="這個評量題型暫時無法出題。"), 422
                    response.update(practice_stage="assessment", practice_stage_review=bool(review_stage))
                else:
                    previous = (get_current() or {}).get("component_id")
                    pool = [(r, f"chapter_original_{r.source_volume[-2:]}_{r.chapter_number}_{-r.id}") for r in recovered]
                    row, component = random.choice([pair for pair in pool if pair[1] != previous] or pool)
                    image = url_for("practice.chapter_self_practice_image", volume=row.source_volume,
                                    chapter=row.source_chapter, item=-row.id)
                    asset = [{"url": image, "alt": "課本原題與選項"}]
                    response = {
                        "skill_id": skill_id, "question_text": f"課本自我評量第 {-row.id} 題，請閱讀原題選出答案。",
                        "new_question_text": f"課本自我評量第 {-row.id} 題，請閱讀原題選出答案。",
                        "choices": [{"key": key, "text": "選項 " + key} for key in "ABCD"],
                        "answer": row.correct_answer, "correct_answer": row.correct_answer,
                        "answer_type": "single_choice", "answer_input_type": "single_choice",
                        "presentation_mode": "single_choice", "answer_contract": {
                            "checker_key": "choice_label_checker", "answer_type": "single_choice",
                            "equivalence_type": "choice_label", "presentation_mode": "single_choice",
                        },
                        "component_id": component, "problem_type_id": str(problem_type),
                        "practice_stage": "assessment", "practice_stage_review": bool(review_stage),
                        "image_assets": asset, "visual_backed": True, "source_kind": "test",
                        "route_mode": "legacy_reviewed_chapter_original",
                    }
                # Standard question store + grader normalizes options and persists
                # mastery only in normal card practice, never from chapter mode.
                served = _normalize_gencode_runtime_payload(dict(response), skill_id=skill_id)
                set_current(skill_id, served)
                saved = get_current() or {}
                response.update(question_uid=saved.get("question_uid"), question_text_hash=saved.get("question_text_hash"))
                return jsonify(student_question_payload(response, keyboard_source=served))
    variant = request.args.get('variant', B4_TREE_DIAGRAM_DEFAULT_VARIANT)
    tree_diagram_index = request.args.get('tree_diagram_index', type=int)
    pascal_triangle_index = request.args.get('pascal_triangle_index', type=int)
    requested_level = request.args.get('level', type=int)
    review_entry, review_error = _mistake_notebook_review_request(
        skill_id, problem_type, requested_component_id
    )
    if review_error is not None:
        return review_error
    if review_entry is not None:
        review_metadata = review_entry.generator_metadata if isinstance(review_entry.generator_metadata, dict) else {}
        problem_type = str(review_entry.problem_type_id or review_metadata.get("problem_type_id") or review_metadata.get("problem_type") or problem_type)
        requested_component_id = str(review_entry.component_id or review_metadata.get("component_id") or requested_component_id or "").strip() or None
        requested_level = requested_level or review_metadata.get("difficulty") or review_metadata.get("current_level")

    requested_textbook_id = request.args.get("textbook_example_id", type=int)
    if _is_withheld_b4_drawing(requested_component_id, requested_textbook_id, problem_type):
        return _withheld_b4_drawing_response()
    if requested_component_id and re.fullmatch(r"src_\d+", requested_component_id):
        component_textbook_id = int(requested_component_id[4:])
    else:
        component_textbook_id = None
    if any(
        not _textbook_choice_allowed(skill_id, te_id)
        for te_id in (requested_textbook_id, component_textbook_id) if te_id is not None
    ):
        return jsonify({
            "success": False,
            "error_code": "B1_33_ITEM_UNAVAILABLE",
            "message": "這題目前不在此技能提供練習，請重新選題。",
        }), 422

    # [?桀??粹?] mode=unit嚗??桀???pattern skill
    if mode == 'unit':
        chapter = request.args.get('chapter', '').strip()
        volume = request.args.get('volume', '').strip()
        curriculum = request.args.get('curriculum') or session.get('current_curriculum', 'junior_high')
        if not chapter:
            return jsonify({"error": "?桀?璅∪????chapter ?"}), 400
        if not volume:
            vols = db.session.query(SkillCurriculum.volume).filter(
                SkillCurriculum.curriculum == curriculum,
                SkillCurriculum.chapter == chapter
            ).distinct().all()
            vols = [v[0] for v in vols if v[0]]
            if len(vols) != 1:
                return jsonify({"error": "?桀?璅∪????volume ?嚗府 chapter 撠?憭???volume嚗?"}), 400
            volume = vols[0]
        try:
            from core.unit_selector import select_pattern_skill_for_unit
            skill_id = select_pattern_skill_for_unit(curriculum, volume, chapter)
        except Exception as e:
            current_app.logger.error(f"?桀? selector 憭望?: {e}")
            return jsonify({"error": f"?⊥???閰脣??憿?: {str(e)}"}), 500
        if not skill_id:
            return jsonify({"error": "閰脣???∪?函?憿????"}), 404

    manual_review_info = None if _is_b4_pascal_triangle_request(skill_id, problem_type) else MANUAL_REVIEW_SKILLS.get(skill_id)
    if manual_review_info:
        review_stem = (
            f"<strong>{manual_review_info['display_name']}：暫緩 / 尚未開放一般自動判分練習</strong><br>"
            f"{manual_review_info['reason']}<br><br>"
            "此題型目前屬於 AI 手寫判分 / 教師審閱候選題型，尚未開放一般自動判分練習。<br>"
            "未來可透過手寫作答、OCR / Vision、AI 助教判斷 correct / partially_correct / needs_review。"
        )
        return jsonify(student_question_payload(_finalize_practice_question_api_fields({
            "manual_review_unavailable": True,
            "new_question_text": review_stem,
            "context_string": "",
            "inequality_string": "",
            "consecutive_correct": 0,
            "current_level": "暫緩",
            "image_base64": "",
            "visual_aids": [],
            "answer_type": "unavailable",
            "reason": manual_review_info["reason"],
            "future_path": manual_review_info["future_path"],
        }, skill_id=skill_id)))

    # Phase 6C-1R2: gated Chap2 skills ??clear gate error instead of importing missing skills.<id>
    if is_b4_chapter2_skill_not_enabled_in_phase6c1(skill_id):
        if not is_guest_demo():
            persist_b4_chap2_gated_event(
                gated_event_type="not_enabled_skill",
                skill_id=str(skill_id),
                problem_type_id=str(problem_type).strip() if problem_type else None,
                public_message=B4_CHAP2_SKILL_NOT_ENABLED_PUBLIC_ERROR,
            )
        return jsonify({"error": B4_CHAP2_SKILL_NOT_ENABLED_PUBLIC_ERROR}), 422

    # Phase 7B: gated Chap3 skills
    if is_b4_chapter3_skill_not_enabled(skill_id):
        return jsonify({"error": B4_CHAP3_SKILL_NOT_ENABLED_PUBLIC_ERROR}), 422
    if skill_id in B4_CHAP3_REQUIRES_EXPLICIT_PROBLEM_TYPE_SKILLS and not str(problem_type or "").strip():
        return jsonify({"error": B4_CHAP3_SKILL_NOT_ENABLED_PUBLIC_ERROR}), 422

    try:
        from core.skill_card_mastery import is_known_empty_shell_skill

        if is_known_empty_shell_skill(skill_id):
            return jsonify({
                "error": "本單元尚無可練習題型（空殼）。請改練習同節「分式的四則運算」或「分式方程式」。",
                "error_code": "empty_shell_no_runtime",
                "skill_id": skill_id,
            }), 422
    except Exception:
        current_app.logger.exception("[PRACTICE] empty-shell gate failed skill_id=%s", skill_id)

    skill_info = get_skill_info(skill_id)
    # [?桀?璅∪?] ?迂 pattern skill ??瑼?????DB 閮餃????臬憿?
    if not skill_info:
        if _is_b4_tree_diagram_request(skill_id, problem_type):
            skill_info = {"input_type": "handwriting", "skill_id": B4_TREE_DIAGRAM_FREE_RESPONSE_SKILL_ID}
        elif _is_b4_pascal_triangle_request(skill_id, problem_type):
            skill_info = {"input_type": "handwriting", "skill_id": B4_PASCAL_TRIANGLE_FREE_RESPONSE_SKILL_ID}
        elif is_b4_chapter2_phase6c1_deterministic_skill(skill_id):
            # Phase 6C-1R: Chap2 P0 skills may not have a DB SkillInfo row.
            # Bypass DB lookup; generator handles everything.
            skill_info = {"input_type": "text", "skill_id": skill_id}
        elif is_b4_chapter3_phase7b_runtime_skill(skill_id):
            skill_info = {"input_type": "text", "skill_id": skill_id}
        elif mode == 'unit':
            skill_info = {"input_type": "text", "skill_id": skill_id}
        elif _has_runtime_skill_module(skill_id):
            # Gencode-published skills may be available before a SkillInfo row is provisioned.
            skill_info = {"input_type": "text", "skill_id": skill_id}
        else:
            return jsonify({"error": f"???{skill_id} 銝??冽??芸???"}), 404
        
    try:
        # 1. Resolve runtime route with published V3 facade precedence.
        from core.generator_route_resolver import resolve_runtime_route_decision
        from core.legacy_generator_adapter import invoke_legacy_generator, normalize_legacy_payload

        # Load skill module
        reload_runtime = False
        if _is_b4_tree_diagram_request(skill_id, problem_type) or _is_b4_pascal_triangle_request(skill_id, problem_type):
            route_decision = None
        elif is_b4_chapter2_phase6c1_deterministic_skill(skill_id):
            route_decision = None
        else:
            reload_runtime = _runtime_reload_skill_modules()
            route_decision = resolve_runtime_route_decision(
                skill_id=skill_id,
                reload_module=reload_runtime,
                is_b4_phase7b_runtime_skill=is_b4_chapter3_phase7b_runtime_skill(skill_id),
                legacy_module_loader=get_skill,
            )

        mod = route_decision.module if route_decision is not None else None

        wrapper_loaded = bool(mod is not None and hasattr(mod, "generate"))
        wrapper_path = f"skills.{skill_id}"
        route_mode = route_decision.mode if route_decision is not None else "special_b4"
        route_reason = route_decision.reason if route_decision is not None else "special_b4_runtime"
        legacy_fallback_used = bool(route_decision.legacy_fallback_used) if route_decision is not None else False
        legacy_fallback_reason = route_decision.legacy_fallback_reason if route_decision is not None else ""
        route_source = "gencode_wrapper" if route_mode == "v3" else "legacy"
        module_file = ""
        if mod is not None:
            module_file = str(getattr(mod, "__file__", "") or "")

        current_app.logger.info("[GENCODE WEB RUNTIME] wrapper_loaded=%s", str(wrapper_loaded).lower())
        current_app.logger.info("[GENCODE WEB RUNTIME] wrapper_path=%s", wrapper_path)
        current_app.logger.info("[GENCODE WEB RUNTIME] module_file=%s reload=%s", module_file, reload_runtime)
        current_app.logger.info("[GENCODE WEB RUNTIME] route_source=%s", route_source)
        current_app.logger.info(
            "[GENCODE WEB RUNTIME] route_mode=%s route_reason=%s legacy_fallback_used=%s legacy_fallback_reason=%s",
            route_mode,
            route_reason,
            str(legacy_fallback_used).lower(),
            legacy_fallback_reason,
        )
        if wrapper_loaded and hasattr(mod, "GENERATOR_SPECS"):
            current_app.logger.info("[GENCODE WEB RUNTIME] generator_specs=%s", getattr(mod, "GENERATOR_SPECS", []))

        # Determine difficulty level
        current_curriculum_context = session.get('current_curriculum', 'general')
        curriculum_entry = db.session.query(SkillCurriculum).filter_by(
            skill_id=skill_id,
            curriculum=current_curriculum_context
        ).first()

        if requested_level: 
            difficulty_level = requested_level
        elif curriculum_entry and curriculum_entry.difficulty_level: 
            difficulty_level = curriculum_entry.difficulty_level
        else:
            difficulty_level = 1 

        progress = db.session.query(Progress).filter_by(user_id=current_user.id, skill_id=skill_id).first()
        consecutive = progress.consecutive_correct if progress else 0
        pass_target_for_payload = None
        progress_mode_for_payload = "streak"
        try:
            from core.practice_type_mastery import (
                get_skill_type_progress,
                is_b1_type_mastery_skill,
                list_required_problem_types,
            )

            if is_b1_type_mastery_skill(skill_id):
                progress_mode_for_payload = "problem_type_mastery"
                if not is_guest_demo():
                    mp = get_skill_type_progress(int(current_user.id), skill_id)
                    consecutive = int(mp.get("mastered_count") or 0)
                    pass_target_for_payload = int(mp.get("total_types") or 0)
                else:
                    # Guest demo: show X/Y contract without writing mastery rows.
                    consecutive = 0
                    pass_target_for_payload = len(list_required_problem_types(skill_id))
        except Exception:
            current_app.logger.exception(
                "[B1 type mastery] get_next_question progress failed skill_id=%s", skill_id
            )

        if b4_original_rows:
            from models import TextbookExample

            previous = get_current() or {}
            last = previous.get("textbook_example_id") if previous.get("skill_id") == skill_id else None
            if b4_review_original_id in b4_original_rows:
                chosen = b4_review_original_id
            elif last in b4_original_rows:
                offset = 0 if request.args.get("resume") == "1" else 1
                chosen = b4_original_rows[(b4_original_rows.index(last) + offset) % len(b4_original_rows)]
            else:
                chosen = b4_original_rows[0]
            original = db.session.get(TextbookExample, chosen)
            if original is None or original.skill_id != skill_id or not _textbook_choice_allowed(skill_id, chosen):
                return jsonify(error="B4_ORIGINAL_NOT_AVAILABLE", message="本題目前無法載入。"), 409
            return _build_textbook_example_practice_response(
                original, skill_id=skill_id, difficulty_level=difficulty_level, consecutive=consecutive,
                skill_info=skill_info, b4_stage_context={
                    "problem_type_id": b4_mastery_type,
                    "mastery_problem_type_id": b4_mastery_type,
                    "practice_stage": selected_stage["id"],
                    "practice_stage_review": bool(review_stage),
                    "practice_stages": stages,
                    "progress_mode": progress_mode_for_payload,
                    "pass_target": pass_target_for_payload,
                },
            )

        # A B4 review must resolve a gradable type before falling back to an
        # ordinary textbook row. SamplingSurvey has no standalone V3 wrapper.
        b4_chapter_review = (
            skill_id.startswith("vh_數學B4_")
            and mode == "type_rotation"
            and request.args.get("chapter_review") == "1"
        )

        # No generator module: serve existing TextbookExample stems (read-only).
        # Supports optional ?textbook_example_id= for verifying a specific TE.
        _te_id_raw = None if moved or b4_chapter_review else request.args.get("textbook_example_id", type=int)
        # This Math 2 exercise depends on the preceding textbook chart. In the
        # ordinary general-high student route delivers its reviewed, standalone
        # generator with a matching chart rather than the dependent original.
        if (
            _te_id_raw == 12930
            and skill_id == "gh_VarianceAndStandardDeviation"
            and session.get("current_curriculum") == "general"
            and not is_guest_demo()
            and not requested_component_id
            and wrapper_loaded
            and "src_12930" in (getattr(mod, "GENERATOR_KEYS", ()) or ())
        ):
            requested_component_id = "src_12930"
            _te_id_raw = None
        _need_te_fallback = not b4_chapter_review and not (
            is_curriculum_variant(skill_id, problem_type) or is_assessment_variant(skill_id, problem_type)
        ) and (
            route_mode == "unavailable"
            or (
                route_decision is not None and not wrapper_loaded and mod is None
                # The Phase 7B router can answer explicit reviewed types even
                # for skills with no standalone V3 wrapper.
                and not (route_mode == "b4_phase7b" and (b4_mastery_type or problem_type))
            )
        )
        if _need_te_fallback or _te_id_raw:
            te_row = _select_textbook_example_for_skill(skill_id, example_id=_te_id_raw)
            if te_row is not None and (_need_te_fallback or _te_id_raw):
                return _build_textbook_example_practice_response(
                    te_row,
                    skill_id=skill_id,
                    difficulty_level=difficulty_level,
                    consecutive=consecutive,
                    skill_info=skill_info,
                )
            if _need_te_fallback and te_row is None:
                current_app.logger.error(
                    "[PRACTICE] no generator and no TextbookExample for skill_id=%s example_id=%s",
                    skill_id,
                    _te_id_raw,
                )
                return jsonify({
                    "success": False,
                    "error_code": "SKILL_MODULE_NOT_FOUND",
                    "skill_id": skill_id,
                    "message": "題目載入失敗，請通知教師檢查此技能。"
                }), 404

        # Textbook order: for a skill that has reviewed fixed textbook rows, "next question" follows the textbook's own sequence and each row is
        # served the way it can be practised (published generator component, else the fixed original question).  One pool, one sequence.
        if (
            request.args.get("mode", "").strip() == "type_rotation"
            and request.args.get("chapter_review", "").strip() != "1"
            and not requested_component_id
            and not str(problem_type or "").strip()
            and review_entry is None
            and not _te_id_raw
        ):
            from core.textbook_order_practice import pick_next_in_textbook_order
            from models import TextbookExample as _TextbookExample

            from core.b4_textbook_catalog import filter_active_b4_textbook_rows

            _order_rows = [
                row for row in filter_active_b4_textbook_rows(
                    db.session, skill_id, _TextbookExample.query.filter_by(skill_id=skill_id).all(),
                    include_reviewed=not is_guest_demo(),
                )
                if _textbook_choice_allowed(skill_id, row.id)
            ]
            _last_served = session.get("current_textbook_example_id") if str(session.get("current_skill_id", "")).strip() == skill_id else None
            _generator_keys = set(getattr(mod, "GENERATOR_KEYS", ()) or ()) if wrapper_loaded else set()
            _stay = False
            if _last_served and request.args.get("resume", "").strip() == "1":
                # page just opened / refreshed: if the row last served was never answered, show that row again (no skipping, no jumping back)
                _open = get_current() or {}
                _stay = str(_open.get("skill_id", "")).strip() == skill_id and str(_open.get("status", "")).strip() == "generated"
            _order_pick = pick_next_in_textbook_order(_order_rows, last_served_id=_last_served, generator_keys=_generator_keys, stay_on_last=_stay)
            if _order_pick is not None:
                if _order_pick["kind"] == "fixed":
                    return _build_textbook_example_practice_response(
                        _order_pick["row"],
                        skill_id=skill_id,
                        difficulty_level=difficulty_level,
                        consecutive=consecutive,
                        skill_info=skill_info,
                    )
                requested_component_id = _order_pick["component_id"]

        # AI prereq query
        prereq_query = db.session.query(SkillInfo).join(
            SkillPrerequisites, SkillInfo.skill_id == SkillPrerequisites.prerequisite_id
        ).filter(
            SkillPrerequisites.skill_id == skill_id,
            SkillInfo.is_active.is_(True)
        ).order_by(SkillInfo.skill_ch_name).all()
        
        prereq_info_for_ai = [{'id': p.skill_id, 'name': p.skill_ch_name} for p in prereq_query]

        resolved_mode = route_mode
        resolved_route_source = route_reason
        type_rotation_pick = None
        chapter_review_run = None
        if (
            request.args.get("mode", "").strip() == "type_rotation"
            and request.args.get("chapter_review", "").strip() == "1"
            and not requested_component_id
            and not str(problem_type or "").strip()
        ):
            chapter_review_run = _chapter_review_run(skill_id)
        if b4_chapter_review and chapter_review_run is None:
            return jsonify(success=False, message="請從儀表板重新進入本章總複習。"), 409
        if chapter_review_run is not None:
            rotation_state = _chapter_review_rotation_summary(chapter_review_run, skill_id)
            if rotation_state["chapter_completed"]:
                return jsonify({
                    "success": True,
                    "skill_id": skill_id,
                    "chapter_completed": True,
                    "chapter_summary": rotation_state["chapter_summary"],
                    "practice_type_rotation": rotation_state,
                })
            if rotation_state["section_completed"]:
                return jsonify({
                    "success": True,
                    "skill_id": skill_id,
                    "chapter_review_next_section": rotation_state["next_section_skill_id"],
                    "practice_type_rotation": rotation_state,
                })
        elif (
            request.args.get("mode", "").strip() == "type_rotation"
            and not requested_component_id
            and not str(problem_type or "").strip()
        ):
            chapter_done = _practice_chapter_completed_summary(skill_id)
            if chapter_done is not None:
                return jsonify({
                    "success": True,
                    "skill_id": skill_id,
                    "chapter_completed": True,
                    "chapter_summary": chapter_done,
                })

        b4_chapter_staged = False
        if chapter_review_run is not None and skill_id.startswith("vh_數學B4_"):
            from core.b4_practice_policy import b4_staged_route, b4_staged_types

            if b4_staged_types(skill_id):
                type_rotation_pick = _practice_type_rotation_next(skill_id, mod, run=chapter_review_run)
                if type_rotation_pick:
                    b4_chapter_staged = True
                    picked_kind = type_rotation_pick["component_id"]
                    picked_type = type_rotation_pick["type_key"]
                    if picked_kind.startswith("original:"):
                        from models import TextbookExample

                        row_id = int(picked_kind.split(":", 1)[1])
                        row = db.session.get(TextbookExample, row_id)
                        if row is None or row.skill_id != skill_id or not _textbook_choice_allowed(skill_id, row_id):
                            return jsonify(error="B4_ORIGINAL_NOT_AVAILABLE", message="本題目前無法載入。"), 409
                        return _build_textbook_example_practice_response(
                            row, skill_id=skill_id, difficulty_level=difficulty_level, consecutive=consecutive,
                            skill_info=skill_info, b4_stage_context={
                                "problem_type_id": picked_type, "practice_stage_review": True,
                                "chapter_review_run_id": chapter_review_run["run_id"],
                                "chapter_review_type_key": picked_type,
                                "practice_type_rotation": rotation_state,
                            },
                        )
                    problem_type, components = b4_staged_route(skill_id, picked_type)
                    if picked_kind in components:
                        requested_component_id = picked_kind
                        problem_type = components[picked_kind]
                    elif resolved_mode == "unavailable" and is_b4_chapter3_phase7b_runtime_skill(skill_id):
                        resolved_mode = "b4_phase7b"

        curated_variant = is_curriculum_variant(skill_id, problem_type) or (
            not b4_chapter_review and is_assessment_variant(
                skill_id, problem_type, include_existing=bool(selected_stage and not review_stage)
            )
        )
        if curated_variant:
            resolved_mode = "b4_curriculum_variant"
            route_mode = resolved_mode
            route_source = resolved_mode

        # Handle legacy route separately (strictly no retry loop, single call, only pass level)
        if resolved_mode == "legacy":
            # final route log
            current_app.logger.info(
                "[GENERATOR ROUTE FINAL]\n"
                "skill_id=%s\n"
                "module_file=%s\n"
                "initial_route_source=%s\n"
                "resolved_mode=legacy\n"
                "resolved_route_source=legacy_skill\n"
                "reason=%s\n"
                "passed_params=['level']",
                skill_id,
                module_file,
                route_source,
                route_reason
            )
            data = invoke_legacy_generator(
                mod,
                skill_id=skill_id,
                level=difficulty_level,
            )
            route_source = "legacy_skill"
            data = _canonicalize_route_payload(data)
            session_data = _prepare_runtime_session_payload(data, skill_id, prereq_info_for_ai)
            delivery_errors = _question_delivery_errors(session_data)
            if delivery_errors:
                _log_rejected_question(
                    skill_id, session_data, ",".join(delivery_errors), attempt=1, max_attempts=1
                )
                return _question_delivery_failure_response(skill_id, 1)
        else:
            # Modern generator path: every attempt must pass session normalization and the
            # delivery gate; malformed payloads are skipped within a bounded number of attempts.
            max_retries = 5
            data = None
            session_data = None
            rejected_attempts: list[dict[str, Any]] = []

            for attempt in range(max_retries):
                data = None
                attempt_context: dict[str, Any] = {
                    "seed": None,
                    "component_id": requested_component_id,
                    "problem_type_id": problem_type or None,
                }
                try:
                    if curated_variant:
                        gen_seed = request.args.get("gen_seed", type=int)
                        if gen_seed is None:
                            gen_seed = random.randrange(10_000_001)
                        data = generate_curriculum_variant(skill_id, problem_type, gen_seed + attempt * _RETRY_SEED_STRIDE)
                    elif _is_b4_tree_diagram_request(skill_id, problem_type):
                        data = _build_b4_tree_diagram_runtime_payload(variant, tree_diagram_index)
                    elif _is_b4_pascal_triangle_request(skill_id, problem_type):
                        data = _build_b4_pascal_triangle_runtime_payload(pascal_triangle_index)
                    elif is_b4_chapter2_phase6c1_deterministic_skill(skill_id):
                        if problem_type and is_b4_chapter2_excluded_problem_type(problem_type):
                            if not is_guest_demo():
                                persist_b4_chap2_gated_event(
                                    gated_event_type="reserved_problem_type",
                                    skill_id=str(skill_id),
                                    problem_type_id=str(problem_type),
                                    public_message=B4_CHAP2_RESERVED_PROBLEM_TYPE_PUBLIC_ERROR,
                                )
                            return jsonify(
                                {"error": B4_CHAP2_RESERVED_PROBLEM_TYPE_PUBLIC_ERROR}
                            ), 422
                        gen_seed = request.args.get("gen_seed", type=int)
                        if chapter_review_run is not None and attempt == 0 and not b4_chapter_staged:
                            type_rotation_pick = _practice_type_rotation_next(
                                skill_id, None, run=chapter_review_run
                            )
                        chap2_payload = generate_for_chap2_skill(
                            skill_id=skill_id,
                            level=difficulty_level,
                            seed=gen_seed,
                            problem_type_id=(
                                problem_type if b4_chapter_staged else
                                type_rotation_pick["type_key"] if type_rotation_pick else problem_type or None
                            ),
                        )
                        ok_p, deny_r = validate_b4_chap2_phase6c1_generator_payload(
                            skill_id, chap2_payload,
                            staged_runtime_type=problem_type if b4_mastery_type or b4_chapter_staged else "",
                        )
                        if not ok_p:
                            current_app.logger.error(
                                "[Chap2 Phase6C1R] payload blocked skill=%s reason=%s", skill_id, deny_r
                            )
                            return jsonify(
                                {"error": _b4_chap2_public_payload_validation_message(deny_r)}
                            ), 422
                        data = chap2_payload
                    elif resolved_mode == "b4_phase7b":
                        gen_seed = request.args.get("gen_seed", type=int)
                        previous_current = get_current() or {}
                        previous_scenario_id = str(previous_current.get("scenario_id") or "")
                        previous_question_text = str(previous_current.get("question_text") or "")
                        previous_parameter_signature = str(previous_current.get("parameter_signature") or "")
                        previous_scenario_family = str(previous_current.get("scenario_family") or "")
                        previous_outcome_set_signature = str(previous_current.get("outcome_set_signature") or "")
                        chap3_payload = generate_for_chap3_skill(
                            skill_id=skill_id,
                            level=difficulty_level,
                            seed=gen_seed,
                            problem_type_id=problem_type or None,
                        )
                        if difficulty_level <= 1 and not str(problem_type or "").strip():
                            deterministic_mixed_suffixes = {
                                "StatisticalBasicConcepts",
                                "SamplingSurvey",
                                "SamplingMethods",
                                "DataOrganizationAndCharts",
                                "StatisticalChartReading",
                                "CumulativeFrequencyTablesAndGraphs",
                                "FrequencyDistributionTableConstruction",
                                "HistogramsAndFrequencyPolygons",
                                "CentralTendencyMeasures",
                                "DispersionMeasures",
                                "WeightedMean",
                                "VarianceAndStandardDeviation",
                                "LinearTransformationOfData",
                                "NormalDistributionAndEmpiricalRule",
                            }
                            if any(str(skill_id).endswith(sfx) for sfx in deterministic_mixed_suffixes):
                                retry_count = 0
                                retry_limit = 3
                                open_ended_tokens = ["請", "說明", "理由", "解釋", "作答", "回答", "證明", "計算過程"]
                                while retry_count < retry_limit:
                                    current_question_text = str(chap3_payload.get("question_text") or "")
                                    current_scenario_id = str(chap3_payload.get("scenario_id") or "")
                                    current_parameter_signature = str(chap3_payload.get("parameter_signature") or "")
                                    current_scenario_family = str(chap3_payload.get("scenario_family") or "")
                                    current_outcome_set_signature = str(chap3_payload.get("outcome_set_signature") or "")
                                    current_pattern_id = str(chap3_payload.get("question_pattern_id") or "")
                                    current_table_hash = str(chap3_payload.get("table_spec_hash") or "")
                                    current_chart_hash = str(chap3_payload.get("chart_spec_hash") or "")
                                    current_visual_hash = str(chap3_payload.get("visual_asset_hash") or "")
                                    previous_pattern_id = str(previous_current.get("question_pattern_id") or "")
                                    previous_table_hash = str(previous_current.get("table_spec_hash") or "")
                                    previous_chart_hash = str(previous_current.get("chart_spec_hash") or "")
                                    previous_visual_hash = str(previous_current.get("visual_asset_hash") or "")

                                    duplicate_hit = (
                                        (current_question_text and current_question_text == previous_question_text)
                                        or (current_scenario_id and current_scenario_id == previous_scenario_id)
                                        or (current_parameter_signature and current_parameter_signature == previous_parameter_signature)
                                        or (current_scenario_family and current_scenario_family == previous_scenario_family)
                                        or (
                                            current_outcome_set_signature
                                            and current_outcome_set_signature == previous_outcome_set_signature
                                        )
                                        or (current_pattern_id and current_pattern_id == previous_pattern_id)
                                        or (current_table_hash and current_table_hash == previous_table_hash)
                                        or (current_chart_hash and current_chart_hash == previous_chart_hash)
                                        or (current_visual_hash and current_visual_hash == previous_visual_hash)
                                    )
                                    open_ended_hit = any(tok in current_question_text for tok in open_ended_tokens)
                                    if not duplicate_hit and not open_ended_hit:
                                        break
                                    retry_count += 1
                                    retry_seed = (
                                        (gen_seed + retry_count + 7000)
                                        if gen_seed is not None
                                        else random.randint(1, 10_000_000)
                                    )
                                    chap3_payload = generate_for_chap3_skill(
                                        skill_id=skill_id,
                                        level=difficulty_level,
                                        seed=retry_seed,
                                        problem_type_id=problem_type or None,
                                    )

                                rt = chap3_payload.get("router_trace") or {}
                                final_question_text = str(chap3_payload.get("question_text") or "")
                                final_duplicate = (
                                    (final_question_text and final_question_text == previous_question_text)
                                    or (str(chap3_payload.get("scenario_id") or "") and str(chap3_payload.get("scenario_id") or "") == previous_scenario_id)
                                    or (str(chap3_payload.get("parameter_signature") or "") and str(chap3_payload.get("parameter_signature") or "") == previous_parameter_signature)
                                    or (str(chap3_payload.get("scenario_family") or "") and str(chap3_payload.get("scenario_family") or "") == previous_scenario_family)
                                    or (str(chap3_payload.get("outcome_set_signature") or "") and str(chap3_payload.get("outcome_set_signature") or "") == previous_outcome_set_signature)
                                )
                                rt["duplicate_guard_attempted"] = True
                                rt["duplicate_guard_retry_count"] = retry_count
                                rt["duplicate_guard_fallback_reason"] = (
                                    "retry_limit_reached" if final_duplicate else ""
                                )
                                chap3_payload["router_trace"] = rt
                        ok_p, deny_r = validate_b4_chap3_phase7b_generator_payload(skill_id, chap3_payload)
                        if not ok_p:
                            current_app.logger.error(
                                "[Chap3 Phase7B] payload blocked skill=%s reason=%s", skill_id, deny_r
                            )
                            return jsonify(
                                {"error": _b4_chap3_public_payload_validation_message(deny_r)}
                            ), 422
                        data = chap3_payload
                    else:
                        gen_seed = request.args.get("gen_seed", type=int)
                        if gen_seed is None:
                            gen_seed = random.randint(0, 10_000_000)
                        elif attempt:
                            gen_seed += attempt * _RETRY_SEED_STRIDE
                        attempt_context["seed"] = gen_seed

                        # mode=type_rotation (student practice page) serves one question per
                        # practice type; it falls back to curriculum_sequence (the default)
                        # when the section has no reliable type metadata.
                        p_mode = "type_rotation" if selected_stage else request.args.get("mode", "").strip()
                        picked_component_id = None
                        if (
                            p_mode == "type_rotation"
                            and wrapper_loaded
                            and not requested_component_id
                            and not str(problem_type or "").strip()
                        ):
                            if attempt == 0:
                                type_rotation_pick = _practice_type_rotation_next(
                                    skill_id, mod, run=chapter_review_run
                                )
                            if type_rotation_pick:
                                picked_component_id = type_rotation_pick["component_id"]
                            else:
                                p_mode = ""
                        if not p_mode:
                            p_mode = "curriculum_sequence"

                        if wrapper_loaded and hasattr(mod, "GENERATOR_KEYS") and p_mode == "curriculum_sequence":
                            from core.gencode.services.v3_curriculum_ordering_service import get_sorted_component_ids_for_skill
                            raw_conn = db.engine.raw_connection()
                            try:
                                sorted_keys = get_sorted_component_ids_for_skill(raw_conn, skill_id, list(mod.GENERATOR_KEYS))
                            finally:
                                raw_conn.close()

                            if sorted_keys:
                                session_key = f"v3_sequence_{skill_id}"
                                seq_data = session.get(session_key)
                                if not isinstance(seq_data, dict) or seq_data.get("ordered_component_ids") != sorted_keys:
                                    seq_data = {
                                        "skill_id": skill_id,
                                        "current_round": 1,
                                        "ordered_component_ids": sorted_keys,
                                        "current_component_index": 0,
                                        "completed_component_ids": [],
                                    }

                                idx = seq_data.get("current_component_index", 0)
                                if idx >= len(sorted_keys):
                                    idx = 0
                                    seq_data["current_round"] = seq_data.get("current_round", 1) + 1
                                    seq_data["completed_component_ids"] = []

                                picked_component_id = sorted_keys[idx]
                                seq_data["current_component_index"] = idx + 1
                                if picked_component_id not in seq_data["completed_component_ids"]:
                                    seq_data["completed_component_ids"].append(picked_component_id)

                                session[session_key] = seq_data
                                session.modified = True

                        # final route log for modern
                        current_app.logger.info(
                            "[GENERATOR ROUTE FINAL]\n"
                            "skill_id=%s\n"
                            "module_file=%s\n"
                            "initial_route_source=%s\n"
                            "resolved_mode=modern\n"
                            "resolved_route_source=gencode_wrapper\n"
                            "reason=%s\n"
                            "passed_params=['level','seed','component_id']",
                            skill_id,
                            module_file,
                            route_source,
                            route_reason
                        )

                        try:
                            from core.legacy_generator_adapter import invoke_skill_generate, normalize_runtime_value
                            effective_component_id = requested_component_id or picked_component_id
                            attempt_context["component_id"] = effective_component_id
                            data = invoke_skill_generate(
                                mod,
                                level=difficulty_level,
                                seed=gen_seed,
                                component_id=effective_component_id,
                                problem_type_id=problem_type or None,
                                skill_id=skill_id
                            )
                            data = normalize_runtime_value(data)
                        except Exception as generate_exc:
                            current_app.logger.exception(
                                "Runtime generation failed: skill_id=%s component_id=%s seed=%s attempt=%s",
                                skill_id,
                                effective_component_id,
                                gen_seed,
                                attempt,
                            )
                            raise generate_exc

                        route_source = "gencode_wrapper" if wrapper_loaded else "legacy"

                    data = _canonicalize_route_payload(data)
                    candidate = _prepare_runtime_session_payload(data, skill_id, prereq_info_for_ai)
                    delivery_errors = _question_delivery_errors(candidate)
                    if _is_withheld_b4_drawing(
                        candidate.get("component_id"), candidate.get("textbook_example_id"), candidate.get("problem_type_id")
                    ):
                        delivery_errors.append("withheld_b4_drawing")
                    if b4_mastery_type:
                        if candidate.get("problem_type_id") != problem_type:
                            delivery_errors.append("b4_staged_type_mismatch")
                        if b4_approved_components and candidate.get("component_id") != requested_component_id:
                            delivery_errors.append("b4_staged_component_mismatch")
                        candidate["mastery_problem_type_id"] = b4_mastery_type
                    if (not delivery_errors and curated_variant and request.args.get("resume") != "1"
                            and request.args.get("gen_seed") is None and attempt + 1 < max_retries):
                        previous = get_current() or {}
                        if previous.get("skill_id") == skill_id and all(
                            previous.get(field) == candidate.get(field)
                            for field in ("question_text", "table_data", "visual_spec")
                        ):
                            continue
                    if (not delivery_errors and not curated_variant and b4_completed_basic_review
                            and not b4_approved_components and attempt + 1 < max_retries):
                        previous = get_current() or {}
                        if previous.get("skill_id") == skill_id and previous.get("practice_stage_review"):
                            before = str(previous.get("question_text") or "")
                            after = str(candidate.get("question_text") or "")
                            values = re.findall(r"\d+", before)
                            if after == before or (values and values == re.findall(r"\d+", after)):
                                continue
                    if not delivery_errors:
                        if skill_id.startswith("vh_數學B4_") and candidate.get("component_id"):
                            from core.b4_textbook_catalog import active_b4_generator_source

                            provenance = active_b4_generator_source(db.session, skill_id, str(candidate["component_id"]))
                            if provenance:
                                candidate["b4_generator_source"] = provenance
                        session_data = candidate
                        break
                    rejected_attempts.append(_log_rejected_question(
                        skill_id, candidate, ",".join(delivery_errors),
                        attempt=attempt + 1, max_attempts=max_retries, context=attempt_context,
                    ))
                except Exception as e:
                    rejected_attempts.append(_log_rejected_question(
                        skill_id, data, f"{type(e).__name__}: {e}",
                        attempt=attempt + 1, max_attempts=max_retries, context=attempt_context,
                    ))

            if session_data is None:
                return _question_delivery_failure_response(skill_id, len(rejected_attempts))

        # ??? 'image' ??'Figure' ?賊??萄?
        for k in ['image', 'fig', 'figure', 'image_base64', 'visuals']:
            if k in session_data: del session_data[k]
        if chapter_review_run is not None:
            session_data["chapter_review_run_id"] = chapter_review_run["run_id"]
            session_data["chapter_review_type_key"] = (
                type_rotation_pick["type_key"] if type_rotation_pick else ""
            )

        if _is_withheld_b4_drawing(
            session_data.get("component_id"), session_data.get("textbook_example_id"), session_data.get("problem_type_id")
        ):
            return _withheld_b4_drawing_response()
        if selected_stage or b4_chapter_staged:
            session_data["practice_stage_review"] = bool(review_stage or b4_chapter_staged)
        if general_high_mastery_type:
            if (session_data.get("component_id") != requested_component_id
                    or session_data.get("problem_type_id") != problem_type):
                return _question_delivery_failure_response(skill_id, 0)
            session_data["mastery_problem_type_id"] = general_high_mastery_type
        set_current(skill_id, session_data)
        stored_current = get_current()
        session_data["question_uid"] = stored_current.get("question_uid", "")
        session_data["question_text_hash"] = stored_current.get("question_text_hash", "")
        session_data["skill_id"] = skill_id
        if review_entry is not None:
            session["mistake_notebook_review"] = {
                "mistake_id": review_entry.id,
                "skill_id": skill_id,
                "question_uid": session_data["question_uid"],
            }
            session.modified = True
        _log_runtime_generate_payload(skill_id, session_data, module_file=module_file if wrapper_loaded else "")
        if type_rotation_pick:
            _practice_type_rotation_register(
                skill_id, mod, session_data["question_uid"], type_rotation_pick["type_key"],
                chapter_review=chapter_review_run is not None,
            )

        response_payload = _finalize_practice_question_api_fields({
            "skill_id": skill_id,
            "question_uid": session_data.get("question_uid", ""),
            "question_text_hash": session_data.get("question_text_hash", ""),
            "question_text": session_data.get("question_text", ""),
            "new_question_text": session_data.get("question_text", ""),
            "message": session_data.get("message", ""),
            "choices": session_data.get("choices", []),
            "choices_display": session_data.get("choices", []),
            "context_string": session_data.get("context_string", ""),
            "inequality_string": session_data.get("inequality_string", ""),
            "consecutive_correct": consecutive,
            "pass_target": pass_target_for_payload,
            "progress_mode": progress_mode_for_payload,
            **({"practice_stage": selected_stage["id"]} if selected_stage else {}),
            **({"mastery_problem_type_id": b4_mastery_type or general_high_mastery_type}
               if b4_mastery_type or general_high_mastery_type else {}),
            "mastered_types": consecutive if progress_mode_for_payload == "problem_type_mastery" else None,
            "total_types": pass_target_for_payload if progress_mode_for_payload == "problem_type_mastery" else None,
            "current_level": difficulty_level,
            # B4 reading charts must not depend on a generated-cache mount.
            "image_base64": (
                data.get("image_base64", "") if skill_id.startswith("vh_數學B4_")
                else _materialize_question_image(data.get("image_base64", ""))
            ),
            "visual_spec": data.get("visual_spec", {}),
            "diagram_spec": data.get("diagram_spec"),
            "visual_aids": _omit_duplicate_primary_image_aids(
                session_data.get("visual_aids", data.get("visual_aids", [])), data.get("image_base64", "")
            ),
            "table_data": session_data.get("table_data", data.get("table_data", {})),
            "table_question": session_data.get("table_question", data.get("table_question", {})),
            "subquestions": session_data.get("subquestions", data.get("subquestions", [])),
            "table": session_data.get("table", {}),
            "table_title": session_data.get("table_title", ""),
            **({"practice_scaffold": list(data["practice_scaffold"])}
               if data.get("source_kind") == "guided_bridge" and isinstance(data.get("practice_scaffold"), (list, tuple))
               else {}),
            "answer_type": session_data.get("answer_type", (skill_info.get("input_type", "text") if isinstance(skill_info, dict) else getattr(skill_info, "input_type", "text"))),
            "answer_input_type": session_data.get("answer_input_type", session_data.get("answer_type", (skill_info.get("input_type", "text") if isinstance(skill_info, dict) else getattr(skill_info, "input_type", "text")))),
            "question_type": session_data.get("question_type", ""),
            "checker": session_data.get("checker", session_data.get("checker_type", "")),
            "checker_type": session_data.get("checker_type", session_data.get("checker", "")),
            "answer_contract": session_data.get("answer_contract", {}),
            "equivalence": session_data.get("equivalence", ""),
            "display_answer": session_data.get("display_answer", ""),
            "answer": session_data.get("answer", session_data.get("correct_answer")),
            "correct_answer": session_data.get("correct_answer", session_data.get("answer")),
            "problem_type_id": session_data.get("problem_type_id") or session_data.get("problem_type"),
            "source": session_data.get("source", route_source),
            "route_source": route_source,
            "route_mode": route_mode,
            "route_reason": route_reason,
            "wrapper_path": wrapper_path,
            "module_file": module_file,
            "wrapper_loaded": wrapper_loaded,
            "legacy_fallback_used": legacy_fallback_used,
            "legacy_fallback_reason": legacy_fallback_reason,
            "question_source": session_data.get("question_source", route_source),
            "generator_mode": session_data.get("generator_mode"),
            **_v3_runtime_contract_api_fields(session_data),
            "scenario_id": data.get("scenario_id", ""),
            "scenario_family": data.get("scenario_family", ""),
            "parameter_signature": data.get("parameter_signature", ""),
            "grading_mode": data.get("grading_mode", ""),
            "check_mode": data.get("check_mode", ""),
            "runtime_mode": data.get("runtime_mode", ""),
            "visual_backed": bool(
                data.get("visual_backed")
                or data.get("image_base64")
                or data.get("visual_aids")
            ),
            "visual_asset_type": data.get("visual_asset_type", ""),
            "variant": data.get("variant", ""),
            "expected_count": data.get("expected_count"),
            "path_labels": data.get("path_labels", []),
            "requires_listing_or_tree": data.get("requires_listing_or_tree", False),
            "requires_handwriting": bool(data.get("requires_handwriting", False)),
            "requires_teacher_review": bool(data.get("requires_teacher_review", False)),
            "n": data.get("n"),
            "expected_row": data.get("expected_row", []),
            "expected_terms": data.get("expected_terms", []),
            "expected_expansion": data.get("expected_expansion", ""),
            "practice_type_rotation": type_rotation_pick,
        }, skill_id=skill_id)
        _log_get_next_question_response(response_payload)
        current_app.logger.info(
            "[PRACTICE get_next_question] response.skill_id=%s response.question_uid=%s",
            skill_id,
            response_payload.get("question_uid", ""),
        )
        return jsonify(student_question_payload(response_payload, keyboard_source=session_data))
    except Exception as e:
        import traceback
        current_app.logger.error(f"[RUNTIME ERROR] skill_id={skill_id} exception={str(e)}\ntraceback={traceback.format_exc()}")
        return jsonify({
            "success": False,
            "error_code": "GENERATE_EXECUTION_FAILED",
            "skill_id": skill_id,
            "error": QUESTION_DELIVERY_FAILED_MESSAGE,
            "message": QUESTION_DELIVERY_FAILED_MESSAGE,
        }), 500

@practice_bp.route('/check_answer', methods=['POST'])
def check_answer():
    """API: 瑼Ｘ蝑?"""
    body = dict(request.json) if isinstance(request.json, dict) else {}
    has_structured_answers = "answers" in body
    user_ans = body.get("answers", body.get("answer", ""))
    # Blank multi-part textboxes must not override a non-empty OCR/handwriting answer.
    if isinstance(user_ans, dict) and not any(str(v or "").strip() for v in user_ans.values()):
        fallback_ans = body.get("answer", body.get("user_answer", ""))
        if fallback_ans not in (None, "", user_ans):
            user_ans = fallback_ans
            has_structured_answers = isinstance(user_ans, (dict, list))
    if isinstance(user_ans, str):
        user_ans = user_ans.strip()
        # Only the explicit plural ``answers`` field carries JSON-encoded
        # multi-input data.  A singular answer may legitimately be interval
        # notation such as ``[-14, 10]`` and must remain a scalar string for
        # the interval checker.
        if has_structured_answers and user_ans.startswith("[") and user_ans.endswith("]"):
            try:
                import json as _json
                parsed = _json.loads(user_ans)
                if isinstance(parsed, list):
                    user_ans = parsed
            except Exception:
                pass
    req_skill = str(body.get("skill_id", "")).strip()
    req_uid = str(body.get("question_uid", "")).strip()
    session_skill = str(session.get("current_skill_id", "")).strip()
    session_uid = str(session.get("current_question_uid", "")).strip()
    current_app.logger.info(
        "[PRACTICE check_answer] request.skill_id=%s request.question_uid=%s session.skill_id=%s session.question_uid=%s",
        req_skill,
        req_uid,
        session_skill,
        session_uid,
    )
    ref = session.get('practice_ref') if isinstance(session.get('practice_ref'), dict) else {}
    if ref.get('question_uid') and not str(body.get('question_uid', '')).strip() and not str(body.get('skill_id', '')).strip():
        body.setdefault('question_uid', str(ref.get('question_uid', '')))
        body.setdefault('skill_id', str(ref.get('skill_id', '')))
        body.setdefault('question_text_hash', str(ref.get('question_text_hash', '')))
        body.setdefault('problem_type_id', str(ref.get('problem_type_id', '')))
    current, stale = resolve_check_context(body)
    if _is_incorrect_resubmit(stale):
        current = get_question_by_uid(
            str(body.get("question_uid", "")).strip(),
            skill_id=str(body.get("skill_id", "")).strip(),
        )
        stale = None if current else stale
    if stale:
        return jsonify(stale), 409

    if not current or not str(current.get('skill', current.get('skill_id', ''))).strip():
        return jsonify({
            "correct": False,
            "result": "Session state lost. Please reload and try again.",
            "state_lost": True,
            "stale_question_requires_reload": True,
        }), 400

    skill_id = str(current.get('skill_id', current.get('skill', ''))).strip()
    question_uid = str(current.get('question_uid', body.get('question_uid', ''))).strip()
    # Elective selectable questions must be attempted, not reveal a solution
    # through reference_only. The stored grading flag is authoritative, never
    # the client payload or the user's role (including administrator).
    elective_type = str(current.get("problem_type_id") or "")
    if (body.get("reference_only") is True
            and elective_type.startswith(tuple(f"elective_a{book}_u{unit:02}_" for book, count in ((1, 6), (2, 7)) for unit in range(1, count + 1)))
            and current.get("graded") is not False):
        return jsonify(error_code="ELECTIVE_GRADED_REFERENCE_UNAVAILABLE", result="請先自行作答，或使用 AI 助教提示。"), 403

    # Skill assessment stages reuse chapter-assessment sources. Those sources carry
    # chapter_assessment=True, which would otherwise skip skill mastery.
    # The question store keeps the mastery type and review flag, but not practice_stage.
    # Staged skill assessment assigns mastery_problem_type_id. Direct component
    # requests and chapter self-assessment do not receive that stage assignment.
    skill_assessment_stage = (
        str(current.get("mastery_problem_type_id") or "").startswith(
            (
                "m4a_u06_assessment_", "m4a_u07_assessment_", "m4a_u08_assessment_",
                "m4a_u09_assessment_", "m4a_u10_assessment_", "elective_a1_u01_assessment_", "elective_a1_u02_assessment_", "elective_a1_u03_assessment_", "elective_a1_u04_assessment_", "elective_a1_u05_assessment_", "elective_a1_u06_assessment_", "elective_a2_u01_assessment_", "elective_a2_u02_assessment_", "elective_a2_u03_assessment_", "elective_a2_u04_assessment_", "elective_a2_u05_assessment_", "elective_a2_u06_assessment_", "elective_a2_u07_assessment_",
            )
        )
        and not current.get("practice_stage_review")
        and not current.get("chapter_review_run_id")
        and str(current.get("problem_type_id") or "").startswith(
            (
                "m4a_u06_assessment_", "m4a_u07_assessment_", "m4a_u08_assessment_",
                "m4a_u09_assessment_", "m4a_u10_assessment_", "elective_a1_u01_assessment_", "elective_a1_u02_assessment_", "elective_a1_u03_assessment_", "elective_a1_u04_assessment_", "elective_a1_u05_assessment_", "elective_a1_u06_assessment_", "elective_a2_u01_assessment_", "elective_a2_u02_assessment_", "elective_a2_u03_assessment_", "elective_a2_u04_assessment_", "elective_a2_u05_assessment_", "elective_a2_u06_assessment_", "elective_a2_u07_assessment_",
            )
        )
        and body.get("reference_only") is not True
    )
    if body.get("reference_only") is True and str(current.get("problem_type_id") or "").startswith("elective_a1_u01_"):
        from core.elective_a1_u01_candidate_runtime import is_verified_question as is_verified_elective_reference

        if is_verified_elective_reference(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
    if body.get("reference_only") is True and str(current.get("problem_type_id") or "").startswith("elective_a1_u02_"):
        from core.elective_a1_u02_candidate_runtime import is_verified_question as is_verified_elective_u02_reference

        if is_verified_elective_u02_reference(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
    if body.get("reference_only") is True and str(current.get("problem_type_id") or "").startswith("elective_a1_u03_"):
        from core.elective_a1_u03_candidate_runtime import is_verified_question as is_verified_elective_u03_reference

        if is_verified_elective_u03_reference(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
    if body.get("reference_only") is True and str(current.get("problem_type_id") or "").startswith("elective_a1_u04_"):
        from core.elective_a1_u04_candidate_runtime import is_verified_question as is_verified_elective_u04_reference

        if is_verified_elective_u04_reference(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
    if body.get("reference_only") is True and str(current.get("problem_type_id") or "").startswith("elective_a1_u05_"):
        from core.elective_a1_u05_candidate_runtime import is_verified_question as is_verified_elective_u05_reference

        if is_verified_elective_u05_reference(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
    if body.get("reference_only") is True and str(current.get("problem_type_id") or "").startswith("elective_a1_u06_"):
        from core.elective_a1_u06_candidate_runtime import is_verified_question as is_verified_elective_u06_reference

        if is_verified_elective_u06_reference(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
    if body.get("reference_only") is True and str(current.get("problem_type_id") or "").startswith("elective_a2_u01_"):
        from core.elective_a2_u01_candidate_runtime import is_verified_question as is_verified_elective_a2_u01_reference

        if is_verified_elective_a2_u01_reference(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
    if body.get("reference_only") is True and str(current.get("problem_type_id") or "").startswith("elective_a2_u02_"):
        from core.elective_a2_u02_candidate_runtime import is_verified_question as is_verified_elective_a2_u02_reference

        if is_verified_elective_a2_u02_reference(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
    if body.get("reference_only") is True and str(current.get("problem_type_id") or "").startswith("elective_a2_u03_"):
        from core.elective_a2_u03_candidate_runtime import is_verified_question as is_verified_elective_a2_u03_reference

        if is_verified_elective_a2_u03_reference(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
    if body.get("reference_only") is True and str(current.get("problem_type_id") or "").startswith("elective_a2_u04_"):
        from core.elective_a2_u04_candidate_runtime import is_verified_question as is_verified_elective_a2_u04_reference

        if is_verified_elective_a2_u04_reference(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
    if body.get("reference_only") is True and str(current.get("problem_type_id") or "").startswith("elective_a2_u05_"):
        from core.elective_a2_u05_candidate_runtime import is_verified_question as is_verified_elective_a2_u05_reference

        if is_verified_elective_a2_u05_reference(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
    if body.get("reference_only") is True and str(current.get("problem_type_id") or "").startswith("elective_a2_u06_"):
        from core.elective_a2_u06_candidate_runtime import is_verified_question as is_verified_elective_a2_u06_reference

        if is_verified_elective_a2_u06_reference(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
    if body.get("reference_only") is True and str(current.get("problem_type_id") or "").startswith("elective_a2_u07_"):
        from core.elective_a2_u07_candidate_runtime import is_verified_question as is_verified_elective_a2_u07_reference

        if is_verified_elective_a2_u07_reference(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            payload = {"graded": False, "correct": None, "result": "參考解法", "reference_solution": steps}
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
    if current.get("chapter_assessment") is True and not skill_assessment_stage:
        return _grade_chapter_practice(current, user_ans, body.get("reference_only") is True)
    if _is_withheld_b4_drawing(
        current.get("component_id"), current.get("textbook_example_id"), current.get("problem_type_id")
    ):
        return _withheld_b4_drawing_response()
    for _image_key in ("composite_image_data_url", "student_strokes_image_data_url", "image_data_url", "image_base64", "canvas_image", "drawing_image", "handwriting_image"):
        if body.get(_image_key):
            current[_image_key] = body.get(_image_key)
    chapter_review_ref = {
        k: current[k] for k in ("chapter_review_run_id", "chapter_review_type_key") if current.get(k)
    }
    current = _normalize_gencode_runtime_payload(current, skill_id=skill_id)
    if isinstance(current, dict):
        current.update(chapter_review_ref)
    if isinstance(user_ans, dict):
        from core.gencode.table_question_contract import normalize_table_student_answer

        user_ans = normalize_table_student_answer(user_ans, current)
    elif isinstance(user_ans, str) and user_ans:
        # Vision OCR may return numbered text or a JSON object string for multi_part.
        contract = current.get("answer_contract") if isinstance(current.get("answer_contract"), dict) else {}
        answer_type = str(
            current.get("answer_type") or contract.get("answer_type") or ""
        ).strip().lower()
        if answer_type == "multi_part" or (
            isinstance(contract.get("parts"), list) and contract.get("parts")
        ):
            from core.handwriting_ai_check import (
                HandwritingCheckContext,
                normalize_multi_part_handwriting_answer,
            )

            mapped = normalize_multi_part_handwriting_answer(
                user_ans,
                HandwritingCheckContext(
                    skill_id=skill_id,
                    problem_type_id=str(current.get("problem_type_id") or ""),
                    answer_type=answer_type or "multi_part",
                    correct_answer=current.get("correct_answer", current.get("answer")),
                    answer_contract=contract,
                ),
            )
            if isinstance(mapped, dict) and any(str(v or "").strip() for v in mapped.values()):
                user_ans = mapped
    raw_choice_submission = user_ans
    if not isinstance(user_ans, (list, tuple, dict)):
        user_ans = _normalize_choice_alias_answer(user_ans, current)
    attempt_ctx = _build_attempt_context(user_ans, current, body)
    check_mode = str(
        current.get("check_mode") or current.get("grading_mode") or ""
    ).strip().lower()
    if (skill_id == B4_PASCAL_TRIANGLE_FREE_RESPONSE_SKILL_ID
            and current.get("problem_type_id") == B4_PASCAL_TRIANGLE_PROBLEM_TYPE
            and body.get("reference_only") is True):
        expansion = current.get("expected_expansion")
        row = current.get("expected_row") or []
        if expansion:
            steps = ["用巴斯卡三角形第 n 列作為二項式係數。若是減法，含 y 奇次方的項取負號。",
                     rf"展開結果：\({expansion}\)。"]
        elif row:
            steps = ["每列兩端都是 1，中間每個數是上一列相鄰兩數的和。",
                     "由左到右：" + "、".join(map(str, row)) + "。"]
        else:
            return jsonify(graded=False, result="本題目前沒有參考解法。", reference_solution=[])
        return jsonify(graded=False, result="不列入自動評分。", reference_solution=steps)

    if check_mode == UNGRADED_SELF_STUDY_MODE and str(current.get("problem_type_id") or "").startswith("elective_a1_u06_"):
        from core.elective_a1_u06_candidate_runtime import is_verified_question as is_verified_elective_u06_ungraded
        if is_verified_elective_u06_ungraded(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            return jsonify(correct=None, graded=False, check_mode=check_mode,
                           result="本題為證明題，不自動評分。請查看參考解法自行比對。",
                           reference_solution=steps)
    if check_mode == UNGRADED_SELF_STUDY_MODE and str(current.get("problem_type_id") or "").startswith("elective_a1_u02_"):
        from core.elective_a1_u02_candidate_runtime import is_verified_question as is_verified_elective_u02_ungraded

        if is_verified_elective_u02_ungraded(current):
            reference = current.get("reference_solution") or current.get("chapter_reference_solution") or ""
            steps = list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()]
            payload = {
                "correct": None,
                "graded": False,
                "check_mode": check_mode,
                "result": "本題不自動評分，請查看參考解法自行比對，再按「下一題」繼續。",
                "reference_solution": steps,
            }
            completed = session.get("elective_a1_u02_self_study_completed")
            completed = list(completed) if isinstance(completed, list) else []
            problem_type = str(current.get("mastery_problem_type_id") or current.get("problem_type_id") or "")
            if problem_type and problem_type not in completed:
                completed.append(problem_type)
                session["elective_a1_u02_self_study_completed"] = completed
                session.modified = True
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
    if check_mode==UNGRADED_SELF_STUDY_MODE and str(current.get("skill_id") or "").startswith("jh_數學1下_"):
        from core.junior_kangxuan_11_runtime import is_coordinate_drawing_study
        if is_coordinate_drawing_study(current):
            reference=body.get("reference_only") is True
            coordinate_study = current.get("problem_type_id") in {"junior_kx_1down_21_src06", "junior_kx_1down_21_src07"}
            result=dict(correct=None,graded=False,check_mode=check_mode,result="本題為坐標作圖練習，不自動評分，也不計入答題紀錄。" if coordinate_study else "本題為作圖練習，不自動評分，也不計入答題紀錄。",
                        reference_solution=(current.get("reference_solution") or []) if reference else [])
            ref=current.get("reference_image")
            if reference and isinstance(ref,str) and len(ref)<500000 and ref.startswith("data:image/svg+xml;base64,"):result["reference_image"]=ref
            return jsonify(result)
    if check_mode == UNGRADED_SELF_STUDY_MODE:
        # Nothing reliable to grade against: no verdict, no attempt record (emits before any progress / mistake bookkeeping).
        reference_steps: list[str] = []
        from core.math4a_u03_candidate_runtime import is_verified_question as is_verified_m4a_u03_reference

        if is_verified_m4a_u03_reference(current) and current.get("textbook_example_id") == 2101832:
            reference = current.get("proof_reference") or current.get("reference_solution") or ""
            steps = [line for line in str(reference).splitlines() if line.strip()] if body.get("reference_only") is True else []
            return jsonify(correct=None, graded=False,
                           result="本題為證明題，保留原題與解答參考，請在手寫區作答，不自動評分。",
                           check_mode=check_mode, reference_solution=steps)
        try:  # the reviewed reference solution of a fixed textbook row (bound to the Stage 1 stem by hash); the question store keeps only a slim copy
            from core.fixed_textbook_practice import entry_for_row
            from models import TextbookExample

            row = db.session.get(TextbookExample, int(current.get("textbook_example_id") or 0))
            entry = entry_for_row(row) if row is not None else None
            if entry and (entry.get("u05_manual_plot") is True or entry.get("u07_manual_plot") is True or entry.get("u08_manual_original") is True or entry.get("u09_manual_original") is True):
                reference = body.get("reference_only") is True
                payload = {"correct":None, "graded":False, "result":"教材原題，不自動評分。", "check_mode":check_mode,
                           "reference_solution":entry["reference_solution"] if reference else []}
                if reference and entry.get("reference_image"):
                    payload["reference_image"] = entry["reference_image"]
                return jsonify(payload)
            reference_steps = [str(x) for x in (entry or {}).get("reference_solution") or []]
        except Exception:  # noqa: BLE001 - the notice below is still correct without the steps
            reference_steps = []
        no_answer = (skill_id in UNGRADED_NO_VERIFIED_ANSWER_SKILLS or current.get("ungraded_reason") == "no_verified_answer") and not reference_steps
        return jsonify(
            {
                "correct": None,
                "graded": False,
                "result": _UNGRADED_NO_ANSWER_NOTICE if no_answer else _UNGRADED_PROOF_NOTICE,
                "check_mode": check_mode,
                "reference_solution": reference_steps,
            }
        )
    if check_mode in {
        "ai_judged_free_response",
        "visual_ai_checked",
        "handwriting_ai_checked",
        "review_mode",
    }:
        skill_specific_message = "This item is in AI/Review mode and cannot be checked by deterministic grading."
        if skill_id == "vh_數學B4_StatisticalChartReading":
            skill_specific_message = (
                "This chart-reading item requires AI/Review workflow for checking."
            )
        elif skill_id == "vh_數學B4_CumulativeFrequencyTablesAndGraphs":
            skill_specific_message = "This cumulative-frequency item requires AI/Review workflow for checking."
        return jsonify(
            {
                "correct": False,
                "result": skill_specific_message,
                "check_mode": check_mode,
            }
        )

    if (
        skill_id.startswith("vh_數學B4_")
        and (current.get("metadata") or {}).get("b4_verified_original_choices") is True
        and current.get("presentation_mode") == "multi_choice"
    ):
        from core.b4_reviewed_textbook_choice import reviewed_choice_set_matches

        expected_set = current.get("correct_answer") or current.get("answer")
        is_correct_set = reviewed_choice_set_matches(user_ans, expected_set)
        return _emit_check_result(
            question_uid, skill_id,
            {"correct": is_correct_set,
             "result": "答對了！" if is_correct_set else f"答錯了，正確選項是 {expected_set}"},
            attempt_context=attempt_ctx,
        )

    # Only these reviewed native U10 select-all components use exact sets in
    # staged practice. Legacy chapter-only choice handling is separate.
    native_u10_multi = {
        "src_2101225": "gh_math2_trig_altitude_projection_select",
        "src_2101231": "gh_math2_trig_complement_identity_select",
    }
    component = current.get("component_id")
    operation = native_u10_multi.get(component)
    if skill_id.startswith("gh_") and operation and current.get("mastery_problem_type_id"):
        from core.general_high_practice_policy import general_high_stage_routes, late_math2_candidate_allowed
        from core.checkers.exact_multi_choice import exact_choice_set_matches

        selected = general_high_stage_routes(skill_id).get(current["mastery_problem_type_id"])
        if (not selected or component not in selected[1] or current.get("problem_type_id") != operation
                or current.get("presentation_mode") != "multi_choice"
                or current.get("answer_type") != "multi_choice"
                or not late_math2_candidate_allowed(skill_id, component, operation=operation)):
            return jsonify({"correct": False, "error_code": "MATH2_STAGED_CHOICE_NOT_AVAILABLE",
                            "result": "這道題目前無法判分，請重新出題。"}), 409
        expected_set = current.get("correct_answer") or current.get("answer")
        valid = exact_choice_set_matches(raw_choice_submission, expected_set, current.get("choices"))
        return _emit_check_result(
            question_uid, skill_id,
            {"correct": valid, "result": "答對了！" if valid else "選項不正確，請重新確認。"},
            attempt_context=attempt_ctx,
        )

    from core.math3a_u02_candidate_runtime import grade as grade_u02, is_question as is_u02

    from core.math3a_u03_candidate_runtime import grade as grade_u03, is_question as is_u03

    from core.math3a_u04_candidate_runtime import grade as grade_u04, is_question as is_u04

    from core.math3a_u10_candidate_runtime import grade as grade_u10, is_question as is_u10

    from core.math4a_u01_candidate_runtime import grade as grade_m4a_u01, is_question as is_m4a_u01

    from core.math4a_u02_candidate_runtime import grade as grade_m4a_u02, is_question as is_m4a_u02

    from core.math4a_u03_candidate_runtime import grade as grade_m4a_u03, is_question as is_m4a_u03

    from core.math4a_u04_candidate_runtime import grade as grade_m4a_u04, is_question as is_m4a_u04

    from core.math4a_u05_candidate_runtime import grade as grade_m4a_u05, is_question as is_m4a_u05
    from core.math4a_u06_candidate_runtime import grade as grade_m4a_u06, is_question as is_m4a_u06
    from core.math4a_u07_candidate_runtime import grade as grade_m4a_u07, is_question as is_m4a_u07
    from core.math4a_u08_candidate_runtime import grade as grade_m4a_u08, is_question as is_m4a_u08
    from core.math4a_u09_candidate_runtime import grade as grade_m4a_u09, is_question as is_m4a_u09
    from core.math4a_u10_candidate_runtime import grade as grade_m4a_u10, is_question as is_m4a_u10
    from core.elective_a1_u01_candidate_runtime import grade as grade_elective_a1_u01, is_question as is_elective_a1_u01
    from core.elective_a1_u02_candidate_runtime import grade as grade_elective_a1_u02, is_question as is_elective_a1_u02
    from core.elective_a1_u03_candidate_runtime import grade as grade_elective_a1_u03, is_question as is_elective_a1_u03
    from core.elective_a1_u04_candidate_runtime import grade as grade_elective_a1_u04, is_question as is_elective_a1_u04
    from core.elective_a1_u05_candidate_runtime import grade as grade_elective_a1_u05, is_question as is_elective_a1_u05
    from core.elective_a1_u06_candidate_runtime import grade as grade_elective_a1_u06, is_question as is_elective_a1_u06
    from core.elective_a2_u01_candidate_runtime import grade as grade_elective_a2_u01, is_question as is_elective_a2_u01
    from core.elective_a2_u02_candidate_runtime import grade as grade_elective_a2_u02, is_question as is_elective_a2_u02
    from core.elective_a2_u03_candidate_runtime import grade as grade_elective_a2_u03, is_question as is_elective_a2_u03
    from core.elective_a2_u04_candidate_runtime import grade as grade_elective_a2_u04, is_question as is_elective_a2_u04
    from core.elective_a2_u05_candidate_runtime import grade as grade_elective_a2_u05, is_question as is_elective_a2_u05
    from core.elective_a2_u06_candidate_runtime import grade as grade_elective_a2_u06, is_question as is_elective_a2_u06
    from core.elective_a2_u07_candidate_runtime import grade as grade_elective_a2_u07, is_question as is_elective_a2_u07

    if is_elective_a1_u01(current):
        verdict = grade_elective_a1_u01(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="ELECTIVE_A1_U01_CANDIDATE_NOT_AVAILABLE"), 409
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_elective_a1_u02(current):
        verdict = grade_elective_a1_u02(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="ELECTIVE_A1_U02_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("graded") is False:
            reference = current.get("reference_solution") or ""
            payload = {
                "correct": None, "graded": False, "result": verdict["result"],
                "reference_solution": list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()],
            }
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_elective_a1_u03(current):
        verdict = grade_elective_a1_u03(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="ELECTIVE_A1_U03_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("graded") is False:
            reference = current.get("reference_solution") or ""
            payload = {
                "correct": None, "graded": False, "result": verdict["result"],
                "reference_solution": list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()],
            }
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_elective_a1_u04(current):
        verdict = grade_elective_a1_u04(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="ELECTIVE_A1_U04_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("graded") is False:
            reference = current.get("reference_solution") or ""
            payload = {
                "correct": None, "graded": False, "result": verdict["result"],
                "reference_solution": list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()],
            }
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_elective_a1_u05(current):
        verdict = grade_elective_a1_u05(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="ELECTIVE_A1_U05_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("graded") is False:
            reference = current.get("reference_solution") or ""
            payload = {
                "correct": None, "graded": False, "result": verdict["result"],
                "reference_solution": list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()],
            }
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_elective_a1_u06(current):
        verdict = grade_elective_a1_u06(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="ELECTIVE_A1_U06_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("graded") is False:
            reference = current.get("reference_solution") or ""
            payload = {
                "correct": None, "graded": False, "result": verdict["result"],
                "reference_solution": list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()],
            }
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_elective_a2_u01(current):
        verdict = grade_elective_a2_u01(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="ELECTIVE_A2_U01_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("graded") is False:
            reference = current.get("reference_solution") or ""
            payload = {
                "correct": None, "graded": False, "result": verdict["result"],
                "reference_solution": list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()],
            }
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_elective_a2_u02(current):
        verdict = grade_elective_a2_u02(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="ELECTIVE_A2_U02_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("graded") is False:
            reference = current.get("reference_solution") or ""
            payload = {
                "correct": None, "graded": False, "result": verdict["result"],
                "reference_solution": list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()],
            }
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_elective_a2_u03(current):
        verdict = grade_elective_a2_u03(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="ELECTIVE_A2_U03_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("graded") is False:
            reference = current.get("reference_solution") or ""
            payload = {
                "correct": None, "graded": False, "result": verdict["result"],
                "reference_solution": list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()],
            }
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_elective_a2_u04(current):
        verdict = grade_elective_a2_u04(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="ELECTIVE_A2_U04_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("graded") is False:
            reference = current.get("reference_solution") or ""
            payload = {
                "correct": None, "graded": False, "result": verdict["result"],
                "reference_solution": list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()],
            }
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_elective_a2_u05(current):
        verdict = grade_elective_a2_u05(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="ELECTIVE_A2_U05_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("graded") is False:
            reference = current.get("reference_solution") or ""
            payload = {
                "correct": None, "graded": False, "result": verdict["result"],
                "reference_solution": list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()],
            }
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_elective_a2_u06(current):
        verdict = grade_elective_a2_u06(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="ELECTIVE_A2_U06_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("graded") is False:
            reference = current.get("reference_solution") or ""
            payload = {
                "correct": None, "graded": False, "result": verdict["result"],
                "reference_solution": list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()],
            }
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_elective_a2_u07(current):
        verdict = grade_elective_a2_u07(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="ELECTIVE_A2_U07_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("graded") is False:
            reference = current.get("reference_solution") or ""
            payload = {
                "correct": None, "graded": False, "result": verdict["result"],
                "reference_solution": list(reference) if isinstance(reference, list) else [line for line in str(reference).splitlines() if line.strip()],
            }
            if isinstance(current.get("reference_image"), str) and current["reference_image"].startswith("data:image/png;base64,"):
                payload["reference_image"] = current["reference_image"]
            return jsonify(payload)
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_m4a_u01(current):
        verdict = grade_m4a_u01(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH4A_U01_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("graded") is False:
            return jsonify(correct=None, graded=False, result=verdict["result"])
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_m4a_u02(current):
        verdict = grade_m4a_u02(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH4A_U02_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("graded") is False:
            return jsonify(correct=None, graded=False, result=verdict["result"])
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_m4a_u03(current):
        verdict = grade_m4a_u03(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH4A_U03_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("graded") is False:
            return jsonify(correct=None, graded=False, result=verdict["result"])
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_m4a_u04(current):
        verdict = grade_m4a_u04(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False,             error_code="MATH4A_U04_CANDIDATE_NOT_AVAILABLE"), 409
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_m4a_u05(current):
        verdict = grade_m4a_u05(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH4A_U05_CANDIDATE_NOT_AVAILABLE"), 409
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_m4a_u06(current):
        verdict = grade_m4a_u06(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH4A_U06_CANDIDATE_NOT_AVAILABLE"), 409
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_m4a_u07(current):
        verdict = grade_m4a_u07(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH4A_U07_CANDIDATE_NOT_AVAILABLE"), 409
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_m4a_u08(current):
        verdict = grade_m4a_u08(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH4A_U08_CANDIDATE_NOT_AVAILABLE"), 409
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_m4a_u09(current):
        verdict = grade_m4a_u09(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH4A_U09_CANDIDATE_NOT_AVAILABLE"), 409
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)
    if is_m4a_u10(current):
        verdict = grade_m4a_u10(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH4A_U10_CANDIDATE_NOT_AVAILABLE"), 409
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)

    if is_u10(current):
        verdict = grade_u10(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH3A_U10_CANDIDATE_NOT_AVAILABLE"), 409
        verdict["result"] = _math3a_u10_part_feedback(verdict)
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)

    from core.math3a_u09_candidate_runtime import grade as grade_u09, is_question as is_u09

    if is_u09(current):
        verdict = grade_u09(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH3A_U09_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("correct") is False:
            rows = verdict.get("per_part_results") or []
            if len(rows) > 1:
                status = {"correct": "\u6b63\u78ba", "missing_part": "\u5c1a\u672a\u586b\u5beb", "incorrect": "\u8acb\u518d\u6aa2\u67e5"}
                verdict["result"] += " " + "\u3000".join(
                    f"{row.get('label') or '(' + str(i) + ')'}\uff1a{status.get(row.get('reason'), status['incorrect'])}"
                    for i, row in enumerate(rows, 1)
                )
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)

    from core.math3a_u08_candidate_runtime import grade as grade_u08, is_question as is_u08

    if is_u08(current):
        verdict = grade_u08(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH3A_U08_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("correct") is False:
            rows = verdict.get("per_part_results") or []
            if len(rows) > 1:
                status = {"correct": "\u6b63\u78ba", "missing_part": "\u5c1a\u672a\u586b\u5beb", "incorrect": "\u8acb\u518d\u6aa2\u67e5"}
                verdict["result"] += " " + "\u3000".join(
                    f"{row.get('label') or '(' + str(i) + ')'}\uff1a{status.get(row.get('reason'), status['incorrect'])}"
                    for i, row in enumerate(rows, 1)
                )
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)

    from core.math3a_u07_candidate_runtime import grade as grade_u07, is_question as is_u07

    if is_u07(current):
        verdict = grade_u07(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH3A_U07_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("correct") is False:
            rows = verdict.get("per_part_results") or []
            if len(rows) > 1:
                status = {"correct": "\u6b63\u78ba", "missing_part": "\u5c1a\u672a\u586b\u5beb", "incorrect": "\u8acb\u518d\u6aa2\u67e5"}
                verdict["result"] += " " + "\u3000".join(
                    f"{row.get('label') or '(' + str(i) + ')'}\uff1a{status.get(row.get('reason'), status['incorrect'])}"
                    for i, row in enumerate(rows, 1)
                )
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)

    from core.math3a_u06_candidate_runtime import grade as grade_u06, is_question as is_u06

    if is_u06(current):
        verdict = grade_u06(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH3A_U06_CANDIDATE_NOT_AVAILABLE"), 409
        if verdict.get("correct") is False:
            rows = verdict.get("per_part_results") or []
            if len(rows) > 1:
                status = {"correct": "\u6b63\u78ba", "missing_part": "\u5c1a\u672a\u586b\u5beb", "incorrect": "\u8acb\u518d\u6aa2\u67e5"}
                verdict["result"] += " " + "\u3000".join(
                    f"{row.get('label') or '(' + str(i) + ')'}\uff1a{status.get(row.get('reason'), status['incorrect'])}"
                    for i, row in enumerate(rows, 1)
                )
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx,
                                  reveal_incorrect_answer=False)

    from core.math3a_u05_candidate_runtime import grade as grade_u05, is_question as is_u05

    if is_u05(current):
        verdict = grade_u05(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH3A_U05_CANDIDATE_NOT_AVAILABLE"), 409
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx)

    if is_u04(current):
        verdict = grade_u04(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH3A_U04_CANDIDATE_NOT_AVAILABLE"), 409
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx)

    if is_u03(current):
        verdict = grade_u03(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH3A_U03_CANDIDATE_NOT_AVAILABLE"), 409
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx)

    if is_u02(current):
        verdict = grade_u02(current, raw_choice_submission)
        if verdict is None:
            return jsonify(correct=False, graded=False, error_code="MATH3A_U02_CANDIDATE_NOT_AVAILABLE"), 409
        return _emit_check_result(question_uid, skill_id, verdict, attempt_context=attempt_ctx)

    # The two Math3A U01 coterminal-angle questions are reviewed select-all,
    # not ordinary choice or an unordered mathematical solution-set field.
    from core.math3a_u01_source_gate import (
        grade_reviewed_math3a_u01_multiselect, is_reviewed_math3a_u01_multiselect,
    )
    if is_reviewed_math3a_u01_multiselect(skill_id, current):
        from core.general_high_practice_policy import general_high_stage_routes
        correct_set = grade_reviewed_math3a_u01_multiselect(
            raw_choice_submission, current, general_high_stage_routes(skill_id),
        )
        if correct_set is None:
            return jsonify({"correct": False, "error_code": "MATH3A_U01_CHOICE_NOT_AVAILABLE",
                            "result": "此題目前無法判分，請重新出題。"}), 409
        return _emit_check_result(
            question_uid, skill_id,
            {"correct": correct_set, "result": "答對了！" if correct_set else "選項不正確，請重新確認。"},
            attempt_context=attempt_ctx,
        )

    if skill_id.startswith("jh_") and current.get("problem_type_id") == "junior_kx_14_src24":
        from core.checkers.exact_multi_choice import exact_choice_set_matches
        from core.junior_kangxuan_11_runtime import verified_kx14_multiselect
        if not verified_kx14_multiselect(current):
            return jsonify(correct=False, graded=False, error_code="JUNIOR_CHAPTER_ITEM_NOT_AVAILABLE"), 409
        correct = exact_choice_set_matches(raw_choice_submission, current.get("correct_answer"), current.get("choices"))
        return _emit_check_result(question_uid, skill_id,
                                  {"correct":correct,"result":"答對了！" if correct else "請再確認勾選的所有選項。"},
                                  attempt_context=attempt_ctx, reveal_incorrect_answer=False)

    # Choice questions are graded by normalized label (A/B/C/...), not raw string.
    if _is_choice_question(current):
        choices = current.get("choices") or current.get("options") or []
        choices = choices if isinstance(choices, list) else []
        expected_answer = str(current.get("answer", "")).strip()
        user_label = _choice_value_to_label(user_ans, choices)
        correct_raw = current.get("correct_answer") or current.get("answer") or expected_answer
        correct_label = _choice_value_to_label(correct_raw, choices)
        is_correct_choice = (
            user_label is not None
            and correct_label is not None
            and user_label != ""
            and correct_label != ""
            and user_label == correct_label
        )
        correct_display = _choice_display_label_and_text(correct_raw, choices)
        if not correct_display:
            correct_display = correct_label or str(correct_raw or "").strip()
        return _emit_check_result(
            question_uid,
            skill_id,
            {
                "correct": is_correct_choice,
                "result": "答對了！" if is_correct_choice else f"答錯了，正確答案是 {correct_display}",
            },
            attempt_context=attempt_ctx,
        )

    # Deterministic auto-checked route (including Chap3 runtime skills with mixed review entries).
    if check_mode == "deterministic_auto_checked":
        correct_ans = str(current.get("correct_answer", current.get("answer", ""))).strip()
        is_correct_det = False
        try:
            answer_input_type = str(current.get("answer_input_type", "")).strip().lower()
            if answer_input_type == "choice":
                is_correct_det = str(user_ans).strip() == correct_ans
            elif current.get("answer_type") == "integer":
                is_correct_det = check_integer_answer(user_ans, int(correct_ans))
            else:
                if "/" in correct_ans:
                    num_str, den_str = correct_ans.split("/", 1)
                    exp_num, exp_den = int(num_str), int(den_str)
                else:
                    exp_num, exp_den = int(correct_ans), 1
                is_correct_det = check_rational_answer(
                    user_ans, exp_num, exp_den,
                    allow_decimal=True, allow_percentage=True,
                    validate_probability_range=False,
                )
        except Exception as _det_err:
            current_app.logger.warning("[DeterministicAutoChecked] check_answer error skill=%s err=%s", skill_id, _det_err)
            is_correct_det = False

        return _emit_check_result(
            question_uid,
            skill_id,
            {
                "correct": is_correct_det,
                "result": "答對了！" if is_correct_det else f"答錯了，正確答案是 {correct_ans}",
            },
            attempt_context=attempt_ctx,
        )

    from core.checkers.free_response_drawing_checker import is_drawing_answer_contract
    from core.gencode.answer_payload import answer_type_family, resolve_answer_contract_for_runtime

    _drawing_ac = resolve_answer_contract_for_runtime(current, skill_id=skill_id)

    # Additive isolated gate: directed-segment drawing check (does not alter legacy drawing/AI).
    from core.checkers.vector_drawing_checker import (
        check_vector_drawing_answer,
        drawing_check_enabled,
    )

    _student_strokes = body.get("student_strokes")
    if (
        drawing_check_enabled(_drawing_ac, current)
        and isinstance(_student_strokes, list)
        and (
            str(user_ans).strip() in {"[vector_drawing]", "[drawing]", ""}
            or body.get("vector_drawing_check") is True
        )
    ):
        current_app.logger.info(
            "[PRACTICE check_answer] vector_drawing dispatch skill_id=%s problem_type_id=%s",
            skill_id,
            current.get("problem_type_id", ""),
        )
        expected = (
            (_drawing_ac or {}).get("expected_answer")
            or (_drawing_ac or {}).get("semantic_answer")
            or current.get("correct_answer")
            or current.get("answer")
        )
        vec_result = check_vector_drawing_answer(
            student_strokes=_student_strokes,
            labeled_point_canvas_positions=body.get("labeled_point_canvas_positions"),
            expected_answer=expected,
            answer_contract=_drawing_ac if isinstance(_drawing_ac, dict) else {},
            payload=current,
            canvas_css_size=body.get("canvas_css_size"),
        )
        status = str(vec_result.get("status") or "uncertain")
        if status == "correct":
            contract_result = {
                "correct": True,
                "is_correct": True,
                "status": "correct",
                "result": vec_result.get("result"),
                "message": vec_result.get("result"),
                "checker": "vector_drawing_checker",
                "vector_drawing": vec_result,
            }
            should_record = True
        elif status == "uncertain":
            contract_result = {
                "correct": None,
                "is_correct": None,
                "status": "parse_error",
                "invalid_input": False,
                "result": vec_result.get("result"),
                "message": vec_result.get("result"),
                "checker": "vector_drawing_checker",
                "vector_drawing": vec_result,
            }
            should_record = False
        else:
            contract_result = {
                "correct": False,
                "is_correct": False,
                "status": "incorrect",
                "result": vec_result.get("result"),
                "message": vec_result.get("result"),
                "checker": "vector_drawing_checker",
                "vector_drawing": vec_result,
            }
            should_record = True
        if should_record:
            _record_compact_practice_progress(skill_id, bool(contract_result.get("correct")))
        return _emit_check_result(
            question_uid,
            skill_id,
            contract_result,
            record_progress=should_record,
            attempt_context=attempt_ctx,
        )

    if is_drawing_answer_contract(_drawing_ac, current) or answer_type_family(str(_drawing_ac.get("answer_type", ""))) == "drawing":
        from core.gencode.answer_grading import grade_answer_for_current_question

        current_app.logger.info(
            "[PRACTICE check_answer] drawing dispatch skill_id=%s component_id=%s problem_type_id=%s checker_key=%s",
            skill_id,
            current.get("component_id", ""),
            current.get("problem_type_id", ""),
            _drawing_ac.get("checker") or _drawing_ac.get("checker_key") or current.get("checker", ""),
        )
        drawing_user_answer = {
            "image_data_url": body.get("image_data_url"),
            "composite_image_data_url": body.get("composite_image_data_url"),
            "student_strokes_image_data_url": body.get("student_strokes_image_data_url"),
            "image_base64": body.get("image_base64"),
            "canvas_image": body.get("canvas_image"),
            "drawing_image": body.get("drawing_image"),
            "handwriting_image": body.get("handwriting_image"),
        }
        contract_result = grade_answer_for_current_question(
            drawing_user_answer, current, skill_id, log=current_app.logger
        )
        if contract_result is not None:
            is_correct_value = contract_result.get("correct")
            _cr_status = str(contract_result.get("status", "")).strip()
            # Only record progress for genuine correct/incorrect verdicts.
            # parse_error and system_error must not affect mastery, fail_streak or
            # student records.
            should_record = _cr_status in ("correct", "incorrect") or (
                _cr_status == ""
                and is_correct_value is not None
                and not contract_result.get("system_error")
                and not contract_result.get("invalid_input")
            )
            if should_record:
                _record_compact_practice_progress(skill_id, bool(is_correct_value))
            return _emit_check_result(
                question_uid,
                skill_id,
                contract_result,
                record_progress=should_record,
                attempt_context=_build_attempt_context(drawing_user_answer, current),
            )

    # Phase 7B: Chap3 deterministic checker logic.  It only understands integer /
    # fraction strings, so payloads that carry their own answer-contract checker
    # (decimal tolerance, multi-part, ...) must reach contract-aware grading.
    _phase7b_contract = current.get("answer_contract") if isinstance(current.get("answer_contract"), dict) else {}
    if is_b4_chapter3_phase7b_deterministic_skill(skill_id) and not str(
        _phase7b_contract.get("checker") or _phase7b_contract.get("checker_key") or ""
    ).strip():
        correct_ans = str(current.get("correct_answer", current.get("answer", ""))).strip()
        is_correct_chap3 = False
        try:
            if current.get("answer_type") == "integer":
                is_correct_chap3 = check_integer_answer(user_ans, int(correct_ans))
            else:
                if "/" in correct_ans:
                    num_str, den_str = correct_ans.split("/", 1)
                    exp_num, exp_den = int(num_str), int(den_str)
                else:
                    exp_num, exp_den = int(correct_ans), 1
                is_correct_chap3 = check_rational_answer(
                    user_ans, exp_num, exp_den,
                    allow_decimal=True, allow_percentage=True,
                    validate_probability_range=False,
                )
        except Exception as _err:
            current_app.logger.warning("[Chap3 Phase7B] check_answer error skill=%s err=%s", skill_id, _err)
            is_correct_chap3 = False
            
        return _emit_check_result(
            question_uid,
            skill_id,
            {
                "correct": is_correct_chap3,
                "result": "答對了！" if is_correct_chap3 else f"答錯了，正確答案是 {correct_ans}",
            },
            attempt_context=attempt_ctx,
        )

    # Phase 6C-1R2: deterministic Chap2 BEFORE legacy skills.<id> import (get_skill loads module).
    from core.b4_curriculum_variants import is_variant as is_curriculum_variant

    if is_b4_chapter2_phase6c1_deterministic_skill(skill_id) and not (
        (current.get("metadata") or {}).get("b4_verified_original_written") is True
        or is_curriculum_variant(skill_id, current.get("problem_type_id"))
    ):
        correct_ans = str(current.get("correct_answer", current.get("answer", ""))).strip()
        is_correct_chap2 = False
        chap2_checker_name = "check_rational_answer"
        try:
            if current.get("answer_type") == "integer":
                chap2_checker_name = "check_integer_answer"
                is_correct_chap2 = check_integer_answer(user_ans, int(correct_ans))
            elif current.get("answer_type") == "expected_value":
                chap2_checker_name = "check_expected_value_answer"
                is_correct_chap2 = check_expected_value_answer(user_ans, correct_ans)
            else:
                chap2_checker_name = "check_rational_answer"
                if "/" in correct_ans:
                    num_str, den_str = correct_ans.split("/", 1)
                    exp_num, exp_den = int(num_str), int(den_str)
                elif correct_ans in ("0", "1"):
                    exp_num, exp_den = int(correct_ans), 1
                else:
                    exp_num, exp_den = int(correct_ans), 1
                is_correct_chap2 = check_rational_answer(
                    user_ans, exp_num, exp_den,
                    allow_decimal=True, allow_percentage=True,
                    validate_probability_range=True,
                )
        except Exception as _chap2_check_err:
            current_app.logger.warning(
                "[Chap2 Phase6C1R2] check_answer error skill=%s err=%s",
                skill_id,
                _chap2_check_err,
            )
            is_correct_chap2 = False
            chap2_checker_name = "checker_exception"

        # Chapter review answers are saved as practice_attempts rows instead, so the
        # visibility audit log does not count the same answer a second time.
        b4_staged_attempt = bool(current.get("mastery_problem_type_id"))
        if not is_guest_demo() and not current.get("chapter_review_run_id") and not b4_staged_attempt:
            try:
                persist_b4_chap2_deterministic_answer_event(
                    skill_id=skill_id,
                    current_question=current,
                    user_answer=user_ans,
                    is_correct=is_correct_chap2,
                    checker_name=chap2_checker_name,
                )
            except Exception:
                current_app.logger.exception(
                    "[Chap2 Phase6C1R2] visibility audit persist failed skill_id=%s",
                    skill_id,
                )

        return _emit_check_result(
            question_uid,
            skill_id,
            {
                "correct": is_correct_chap2,
                "result": "答對了！" if is_correct_chap2 else f"答錯了，正確答案是 {correct_ans}",
            },
            attempt_context=attempt_ctx,
            skip_practice_attempt=not b4_staged_attempt,
        )

    # ?寞???嚗?敶ａ?
    if current.get('correct_answer') == "graph":
        return _emit_check_result(
            question_uid,
            skill_id,
            {
                "correct": False,
                "result": "Graph answers require AI-based checking.",
                "next_question": False,
            },
            record_progress=False,
        )

    from core.gencode.answer_grading import grade_answer_for_current_question

    contract_result = grade_answer_for_current_question(
        user_ans, current, skill_id, log=current_app.logger
    )
    if contract_result is not None:
        result = contract_result
        is_correct = bool(result.get("correct", False))
        _res_status = str(result.get("status", "")).strip()
        # Only record progress for genuine correct/incorrect verdicts.
        # parse_error and system_error must not affect mastery, fail_streak or
        # student records.
        should_record = _res_status in ("correct", "incorrect") or (
            _res_status == ""
            and not result.get("system_error")
            and not result.get("invalid_input")
        )
        _log_runtime_check_session(
            skill_id,
            user_ans,
            current,
            selected_checker=str(current.get("checker", current.get("checker_type", ""))),
            checker_result=is_correct,
            feedback_display=str(result.get("result", "")),
        )
        if should_record:
            _record_compact_practice_progress(skill_id, is_correct)
        return _emit_check_result(
            question_uid,
            skill_id,
            result,
            record_progress=should_record,
            attempt_context=attempt_ctx,
        )

    mod = get_skill(skill_id)

    if not mod:
        return _emit_check_result(
            question_uid,
            skill_id,
            {"correct": False, "result": "模組載入錯誤"},
            record_progress=False,
        )

    from core.gencode.answer_grading import normalize_grading_result, validate_answer_input

    # --- [Legacy Guard] Pre-flight: classify user_ans before calling mod.check() ---
    # Structurally invalid input → parse_error (not a student mistake)
    _legacy_contract = (
        current.get("answer_contract")
        if isinstance(current.get("answer_contract"), dict)
        else None
    )
    _legacy_parse_fail = validate_answer_input(user_ans, _legacy_contract)
    if _legacy_parse_fail is not None:
        current_app.logger.info(
            "[PRACTICE legacy check] parse_error skill_id=%s error_code=%s",
            skill_id,
            _legacy_parse_fail.get("error_code"),
        )
        return _emit_check_result(
            question_uid,
            skill_id,
            _legacy_parse_fail,
            record_progress=False,
            attempt_context=attempt_ctx,
        )

    correct_for_check = current.get("correct_answer", current.get("answer"))
    grading_payload = {
        "skill_id": skill_id,
        "problem_type_id": current.get("problem_type_id", ""),
        "answer_contract": current.get("answer_contract"),
        "checker": current.get("checker", current.get("checker_type", "")),
        "equivalence": current.get("equivalence", current.get("equivalence_type", "")),
        "answer_type": current.get("answer_type", ""),
    }

    # --- [Legacy Guard] Invoke mod.check() and catch ALL exceptions → system_error ---
    _legacy_checker_exc: Exception | None = None
    try:
        try:
            result = mod.check(user_ans, correct_for_check, question_payload=grading_payload)
        except TypeError:
            result = mod.check(user_ans, correct_for_check)
    except Exception as _exc:
        _legacy_checker_exc = _exc
        current_app.logger.error(
            "[PRACTICE legacy check] checker exception skill_id=%s err=%s",
            skill_id,
            _exc,
            exc_info=True,
        )
        result = normalize_grading_result({
            "correct": False,
            "system_error": True,
            "error_code": "CHECKER_EXECUTION_FAILED",
            "result": f"批改系統錯誤：{_exc}",
        })

    # [V10.1 Repair] bool → dict
    if isinstance(result, bool):
        result = {
            "correct": result,
            "result": "Correct!" if result else "Incorrect.",
        }

    # Normalize to ensure 'status' is always present
    if isinstance(result, dict) and "status" not in result:
        result = normalize_grading_result(result)

    # --- [Legacy Guard] Single gradability gate for all downstream persistence ---
    # Only status="correct" / "incorrect" (or legacy results without error flags)
    # may write to student records.  parse_error and system_error are silently
    # returned to the caller without touching any persistence layer.
    _legacy_status = str(result.get("status", "")).strip() if isinstance(result, dict) else ""
    _legacy_gradable = _legacy_status in ("correct", "incorrect") or (
        _legacy_status == ""
        and not result.get("system_error")
        and not result.get("invalid_input")
    )

    if not _legacy_gradable:
        current_app.logger.info(
            "[PRACTICE legacy check] non-gradable result – skipping all persistence "
            "skill_id=%s status=%s error_code=%s",
            skill_id,
            result.get("status"),
            result.get("error_code"),
        )
        return _emit_check_result(question_uid, skill_id, result, record_progress=False)

    is_correct = bool(result.get("correct", False))

    if is_guest_demo():
        return _emit_check_result(
            question_uid,
            skill_id,
            result,
            attempt_context=attempt_ctx,
        )

    # --- [Phase 8] Update compact review hints and stats ---
    _record_compact_practice_progress(skill_id, is_correct)

    # --- [Phase 2 & 5] ?芷?飛蝧芋撘??---
    is_adaptive_mode = request.json.get('mode') == 'adaptive'
    if is_adaptive_mode:
        try:
            question_id = request.json.get('question_id')
            time_taken = request.json.get('time_taken', 60.0) # ?身 60 蝘?
            
            if question_id:
                # 銝?撠嚗??湔?賢?嚗?撠???嚗??臬甇日?畾萎?霈?
                update_student_ability(
                    user_id=current_user.id,
                    skill_id=skill_id,
                    question_id=question_id,
                    is_correct=is_correct,
                    time_taken_seconds=float(time_taken)
                )

                # 憒?蝑嚗??隤文????脩蔑嚗???拇?璅∪?嚗?
                if not is_correct:
                    question_text = current.get('question_text', '')
                    correct_answer = current.get('correct_answer', '')
                    
                    # ?園??蔭?桀?鞈?
                    from models import SkillInfo
                    skill_info = db.session.get(SkillInfo, skill_id)
                    prerequisite_units = []
                    if skill_info and skill_info.prerequisites:
                        prerequisite_units = [
                            {"id": prereq.skill_id, "name": prereq.skill_ch_name}
                            for prereq in skill_info.prerequisites
                        ]
                    
                    # ?園?撠店甇瑕嚗????店嚗?
                    conversation_history = session.get('conversation_history', [])

                    release_db_session_before_external_call(
                        db, logger=current_app.logger
                    )
                    
                    # ?澆憓撥??AI 閮箸
                    error_diagnosis = diagnose_error(
                        question_text, 
                        correct_answer, 
                        user_ans,
                        prerequisite_units=prerequisite_units,
                        conversation_history=conversation_history
                    )
                    
                    error_type = error_diagnosis.get("error_type", "unknown")
                    
                    # ??脩蔑嚗??芷?芋撘?
                    if error_type != "unknown":
                        apply_error_penalty(
                            user_id=current_user.id,
                            skill_id=skill_id,
                            question_id=question_id,
                            error_type=error_type
                        )
                    
                    # [Phase 6] 憒?????蔭?桀??刻嚗??亙??葉
                    if error_diagnosis.get("related_prerequisite_id"):
                        prereq_id = error_diagnosis["related_prerequisite_id"]
                        prereq_skill = db.session.get(SkillInfo, prereq_id)
                        if prereq_skill:
                            result["suggested_prerequisite"] = {
                                "id": prereq_id,
                                "name": prereq_skill.skill_ch_name,
                                "reason": error_diagnosis.get("prerequisite_explanation", "請先補強前置概念。")
                            }

        except Exception as e:
            current_app.logger.error(f"?芷?????仃?? {e}")
    
    # [Phase 6] ?桅芋撘??航炊閮箸??蝵桀???
    if not is_adaptive_mode and not is_correct:
        try:
            question_text = current.get('question_text', '')
            correct_answer = current.get('correct_answer', '')
            
            current_app.logger.info(f"[?蔭?桀??刻] ??閮箸 - ??? {skill_id}")
            
            # ?園??蔭?桀?鞈?
            from models import SkillInfo
            skill_info = db.session.get(SkillInfo, skill_id)
            prerequisite_units = []
            if skill_info and skill_info.prerequisites:
                prerequisite_units = [
                    {"id": prereq.skill_id, "name": prereq.skill_ch_name}
                    for prereq in skill_info.prerequisites
                ]
            
            current_app.logger.info(f"[Prerequisite Suggestion] found {len(prerequisite_units)} units")
            
            # ?芣??嗆??蔭?桀????脰?閮箸嚗???API ?嚗?
            if prerequisite_units:
                # ?園?撠店甇瑕
                conversation_history = session.get('conversation_history', [])
                
                current_app.logger.info(f"[?蔭?桀??刻] ?澆 AI 閮箸...")

                release_db_session_before_external_call(
                    db, logger=current_app.logger
                )
                
                # ?澆 AI 閮箸
                error_diagnosis = diagnose_error(
                    question_text, 
                    correct_answer, 
                    user_ans,
                    prerequisite_units=prerequisite_units,
                    conversation_history=conversation_history
                )
                
                current_app.logger.info(f"[?蔭?桀??刻] AI 閮箸蝯?: {error_diagnosis}")
                
                # 憒?????蔭?桀??刻嚗??亙??葉
                if error_diagnosis.get("related_prerequisite_id"):
                    prereq_id = error_diagnosis["related_prerequisite_id"]
                    prereq_skill = db.session.get(SkillInfo, prereq_id)
                    if prereq_skill:
                        result["suggested_prerequisite"] = {
                            "id": prereq_id,
                            "name": prereq_skill.skill_ch_name,
                            "reason": error_diagnosis.get("prerequisite_explanation", "請先補強前置概念。")
                        }
                        current_app.logger.info(f"[?蔭?桀??刻] ?刻?桀?: {prereq_skill.skill_ch_name}")
                    else:
                        current_app.logger.warning(f"[?蔭?桀??刻] ?曆??啣?蝵桀?? {prereq_id}")
                else:
                    current_app.logger.info("[Prerequisite Suggestion] AI did not return a prerequisite.")
            else:
                current_app.logger.info("[Prerequisite Suggestion] no prerequisite units available.")
        except Exception as e:
            current_app.logger.error(f"?蔭?桀??刻憭望?: {e}")
            import traceback
            traceback.print_exc()
    
    # [IRT] ???湔撠??亥???敺桃?暺?釭
    if not is_guest_demo():
        try:
            difficulty = current.get('current_level', 1)
            q_text = current.get('question_text', '')
            update_node_competencies(current_user.id, skill_id, q_text, is_correct, difficulty)
        except Exception as e:
            current_app.logger.error(f"IRT ?湔蝭暺?仃?? {e}")

    return _emit_check_result(question_uid, skill_id, result, attempt_context=attempt_ctx)


@practice_bp.route('/debug/clear_practice_state', methods=['POST', 'GET'])
def debug_clear_practice_state():
    """Development-only: reset practice pointers and server-side question store."""
    if not current_app.debug and not current_app.config.get("TESTING"):
        return jsonify({"error": "not_available"}), 404
    clear_practice_state()
    return jsonify({"ok": True, "message": "practice state cleared"})


@practice_bp.route('/draw_diagram', methods=['POST'])
def draw_diagram():
    """Draw a diagram with AI and return image data."""
    try:
        import google.generativeai as genai
        data = request.get_json()
        question_text = data.get('question_text')

        if not question_text:
            return jsonify({"success": False, "message": "Missing question_text."}), 400

        # 1. ?澆 Gemini ???寧?撘?
        api_key = current_app.config['GEMINI_API_KEY']
        genai.configure(api_key=api_key)
        from core.ai_settings import get_active_ai_model
        model = genai.GenerativeModel(get_active_ai_model())
        
        prompt = (
            "Extract a 2D equation from this math question. "
            "Return only a Python-friendly equation string, or 'No equation found'.\n"
            f"Question: {question_text}"
        )
        release_db_session_before_external_call(db, logger=current_app.logger)
        response = model.generate_content(prompt)
        equations_text = response.text.strip()

        if "No equation found" in equations_text or not equations_text:
            return jsonify({"success": False, "message": "AI could not extract an equation."}), 400

        # 2. ??蝜芸? (Thread-Safe Pattern)
        # ?嚗?蝣箏遣蝡?figure ?拐辣嚗?雿輻?典? plt
        fig = plt.figure(figsize=(6, 6))
        
        x = np.linspace(-10, 10, 400)
        y = np.linspace(-10, 10, 400)
        x, y = np.meshgrid(x, y)

        eval_context = {
            'np': np, 'x': x, 'y': y,
            'a': 2, 'b': 3, 'c': 4 # ?身??踹??梢
        }

        has_plot = False
        for line in equations_text.splitlines():
            line = line.strip()
            if not line: continue
            
            # 蝪⊥?皜?
            line = line.strip('$').replace('sqrt', 'np.sqrt').replace('^', '**')
            
            try:
                # 蝑???
                if '=' in line and '==' not in line and '>' not in line and '<' not in line:
                    parts = line.split('=')
                    expr = f"({parts[0].strip()}) - ({parts[1].strip()})"
                    plt.contour(x, y, eval(expr, eval_context), levels=[0], colors='b')
                    has_plot = True
                # 銝?撘???
                elif '>' in line or '<' in line:
                    plt.contourf(x, y, eval(line, eval_context), levels=[0, np.inf], colors=['#3498db'], alpha=0.3)
                    has_plot = True
            except Exception as e:
                continue
        
        if not has_plot:
            plt.close(fig) # ?鞈?
            return jsonify({"success": False, "message": "No valid equation could be plotted."}), 400

        plt.grid(True, linestyle='--', alpha=0.6)
        plt.axhline(0, color='black', linewidth=0.5)
        plt.axvline(0, color='black', linewidth=0.5)
        plt.gca().set_aspect('equal')

        # 3. ?脣???
        static_dir = os.path.join(current_app.static_folder)
        if not os.path.exists(static_dir): os.makedirs(static_dir)
            
        unique_filename = f"diagram_{uuid.uuid4().hex}.svg"
        image_path = os.path.join(static_dir, unique_filename)
        
        plt.savefig(image_path, format='svg')
        plt.close(fig) # [CRITICAL] ???? figure 隞仿??曇??園?

        return jsonify({
            "success": True,
            "image_path": url_for('static', filename=unique_filename)
        })

    except Exception as e:
        plt.close('all') # ?潛??航炊??靽璈
        current_app.logger.error(f"蝜芸??航炊: {e}")
        return jsonify({"success": False, "message": f"隡箸??券隤? {e}"}), 500

# ==========================================
# [?箸?鋆?] Advanced Practice Features (?脤?蝺渡??)
# ==========================================

@practice_bp.route('/similar-questions-page')
@login_required
def similar_questions_page():
    return render_template('similar_questions.html')

@practice_bp.route('/generate-similar-questions', methods=['POST'])
@login_required
def generate_similar_questions():
    data = request.get_json()
    problem_text = data.get('problem_text')
    if not problem_text: return jsonify({"error": "Missing problem_text"}), 400

    from core.ai_analyzer import identify_skills_from_problem
    skill_ids = identify_skills_from_problem(problem_text)

    if not skill_ids:
        return jsonify({"questions": [], "message": "AI could not identify target skills."})

    generated_questions = []
    for skill_id in skill_ids:
        try:
            mod = importlib.import_module(f"skills.{skill_id}")
            from core.legacy_generator_adapter import invoke_skill_generate, normalize_runtime_value
            new_question = invoke_skill_generate(mod, level=1, skill_id=skill_id)
            new_question = normalize_runtime_value(new_question)
            skill_info = get_skill_info(skill_id)
            new_question['skill_id'] = skill_id
            new_question['skill_ch_name'] = skill_info.skill_ch_name if skill_info else "?芰"
            generated_questions.append(new_question)
        except: pass

    return jsonify({"questions": generated_questions})

@practice_bp.route('/image-quiz-generator')
@login_required
def image_quiz_generator():
    return render_template('image_quiz_generator.html')

@practice_bp.route('/generate-quiz-from-image', methods=['POST'])
@login_required
def generate_quiz_from_image():
    if 'image_file' not in request.files: return jsonify({"error": "No file"}), 400
    file = request.files['image_file']
    if file.filename == '': return jsonify({"error": "No selected file"}), 400

    try:
        from core.ai_analyzer import generate_quiz_from_image as ai_gen_quiz
        filename = secure_filename(file.filename)
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        description = request.form.get('description', '')
        questions = ai_gen_quiz(filepath, description)
        return jsonify({"questions": questions})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@practice_bp.route('/get_suggested_prompts/<skill_id>')
@login_required
def get_suggested_prompts(skill_id):
    """????賜?撱箄降?? (Suggested Prompts)"""
    skill_info = db.session.get(SkillInfo, skill_id)
    prompts = []
    if skill_info:
        prompts = [p for p in [skill_info.suggested_prompt_1, skill_info.suggested_prompt_2, skill_info.suggested_prompt_3] if p]
    return jsonify(prompts)
