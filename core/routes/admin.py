# -*- coding: utf-8 -*-
"""
=============================================================================
?????? (Module Name): core/routes/admin.py
?賹??方? (Description): ?綽?潸????閰??????????謕??砍?憸?蹓??謆??穿?蹓??鞈??蹓曄???蹓賣??蹓??選???蹍ompt ???????菜??鞈???
????止等? (Usage): ?璇??舀０???
??秧?? (Version): V2.0
?皝??鈭? (Date): 2026-01-13
?砍?憸?謢? (Maintainer): Math AI Project Team
=============================================================================
"""

from flask import Blueprint, request, jsonify, current_app, redirect, url_for, render_template, flash, session, send_file, Response, stream_with_context
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from sqlalchemy import distinct, text, MetaData, Table, select, func, or_, and_, inspect, cast, Integer, case
from sqlalchemy.exc import IntegrityError
from datetime import datetime
import os
import uuid
import queue
import threading
import traceback
import subprocess
import sys
import logging
from pathlib import Path
from collections import defaultdict
import pandas as pd
import io
import re
import hashlib
import shutil
import importlib
import json


_admin_v3_logger = logging.getLogger(__name__)
from core.gencode.pipeline_orchestrator import (
    run_gencode_auto_pipeline,
    run_gencode_phase1,
    run_gencode_phase2,
    run_gencode_phase3_package,
    run_gencode_publish_check,
    publish_gencode_draft_skill,
    register_classifier_rulepack_from_draft,
)
def _admin_v3_json_safe(
    value,
    _seen=None,
    _path="root",
    _depth=0,
):
    """Recursively make admin V3 payloads JSON serializable.

    Protects against circular references and runaway recursion while keeping
    legitimate shared references (the same object appearing in two separate
    branches) untouched.
    """
    if _depth > 100:
        try:
            logger = current_app.logger
        except RuntimeError:
            logger = _admin_v3_logger
        logger.warning(
            "[admin_v3_json_safe] max depth exceeded at path=%s type=%s",
            _path,
            type(value).__name__,
        )
        return "[Max Depth Exceeded]"

    if value is None or isinstance(value, (str, int, float, bool)):
        return value

    if isinstance(value, datetime):
        return value.isoformat()

    if isinstance(value, Path):
        return str(value)

    if isinstance(value, bytes):
        try:
            return value.decode("utf-8")
        except UnicodeDecodeError:
            return value.hex()

    if isinstance(value, bytearray):
        try:
            return bytes(value).decode("utf-8")
        except UnicodeDecodeError:
            return bytes(value).hex()

    if isinstance(value, (dict, list, tuple, set)):
        if _seen is None:
            _seen = set()

        obj_id = id(value)
        if obj_id in _seen:
            try:
                logger = current_app.logger
            except RuntimeError:
                logger = _admin_v3_logger
            logger.warning(
                "[admin_v3_json_safe] circular reference detected "
                "path=%s type=%s object_id=%s",
                _path,
                type(value).__name__,
                obj_id,
            )
            return "[Circular Reference]"

        _seen.add(obj_id)
        try:
            if isinstance(value, dict):
                return {
                    str(k): _admin_v3_json_safe(
                        v,
                        _seen=_seen,
                        _path=f"{_path}.{k}",
                        _depth=_depth + 1,
                    )
                    for k, v in value.items()
                }

            return [
                _admin_v3_json_safe(
                    item,
                    _seen=_seen,
                    _path=f"{_path}[{index}]",
                    _depth=_depth + 1,
                )
                for index, item in enumerate(value)
            ]
        finally:
            _seen.discard(obj_id)

    try:
        return str(value)
    except Exception:
        return f"<{type(value).__name__}>"


def _parse_admin_v3_induced_spec_payload(payload_raw):
    if payload_raw is None or str(payload_raw).strip() == "":
        return {}, []
    if isinstance(payload_raw, dict):
        return payload_raw, []
    if isinstance(payload_raw, (bytes, bytearray)):
        try:
            payload_text = bytes(payload_raw).decode("utf-8")
        except UnicodeDecodeError:
            payload_text = bytes(payload_raw).hex()
    else:
        payload_text = str(payload_raw)
    try:
        parsed = json.loads(payload_text)
    except Exception as exc:
        return {}, [{
            "reason": "invalid_induced_spec_payload_json",
            "details": str(exc),
            "raw_preview": payload_text[:200],
        }]
    if not isinstance(parsed, dict):
        return {}, [{
            "reason": "induced_spec_payload_not_object",
            "raw_preview": payload_text[:200],
        }]
    return parsed, []


def _run_admin_v3_integrity_gate_for_example(
    *,
    conn,
    textbook_example_id: int,
    skill_id: str,
    project_root: Path,
    dryrun_base_dir: str = "reports/gencode_v3_dryrun",
    seed: int = 42,
) -> dict[str, object]:
    from core.gencode.services.admin_gencode_action_service import _load_module_from_file
    from core.gencode.services.component_tracker_service import _fetch_tracker_row, save_tracker_record
    from core.gencode.services.v3_question_integrity_validator import validate_component_payload
    import py_compile

    tracker = _fetch_tracker_row(conn, textbook_example_id=textbook_example_id)
    if not tracker:
        raise ValueError("tracker_record_not_found")

    component_id = str(tracker.get("component_id") or "").strip()
    if not component_id:
        raise ValueError("missing_component_id")

    component_dir = project_root / dryrun_base_dir / skill_id / "components" / component_id
    required_files = {
        "metadata.py": component_dir / "metadata.py",
        "generate.py": component_dir / "generate.py",
        "get_hint.py": component_dir / "get_hint.py",
    }
    missing_files = [name for name, path in required_files.items() if not path.is_file()]
    if missing_files:
        raise ValueError(f"missing_files:{','.join(missing_files)}")

    for target_path in required_files.values():
        py_compile.compile(str(target_path), doraise=True)

    generate_module = _load_module_from_file(required_files["generate.py"])
    hint_module = _load_module_from_file(required_files["get_hint.py"])

    generate_fn = getattr(generate_module, "generate", None)
    if not callable(generate_fn):
        raise RuntimeError("missing_generate_function")
    payload = generate_fn(seed=seed)
    if not isinstance(payload, dict):
        payload = {}

    hint_fn = getattr(hint_module, "get_hint", None)
    if not callable(hint_fn):
        raise RuntimeError("missing_get_hint_function")
    hint_fn(1, payload)

    validation = validate_component_payload(payload, component_id)
    blockers = list(validation.get("blockers") or [])
    if not validation.get("passed"):
        if not blockers:
            blockers = ["integrity_validation_failed"]
        raise ValueError("; ".join(str(blocker) for blocker in blockers))

    induced_spec_payload, warnings = _parse_admin_v3_induced_spec_payload(
        tracker.get("induced_spec_payload")
    )
    induced_spec_payload["integrity_gate_passed"] = True
    induced_spec_payload["integrity_gate_version"] = "v1"
    induced_spec_payload["integrity_gate_blockers"] = []
    saved = save_tracker_record(
        conn,
        textbook_example_id=textbook_example_id,
        skill_id=skill_id,
        gencode_status="verified",
        induced_spec_payload=induced_spec_payload,
        gencode_error_log=None,
    )
    return {
        "status": "success",
        "textbook_example_id": textbook_example_id,
        "skill_id": skill_id,
        "component_id": component_id,
        "gencode_status": "verified",
        "integrity_gate_passed": True,
        "integrity_gate_version": "v1",
        "warnings": warnings,
        "updated_at": saved.get("updated_at"),
    }

from . import core_bp
from core.globals import TASK_QUEUES
from core.general_v1_import_status import (
    PIPELINE as GENERAL_V1_PIPELINE,
    get_general_v1_task_snapshot,
    register_general_v1_task,
)
from core import textbook_processor
from core.textbook_filename_parser import (
    parse_textbook_filename_metadata,
    resolve_upload_filenames,
)
from core.textbook_importer_v3_storage import upload_textbook_source_batch
from core.textbook_importer_v3_pipeline import (
    enqueue_v3_batch_pipeline,
    get_v3_import_task,
)
from core.textbook_structure_parser import get_structure_map
from core.ai_wrapper import resolve_gemini_api_key, mask_api_key, mask_api_key_last4
from core.session_safety import (
    get_large_result_from_server_store,
    list_recent_import_jobs,
    put_large_result_in_server_store,
    safe_flash_message,
    summarize_import_result,
)
from core.utils import (
    handle_curriculum_filters,
    normalize_curriculum,
    get_curriculum_label,
    get_curriculum_options,
    get_curriculum_aliases,
    apply_skill_display_order,
    find_skill_curriculum_entry,
    parse_display_order_value,
    chapter_natural_sort_key,
)
from core.guest_demo import guest_demo_curriculum, guest_demo_skill_filter
from core.ai_settings import (
    AI_ROLE_KEYS,
    SETTING_AI_CLOUD_MODEL,
    SETTING_AI_DEFAULT_PROVIDER,
    SETTING_AI_ENABLE_HIGH_PRECISION_VISION,
    SETTING_AI_ENABLE_TUTOR_RESPONSE,
    SETTING_GEMINI_API_KEY,
    SETTING_AI_GLOBAL_STRATEGY,
    SETTING_AI_MODEL_ROLES,
    apply_ai_runtime_settings,
    get_ai_settings_snapshot,
    get_available_model_presets,
    get_google_model_options,
    normalize_google_model_id,
    set_system_setting_value,
)

# [Fix] ?????賤?堊城?????鞈??橫???ImportError
from core.backup.backup_registry import (
    CORE_TEXTBOOK_FULL_CLEAR_TABLES,
    build_account_clear_where,
    get_core_account_clear_specs,
    get_core_delete_specs,
    get_core_table_names,
    get_core_textbook_clear_specs,
)
from core.backup.backup_validator import (
    ExportValidationError,
    build_and_validate_export,
    collect_source_counts,
    ensure_dataframe_columns,
)
from core.data_importer import import_excel_to_db, FULL_CONFIRM_TOKEN

from config import Config
# [Fix] 蝞? SkillPrerequisites ?⊥???
from models import db, SkillInfo, SkillCurriculum, User, TextbookExample, Progress, SkillGenCodePrompt, SkillPrerequisites, init_db, StudentUploadedQuestion
from core.models.prompt_template import PromptTemplate

CORE_CLEAR_CONFIRM_TOKEN = "DELETE_CORE"
CORE_TEXTBOOK_ONLY_TABLES = ("textbook_examples", "skill_curriculum", "skills_info")
OUTLINE_SKILL_PREFIX = "outline_"
VOCATIONAL_MATH_B_CONFIRM_TOKEN = "CLEAR_VOCATIONAL_MATH_B"
VOCATIONAL_MATH_B_PREFIX = "vh_數學B%"
VOCATIONAL_MATH_B_OUTLINE_PREFIX = "outline_vocational_數學B%"
# Textbook tables that DELETE_CORE always reports (preview + execute).
CORE_TEXTBOOK_REPORT_TABLES = CORE_TEXTBOOK_FULL_CLEAR_TABLES
# Backward-compatible alias (older Math-B-only reporting).
CORE_MATH_B_REPORT_TABLES = CORE_TEXTBOOK_REPORT_TABLES


def _scoped_skill_query(query):
    """Limit a SkillInfo query to the Guest Demo curriculum; real accounts are unchanged."""
    scope = guest_demo_skill_filter(SkillInfo.skill_id)
    return query if scope is None else query.filter(scope)


def _requested_curriculum(raw):
    return guest_demo_curriculum() or normalize_curriculum(raw)


def _is_outline_skill_id(skill_id):
    return str(skill_id or "").startswith(OUTLINE_SKILL_PREFIX)


def _coerce_progress_message(msg):
    """Normalize queue/SSE messages to UTF-8-safe text."""
    if isinstance(msg, dict):
        return json.dumps(msg, ensure_ascii=False)
    if isinstance(msg, (list, tuple)):
        return json.dumps(msg, ensure_ascii=False)
    if isinstance(msg, bytes):
        return msg.decode("utf-8", errors="replace")
    return str(msg)


def _format_sse_data(msg):
    text = _coerce_progress_message(msg).replace("\r\n", "\n").replace("\r", "\n")
    return "".join(f"data: {line}\n" for line in text.split("\n")) + "\n"


def _derive_formula_status(*, formula_assets_count, has_formula_image_placeholder, has_formula_missing_placeholder, needs_formula_review):
    """Derive formula status for admin examples page."""
    if has_formula_image_placeholder and formula_assets_count > 0:
        return "asset_attached", "?砍???撌脫?頛?敺?OCR/銴", "info"
    if has_formula_missing_placeholder and formula_assets_count > 0:
        return "asset_attached_but_text_missing", "??蝻箏撘?雿歇?撘????ｇ?敺?OCR/銴", "warning"
    if has_formula_image_placeholder and formula_assets_count == 0:
        return "image_placeholder_no_asset", "???撘???閮?雿?曉撠?鞈", "danger"
    if has_formula_missing_placeholder and formula_assets_count == 0:
        return "missing_no_asset", "?砍?蝻箏仃嚗?舐鞈", "danger"
    if not has_formula_image_placeholder and not has_formula_missing_placeholder and not needs_formula_review:
        return "ok", "甇?虜", "secondary"
    return "ok", "甇?虜", "secondary"


def _resolve_admin_project_root() -> Path:
    from core.gencode.services.gencode_status_query_service import resolve_admin_project_root

    return resolve_admin_project_root(current_app.root_path)


def _load_examples_gencode_status_map(examples) -> dict[int, dict[str, object]]:
    from core.gencode.services.gencode_status_query_service import (
        build_admin_examples_gencode_status_map,
    )

    if not examples:
        return {}
    raw_conn = db.engine.raw_connection()
    try:
        return build_admin_examples_gencode_status_map(
            raw_conn,
            [(int(ex.id), str(ex.skill_id)) for ex in examples],
            project_root=_resolve_admin_project_root(),
        )
    except Exception as exc:
        current_app.logger.exception("Failed to build admin example V3 status map: %s", exc)
        raise
    finally:
        raw_conn.close()


def _load_skills_v3_gencode_status_map(skill_ids: list[str]) -> dict[str, dict[str, object]]:
    from core.gencode.services.gencode_status_query_service import (
        build_admin_skills_gencode_status_map,
    )

    if not skill_ids:
        return {}
    raw_conn = db.engine.raw_connection()
    try:
        return build_admin_skills_gencode_status_map(
            raw_conn,
            [str(skill_id) for skill_id in skill_ids if str(skill_id or "").strip()],
            project_root=_resolve_admin_project_root(),
        )
    except Exception as exc:
        current_app.logger.exception("Failed to build admin skills V3 status map: %s", exc)
        return {}
    finally:
        raw_conn.close()


def _load_skills_generator_problem_type_count_map(
    skills: list[dict[str, object]],
) -> dict[str, dict[str, object]]:
    """Admin list column: usable Generator problem-type counts (not promotion threshold)."""
    from core.gencode.services.generator_problem_type_inventory import (
        build_generator_problem_type_count_map,
    )

    if not skills:
        return {}
    skill_ids = [str(s.get("skill_id") or "").strip() for s in skills if str(s.get("skill_id") or "").strip()]
    categories = {
        str(s.get("skill_id") or "").strip(): str(s.get("category") or "")
        for s in skills
        if str(s.get("skill_id") or "").strip()
    }
    try:
        return build_generator_problem_type_count_map(
            skill_ids,
            project_root=_resolve_admin_project_root(),
            categories=categories,
        )
    except Exception as exc:
        current_app.logger.exception("Failed to build generator problem-type count map: %s", exc)
        return {}


def _skills_route_timing_enabled() -> bool:
    return str(os.environ.get("SKILLS_ROUTE_TIMING", "")).strip().lower() in {"1", "true", "yes", "on"}


def _log_skills_route_phase(
    phase: str,
    elapsed_s: float,
    *,
    count: int | None = None,
    filters: dict | None = None,
) -> None:
    if not _skills_route_timing_enabled():
        return
    parts = [f"[admin_skills] {phase}: {elapsed_s:.4f}s"]
    if count is not None:
        parts.append(f"count={count}")
    if filters:
        parts.append(f"filters={filters}")
    current_app.logger.info(" | ".join(parts))


def _normalize_core_option_value(raw):
    val = str(raw or "").strip()
    return "" if val in ("", "all", "None", "null") else val


def _collect_core_scope_options(filters=None):
    filters = dict(filters or {})
    curriculum = _requested_curriculum(_normalize_core_option_value(filters.get("curriculum")))
    grade_raw = _normalize_core_option_value(filters.get("grade"))
    volume = _normalize_core_option_value(filters.get("volume"))
    chapter = _normalize_core_option_value(filters.get("chapter"))
    grade = int(grade_raw) if str(grade_raw).isdigit() else None

    # Sort curricula based on the defined order (junior_high -> general -> vocational)
    defined_keys = [opt['key'] for opt in get_curriculum_options()]
    distinct_currs = [r[0] for r in db.session.query(distinct(SkillCurriculum.curriculum)).all() if r[0] is not None]
    curricula = [k for k in defined_keys if k in distinct_currs]
    for c in distinct_currs:
        if c not in curricula:
            curricula.append(c)
    if guest_demo_curriculum():
        curricula = [curriculum]

    q_grade = db.session.query(SkillCurriculum.grade)
    if curriculum:
        aliases = get_curriculum_aliases(curriculum)
        q_grade = q_grade.filter(SkillCurriculum.curriculum.in_(aliases))
    grades = sorted({int(r[0]) for r in q_grade.distinct().all() if r[0] is not None})

    q_volume = db.session.query(SkillCurriculum.volume)
    if curriculum:
        aliases = get_curriculum_aliases(curriculum)
        q_volume = q_volume.filter(SkillCurriculum.curriculum.in_(aliases))
    if grade is not None:
        q_volume = q_volume.filter(SkillCurriculum.grade == grade)
    volumes = sorted({str(r[0]) for r in q_volume.distinct().all() if r[0] is not None})

    q_chapter = db.session.query(SkillCurriculum.chapter)
    if curriculum:
        aliases = get_curriculum_aliases(curriculum)
        q_chapter = q_chapter.filter(SkillCurriculum.curriculum.in_(aliases))
    if grade is not None:
        q_chapter = q_chapter.filter(SkillCurriculum.grade == grade)
    if volume:
        q_chapter = q_chapter.filter(SkillCurriculum.volume == volume)
    chapters = sorted({str(r[0]) for r in q_chapter.distinct().all() if r[0] is not None},
                      key=chapter_natural_sort_key)

    q_section = db.session.query(SkillCurriculum.section)
    if curriculum:
        aliases = get_curriculum_aliases(curriculum)
        q_section = q_section.filter(SkillCurriculum.curriculum.in_(aliases))
    if grade is not None:
        q_section = q_section.filter(SkillCurriculum.grade == grade)
    if volume:
        q_section = q_section.filter(SkillCurriculum.volume == volume)
    if chapter:
        q_section = q_section.filter(SkillCurriculum.chapter == chapter)
    sections = sorted({str(r[0]) for r in q_section.distinct().all() if r[0] is not None})

    return {
        "curricula": curricula,
        "grades": grades,
        "volumes": volumes,
        "chapters": chapters,
        "sections": sections,
    }


def _normalize_core_scope_filters(form_data):
    mode = str(form_data.get("core_scope_mode", "all") or "all").strip().lower()
    if mode not in ("all", "filtered"):
        mode = "all"

    def _pick(name):
        val = str(form_data.get(name, "") or "").strip()
        return "" if val in ("", "all", "None") else val

    grade_raw = _pick("core_grade")
    grade = int(grade_raw) if grade_raw.isdigit() else None
    return {
        "scope_mode": mode,
        "curriculum": _pick("core_curriculum"),
        "grade": grade,
        "volume": _pick("core_volume"),
        "chapter": _pick("core_chapter"),
        "section": _pick("core_section"),
    }


def _core_scope_has_any_filter(filters):
    if not isinstance(filters, dict):
        return False
    return any(
        [
            bool(filters.get("curriculum")),
            filters.get("grade") is not None,
            bool(filters.get("volume")),
            bool(filters.get("chapter")),
            bool(filters.get("section")),
        ]
    )


def _tracker_table_exists_for_clear() -> bool:
    try:
        row = db.session.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='gencode_component_tracker'")
        ).fetchone()
        return row is not None
    except Exception:
        return False


def _count_tracker_for_example_ids(example_ids: list[int]) -> int:
    ids = [int(x) for x in example_ids if x is not None]
    if not ids or not _tracker_table_exists_for_clear():
        return 0
    placeholders = ", ".join(f":id_{idx}" for idx, _ in enumerate(ids))
    params = {f"id_{idx}": value for idx, value in enumerate(ids)}
    return int(
        db.session.execute(
            text(f"SELECT COUNT(*) FROM gencode_component_tracker WHERE textbook_example_id IN ({placeholders})"),
            params,
        ).scalar()
        or 0
    )


def _delete_tracker_for_example_ids(example_ids: list[int]) -> int:
    ids = [int(x) for x in example_ids if x is not None]
    if not ids or not _tracker_table_exists_for_clear():
        return 0
    placeholders = ", ".join(f":id_{idx}" for idx, _ in enumerate(ids))
    params = {f"id_{idx}": value for idx, value in enumerate(ids)}
    result = db.session.execute(
        text(f"DELETE FROM gencode_component_tracker WHERE textbook_example_id IN ({placeholders})"),
        params,
    )
    return int(result.rowcount or 0)


def _core_scope_summary(filters):
    mode = str((filters or {}).get("scope_mode", "all") or "all").strip().lower()
    if mode == "all":
        return "mode=all"
    parts = []
    for k in ("curriculum", "grade", "volume", "chapter", "section"):
        v = (filters or {}).get(k)
        if v is None or v == "":
            continue
        parts.append(f"{k}={v}")
    if not parts:
        return "mode=filtered (no_filters)"
    return "mode=filtered " + " / ".join(parts)


def _core_scope_form_state(filters):
    f = filters or {}
    return {
        "core_scope_mode": str(f.get("scope_mode", "all") or "all"),
        "core_curriculum": str(f.get("curriculum", "") or "all"),
        "core_grade": str(f.get("grade")) if f.get("grade") is not None else "all",
        "core_volume": str(f.get("volume", "") or "all"),
        "core_chapter": str(f.get("chapter", "") or "all"),
        "core_section": str(f.get("section", "") or "all"),
    }


def _clear_core_textbook_data(filters):
    query = SkillCurriculum.query
    if filters.get("scope_mode") == "filtered":
        if filters.get("curriculum"):
            query = query.filter(SkillCurriculum.curriculum == filters["curriculum"])
        if filters.get("grade") is not None:
            query = query.filter(SkillCurriculum.grade == filters["grade"])
        if filters.get("volume"):
            query = query.filter(SkillCurriculum.volume == filters["volume"])
        if filters.get("chapter"):
            query = query.filter(SkillCurriculum.chapter == filters["chapter"])
        if filters.get("section"):
            query = query.filter(SkillCurriculum.section == filters["section"])

    target_rows = query.all()
    outline_rows = [r for r in target_rows if _is_outline_skill_id(r.skill_id)]
    if filters.get("scope_mode") == "filtered":
        deletable_rows = [r for r in target_rows if not _is_outline_skill_id(r.skill_id)]
    else:
        deletable_rows = list(target_rows)
        outline_rows = []
    target_row_ids = [r.id for r in deletable_rows]
    target_skill_ids = sorted({str(r.skill_id) for r in deletable_rows if r.skill_id})
    stats = {
        "deleted_gencode_component_tracker": 0,
        "deleted_textbook_examples": 0,
        "deleted_skill_curriculum": 0,
        "deleted_orphan_skills_info": 0,
        "target_skill_count": len(target_skill_ids),
        "skipped_shared_skill_ids": [],
        "preserved_outline_curriculum": len(outline_rows),
    }
    if not target_row_ids:
        return stats

    shared_rows = (
        db.session.query(SkillCurriculum.skill_id)
        .filter(
            SkillCurriculum.skill_id.in_(target_skill_ids),
            ~SkillCurriculum.id.in_(target_row_ids),
        )
        .distinct()
        .all()
    )
    skipped_shared = sorted({str(r[0]) for r in shared_rows if r and r[0]})
    stats["skipped_shared_skill_ids"] = skipped_shared
    deletable_example_skills = [sid for sid in target_skill_ids if sid not in skipped_shared and not _is_outline_skill_id(sid)]
    deletable_example_ids = [
        int(row[0])
        for row in db.session.query(TextbookExample.id)
        .filter(TextbookExample.skill_id.in_(deletable_example_skills))
        .all()
    ] if deletable_example_skills else []

    try:
        stats["deleted_gencode_component_tracker"] = _delete_tracker_for_example_ids(deletable_example_ids)
        if deletable_example_skills:
            stats["deleted_textbook_examples"] = (
                TextbookExample.query.filter(TextbookExample.skill_id.in_(deletable_example_skills))
                .delete(synchronize_session=False)
            )

        stats["deleted_skill_curriculum"] = (
            SkillCurriculum.query.filter(SkillCurriculum.id.in_(target_row_ids))
            .delete(synchronize_session=False)
        )

        orphan_skills = []
        for sid in target_skill_ids:
            if _is_outline_skill_id(sid):
                continue
            still_in_curriculum = db.session.query(SkillCurriculum.id).filter_by(skill_id=sid).first() is not None
            still_in_examples = db.session.query(TextbookExample.id).filter_by(skill_id=sid).first() is not None
            if not still_in_curriculum and not still_in_examples:
                orphan_skills.append(sid)
        if orphan_skills:
            stats["deleted_orphan_skills_info"] = (
                SkillInfo.query.filter(SkillInfo.skill_id.in_(orphan_skills))
                .delete(synchronize_session=False)
            )
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return stats


def _preview_core_textbook_data(filters):
    query = SkillCurriculum.query
    if filters.get("scope_mode") == "filtered":
        if filters.get("curriculum"):
            query = query.filter(SkillCurriculum.curriculum == filters["curriculum"])
        if filters.get("grade") is not None:
            query = query.filter(SkillCurriculum.grade == filters["grade"])
        if filters.get("volume"):
            query = query.filter(SkillCurriculum.volume == filters["volume"])
        if filters.get("chapter"):
            query = query.filter(SkillCurriculum.chapter == filters["chapter"])
        if filters.get("section"):
            query = query.filter(SkillCurriculum.section == filters["section"])

    target_rows = query.all()
    outline_rows = [r for r in target_rows if _is_outline_skill_id(r.skill_id)]
    if filters.get("scope_mode") == "filtered":
        deletable_rows = [r for r in target_rows if not _is_outline_skill_id(r.skill_id)]
    else:
        deletable_rows = list(target_rows)
        outline_rows = []
    target_row_ids = [r.id for r in deletable_rows]
    target_skill_ids = sorted({str(r.skill_id) for r in deletable_rows if r.skill_id})
    if not target_row_ids:
        return {
            "deleted_gencode_component_tracker": 0,
            "deleted_textbook_examples": 0,
            "deleted_skill_curriculum": 0,
            "deleted_orphan_skills_info": 0,
            "target_skill_count": 0,
            "skipped_shared_skill_ids": [],
            "preserved_outline_curriculum": len(outline_rows),
        }
    shared_rows = (
        db.session.query(SkillCurriculum.skill_id)
        .filter(
            SkillCurriculum.skill_id.in_(target_skill_ids),
            ~SkillCurriculum.id.in_(target_row_ids),
        )
        .distinct()
        .all()
    )
    skipped_shared = sorted({str(r[0]) for r in shared_rows if r and r[0]})
    deletable_example_skills = [sid for sid in target_skill_ids if sid not in skipped_shared and not _is_outline_skill_id(sid)]
    deletable_example_ids = [
        int(row[0])
        for row in db.session.query(TextbookExample.id)
        .filter(TextbookExample.skill_id.in_(deletable_example_skills))
        .all()
    ] if deletable_example_skills else []
    preview_deleted_examples = 0
    if deletable_example_skills:
        preview_deleted_examples = (
            db.session.query(TextbookExample.id)
            .filter(TextbookExample.skill_id.in_(deletable_example_skills))
            .count()
        )
    preview_deleted_curriculum = len(target_row_ids)
    preview_deleted_orphan_skills = 0
    for sid in target_skill_ids:
        if _is_outline_skill_id(sid):
            continue
        has_other_curriculum = (
            db.session.query(SkillCurriculum.id)
            .filter(
                SkillCurriculum.skill_id == sid,
                ~SkillCurriculum.id.in_(target_row_ids),
            )
            .first()
            is not None
        )
        if has_other_curriculum:
            continue
        has_examples = db.session.query(TextbookExample.id).filter_by(skill_id=sid).first() is not None
        if not has_examples:
            preview_deleted_orphan_skills += 1
    return {
        "deleted_gencode_component_tracker": _count_tracker_for_example_ids(deletable_example_ids),
        "deleted_textbook_examples": preview_deleted_examples,
        "deleted_skill_curriculum": preview_deleted_curriculum,
        "deleted_orphan_skills_info": preview_deleted_orphan_skills,
        "target_skill_count": len(target_skill_ids),
        "skipped_shared_skill_ids": skipped_shared,
        "preserved_outline_curriculum": len(outline_rows),
    }


def _is_admin_or_teacher():
    return bool(current_user.is_admin or current_user.role == "teacher")


def _table_exists(table_name: str) -> bool:
    return table_name in inspect(db.engine).get_table_names()


def _columns_of(table_name: str) -> set[str]:
    if not _table_exists(table_name):
        return set()
    return {c["name"] for c in inspect(db.engine).get_columns(table_name)}


def _count_sql(sql: str, params: dict | None = None) -> int:
    return int(db.session.execute(text(sql), params or {}).scalar() or 0)


def _delete_sql(sql: str, params: dict | None = None) -> int:
    result = db.session.execute(text(sql), params or {})
    return int(result.rowcount or 0)


def _quote_sqlite_identifier(name: str) -> str:
    return '"' + str(name).replace('"', '""') + '"'


def _full_clear_table_priority(table_name: str) -> tuple[int, str]:
    priorities = {
        "gencode_component_tracker": 0,
        "textbook_examples": 10,
        "skill_family_bridge": 20,
        "skill_prerequisites": 20,
        "skill_curriculum": 30,
        "skills_info": 40,
    }
    return (priorities.get(str(table_name), 100), str(table_name))


def _build_full_clear_table_plan(table_names: list[str]) -> list[str]:
    system_tables = {"sqlite_sequence"}
    clear_tables = [
        str(table_name)
        for table_name in table_names
        if str(table_name) not in system_tables and not str(table_name).startswith("sqlite_")
    ]
    return sorted(clear_tables, key=_full_clear_table_priority)


def _run_full_clear(*, execute: bool, table_names: list[str]) -> dict:
    clear_tables = _build_full_clear_table_plan(table_names)
    counts: dict[str, int] = {}
    failed_tables: list[tuple[str, str]] = []

    for table_name in clear_tables:
        counts[table_name] = _count_sql(f"SELECT COUNT(*) FROM {_quote_sqlite_identifier(table_name)}")

    if not execute:
        return {
            "counts": counts,
            "failed_tables": failed_tables,
            "cleared_table_count": 0,
            "planned_tables": clear_tables,
            "gencode_component_tracker": counts.get("gencode_component_tracker", 0),
        }

    try:
        db.session.execute(text("PRAGMA foreign_keys = OFF"))
        for table_name in clear_tables:
            try:
                _delete_sql(f"DELETE FROM {_quote_sqlite_identifier(table_name)}")
                current_app.logger.info(f"INFO: clearing full table {table_name}")
            except Exception as e:
                failed_tables.append((table_name, str(e)))
                current_app.logger.warning(f"FULL_CLEAR_FAIL table={table_name} error={e}")
        if failed_tables:
            raise RuntimeError(f"full clear failed for {len(failed_tables)} table(s)")
        if "sqlite_sequence" in table_names:
            db.session.execute(text("DELETE FROM sqlite_sequence"))
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    finally:
        try:
            db.session.execute(text("PRAGMA foreign_keys = ON"))
            db.session.commit()
        except Exception:
            db.session.rollback()

    return {
        "counts": counts,
        "failed_tables": failed_tables,
        "cleared_table_count": len(clear_tables),
        "planned_tables": clear_tables,
        "gencode_component_tracker": counts.get("gencode_component_tracker", 0),
    }


def _format_core_deleted_counts(deleted: dict, tables: tuple[str, ...] | list[str] | None = None) -> str:
    names = tables or CORE_TEXTBOOK_REPORT_TABLES
    parts = [f"{name}={int(deleted.get(name, 0) or 0)}" for name in names]
    return ", ".join(parts)


def _ensure_textbook_report_counts(deleted: dict) -> dict:
    out = dict(deleted or {})
    for name in CORE_TEXTBOOK_REPORT_TABLES:
        out.setdefault(name, 0)
    return out


def _format_math_b_deleted_counts(deleted: dict) -> str:
    """Backward-compatible alias."""
    return _format_core_deleted_counts(deleted)


def _ensure_math_b_report_counts(deleted: dict) -> dict:
    """Backward-compatible alias."""
    return _ensure_textbook_report_counts(deleted)


def _core_clear_plan() -> list[tuple[str, str | None]]:
    """
    Full DELETE_CORE plan in registry delete_order.
    where_sql=None means wipe the whole table.
    """
    plan: list[tuple[str, str | None]] = []
    for spec in get_core_delete_specs():
        if not _table_exists(spec.table_name):
            continue
        if spec.clear_mode == "student_fk":
            cols = _columns_of(spec.table_name)
            fk = str(spec.clear_fk_column or "").strip()
            if fk not in cols:
                continue
        plan.append((spec.table_name, build_account_clear_where(spec)))
    return plan


def _core_account_clear_plan() -> list[tuple[str, str | None]]:
    """Account / student-learning portion of DELETE_CORE (excludes textbook full wipes)."""
    textbook = set(CORE_TEXTBOOK_FULL_CLEAR_TABLES)
    return [(name, where) for name, where in _core_clear_plan() if name not in textbook]


def _core_textbook_remaining_check() -> dict[str, int]:
    """Counts remaining rows in core textbook tables (must all be 0 after DELETE_CORE)."""
    checks: dict[str, int] = {}
    for name in CORE_TEXTBOOK_FULL_CLEAR_TABLES:
        if _table_exists(name):
            checks[name] = _count_sql(f"SELECT COUNT(*) FROM {_quote_sqlite_identifier(name)}")
        else:
            checks[name] = 0
    return checks


def _hard_clear_core_data(*, execute: bool = False) -> dict:
    """
    DELETE_CORE implementation:
    - student users / student learning rows / full classes roster
    - full wipe of all core textbook tables (junior_high + general + vocational)
    Never uses Math-B scoped WHERE. Keeps admin/teacher and system_settings;
    prompt_templates is cleared because it is restored by core import.
    """
    deleted: dict[str, int] = {name: 0 for name in CORE_TEXTBOOK_REPORT_TABLES}
    plan = _core_clear_plan()
    account_plan = [(n, w) for n, w in plan if n not in set(CORE_TEXTBOOK_FULL_CLEAR_TABLES)]
    textbook_plan = [(n, w) for n, w in plan if n in set(CORE_TEXTBOOK_FULL_CLEAR_TABLES)]
    ordered_plan_names = [n for n, _w in plan]

    for table_name, where_sql in plan:
        qtable = _quote_sqlite_identifier(table_name)
        if where_sql is None:
            deleted[table_name] = _count_sql(f"SELECT COUNT(*) FROM {qtable}")
        else:
            deleted[table_name] = _count_sql(f"SELECT COUNT(*) FROM {qtable} WHERE {where_sql}")

    deleted = _ensure_textbook_report_counts(deleted)
    meta = {
        "deleted": deleted,
        "missing_columns": {},
        "plan": ordered_plan_names,
        "account_clear": [
            {"table": name, "where": where_sql if where_sql is not None else "1=1"}
            for name, where_sql in account_plan
        ],
        "textbook_clear": [
            {"table": name, "where": "1=1"}
            for name, _where in textbook_plan
        ],
    }
    if not execute:
        return meta

    try:
        db.session.execute(text("PRAGMA foreign_keys = OFF"))
        for table_name, where_sql in plan:
            qtable = _quote_sqlite_identifier(table_name)
            if where_sql is None:
                deleted[table_name] = _delete_sql(f"DELETE FROM {qtable}")
                where_label = "ALL"
            else:
                deleted[table_name] = _delete_sql(f"DELETE FROM {qtable} WHERE {where_sql}")
                where_label = where_sql
            kind = "textbook-full" if table_name in set(CORE_TEXTBOOK_FULL_CLEAR_TABLES) else "account-clear"
            current_app.logger.info(
                f"INFO: core {kind} table={table_name} where={where_label} rows={deleted[table_name]}"
            )
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    finally:
        try:
            db.session.execute(text("PRAGMA foreign_keys = ON"))
            db.session.commit()
        except Exception:
            db.session.rollback()

    deleted = _ensure_textbook_report_counts(deleted)
    meta["deleted"] = deleted
    return meta


def _hard_clear_vocational_math_b_core(*, execute: bool = False) -> dict:
    """DELETE_CORE entrypoint: full core textbook wipe (not Math-B scoped)."""
    return _hard_clear_core_data(execute=execute)


def _build_like_conditions(columns: set[str], field_names: list[str], alias: str = "") -> list[str]:
    out = []
    for f in field_names:
        if f in columns:
            col = f"{alias}{f}" if alias else f
            out.append(f"{col} LIKE :vh_prefix")
            out.append(f"{col} LIKE :outline_prefix")
    return out


def _math_b_skill_id_where(column: str = "skill_id") -> str:
    return f"({column} LIKE :vh_prefix OR {column} LIKE :outline_prefix)"


def _math_b_textbook_examples_where() -> str:
    return (
        "source_curriculum = 'vocational' OR source_volume LIKE '數學B%' "
        f"OR {_math_b_skill_id_where('skill_id')}"
    )


def _math_b_skill_curriculum_where() -> str:
    return (
        "curriculum = 'vocational' OR volume LIKE '數學B%' "
        f"OR {_math_b_skill_id_where('skill_id')}"
    )


def _math_b_skill_prerequisites_where() -> str:
    return (
        f"{_math_b_skill_id_where('skill_id')} OR {_math_b_skill_id_where('prerequisite_id')}"
    )


def _math_b_skill_family_bridge_where(columns: set[str]) -> str | None:
    conds = _build_like_conditions(columns, ["skill_id", "source_skill_id", "target_skill_id"])
    if "curriculum" in columns:
        conds.append("curriculum = 'vocational'")
    if "volume" in columns:
        conds.append("volume LIKE '數學B%'")
    if not conds:
        return None
    return " OR ".join(conds)


def _math_b_gencode_tracker_where() -> str:
    textbook_where = _math_b_textbook_examples_where()
    return (
        f"(textbook_example_id IN (SELECT id FROM textbook_examples WHERE {textbook_where})) "
        f"OR {_math_b_skill_id_where('skill_id')}"
    )


def _hard_clear_vocational_math_b_scoped(*, execute: bool = False) -> dict:
    """
    Legacy CLEAR_VOCATIONAL_MATH_B endpoint only — Math-B scoped WHERE.
    DELETE_CORE must not call this.
    """
    params = {"vh_prefix": VOCATIONAL_MATH_B_PREFIX, "outline_prefix": VOCATIONAL_MATH_B_OUTLINE_PREFIX}
    deleted: dict[str, int] = {name: 0 for name in CORE_TEXTBOOK_REPORT_TABLES}
    plan: list[tuple[str, str]] = []

    if _table_exists("gencode_component_tracker") and _table_exists("textbook_examples"):
        plan.append(("gencode_component_tracker", _math_b_gencode_tracker_where()))
    if _table_exists("textbook_examples"):
        plan.append(("textbook_examples", _math_b_textbook_examples_where()))
    if _table_exists("skill_prerequisites"):
        plan.append(("skill_prerequisites", _math_b_skill_prerequisites_where()))
    if _table_exists("skill_family_bridge"):
        bridge_where = _math_b_skill_family_bridge_where(_columns_of("skill_family_bridge"))
        if bridge_where:
            plan.append(("skill_family_bridge", bridge_where))
    if _table_exists("skill_curriculum"):
        plan.append(("skill_curriculum", _math_b_skill_curriculum_where()))
    if _table_exists("skills_info"):
        plan.append(("skills_info", _math_b_skill_id_where("skill_id")))

    for table_name, where_sql in plan:
        deleted[table_name] = _count_sql(f"SELECT COUNT(*) FROM {table_name} WHERE {where_sql}", params)
    deleted = _ensure_textbook_report_counts(deleted)
    if not execute:
        return {"deleted": deleted, "plan": [n for n, _ in plan]}

    try:
        db.session.execute(text("PRAGMA foreign_keys = OFF"))
        for table_name, where_sql in plan:
            deleted[table_name] = _delete_sql(f"DELETE FROM {table_name} WHERE {where_sql}", params)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    finally:
        try:
            db.session.execute(text("PRAGMA foreign_keys = ON"))
            db.session.commit()
        except Exception:
            db.session.rollback()
    return {"deleted": _ensure_textbook_report_counts(deleted), "plan": [n for n, _ in plan]}


def _vocational_math_b_remaining_check():
    params = {"vh_prefix": VOCATIONAL_MATH_B_PREFIX, "outline_prefix": VOCATIONAL_MATH_B_OUTLINE_PREFIX}
    checks = {
        "skills_info_vh_mathB": 0,
        "textbook_examples_mathB": 0,
        "skill_curriculum_mathB": 0,
        "skill_prerequisites_mathB": 0,
        "skill_family_bridge_mathB": 0,
        "gencode_component_tracker_mathB": 0,
    }

    if _table_exists("skills_info"):
        checks["skills_info_vh_mathB"] = _count_sql(
            f"SELECT COUNT(*) FROM skills_info WHERE {_math_b_skill_id_where('skill_id')}",
            params,
        )
    if _table_exists("textbook_examples"):
        checks["textbook_examples_mathB"] = _count_sql(
            f"SELECT COUNT(*) FROM textbook_examples WHERE {_math_b_textbook_examples_where()}",
            params,
        )
    if _table_exists("skill_curriculum"):
        checks["skill_curriculum_mathB"] = _count_sql(
            f"SELECT COUNT(*) FROM skill_curriculum WHERE {_math_b_skill_curriculum_where()}",
            params,
        )
    if _table_exists("skill_prerequisites"):
        checks["skill_prerequisites_mathB"] = _count_sql(
            f"SELECT COUNT(*) FROM skill_prerequisites WHERE {_math_b_skill_prerequisites_where()}",
            params,
        )
    if _table_exists("skill_family_bridge"):
        bridge_where = _math_b_skill_family_bridge_where(_columns_of("skill_family_bridge"))
        if bridge_where:
            checks["skill_family_bridge_mathB"] = _count_sql(
                f"SELECT COUNT(*) FROM skill_family_bridge WHERE {bridge_where}",
                params,
            )
    if _table_exists("gencode_component_tracker"):
        if _table_exists("textbook_examples"):
            tracker_where = _math_b_gencode_tracker_where()
        else:
            tracker_where = _math_b_skill_id_where("skill_id")
        checks["gencode_component_tracker_mathB"] = _count_sql(
            f"SELECT COUNT(*) FROM gencode_component_tracker WHERE {tracker_where}",
            params,
        )
    return checks


# General-only: trailing file-type label (e.g. 「-課本word檔」→「-課本」); also used by the V3 preview JS.
GENERAL_SOURCE_PAIR_SUFFIX_PATTERN = r"[\s_\-.]*(?:word\s*檔|pdf\s*檔|word|pdf)$"
_GENERAL_SOURCE_PAIR_SUFFIX_RE = re.compile(GENERAL_SOURCE_PAIR_SUFFIX_PATTERN, re.IGNORECASE)


def general_source_pair_stem(filename) -> str:
    stem = os.path.splitext(os.path.basename(str(filename or "")))[0].lower()
    return _GENERAL_SOURCE_PAIR_SUFFIX_RE.sub("", stem) or stem

# ==========================================
# Background Tasks (??魂????)
# ==========================================

def background_processing(file_paths, task_queue, app_context, curriculum_info, skip_code_gen, **kwargs):
    """Background textbook processing worker."""
    def _safe_report_token(value):
        token = re.sub(r"\s+", "_", str(value or "").strip())
        token = re.sub(r"[^\w\-\u4e00-\u9fff]+", "_", token, flags=re.UNICODE)
        token = re.sub(r"_+", "_", token).strip("_")
        return token or "unknown"

    def _resolve_canonical_section_title(filename):
        filename_meta = parse_textbook_filename_metadata(filename)
        section_code = str((filename_meta or {}).get("section_code") or "").strip()
        if not section_code:
            return ""

        curriculum = str(curriculum_info.get("curriculum") or "").strip()
        volume = str(curriculum_info.get("volume") or "").strip()
        publisher = str(curriculum_info.get("publisher") or "longteng").strip()

        # Priority 1: anchor section aligned in DB (import result anchor).
        existing_anchor = SkillCurriculum.query.filter(
            SkillCurriculum.curriculum == curriculum,
            SkillCurriculum.volume == volume,
            SkillCurriculum.section.like(f"{section_code} %"),
        ).first()
        if existing_anchor and existing_anchor.section:
            return str(existing_anchor.section).strip()

        # Priority 2: textbook structure map canonical section_title.
        struct_map = get_structure_map(curriculum, volume, publisher=publisher)
        if struct_map:
            section_meta = struct_map.get_metadata(section_code)
            if section_meta and section_meta.get("section_title"):
                return str(section_meta["section_title"]).strip()

        # Priority 3: fallback DB matching section_code (non-anchor query).
        fallback_row = (
            db.session.query(SkillCurriculum.section)
            .filter(
                SkillCurriculum.curriculum == curriculum,
                SkillCurriculum.volume == volume,
                SkillCurriculum.section.like(f"{section_code}%"),
            )
            .order_by(SkillCurriculum.id.asc())
            .first()
        )
        if fallback_row and fallback_row[0]:
            return str(fallback_row[0]).strip()
        return ""

    def _is_invalid_section_title(section_title):
        sec = str(section_title or "").strip()
        if not sec:
            return True
        # Example invalid value from filename parse: "1-1_-"
        if re.fullmatch(r"\d+\s*-\s*\d+[_\-\s]*", sec):
            return True
        return False

    def _write_postprocess_skip_report(report_path, *, volume, section, mode, reason, script_name):
        lines = [
            "# DOCX Formula Asset Postprocess Skipped Report",
            f"- volume: `{volume}`",
            f"- section: `{section}`",
            f"- mode: `{mode}`",
            "- dry_run: `True`",
            f"- postprocess_script: `{script_name}`",
            f"- postprocess_skipped_reason: `{reason}`",
            "",
            "Summary:",
            "- processed_records=0",
            "- formula_assets_total=0",
            "- auto_applied_records=0",
            "",
        ]
        with open(report_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

    def _group_docx_with_optional_pdf(paths):
        grouped = []
        by_stem = defaultdict(list)
        is_general = str((curriculum_info or {}).get("curriculum") or "").strip() == "general"
        for p in paths:
            if is_general:
                stem = general_source_pair_stem(p)
            else:
                stem = os.path.splitext(os.path.basename(str(p or "")))[0].lower()
            by_stem[stem].append(p)
        consumed = set()
        for stem, items in by_stem.items():
            docx = [x for x in items if str(x).lower().endswith((".docx", ".doc"))]
            pdfs = [x for x in items if str(x).lower().endswith(".pdf")]
            if docx:
                for d in docx:
                    enrich_pdf = pdfs[0] if pdfs else None
                    grouped.append((d, enrich_pdf))
                    consumed.add(d)
                    if enrich_pdf:
                        consumed.add(enrich_pdf)
        for p in paths:
            if p in consumed:
                continue
            grouped.append((p, None))
        return grouped

    import_policy = dict(kwargs.pop("import_policy", {}) or {})
    preview_upload_dir = import_policy.pop("general_preview_upload_dir", None)
    enable_formula_postprocess = bool(import_policy.get("enable_formula_postprocess", False))
    enable_formula_auto_apply = bool(import_policy.get("enable_formula_auto_apply", False))
    formula_postprocess_mode = str(import_policy.get("formula_postprocess_mode", "convert_only") or "convert_only").strip()
    docx_formula_source_mode = str(import_policy.get("docx_formula_source_mode", "auto_detect") or "auto_detect").strip()
    enable_formula_detailed_report = bool(import_policy.get("enable_formula_detailed_report", False))
    confidence_threshold = float(import_policy.get("auto_fill_confidence_threshold", 0.85) or 0.85)
    general_status = getattr(task_queue, "general_status", None)
    with app_context:
        try:
            if import_policy.get("general_preview") is True:
                task_queue.put("INFO: [GENERAL PREVIEW] mode=enabled")
            grouped_files = _group_docx_with_optional_pdf(file_paths)
            if general_status is not None:
                general_status.start(grouped_files)
            total_files = len(grouped_files)
            task_queue.put(f"INFO: ????隞餃?嚗 {total_files} ??亙雿?..")

            for idx, (file_path, optional_pdf_path) in enumerate(grouped_files, 1):
                filename = os.path.basename(file_path)
                if filename.startswith('~$') or filename.startswith('.'):
                    continue
                if (
                    curriculum_info.get('curriculum') == 'general'
                    and not kwargs.get('outline_only')
                    and str(file_path).lower().endswith('.pdf')
                ):
                    task_queue.put(f"WARN: [{idx}/{total_files}] unpaired PDF skipped (visual source only): {filename}")
                    continue

                task_queue.put(f"INFO: [{idx}/{total_files}] 甇???: {filename} ...")
                if optional_pdf_path:
                    task_queue.put(
                        f"INFO: [{idx}/{total_files}] Optional enrich PDF detected and will be used."
                    )
                if general_status is not None:
                    general_status.begin_pair(filename, idx)
                try:
                    process_result = textbook_processor.process_textbook_file(
                        file_path, 
                        curriculum_info=curriculum_info, 
                        queue=task_queue, 
                        skip_code_gen=skip_code_gen,
                        import_policy=import_policy,
                        optional_enrich_pdf_path=optional_pdf_path,
                        **kwargs
                    )
                    if general_status is not None:
                        general_status.finish_pair(filename, process_result)
                    if docx_formula_source_mode == "converted_docx_latex":
                        task_queue.put("INFO: docx_formula_source_mode=converted_docx_latex, skipping formula asset OCR/pix2tex postprocess.")
                    elif enable_formula_postprocess:
                        try:
                            is_docx = str(file_path or "").lower().endswith((".docx", ".doc"))
                            canonical_volume = str(curriculum_info.get("volume") or "").strip()
                            canonical_section = _resolve_canonical_section_title(filename) if is_docx else ""
                            report_dir = os.path.join("reports", "import_debug")
                            os.makedirs(report_dir, exist_ok=True)
                            safe_vol = _safe_report_token(canonical_volume or "unknown")
                            safe_sec = _safe_report_token(canonical_section or "unknown_section")
                            run_mode = "write" if enable_formula_auto_apply else "dry_run"
                            report_path = os.path.join(
                                report_dir,
                                f"{safe_vol}_{safe_sec}_docx_formula_asset_pool_{run_mode}_report.md",
                            )

                            if is_docx and formula_postprocess_mode == "convert_only":
                                task_queue.put("INFO: formula_postprocess_mode=convert_only, skipping OCR postprocess.")
                            elif is_docx and formula_postprocess_mode in ("local_ocr", "local_first_gemini_fallback"):
                                if _is_invalid_section_title(canonical_section):
                                    _write_postprocess_skip_report(
                                        report_path,
                                        volume=canonical_volume,
                                        section=str(canonical_section or ""),
                                        mode=formula_postprocess_mode,
                                        reason="missing_canonical_section",
                                        script_name="docx_formula_asset_pix2tex_backfill.py",
                                    )
                                    task_queue.put(
                                        f"WARN: 蝻箏? canonical section嚗歇?仿??臬敺撘????eport={report_path}"
                                    )
                                else:
                                    script_path = os.path.join(
                                        current_app.root_path,
                                        "scripts",
                                        "docx_formula_asset_pix2tex_backfill.py",
                                    )
                                    cmd = [
                                        sys.executable,
                                        script_path,
                                        "--volume",
                                        canonical_volume,
                                        "--section",
                                        canonical_section,
                                        "--formula-ocr-backend",
                                        "pix2tex",
                                        "--confidence-threshold",
                                        str(confidence_threshold),
                                        "--report",
                                        report_path,
                                    ]
                                    if enable_formula_auto_apply:
                                        cmd.append("--write")
                                    else:
                                        cmd.append("--dry-run")
                                    task_queue.put("INFO: ?? DOCX ?臬敺撘???...")
                                    run = subprocess.run(
                                        cmd,
                                        stdout=subprocess.PIPE,
                                        stderr=subprocess.PIPE,
                                        text=True,
                                        cwd=current_app.root_path,
                                        check=False,
                                    )
                                    if run.returncode == 0:
                                        task_queue.put(f"INFO: ?砍?敺?????report={report_path}")
                                    else:
                                        task_queue.put("WARN: Formula postprocess failed for this file; continuing.")
                            else:
                                task_queue.put("INFO: DOCX source mode does not require formula OCR postprocess.")
                        except Exception as post_err:
                            task_queue.put(f"WARN: ?砍?敺????仃?? {post_err}")
                except Exception as e:
                    if general_status is not None:
                        general_status.finish_pair(filename, exc=e)
                    task_queue.put(f"ERROR: 瑼? {filename} ??憭望?: {e}")
                
                if 'uploads' in file_path and os.path.exists(file_path):
                    try: os.remove(file_path)
                    except: pass

            if general_status is not None:
                general_status.finish()
            task_queue.put("SUCCESS: ???璆剖???")
        except Exception as e:
            if general_status is not None:
                general_status.fail(e)
            task_queue.put(f"ERROR: 隞餃????潛??芷??隤? {str(e)}")
        finally:
            if preview_upload_dir:
                shutil.rmtree(preview_upload_dir, ignore_errors=True)
            task_queue.put("END_OF_STREAM")

# ==========================================
# Textbook Importer
# ==========================================

MATH_B_FORCED_VOLUMES = frozenset({"數學B1", "數學B2", "數學B3", "數學B4"})


def is_vocational_mathb_volume(volume: str) -> bool:
    v = str(volume or "").strip()
    if not v:
        return False
    v = re.sub(r"\s+", "", v)
    if v in MATH_B_FORCED_VOLUMES:
        return True
    return bool(
        re.fullmatch(r"數學B[1-4]", v, flags=re.IGNORECASE)
        or re.fullmatch(r"MathB[1-4]", v, flags=re.IGNORECASE)
    )


def apply_mathb_import_policy(curriculum_info: dict, import_policy: dict, *, filenames=None, logger=None) -> bool:
    """Force converted_docx_latex import policy for ?擃摮?B1?4."""
    volume = str((curriculum_info or {}).get("volume", "") or "").strip()
    if not is_vocational_mathb_volume(volume):
        return False
    curriculum_info["curriculum"] = "vocational"
    from core.textbook_processor import grade_for_vocational_math_volume

    mapped_grade = grade_for_vocational_math_volume(volume)
    if mapped_grade is not None:
        curriculum_info["grade"] = mapped_grade
    import_policy["docx_formula_source_mode"] = "converted_docx_latex"
    import_policy["enable_formula_postprocess"] = False
    import_policy["enable_formula_auto_apply"] = False
    import_policy["enable_formula_detailed_report"] = False
    import_policy["formula_postprocess_mode"] = "convert_only"
    log = logger.info if logger is not None else (lambda *_a, **_k: None)
    log("[IMPORT POLICY] mathB_forced_converted_docx_latex=true")
    log("[IMPORT POLICY] mathB_forced_curriculum=vocational")
    log("[IMPORT POLICY] formula_assets_ocr_pix2tex_disabled=true")
    for fn in filenames or []:
        name = os.path.basename(str(fn or ""))
        if name and not name.lower().endswith("_latex.docx"):
            warn_msg = f"[IMPORT WARNING] converted_docx_latex_expected_latex_suffix=true filename={name}"
            if logger is not None:
                logger.warning(warn_msg)
            else:
                log(warn_msg)
    return True


def retain_textbook_upload_source(saved_path, original_filename, curriculum_info):
    """Keep a copy of the uploaded source; ``background_processing`` deletes files under uploads/."""
    try:
        with open(saved_path, "rb") as fh:
            digest = hashlib.sha256(fh.read()).hexdigest()
        info = curriculum_info or {}
        safe_part = lambda v: re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", str(v or "").strip()) or "unknown"
        retain_dir = os.path.join(
            current_app.root_path, "textbook_import", "uploaded_sources",
            safe_part(info.get("curriculum")), safe_part(info.get("volume")),
        )
        os.makedirs(retain_dir, exist_ok=True)
        dst = os.path.join(retain_dir, f"{digest[:12]}_{safe_part(original_filename)}")
        if not os.path.exists(dst):
            shutil.copy2(saved_path, dst)
        return dst
    except Exception as exc:
        current_app.logger.warning(f"[UPLOAD SOURCE] retain failed for {original_filename}: {exc}")
        return None


def enqueue_v1_textbook_upload_batch(upload_files, curriculum_info, *, skip_code_gen=False,
                                     outline_only=False, toc_pages=5, import_policy=None,
                                     track_general_status=False):
    """Save a V1 upload batch and start the existing V1 background worker."""
    target_files = []
    import_policy = dict(import_policy or {})
    preview = track_general_status and import_policy.get("general_preview") is True
    if preview:
        import tempfile

        upload_dir = tempfile.mkdtemp(prefix="general_textbook_preview_")
        import_policy["general_preview_upload_dir"] = upload_dir
    else:
        upload_dir = os.path.join(current_app.root_path, 'uploads')
        if track_general_status:
            upload_dir = os.path.join(upload_dir, uuid.uuid4().hex)
        os.makedirs(upload_dir, exist_ok=True)
    original_names = dict(import_policy.get("source_original_filenames") or {})
    uploaded_pairs = []

    for upload in upload_files:
        if not upload or not upload.filename:
            continue
        filename = os.path.basename(upload.filename.replace("\\", "/"))
        if not filename.lower().endswith(('.pdf', '.docx', '.doc')):
            continue
        path = os.path.join(upload_dir, secure_filename(filename))
        try:
            upload.save(path)
        except Exception:
            if preview:
                shutil.rmtree(upload_dir, ignore_errors=True)
            raise
        if track_general_status:
            uploaded_pairs.append((Path(path), filename))
        else:
            retain_textbook_upload_source(path, filename, curriculum_info)
        original_names[path] = filename
        target_files.append(path)

    if not target_files:
        if preview:
            shutil.rmtree(upload_dir, ignore_errors=True)
        return None
    if track_general_status and not preview:
        from core.textbook_uploaded_sources import retain_uploaded_pair
        try:
            by_stem = defaultdict(list)
            for source, original in uploaded_pairs:
                by_stem[general_source_pair_stem(original)].append((source, original))
            retained = {}
            for pair in by_stem.values():
                records = retain_uploaded_pair(
                    Path(current_app.root_path), pair,
                    str(curriculum_info.get("curriculum") or ""),
                    str(curriculum_info.get("volume") or ""),
                )
                retained.update({str(path): records[path.suffix.lower().lstrip(".")] for path, _ in pair})
        except Exception:
            for path in target_files:
                Path(path).unlink(missing_ok=True)
            raise
        import_policy["retained_source_provenance"] = retained
    import_policy["source_original_filenames"] = original_names

    task_id = str(uuid.uuid4())
    if track_general_status and str((curriculum_info or {}).get("curriculum") or "") == "general":
        q = register_general_v1_task(task_id)
    else:
        q = queue.Queue()
    TASK_QUEUES[task_id] = q
    app = current_app._get_current_object()
    threading.Thread(
        target=background_processing,
        args=(target_files, q, app.app_context(), curriculum_info, skip_code_gen),
        kwargs={
            'outline_only': outline_only,
            'toc_pages': toc_pages,
            'import_policy': import_policy or {},
        }
    ).start()
    return task_id


@core_bp.route('/textbook_importer', methods=['GET', 'POST'])
@login_required
def admin_textbook_importer():
    if not (current_user.is_admin or current_user.role == 'teacher'):
        flash('Permission denied', 'error')
        return redirect(url_for('dashboard'))

    api_key, key_source = resolve_gemini_api_key()
    has_gemini_api_key = bool(api_key)
    current_app.logger.info(f"[AI KEY] source={key_source or 'none'}")

    if request.method == 'POST':
        if not has_gemini_api_key:
            flash("Please configure Gemini API Key before importing.", "danger")
            return redirect(url_for('core.admin_textbook_importer'))

        single_file = request.files.get('textbook_pdf')
        batch_files = request.files.getlist('textbook_folder')
        upload_files = [single_file] if single_file and single_file.filename else batch_files
        if upload_files:
            curriculum_info = {
                'curriculum': normalize_curriculum(request.form.get('curriculum')),
                'publisher': request.form.get('publisher'),
                'grade': request.form.get('grade'),
                'volume': request.form.get('volume')
            }
            skip_code = request.form.get('skip_code_gen') == 'on'
            outline_only = request.form.get('outline_only') == 'true'
            toc_pages = int(request.form.get('toc_pages', 5))
            execution_arch = str(request.form.get('execution_arch', 'native') or 'native').strip().lower()
            confidence_threshold_raw = request.form.get('auto_fill_confidence_threshold', '0.85')
            try:
                confidence_threshold = float(confidence_threshold_raw)
            except Exception:
                confidence_threshold = 0.85
            confidence_threshold = max(0.0, min(1.0, confidence_threshold))
            import_policy = {
                "execution_arch": execution_arch,
                "docx_primary": True,
                "pdf_optional_enrich": True,
                "auto_post_ocr_ai": True,
                "auto_backfill_high_confidence": True,
                "review_low_confidence": True,
                "auto_fill_confidence_threshold": confidence_threshold,
                "preserve_rollback_metadata": True,
                "enable_formula_postprocess": request.form.get("enable_formula_postprocess") in ("on", "true"),
                "enable_formula_auto_apply": request.form.get("enable_formula_auto_apply") in ("on", "true"),
                "enable_formula_detailed_report": request.form.get("enable_formula_detailed_report") in ("on", "true"),
                "formula_postprocess_mode": str(
                    request.form.get("formula_postprocess_mode", "convert_only") or "convert_only"
                ).strip(),
                "docx_formula_source_mode": str(
                    request.form.get("docx_formula_source_mode", "converted_docx_latex") or "converted_docx_latex"
                ).strip(),
            }
            if import_policy["docx_formula_source_mode"] == "converted_docx_latex":
                import_policy["enable_formula_postprocess"] = False
                import_policy["enable_formula_auto_apply"] = False
                import_policy["enable_formula_detailed_report"] = False
                import_policy["formula_postprocess_mode"] = "convert_only"
                current_app.logger.info("[IMPORT POLICY] converted_docx_latex_forced_skip_formula_postprocess=true")

            apply_mathb_import_policy(
                curriculum_info,
                import_policy,
                filenames=[os.path.basename(f.filename) for f in upload_files if f and f.filename],
                logger=current_app.logger,
            )
            task_id = enqueue_v1_textbook_upload_batch(
                upload_files,
                curriculum_info,
                skip_code_gen=skip_code,
                outline_only=outline_only,
                toc_pages=toc_pages,
                import_policy=import_policy,
            )
            if task_id:
                return redirect(url_for('core.importer_status', task_id=task_id))
        flash('Only PDF or DOCX files are allowed.', 'warning')

    return render_template(
        'textbook_importer.html',
        has_gemini_api_key=has_gemini_api_key,
        ai_settings_url='/admin/ai_prompt_settings'
    )


def background_processing_v2(file_path, task_queue, app_context, curriculum_info):
    """Antigravity V2: converted_docx_latex only, no OCR/PDF/pix2tex."""
    with app_context:
        try:
            from core.textbook_processor_v2 import process_textbook_file_v2

            filename = os.path.basename(file_path)
            task_queue.put(f"INFO: [antigravity] 開始處理 DOCX 題目檔：{filename}")
            result = process_textbook_file_v2(file_path, curriculum_info, task_queue)
            if result.get("success"):
                task_queue.put(
                    "INFO: [antigravity] DOCX 題目匯入完成 "
                    f"inserted={result.get('inserted', 0)} "
                    f"updated={result.get('updated', 0)} "
                    f"total={result.get('total', 0)} "
                    f"blocks={result.get('blocks', 0)} "
                    f"self_assessment={result.get('self_assessment_imported', 0)} "
                    f"skills=0 curriculums=0 "
                    f"needs_review={result.get('needs_review', 0)}"
                )
            else:
                task_queue.put(f"ERROR: [antigravity] DOCX 題目匯入失敗：{result.get('error', 'unknown')}")
        except Exception as exc:
            err_type = type(exc).__name__
            task_queue.put(f"ERROR: [antigravity] {err_type}: {exc}")
            current_app.logger.error(
                f"[antigravity] background_processing_v2 failed: {exc}\n{traceback.format_exc()}"
            )
        finally:
            task_queue.put("END_OF_STREAM")


def background_processing_v2_pdf_outline(
    file_path, task_queue, app_context, curriculum_info, *, toc_pages: int = 5
):
    """Antigravity V2: parse PDF outline and sync SkillCurriculum via V2 pipeline."""
    with app_context:
        try:
            from core.textbook_processor_v2 import process_pdf_outline_v2

            filename = os.path.basename(file_path)
            task_queue.put(
                f"INFO: [antigravity] Starting PDF outline parse with toc_pages={toc_pages}"
            )
            task_queue.put(f"INFO: [antigravity] 開始處理 PDF 大綱檔：{filename}")
            result = process_pdf_outline_v2(
                file_path,
                curriculum_info,
                task_queue,
                toc_pages=toc_pages,
            )
            if result.get("success"):
                task_queue.put(
                    "INFO: [antigravity] PDF 大綱同步完成 "
                    f"sections_created={result.get('sections_created', 0)} "
                    f"sections_updated={result.get('sections_updated', 0)}"
                )
            else:
                task_queue.put(
                    f"ERROR: [antigravity] PDF 大綱同步失敗：{result.get('error', 'unknown')}"
                )
        except Exception as exc:
            err_type = type(exc).__name__
            task_queue.put(f"ERROR: [antigravity] {err_type}: {exc}")
            current_app.logger.error(
                f"[antigravity] background_processing_v2_pdf_outline failed: {exc}\n"
                f"{traceback.format_exc()}"
            )
        finally:
            task_queue.put("END_OF_STREAM")


@core_bp.route('/textbook_importer_v2', methods=['GET', 'POST'])
@login_required
def admin_textbook_importer_v2():
    if not (current_user.is_admin or current_user.role == 'teacher'):
        flash('甈?銝雲', 'error')
        return redirect(url_for('dashboard'))

    api_key, key_source = resolve_gemini_api_key()
    has_gemini_api_key = bool(api_key)
    current_app.logger.info(f"[AI KEY] source={key_source or 'none'}")

    if request.method == 'POST':
        if not has_gemini_api_key:
            flash("Please configure Gemini API Key before importing.", "danger")
            return redirect(url_for('core.admin_textbook_importer_v2'))

        import_mode = str(request.form.get('import_mode', 'docx_problems') or 'docx_problems').strip()
        if import_mode not in ('docx_problems', 'pdf_outline'):
            import_mode = 'docx_problems'

        upload_file = request.files.get('textbook_file') or request.files.get('textbook_docx')
        if not upload_file or not upload_file.filename:
            if import_mode == 'pdf_outline':
                flash('Only PDF files (.pdf) are allowed.', 'warning')
            else:
                flash('Only Word files (.docx) are allowed for LaTeX conversion.', 'warning')
            return redirect(url_for('core.admin_textbook_importer_v2'))

        filename_lower = str(upload_file.filename).lower()
        if import_mode == 'pdf_outline':
            if not filename_lower.endswith('.pdf'):
                flash('Please upload a valid .pdf file.', 'warning')
                return redirect(url_for('core.admin_textbook_importer_v2'))
        elif not filename_lower.endswith('.docx'):
            flash('Please upload a valid .docx file.', 'warning')
            return redirect(url_for('core.admin_textbook_importer_v2'))

        upload_dir = os.path.join(current_app.root_path, 'uploads')
        os.makedirs(upload_dir, exist_ok=True)
        original_filename = str(upload_file.filename or "").strip()
        _, ext = os.path.splitext(original_filename.lower())
        if import_mode == 'pdf_outline':
            if ext != '.pdf':
                if '.pdf' in original_filename.lower():
                    ext = '.pdf'
                else:
                    flash(
                        '錯誤：解析大綱樹模式 (pdf_outline) 必須上傳真實的 PDF 檔案。',
                        'danger',
                    )
                    return redirect(url_for('core.admin_textbook_importer_v2'))
        elif ext != '.docx':
            ext = '.docx'

        saved_filename = f"{uuid.uuid4().hex}{ext}"
        saved_path = os.path.join(upload_dir, saved_filename)
        upload_file.save(saved_path)
        current_app.logger.info(
            f"[UPLOAD_SAVE] import_mode={import_mode!r} ext={ext!r} saved_path={saved_path!r}"
        )

        upload_names = resolve_upload_filenames(original_filename, saved_filename)
        current_app.logger.info(
            f"[UPLOAD_FILENAME] original_filename={upload_names['original_filename']}"
        )
        current_app.logger.info(
            f"[UPLOAD_FILENAME] saved_filename={upload_names['saved_filename']}"
        )
        current_app.logger.info(
            f"[UPLOAD_FILENAME] parse_filename={upload_names['parse_filename']}"
        )

        filename_meta = parse_textbook_filename_metadata(upload_names['parse_filename'])
        section_code = str((filename_meta or {}).get('section_code') or '').strip()
        if str((filename_meta or {}).get('source_scope') or '') == 'chapter_self_assessment':
            section_code = ''

        try:
            grade_val = int(request.form.get('grade', 10))
        except (TypeError, ValueError):
            grade_val = 10

        curriculum_info = {
            'curriculum': request.form.get('curriculum', 'vocational') or 'vocational',
            'publisher': request.form.get('publisher', 'longteng') or 'longteng',
            'grade': grade_val,
            'volume': request.form.get('volume', '數學B1') or '數學B1',
            'section_code': section_code,
            'import_mode': import_mode,
            'original_filename': upload_names['original_filename'],
            'saved_filename': upload_names['saved_filename'],
            'parse_filename': upload_names['parse_filename'],
            'chapter_index': (filename_meta or {}).get('chapter_index'),
            'source_scope': (filename_meta or {}).get('source_scope'),
        }

        task_id = str(uuid.uuid4())
        q = queue.Queue()
        TASK_QUEUES[task_id] = q
        app = current_app._get_current_object()

        if import_mode == 'pdf_outline':
            try:
                toc_pages = int(request.form.get('toc_pages', 5))
            except (TypeError, ValueError):
                toc_pages = 5
            toc_pages = max(1, min(10, toc_pages))
            current_app.logger.info(
                f"[antigravity] import_mode=pdf_outline toc_pages={toc_pages} file={saved_path}"
            )
            threading.Thread(
                target=background_processing_v2_pdf_outline,
                args=(saved_path, q, app.app_context(), curriculum_info),
                kwargs={'toc_pages': toc_pages},
            ).start()
        else:
            apply_mathb_import_policy(
                curriculum_info,
                {},
                filenames=[upload_names['parse_filename']],
                logger=current_app.logger,
            )
            skip_code_gen = request.form.get('skip_code_gen') == 'on'
            if skip_code_gen:
                current_app.logger.info("[antigravity] skip_code_gen=true (V2 蝺楝銝孛?澆憿Ⅳ??)")
            current_app.logger.info(f"[antigravity] import_mode=docx_problems file={saved_path}")
            threading.Thread(
                target=background_processing_v2,
                args=(saved_path, q, app.app_context(), curriculum_info),
            ).start()

        return redirect(
            url_for('core.importer_status', task_id=task_id, import_mode=import_mode)
        )

    return render_template(
        'textbook_importer_v2.html',
        has_gemini_api_key=has_gemini_api_key,
        ai_settings_url='/admin/ai_prompt_settings',
    )


@core_bp.route('/textbook_importer_v3', methods=['GET', 'POST'])
@login_required
def admin_textbook_importer_v3():
    if not (current_user.is_admin or current_user.role == 'teacher'):
        if request.method == 'POST':
            return jsonify({"ok": False, "error": "forbidden", "message": "權限不足"}), 403
        flash('權限不足', 'error')
        return redirect(url_for('dashboard'))

    api_key, key_source = resolve_gemini_api_key()
    has_gemini_api_key = bool(api_key)
    current_app.logger.info(f"[AI KEY] source={key_source or 'none'}")

    if request.method == 'POST':
        scope_values = request.form.getlist('target_source_types')
        scope_raw = ','.join(str(value or '') for value in scope_values).strip()
        target_source_types = None
        if scope_raw:
            target_source_types = {part.strip() for part in scope_raw.split(',') if part.strip()}
            allowed_scoped_types = {
                'textbook_example', 'in_class_practice', 'textbook_exercise',
                'advanced_exercise',
                'self_assessment', 'exam_practice'
            }
            if not target_source_types or not target_source_types.issubset(allowed_scoped_types):
                return jsonify({'ok': False, 'error': 'invalid_target_source_types'}), 400
        elif request.form.get('source_type_scope_present'):
            return jsonify({'ok': False, 'error': 'invalid_target_source_types'}), 400
        legacy_insert_missing_only = target_source_types is not None and str(
            request.form.get('insert_missing_only') or ''
        ).strip().lower() in {'true', '1', 'on', 'yes'}
        import_mode = str(request.form.get('import_mode') or '').strip() or (
            'insert_missing_only' if legacy_insert_missing_only else 'update_existing'
        )
        if import_mode not in {'update_existing', 'insert_missing_only', 'replace_section'}:
            return jsonify({'ok': False, 'error': 'invalid_import_mode'}), 400
        if target_source_types is None and import_mode != 'update_existing':
            return jsonify({'ok': False, 'error': 'import_mode_requires_scope'}), 400
        if import_mode == 'replace_section' and str(request.form.get('replace_confirmed') or '').lower() != 'true':
            return jsonify({'ok': False, 'error': 'replace_confirmation_required'}), 400
        scoped_dry_run = target_source_types is not None and str(
            request.form.get('dry_run', 'true')
        ).strip().lower() not in {'false', '0', 'no'}
        curriculum = normalize_curriculum(request.form.get('curriculum'))
        if curriculum == 'junior_high' or request.form.get('publisher') == 'kangxuan':
            from core.junior_kangxuan_profile import validate_profile
            try:
                validate_profile(curriculum, request.form.get('publisher'), str(request.form.get('volume') or '').strip())
            except ValueError as exc:
                return jsonify({'ok': False, 'error': str(exc)}), 400
            # Only the separate server-owned signed review workflow may
            # request the isolated writer. Never trust uploaded approval JSON.
            if import_mode != 'update_existing' or str(request.form.get('dry_run')).lower() != 'true':
                return jsonify({'ok': False, 'error': 'junior_stage1_preview_only',
                                'message': '康軒國中目前僅能預覽，Stage 1 驗證前不可寫入或替換教材。'}), 409
            scoped_dry_run = True
        if not has_gemini_api_key and curriculum != 'junior_high':
            return jsonify({
                "ok": False,
                "error": "missing_gemini_api_key",
                "message": "請先設定 Gemini API Key 後再匯入教材。",
            }), 400

        curriculum = normalize_curriculum(request.form.get('curriculum'))
        if curriculum == 'general':
            dry_flag = str(request.form.get('dry_run', 'true')).strip().lower()
            if dry_flag not in {'true', 'false'}:
                return jsonify({'ok': False, 'error': 'invalid_general_dry_run_flag'}), 400
            general_preview = dry_flag == 'true'
            docx_files = request.files.getlist('textbook_docx[]') or request.files.getlist('textbook_docx')
            pdf_files = request.files.getlist('textbook_pdf[]') or request.files.getlist('textbook_pdf')
            docx_files = [f for f in docx_files if f and f.filename]
            pdf_files = [f for f in pdf_files if f and f.filename]
            if not docx_files or len(docx_files) != len(pdf_files):
                return jsonify({'ok': False, 'error': 'general_docx_pdf_pair_required'}), 400
            from itsdangerous import URLSafeSerializer, BadSignature
            from core.general_textbook_replacement import inspect_general_pair, backup_sqlite_database
            pdf_by_stem = {general_source_pair_stem(f.filename): f for f in pdf_files}
            if len(pdf_by_stem) != len(pdf_files):
                return jsonify({'ok': False, 'error': 'general_duplicate_source_stem'}), 400
            try:
                previews = [inspect_general_pair(f, pdf_by_stem[general_source_pair_stem(f.filename)],
                                                 str(request.form.get('volume') or '').strip()) for f in docx_files]
            except Exception as exc:
                return jsonify({'ok': False, 'error': 'general_source_preflight_failed', 'message': str(exc)}), 400
            if len({p['chapter'] for p in previews}) != len(previews):
                return jsonify({'ok': False, 'error': 'general_multi_source_same_unit_requires_manual_scope'}), 409
            scopes = []
            for preview in previews:
                rows = TextbookExample.query.filter_by(
                    source_curriculum='general', source_volume=preview['volume'],
                    source_chapter=preview['chapter'],
                ).order_by(TextbookExample.id).all()
                scopes.append({'preview': preview, 'old_ids': [r.id for r in rows]})
            declined = str(request.form.get('general_replacement_declined') or '').lower() == 'true'
            replacing = [] if declined else [s for s in scopes if s['old_ids']]
            if replacing and len(scopes) > 1:
                return jsonify({'ok': False, 'error': 'general_multi_unit_replacement_requires_separate_uploads'}), 409
            serializer = URLSafeSerializer(current_app.secret_key, salt='general-v3-replacement')
            replacement_policy = None
            if replacing:
                item = replacing[0]
                old_rows = TextbookExample.query.filter(TextbookExample.id.in_(item['old_ids'])).all()
                from core.general_textbook_replacement import (
                    validate_replacement_scope, scope_fingerprint, stale_chapter_skill_bindings,
                )
                try:
                    validate_replacement_scope(sorted(old_rows, key=lambda r: r.id),
                                               expected_ids=item['old_ids'], incoming_sha256=item['preview']['docx_sha256'])
                except ValueError as exc:
                    return jsonify({'ok': False, 'error': str(exc)}), 409
                token_data = {'preview': item['preview'], 'old_ids': item['old_ids'], 'dry_run': general_preview,
                              'old_rows_fingerprint': scope_fingerprint(sorted(old_rows, key=lambda r: r.id))}
                supplied = str(request.form.get('general_replacement_token') or '')
                try:
                    confirmed = serializer.loads(supplied) == token_data if supplied else False
                except BadSignature:
                    confirmed = False
                if not confirmed:
                    return jsonify({'ok': False, 'error': 'general_replacement_confirmation_required',
                                    'requires_confirmation': True, 'dry_run': general_preview, 'replacement': {
                                        'curriculum': 'general', 'volume': item['preview']['volume'],
                                        'chapter': item['preview']['chapter'],
                                        'old_count': len(item['old_ids']),
                                        'old_ids': item['old_ids'],
                                        'stale_binding_count': len(stale_chapter_skill_bindings(
                                            db.session, item['preview']['volume'], item['preview']['chapter'])),
                                        'incoming_count': item['preview']['question_count'],
                                    }, 'replacement_token': serializer.dumps(token_data)}), 409
                backend = db.engine.url.get_backend_name()
                if backend != 'sqlite':
                    return jsonify({'ok': False, 'error': 'general_replacement_sqlite_required'}), 409
                replacement_policy = token_data
                if not general_preview:
                    backup_path = Path(current_app.root_path) / 'backups' / f"general_{uuid.uuid4().hex}_pre_replace.db"
                    try:
                        backup_sqlite_database(Path(db.engine.url.database), backup_path)
                    except Exception as exc:
                        return jsonify({'ok': False, 'error': 'general_replacement_backup_failed', 'message': str(exc)}), 500
                    replacement_policy = {**token_data, 'backup_path': str(backup_path)}
            curriculum_info = {
                'curriculum': 'general',
                'publisher': request.form.get('publisher'),
                'grade': request.form.get('grade'),
                'volume': request.form.get('volume'),
            }
            task_id = enqueue_v1_textbook_upload_batch(
                [*docx_files, *pdf_files],
                curriculum_info,
                import_policy={
                    'docx_primary': True,
                    'pdf_optional_enrich': True,
                    'docx_formula_source_mode': 'converted_docx_latex',
                    'formula_postprocess_mode': 'convert_only',
                    'general_replacement': replacement_policy,
                    'general_preview': general_preview,
                    'auto_stage1_review': True,
                },
                track_general_status=True,
            )
            if not task_id:
                return jsonify({
                    'ok': False,
                    'error': 'missing_general_source_files',
                    'message': '至少需要上傳 DOCX 或 PDF 教材檔案。',
                }), 400
            return jsonify({
                'ok': True,
                'task_id': task_id,
                'pipeline_started': True,
                'import_path': 'v1_general',
                'dry_run': general_preview,
                'pipeline': GENERAL_V1_PIPELINE,
                'stream_url': url_for('core.importer_stream', task_id=task_id),
                'status_url': url_for('core.textbook_importer_v3_general_task_status', task_id=task_id),
            }), 200

        docx_files = request.files.getlist('textbook_docx[]')
        if not docx_files or all(not (f and f.filename) for f in docx_files):
            docx_files = request.files.getlist('textbook_docx')
        if import_mode == 'replace_section' and len([f for f in docx_files if f and f.filename]) != 1:
            return jsonify({'ok': False, 'error': 'replace_requires_one_section_pair'}), 400

        pdf_files = request.files.getlist('textbook_pdf[]')
        if not pdf_files or all(not (f and f.filename) for f in pdf_files):
            pdf_files = request.files.getlist('textbook_pdf')

        payload, status_code = upload_textbook_source_batch(
            project_root=Path(current_app.root_path),
            docx_files=docx_files,
            pdf_files=pdf_files,
            curriculum=request.form.get('curriculum'),
            publisher=request.form.get('publisher'),
            grade=request.form.get('grade'),
            volume=request.form.get('volume'),
            overwrite_existing=request.form.get('overwrite_existing'),
        )

        if status_code == 200 and payload.get("ok"):
            pairs = payload.get("pairs") or []
            storage = payload.get("storage") or {}
            batch = payload.get("batch") or {}
            volume_val = str(batch.get("volume") or request.form.get("volume") or "")
            from core.textbook_processor import grade_for_vocational_math_volume

            mapped_grade = grade_for_vocational_math_volume(volume_val)
            if mapped_grade is not None:
                grade_val = mapped_grade
            else:
                try:
                    grade_val = int(batch.get("grade") or request.form.get("grade") or 10)
                except (TypeError, ValueError):
                    grade_val = 10
            task_id = enqueue_v3_batch_pipeline(
                app=current_app._get_current_object(),
                project_root=Path(current_app.root_path),
                pairs=pairs,
                curriculum=str(batch.get("curriculum") or request.form.get("curriculum") or "vocational"),
                volume=volume_val,
                publisher=str(request.form.get("publisher") or "longteng"),
                grade=grade_val,
                allow_phase4=not scoped_dry_run,
                target_source_types=target_source_types,
                import_mode=import_mode,
                storage_meta=storage,
            )
            if curriculum == 'junior_high':
                from core.junior_kangxuan_web_review import actor_id
                state=get_v3_import_task(task_id)
                if state is not None:state["junior_review_owner"]=actor_id(current_user)
            payload["task_id"] = task_id
            payload["pipeline_started"] = True
            payload["status_url"] = url_for("core.textbook_importer_v3_task_status", task_id=task_id)
            payload["stream_url"] = url_for("core.importer_stream", task_id=task_id)

        return jsonify(_admin_v3_json_safe(payload)), status_code

    return render_template(
        'textbook_importer_v3.html',
        has_gemini_api_key=has_gemini_api_key,
        ai_settings_url='/admin/ai_prompt_settings',
        general_source_pair_suffix_pattern=GENERAL_SOURCE_PAIR_SUFFIX_PATTERN,
    )


@core_bp.route('/textbook_importer_v3/general_task/<task_id>', methods=['GET'])
@login_required
def textbook_importer_v3_general_task_status(task_id):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'ok': False, 'error': 'forbidden', 'message': '權限不足'}), 403
    snapshot = get_general_v1_task_snapshot(task_id)
    if snapshot is None:
        return jsonify({'ok': False, 'error': 'task_not_found', 'message': '找不到匯入任務（伺服器可能已重新啟動）'}), 404
    return jsonify(snapshot), 200


@core_bp.route('/textbook_importer_v3/junior_human_review/<task_id>', methods=['GET','POST'])
@login_required
def junior_kangxuan_human_review(task_id):
    from core.junior_kangxuan_fresh_review import draft_page, record_human_review
    try:
        kw=dict(app=current_app._get_current_object(),database_path=db.engine.url.database,user=current_user,task_id=task_id)
        if request.method=="POST":
            result=record_human_review(**kw,token=request.form.get("review_token",""),
                checked=request.form.getlist("checked_anchor"),confirmed=request.form.get("replace_confirmed")=="yes")
            response=current_app.make_response(render_template("junior_kangxuan_review.html",result=result,review=None))
        else:
            response=current_app.make_response(render_template("junior_kangxuan_review.html",result=None,review=draft_page(**kw)))
        response.headers["Cache-Control"]="no-store"
        return response
    except PermissionError as exc:
        return jsonify({"ok":False,"error":str(exc)}),403
    except (ValueError,OSError) as exc:
        return jsonify({"ok":False,"error":str(exc)}),409


@core_bp.route('/textbook_importer_v3/junior_batch_review', methods=['GET','POST'])
@login_required
def junior_kangxuan_batch_review():
    from core.junior_kangxuan_web_review import batch_review_page,approve_batch_review
    try:
        task_ids=request.args.getlist("task")
        kw=dict(app=current_app._get_current_object(),database_path=db.engine.url.database,user=current_user,task_ids=task_ids)
        if request.method=="POST":
            result=approve_batch_review(**kw,token=request.form.get("review_token",""),replace_confirmed=request.form.get("replace_confirmed")=="yes")
            response=current_app.make_response(render_template("junior_kangxuan_batch_review.html",result=result,review=None))
        else:
            response=current_app.make_response(render_template("junior_kangxuan_batch_review.html",review=batch_review_page(**kw),result=None))
        response.headers["Cache-Control"]="no-store"
        return response
    except PermissionError as exc:
        return jsonify({"ok":False,"error":str(exc)}),403
    except (ValueError,OSError) as exc:
        return jsonify({"ok":False,"error":str(exc)}),409


@core_bp.route('/textbook_importer_v3/junior_review/<task_id>', methods=['GET','POST'])
@login_required
def junior_kangxuan_review(task_id):
    from core.junior_kangxuan_web_review import review_page_data,approve_review
    try:
        if not current_user.is_admin:return jsonify({"ok":False,"error":"junior_review_admin_required"}),403
        if request.method=="POST":
            result=approve_review(current_app._get_current_object(),db.engine.url.database,current_user,task_id,
                request.form.get("review_token",""),request.form.getlist("checked_anchor"),request.form.get("replace_confirmed")=="yes")
            response=current_app.make_response(render_template("junior_kangxuan_review.html",result=result,review=None))
        else:
            data=review_page_data(current_app._get_current_object(),db.engine.url.database,current_user,task_id)
            response=current_app.make_response(render_template("junior_kangxuan_review.html",review=data,result=None))
        response.headers["Cache-Control"]="no-store"
        return response
    except PermissionError as exc:
        return jsonify({"ok":False,"error":str(exc)}),403
    except (ValueError,OSError) as exc:
        return jsonify({"ok":False,"error":str(exc)}),409


@core_bp.route('/textbook_importer_v3/task/<task_id>', methods=['GET'])
@login_required
def textbook_importer_v3_task_status(task_id):
    try:
        if not (current_user.is_admin or current_user.role == 'teacher'):
            return jsonify({"ok": False, "error": "forbidden", "message": "權限不足"}), 403

        state = get_v3_import_task(task_id)
        if state is None:
            return jsonify({
                "ok": False,
                "error": "task_not_found",
                "message": "找不到此匯入任務（可能已結束並清除，或尚未建立）。",
                "task_id": task_id,
            }), 404

        junior_owner=state.get("junior_review_owner")
        review_url=None
        if junior_owner is not None:
            from core.junior_kangxuan_web_review import actor_id
            if not junior_owner or junior_owner!=actor_id(current_user):
                return jsonify({"ok":False,"error":"junior_review_task_owner_required"}),403
            if current_user.is_admin and (current_app.config.get("JUNIOR_REVIEWED_REPLACE_SCRATCH_ROOT") or current_app.config.get("JUNIOR_REVIEWED_PRODUCTION_WRITE_ENABLED") is True) and state.get("status")=="success":
                review_url=url_for("core.junior_kangxuan_review",task_id=task_id)
            elif current_user.is_admin and current_app.config.get("JUNIOR_FRESH_HUMAN_REVIEW_ENABLED") is True and state.get("status")=="success":
                review_url=url_for("core.junior_kangxuan_human_review",task_id=task_id)
        result = state.get("result")
        ui_result = None
        if isinstance(result, dict):
            ui_result = result.get("ui_result") or result

        return jsonify(_admin_v3_json_safe({
            "ok": True,
            "task_id": task_id,
            "status": state.get("status"),
            "stages": state.get("stages"),
            "error": state.get("error"),
            "pair_index": state.get("pair_index"),
            "pair_total": state.get("pair_total"),
            "current_pair": state.get("current_pair"),
            "updated_at": state.get("updated_at"),
            "result": ui_result,
            "review_url": review_url,
            "raw_result": result if junior_owner is None and isinstance(result, dict) and "pairs" in result else None,
        })), 200
    except Exception as exc:
        current_app.logger.exception(
            "[textbook_importer_v3_task_status] failed: task_id=%s", task_id
        )
        return jsonify({
            "status": "error",
            "error": "讀取匯入進度失敗",
            "details": (
                f"{type(exc).__name__}: {exc}"
                if current_app.config.get("DEBUG")
                else "匯入進度資料處理時發生錯誤，請洽管理員。"
            ),
        }), 500


@core_bp.route('/admin/textbook_catalog_v3', methods=['GET', 'POST'])
@login_required
def admin_textbook_catalog_v3():
    if not (current_user.is_admin or current_user.role == 'teacher'):
        if request.method == 'POST':
            return jsonify({"ok": False, "error": "forbidden", "message": "權限不足"}), 403
        flash('權限不足', 'error')
        return redirect(url_for('dashboard'))

    api_key, key_source = resolve_gemini_api_key()
    has_gemini_api_key = bool(api_key)
    if request.method == 'POST':
        local_junior_catalog = request.form.get('curriculum') == 'junior_high'
        if request.form.get('action') == 'confirm' and not has_gemini_api_key:
            from core.textbook_catalog_v3 import decode_preview_token
            try:
                local_junior_catalog = decode_preview_token(str(request.form.get('preview_token') or '')).get('curriculum') == 'junior_high'
            except ValueError:
                local_junior_catalog = False
        if not has_gemini_api_key and not local_junior_catalog:
            return jsonify({
                "ok": False,
                "error": "missing_gemini_api_key",
                "message": "請先設定 Gemini API Key 後再建立目錄結構。",
            }), 400

        try:
            from core.textbook_catalog_v3 import (
                import_catalog_from_pdf_v3,
                import_catalog_from_pdf_v2_text,
                apply_catalog_from_token,
            )

            action = str(request.form.get('action') or 'preview').strip()

            # ── CONFIRM action: token only, no PDF required ──
            if action == 'confirm':
                preview_token = str(request.form.get('preview_token') or '').strip()
                if not preview_token:
                    return jsonify({
                        "ok": False,
                        "error": "missing_preview_token",
                        "message": "預覽資料已失效，請重新解析目錄。",
                    }), 400
                try:
                    result = apply_catalog_from_token(preview_token, commit=True)
                except ValueError as exc:
                    return jsonify({
                        "ok": False,
                        "error": "invalid_preview_token",
                        "message": str(exc),
                    }), 400
                return jsonify(_admin_v3_json_safe(result)), 200

            # ── PREVIEW action: PDF required ──
            pdf_file = request.files.get('catalog_pdf')
            if not pdf_file or not pdf_file.filename:
                return jsonify({
                    "ok": False,
                    "error": "missing_catalog_pdf",
                    "message": "請上傳整冊目錄 PDF。",
                }), 400

            filename = secure_filename(pdf_file.filename)
            upload_dir = Path(current_app.root_path) / 'instance' / 'catalog_uploads'
            upload_dir.mkdir(parents=True, exist_ok=True)
            saved_path = upload_dir / f"{uuid.uuid4().hex}_{filename}"
            try:
                pdf_file.save(str(saved_path))
            except Exception as exc:
                current_app.logger.exception("[admin_textbook_catalog_v3] save pdf failed")
                return jsonify({
                    "ok": False,
                    "error": "pdf_save_failed",
                    "message": f"無法儲存 PDF：{exc}",
                }), 500

            volume = str(request.form.get('volume') or '').strip()
            if not volume:
                return jsonify({
                    "ok": False,
                    "error": "missing_volume",
                    "message": "請輸入冊別。",
                }), 400

            grade_raw = request.form.get('grade', type=str) or ''
            grade = None
            if grade_raw.strip():
                try:
                    grade = int(grade_raw.strip())
                except (TypeError, ValueError):
                    return jsonify({
                        "ok": False,
                        "error": "invalid_grade",
                        "message": "年級必須為整數。",
                    }), 400

            parse_mode = str(request.form.get('parse_mode') or 'v2_text').strip()
            curriculum = str(request.form.get('curriculum') or 'vocational').strip()

            if parse_mode == 'vision':
                result = import_catalog_from_pdf_v3(
                    str(saved_path),
                    curriculum=curriculum,
                    volume=volume,
                    grade=grade,
                    dry_run=True,
                    commit=False,
                    max_pages=5,
                )
            else:
                # default: v2_text — uses V2 PDF text extraction + Gemini text model
                result = import_catalog_from_pdf_v2_text(
                    str(saved_path),
                    curriculum=curriculum,
                    volume=volume,
                    grade=grade,
                    dry_run=True,
                    commit=False,
                    max_pages=5,
                )
            return jsonify(_admin_v3_json_safe(result)), 200
        except Exception as exc:
            _path = locals().get('saved_path', '<no-pdf>')
            current_app.logger.exception(
                "[admin_textbook_catalog_v3] import failed: path=%s", _path
            )
            return jsonify({
                "ok": False,
                "error": "catalog_import_failed",
                "message": "建立目錄結構失敗。",
                "details": str(exc) if current_app.config.get("DEBUG") else None,
            }), 500

    return render_template(
        'textbook_catalog_v3.html',
        has_gemini_api_key=has_gemini_api_key,
        ai_settings_url='/admin/ai_prompt_settings',
    )


@core_bp.route('/importer/status/<task_id>')
@login_required
def importer_status(task_id):
    if task_id not in TASK_QUEUES:
        flash('Import completed with warnings. Please review logs.', 'warning')
        return redirect(url_for('core.admin_textbook_importer'))
    import_mode = str(request.args.get('import_mode', 'docx_problems') or 'docx_problems').strip()
    if import_mode not in ('docx_problems', 'pdf_outline'):
        import_mode = 'docx_problems'
    return render_template(
        'importer_status.html',
        task_id=task_id,
        import_mode=import_mode,
    )

@core_bp.route('/importer/stream/<task_id>')
@login_required
def importer_stream(task_id):
    state=get_v3_import_task(task_id)
    if state and state.get("junior_review_owner") is not None:
        from core.junior_kangxuan_web_review import actor_id
        if not state.get("junior_review_owner") or state["junior_review_owner"]!=actor_id(current_user):
            return jsonify({"ok":False,"error":"junior_review_task_owner_required"}),403
    def event_stream():
        q = TASK_QUEUES.get(task_id)
        if not q:
            yield _format_sse_data("END_OF_STREAM")
            return
        while True:
            msg = q.get()
            normalized = _coerce_progress_message(msg)
            yield _format_sse_data(normalized)
            if normalized == "END_OF_STREAM":
                TASK_QUEUES.pop(task_id, None)
                break
    return Response(
        stream_with_context(event_stream()),
        content_type="text/event-stream; charset=utf-8",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )

# ==========================================
# Database Maintenance (??????
# ==========================================

@core_bp.route('/db_maintenance', methods=['GET', 'POST'])
@login_required
def db_maintenance():
    from core.guest_demo import is_guest_demo
    def sanitize_dataframe_for_excel(df):
        if df is None:
            return pd.DataFrame()

        # ??NaN/NaT ?改????????頦??綽??殉??????剜??
        df = df.copy()
        df = df.where(pd.notnull(df), "")

        # object ????改?????選????int/float/bool ????賹?
        for col in df.columns:
            if str(df[col].dtype) == "object":
                df[col] = df[col].apply(lambda x: "" if x is None else str(x))

        return df

    def safe_sheet_name(name):
        name = str(name)
        name = re.sub(r'[\[\]\:\*\?\/\\]', '_', name)
        return name[:31]

    if not (current_user.is_admin or current_user.role == "teacher"):
        return redirect(url_for('dashboard'))

    core_scope_form_state = _core_scope_form_state({"scope_mode": "all"})
    core_scope_options = _collect_core_scope_options()
    last_op = "" if is_guest_demo() else str(session.get("last_db_maintenance_op") or "").strip().lower()
    import_job_id = None if is_guest_demo() else session.get("last_import_job_id")
    import_job_payload = get_large_result_from_server_store(import_job_id, kind="import") if import_job_id else None
    import_result_missing = bool(import_job_id and import_job_payload is None and last_op == "import")
    import_summary = None
    if import_job_payload:
        stored_result = import_job_payload.get("result", {})
        import_summary = summarize_import_result(stored_result)
    # Only surface import status as "current operation" when the latest op was import.
    show_import_as_current = bool(last_op == "import" and (import_summary or import_result_missing))
    recent_import_jobs = [] if is_guest_demo() else list_recent_import_jobs(limit=10)

    if request.method == 'POST':
        action = request.form.get('action')
        table_name = request.form.get('table_name')
        mode = str(request.form.get('mode', 'core')).strip().lower()
        if mode not in ('core', 'full'):
            mode = 'core'
        core_scope_filters = _normalize_core_scope_filters(request.form)
        core_scope_form_state = _core_scope_form_state(core_scope_filters)
        core_scope_options = _collect_core_scope_options(
            {
                "curriculum": core_scope_filters.get("curriculum", ""),
                "grade": str(core_scope_filters.get("grade")) if core_scope_filters.get("grade") is not None else "",
                "volume": core_scope_filters.get("volume", ""),
                "chapter": core_scope_filters.get("chapter", ""),
            }
        )
        confirm_full_clear = str(request.form.get('confirm_full_clear', '')).strip()
        core_clear_confirm = str(request.form.get('core_clear_confirm', '')).strip()

        if action == 'export_db':
            inspector = inspect(db.engine)
            detected_tables = inspector.get_table_names()
            core_export_tables = get_core_table_names(include="export")
            current_app.logger.info(f"INFO: CORE_TABLES_EXPORT = {list(core_export_tables)}")
            if mode == 'core':
                export_tables = list(core_export_tables)
            else:
                export_tables = list(dict.fromkeys(core_export_tables + detected_tables))

            source_counts = collect_source_counts(db.engine, export_tables)
            source_database_name = Path(str(db.engine.url.database or "kumon_math.db")).name

            frames = {}
            for table in export_tables:
                try:
                    try:
                        df = pd.read_sql_table(table, db.engine)
                    except Exception:
                        try:
                            df = pd.read_sql_query(f"SELECT * FROM {table}", db.engine)
                        except Exception:
                            df = pd.DataFrame()
                            current_app.logger.warning(f"Export empty fallback sheet: {table}")
                    df = ensure_dataframe_columns(table, df, db.engine)
                    df = sanitize_dataframe_for_excel(df)
                    if table == "system_settings" and "key" in df.columns:
                        from core.secret_policy import is_secret_setting_key, redact_system_settings_records
                        secret_rows = df["key"].map(is_secret_setting_key)
                        if bool(secret_rows.any()):
                            df = pd.DataFrame(redact_system_settings_records(df.to_dict("records")), columns=df.columns)
                            current_app.logger.info("INFO: redacted environment-managed secret settings from export")
                    frames[table] = df
                    current_app.logger.info(f"INFO: exporting {mode} table {table} ({len(df)} rows)")
                except Exception:
                    current_app.logger.exception(f"Export failed for table {table}")
                    if mode == 'core':
                        frames[table] = ensure_dataframe_columns(table, pd.DataFrame(), db.engine)
                        current_app.logger.warning(f"INFO: core export fallback to empty sheet {table}")

            if mode == "core":
                from core.data_importer import ensure_core_export_dataframes
                for note in ensure_core_export_dataframes(frames):
                    current_app.logger.info(note)

            try:
                payload, export_summary = build_and_validate_export(
                    mode=mode,
                    engine=db.engine,
                    frames=frames,
                    expected_tables=export_tables,
                    source_counts=source_counts,
                    source_database_name=source_database_name,
                    logger=current_app.logger,
                )
            except ExportValidationError as exc:
                current_app.logger.error("Export validation failed: %s report=%s", exc, exc.report)
                flash(f"備份失敗：{exc}", "danger")
                return redirect(url_for('core.db_maintenance'))

            session["last_db_maintenance_op"] = "export"
            sanitization = export_summary.get("sanitization", {})
            if sanitization.get("sanitized_cells"):
                current_app.logger.warning(
                    "INFO: export sanitization cells=%s latex_repairs=%s escaped_chars=%s details=%s",
                    sanitization.get("sanitized_cells"),
                    sanitization.get("repaired_latex_cells"),
                    sanitization.get("removed_or_escaped_chars"),
                    sanitization.get("cells"),
                )
            completion_message = (
                "備份完成："
                f"{export_summary.get('table_count', len(export_tables))} 張資料表，"
                f"共 {int(export_summary.get('total_rows', 0)):,} 筆資料，"
                + (
                    f"已清理 {int(sanitization.get('sanitized_cells', 0))} 個文字儲存格，"
                    if sanitization.get("sanitized_cells") else ""
                )
                + "完整性驗證通過 ✓"
            )
            flash(completion_message, "success")
            output = io.BytesIO(payload)
            return send_file(
                output,
                download_name=f"kumon_math_backup_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                as_attachment=True,
            )

        elif action == 'clear_all_data':
            inspector = inspect(db.engine)
            all_tables = inspector.get_table_names()
            if mode == 'full':
                if confirm_full_clear != FULL_CONFIRM_TOKEN:
                    flash('Full clear requires confirmation token YES_DELETE_ALL.', 'danger')
                    return redirect(url_for('core.db_maintenance'))
                try:
                    full_clear_result = _run_full_clear(execute=True, table_names=all_tables)
                except Exception:
                    current_app.logger.exception("Full clear failed")
                    full_clear_result = {
                        "failed_tables": [("full_clear", traceback.format_exc())],
                        "cleared_table_count": 0,
                        "counts": {},
                        "planned_tables": [],
                        "gencode_component_tracker": 0,
                    }

                failed_tables = full_clear_result.get("failed_tables", [])
                if failed_tables:
                    job_id = put_large_result_in_server_store(
                        {
                            "action": "clear_all_data",
                            "mode": "full",
                            "failed_tables": failed_tables,
                            "cleared_table_count": full_clear_result.get("cleared_table_count", 0),
                            "counts": full_clear_result.get("counts", {}),
                            "planned_tables": full_clear_result.get("planned_tables", []),
                        },
                        kind="maintenance",
                    )
                    session["last_db_maintenance_job_id"] = job_id
                    safe_flash_message(
                        f"full clear partially failed: {len(failed_tables)} table(s). See maintenance job {job_id}.",
                        "danger",
                    )
                else:
                    flash(
                        "Full clear completed: "
                        f"tables={full_clear_result.get('cleared_table_count', 0)}, "
                        f"gencode_component_tracker={full_clear_result.get('gencode_component_tracker', 0)}",
                        "warning",
                    )
            else:
                if core_scope_filters.get("scope_mode") == "filtered" and not _core_scope_has_any_filter(core_scope_filters):
                    flash(
                        "filtered 模式未選擇任何範圍，已取消清除",
                        "danger",
                    )
                    return render_template(
                        'db_maintenance.html',
                        tables=sorted(inspector.get_table_names()),
                        core_scope_options=core_scope_options,
                        core_scope_form_state=core_scope_form_state,
                        core_scope_summary_text=_core_scope_summary(core_scope_filters),
                        core_clear_confirm_token=CORE_CLEAR_CONFIRM_TOKEN,
                    )
                if core_scope_filters.get("scope_mode") == "filtered":
                    deleted = _clear_core_textbook_data(core_scope_filters)
                    all_clean = True
                    if all_clean:
                        flash(
                            "教材 core 清除完成："
                            f"{_core_scope_summary(core_scope_filters)}, "
                            f"gencode_component_tracker={deleted.get('gencode_component_tracker', deleted.get('deleted_gencode_component_tracker', 0))}, "
                            f"preserved_outline_curriculum={deleted.get('preserved_outline_curriculum', 0)}",
                            "success",
                        )
                else:
                    # scope_mode == all: require DELETE_CORE, wipe accounts + Math-B core
                    if core_clear_confirm != CORE_CLEAR_CONFIRM_TOKEN:
                        flash(f"請輸入確認字串 {CORE_CLEAR_CONFIRM_TOKEN} 才能執行清除。", "danger")
                        return render_template(
                            'db_maintenance.html',
                            tables=sorted(inspector.get_table_names()),
                            core_scope_options=core_scope_options,
                            core_scope_form_state=core_scope_form_state,
                            core_scope_summary_text=_core_scope_summary(core_scope_filters),
                            core_clear_confirm_token=CORE_CLEAR_CONFIRM_TOKEN,
                        )
                    try:
                        result = _hard_clear_core_data(execute=True)
                    except Exception:
                        current_app.logger.exception("DELETE_CORE hard clear failed")
                        flash("DELETE_CORE 清除失敗，請查看伺服器日誌。", "danger")
                        return redirect(url_for('core.db_maintenance'))
                    deleted = _ensure_textbook_report_counts(result.get("deleted", {}))
                    remaining = _core_textbook_remaining_check()
                    all_clean = all(int(v or 0) == 0 for v in remaining.values())
                    success_msg = (
                        "DELETE_CORE 完成：已刪除全部國中、普通高中及高職教材資料，"
                        "並刪除所有學生帳號、班級、班級成員與學生學習紀錄；"
                        "管理員、教師帳號與 system_settings 已保留；prompt_templates 已清除，可由核心備份還原。"
                        f" students_deleted={deleted.get('users', 0)},"
                        f" classes={deleted.get('classes', 0)},"
                        f" class_students={deleted.get('class_students', 0)},"
                        f" progress={deleted.get('progress', 0)},"
                        f" quiz_attempts={deleted.get('quiz_attempts', 0)},"
                        f" {_format_core_deleted_counts(deleted)}。"
                    )
                    if not all_clean:
                        flash(
                            f"DELETE_CORE 已執行但教材仍有殘留：{remaining}。"
                            " 學生帳號／班級／學習紀錄已依規則清除；管理員與教師帳號保留。"
                            f" 已刪除教材筆數：{_format_core_deleted_counts(deleted)}。",
                            "warning",
                        )
                    else:
                        flash(success_msg, "success")
                    session["last_db_maintenance_op"] = "clear"
                    flash(
                        "教材 core 清除完成："
                        f"{_core_scope_summary(core_scope_filters)}, "
                        f"{_format_core_deleted_counts(deleted)}",
                        "success",
                    )
        elif action == 'preview_core_clear':
            if mode == "full":
                full_preview = _run_full_clear(
                    execute=False,
                    table_names=inspect(db.engine).get_table_names(),
                )
                flash(
                    "Full clear preview: "
                    f"tables={len(full_preview.get('planned_tables', []))}, "
                    f"gencode_component_tracker={full_preview.get('gencode_component_tracker', 0)}",
                    "warning",
                )
                return render_template(
                    'db_maintenance.html',
                    tables=sorted(inspect(db.engine).get_table_names()),
                    core_scope_options=core_scope_options,
                    core_scope_form_state=core_scope_form_state,
                    core_scope_summary_text=_core_scope_summary(core_scope_filters),
                    core_preview_stats=full_preview.get("counts", {}),
                    core_clear_confirm_token=CORE_CLEAR_CONFIRM_TOKEN,
                )
            if False and core_scope_filters.get("scope_mode") != "all":
                flash("高職數學 B 硬清除預覽僅支援『全部教材資料』範圍。", "warning")
                return render_template(
                    'db_maintenance.html',
                    tables=sorted(inspect(db.engine).get_table_names()),
                    core_scope_options=core_scope_options,
                    core_scope_form_state=core_scope_form_state,
                    core_scope_summary_text=_core_scope_summary(core_scope_filters),
                    core_clear_confirm_token=CORE_CLEAR_CONFIRM_TOKEN,
                )
            if core_scope_filters.get("scope_mode") == "filtered" and not _core_scope_has_any_filter(core_scope_filters):
                flash(
                    "filtered 模式未選擇任何範圍，已取消預覽",
                    "warning",
                )
                return render_template(
                    'db_maintenance.html',
                    tables=sorted(inspect(db.engine).get_table_names()),
                    core_scope_options=core_scope_options,
                    core_scope_form_state=core_scope_form_state,
                    core_scope_summary_text=_core_scope_summary(core_scope_filters),
                    core_clear_confirm_token=CORE_CLEAR_CONFIRM_TOKEN,
                )
            if core_scope_filters.get("scope_mode") == "filtered":
                deleted = _preview_core_textbook_data(core_scope_filters)
                all_clean_before = False
                flash(
                    (
                        "教材篩選清除預覽："
                        f"gencode_component_tracker={deleted.get('gencode_component_tracker', deleted.get('deleted_gencode_component_tracker', 0))}, "
                        f"textbook_examples={deleted.get('textbook_examples', deleted.get('deleted_textbook_examples', 0))}, "
                        f"skills_info={deleted.get('skills_info', 0)}, "
                        f"skill_curriculum={deleted.get('skill_curriculum', 0)}"
                    ),
                    "warning",
                )
            else:
                result = _hard_clear_core_data(execute=False)
                deleted = _ensure_textbook_report_counts(result.get("deleted", {}))
                remaining = _core_textbook_remaining_check()
                all_clean_before = all(int(v or 0) == 0 for v in remaining.values())
                flash(
                    (
                        "DELETE_CORE 預覽（刪全部教材＋學生帳號／班級／學生學習紀錄＋prompt_templates；保留 admin／teacher／system_settings）："
                        f"users(student)={deleted.get('users', 0)}, "
                        f"classes={deleted.get('classes', 0)}, "
                        f"class_students={deleted.get('class_students', 0)}, "
                        f"prompt_templates={deleted.get('prompt_templates', 0)}, "
                        f"progress={deleted.get('progress', 0)}, "
                        f"quiz_attempts={deleted.get('quiz_attempts', 0)}, "
                        f"student_abilities={deleted.get('student_abilities', 0)}, "
                        f"mistake_logs={deleted.get('mistake_logs', 0)}, "
                        f"adaptive_learning_logs={deleted.get('adaptive_learning_logs', 0)}, "
                        f"{_format_core_deleted_counts(deleted)}, "
                        f"all_clean_before={str(all_clean_before).lower()}"
                    ),
                    "warning",
                )
            return render_template(
                'db_maintenance.html',
                tables=sorted(inspect(db.engine).get_table_names()),
                core_scope_options=core_scope_options,
                core_scope_form_state=core_scope_form_state,
                core_scope_summary_text=_core_scope_summary(core_scope_filters),
                core_preview_stats=deleted,
                core_clear_confirm_token=CORE_CLEAR_CONFIRM_TOKEN,
            )

        elif action == 'batch_import_folder':
            files = request.files.getlist('files')
            success_count, error_count = 0, 0
            for file in files:
                if file and file.filename.endswith(('.csv', '.xlsx', '.xls')):
                    try:
                        df = pd.read_csv(file) if file.filename.endswith('.csv') else pd.read_excel(file)
                        df.columns = [str(c).lower().strip() for c in df.columns]
                        for _, row in df.iterrows():
                            if pd.isna(row.get('skill_id')): continue
                            item = SkillCurriculum(
                                curriculum=row.get('curriculum', 'general'),
                                grade=int(row.get('grade', 10)),
                                volume=row.get('volume', ''),
                                chapter=row.get('chapter', ''),
                                section=row.get('section', ''),
                                skill_id=str(row['skill_id']).strip(),
                                display_order=int(row.get('display_order', 0)) if 'display_order' in row else 0,
                                difficulty_level=int(row.get('difficulty_level', 1)) if 'difficulty_level' in row else 1
                            )
                            db.session.add(item)
                        success_count += 1
                    except: error_count += 1
            db.session.commit()
            flash(f'Batch import completed. success={success_count}, error={error_count}', 'success')
        
        elif table_name and action == 'clear_data':
             try:
                 db.session.execute(text(f"DELETE FROM {table_name}"))
                 db.session.commit()
                 flash(f'Table {table_name} cleared.', 'success')
             except Exception as e:
                 db.session.rollback()
                 flash(f'??芰?: {e}', 'danger')

        return redirect(url_for('core.db_maintenance'))

    return render_template(
        'db_maintenance.html',
        tables=sorted(inspect(db.engine).get_table_names()),
        core_scope_options=core_scope_options,
        core_scope_form_state=core_scope_form_state,
        core_scope_summary_text=_core_scope_summary(_normalize_core_scope_filters(core_scope_form_state)),
        last_import_job_id=import_job_id,
        last_import_summary=import_summary if show_import_as_current else None,
        import_result_missing=import_result_missing if show_import_as_current else False,
        show_import_as_current=show_import_as_current,
        last_db_maintenance_op=last_op,
        recent_import_jobs=recent_import_jobs,
        core_clear_confirm_token=CORE_CLEAR_CONFIRM_TOKEN,
    )


@core_bp.route('/db_maintenance/core_scope_options', methods=['GET'])
@login_required
def db_maintenance_core_scope_options():
    if not (current_user.is_admin or current_user.role == "teacher"):
        return jsonify({"error": "forbidden"}), 403
    filters = {
        "curriculum": request.args.get("curriculum", ""),
        "grade": request.args.get("grade", ""),
        "volume": request.args.get("volume", ""),
        "chapter": request.args.get("chapter", ""),
    }
    return jsonify(_collect_core_scope_options(filters))


def _flash_import_status(summary, job_id):
    status = (summary or {}).get("status") or (summary or {}).get("final_status") or "failed"
    imported_rows = int((summary or {}).get("imported_rows", 0) or 0)
    failed_rows = int((summary or {}).get("failed_rows", 0) or 0)
    warning_count = int((summary or {}).get("warning_count", 0) or 0)
    if status == "completed":
        safe_flash_message(
            f"Import completed successfully. imported={imported_rows}, failed={failed_rows}. See job {job_id}.",
            "success",
        )
    elif status == "completed_with_warnings":
        safe_flash_message(
            f"Import completed with warnings. imported={imported_rows}, failed={failed_rows}, warnings={warning_count}. See job {job_id}.",
            "warning",
        )
    else:
        safe_flash_message(
            f"Import failed. failed={failed_rows}. See job {job_id}.",
            "danger",
        )


@core_bp.route('/admin/maintenance/clear_vocational_math_core', methods=['POST'])
@login_required
def clear_vocational_math_core():
    if not _is_admin_or_teacher():
        return jsonify({"ok": False, "error": "forbidden"}), 403

    payload = request.get_json(silent=True) or request.form
    mode = str((payload or {}).get("mode", "dry_run")).strip().lower()
    if mode not in ("dry_run", "execute"):
        mode = "dry_run"

    confirm_token = str((payload or {}).get("confirm_token", "") or "").strip()
    if mode == "execute" and confirm_token != VOCATIONAL_MATH_B_CONFIRM_TOKEN:
        return jsonify(
            {
                "ok": False,
                "mode": mode,
                "error": "invalid_confirm_token",
                "required_confirm_token": VOCATIONAL_MATH_B_CONFIRM_TOKEN,
            }
        ), 400

    cleanup_result = _hard_clear_vocational_math_b_scoped(execute=(mode == "execute"))
    remaining = _vocational_math_b_remaining_check()
    all_clean = all(int(v or 0) == 0 for v in remaining.values())
    return jsonify(
        {
            "ok": True,
            "mode": mode,
            "deleted": cleanup_result["deleted"],
            "remaining_check": remaining,
            "planned_tables": cleanup_result["plan"],
            "missing_columns": cleanup_result["missing_columns"],
            "confirm_token_required": VOCATIONAL_MATH_B_CONFIRM_TOKEN,
            "all_clean": all_clean,
        }
    )


@core_bp.route('/admin/maintenance/verify_vocational_math_clean', methods=['GET'])
@login_required
def verify_vocational_math_clean():
    if not _is_admin_or_teacher():
        return jsonify({"ok": False, "error": "forbidden"}), 403
    checks = _vocational_math_b_remaining_check()
    return jsonify(
        {
            "ok": True,
            "all_zero": all(int(v or 0) == 0 for v in checks.values()),
            "remaining_check": checks,
        }
    )

@core_bp.route('/upload_db', methods=['POST'])
@login_required
def upload_db():
    if not (current_user.is_admin or current_user.role == 'teacher'):
        flash('Permission denied', 'danger')
        return redirect(url_for('core.db_maintenance'))

    if 'file' not in request.files:
        flash('????澗??', 'danger')
        return redirect(url_for('core.db_maintenance'))
    
    file = request.files['file']
    if file.filename == '':
        flash('Please select a file to upload.', 'danger')
        return redirect(url_for('core.db_maintenance'))
    
    if file and (file.filename.endswith('.xlsx')):
        filename = secure_filename(file.filename)
        filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
        file.save(filepath)
        mode = str(request.form.get('mode', 'core')).strip().lower()
        if mode not in ('core', 'full'):
            mode = 'core'
        confirm_full_clear = str(request.form.get('confirm_full_clear', '')).strip()
        
        try:
            success, message = import_excel_to_db(
                filepath,
                mode=mode,
                confirm_full_clear=confirm_full_clear
            )
            summary = summarize_import_result((success, message))
            job_id = put_large_result_in_server_store(
                {
                    "route": "upload_db",
                    "filename": filename,
                    "mode": mode,
                    "success": success,
                    "message": message,
                    "summary": summary,
                },
                kind="import",
            )
            session["last_import_job_id"] = job_id
            session["last_db_maintenance_op"] = "import"
            _flash_import_status(summary, job_id)
        except Exception as e:
            job_id = put_large_result_in_server_store(
                {
                    "route": "upload_db",
                    "filename": filename,
                    "mode": mode,
                    "success": False,
                    "error": str(e),
                    "traceback": traceback.format_exc(),
                    "summary": summarize_import_result((False, str(e))),
                },
                kind="import",
            )
            session["last_import_job_id"] = job_id
            session["last_db_maintenance_op"] = "import"
            safe_flash_message(f"Import failed. See job {job_id}.", 'danger')
            
        if os.path.exists(filepath):
            os.remove(filepath)
            
        return redirect(url_for('core.db_maintenance'))
    else:
        flash('?瞉???芰?????蹌?.xlsx', 'danger')
        return redirect(url_for('core.db_maintenance'))

@core_bp.route('/admin/import_textbook_examples', methods=['POST'])
@login_required
def import_textbook_examples():
    if not (current_user.is_admin or current_user.role == "teacher"):
        flash('Permission denied', 'danger')
        return redirect(url_for('core.db_maintenance'))
    
    if 'file' not in request.files: return redirect(url_for('core.db_maintenance'))
    file = request.files['file']
    if file.filename == '': return redirect(url_for('core.db_maintenance'))
        
    if file:
        try:
            filename = secure_filename(file.filename)
            upload_dir = os.path.join(current_app.root_path, 'uploads')
            if not os.path.exists(upload_dir): os.makedirs(upload_dir)
            filepath = os.path.join(upload_dir, filename)
            file.save(filepath)
            mode = str(request.form.get('mode', 'core')).strip().lower()
            if mode not in ('core', 'full'):
                mode = 'core'
            confirm_full_clear = str(request.form.get('confirm_full_clear', '')).strip()
            success, message = import_excel_to_db(
                filepath,
                mode=mode,
                confirm_full_clear=confirm_full_clear
            )
            if os.path.exists(filepath): os.remove(filepath)

            summary = summarize_import_result((success, message))
            job_id = put_large_result_in_server_store(
                {
                    "route": "import_textbook_examples",
                    "filename": filename,
                    "mode": mode,
                    "success": success,
                    "message": message,
                    "summary": summary,
                },
                kind="import",
            )
            session["last_import_job_id"] = job_id
            session["last_db_maintenance_op"] = "import"
            _flash_import_status(summary, job_id)
        except Exception as e:
            job_id = put_large_result_in_server_store(
                {
                    "route": "import_textbook_examples",
                    "filename": secure_filename(file.filename) if file and file.filename else "",
                    "success": False,
                    "error": str(e),
                    "traceback": traceback.format_exc(),
                    "summary": summarize_import_result((False, str(e))),
                },
                kind="import",
            )
            session["last_import_job_id"] = job_id
            session["last_db_maintenance_op"] = "import"
            safe_flash_message(f"Import failed. See job {job_id}.", 'error')
            
    return redirect(url_for('core.db_maintenance'))

@core_bp.route('/curriculum', methods=['GET', 'POST'])
@login_required
def admin_curriculum():
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        try:
            new_curr = SkillCurriculum(
                skill_id=request.form.get('skill_id'),
                curriculum=normalize_curriculum(request.form.get('curriculum')),
                grade=int(request.form.get('grade')) if request.form.get('grade') else 0,
                volume=request.form.get('volume'),
                chapter=request.form.get('chapter'),
                section=request.form.get('section'),
                paragraph=request.form.get('paragraph'),
                difficulty_level=int(request.form.get('difficulty_level', 1)),
                display_order=int(request.form.get('display_order', 0))
            )
            db.session.add(new_curr)
            db.session.commit()
            flash('新增成功', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'新增失敗: {str(e)}', 'error')
        return redirect(url_for('core.admin_curriculum'))

    selected, filters_data = handle_curriculum_filters(request)
    
    query = SkillCurriculum.query.join(SkillInfo)
    if selected['f_curriculum'] != 'all': 
        aliases = get_curriculum_aliases(selected['f_curriculum'])
        query = query.filter(SkillCurriculum.curriculum.in_(aliases))
    
    if selected['f_grade'] != 'all' and str(selected['f_grade']).isdigit():
        query = query.filter(SkillCurriculum.grade == int(selected['f_grade']))
        
    if selected['f_volume'] != 'all':
        query = query.filter(SkillCurriculum.volume == selected['f_volume'])

    if selected['f_chapter'] != 'all':
        query = query.filter(SkillCurriculum.chapter == selected['f_chapter'])

    if selected['f_section'] != 'all':
        query = query.filter(SkillCurriculum.section == selected['f_section'])

    items = query.order_by(SkillCurriculum.grade, SkillCurriculum.volume, SkillCurriculum.display_order).limit(200).all()

    # Build curriculum_map with Chinese labels
    curriculum_map = {}
    for opt in get_curriculum_options():
        curriculum_map[opt['key']] = opt['label']
        for alias in opt['aliases']:
            curriculum_map[alias] = opt['label']
            
    # Include all distinct values from DB
    distinct_currs = [r[0] for r in db.session.query(distinct(SkillCurriculum.curriculum)).all()]
    for c in distinct_currs:
        if c not in curriculum_map:
            curriculum_map[c] = get_curriculum_label(c)

    grade_map = {str(g): str(g) for g in filters_data['grades']}

    return render_template('admin_curriculum.html', 
                           items=items,
                           filters=filters_data,
                           selected_filters=selected,
                           curriculum_map=curriculum_map,
                           grade_map=grade_map,
                           skills=_scoped_skill_query(SkillInfo.query).all())

@core_bp.route('/curriculum/edit/<int:id>', methods=['POST'])
@login_required
def admin_edit_curriculum(id):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'success': False}), 403
    try:
        curr = SkillCurriculum.query.get_or_404(id)
        curr.curriculum = normalize_curriculum(request.form.get('curriculum'))
        curr.grade = request.form.get('grade')
        curr.volume = request.form.get('volume')
        curr.chapter = request.form.get('chapter')
        curr.section = request.form.get('section')
        curr.skill_id = request.form.get('skill_id')
        curr.display_order = request.form.get('display_order')
        curr.difficulty_level = request.form.get('difficulty_level')
        db.session.commit()
        flash('更新成功', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'更新失敗: {e}', 'error')
    return redirect(url_for('core.admin_curriculum'))

@core_bp.route('/curriculum/delete/<int:id>', methods=['POST'])
@login_required
def admin_delete_curriculum(id):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'success': False}), 403
    try:
        curr = SkillCurriculum.query.get_or_404(id)
        db.session.delete(curr)
        db.session.commit()
        return jsonify({'success': True})
    except:
        return jsonify({'success': False}), 500

# ==========================================
# Skills Management（技能管理）
# ==========================================

@core_bp.route('/skills')
@login_required
def admin_skills():
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return redirect(url_for('dashboard'))

    import time as _time

    route_started = _time.time()
    selected, filters_data = handle_curriculum_filters(request)
    _log_skills_route_phase("parse_filters", _time.time() - route_started, filters=selected)

    query_started = _time.time()
    query = db.session.query(SkillInfo, SkillCurriculum).join(
        SkillCurriculum,
        SkillInfo.skill_id == SkillCurriculum.skill_id
    )

    if selected['f_curriculum'] != 'all':
        aliases = get_curriculum_aliases(selected['f_curriculum'])
        query = query.filter(SkillCurriculum.curriculum.in_(aliases))
    if selected['f_grade'] != 'all' and str(selected['f_grade']).isdigit():
        query = query.filter(SkillCurriculum.grade == int(selected['f_grade']))
    if selected['f_volume'] != 'all':
        query = query.filter(SkillCurriculum.volume == selected['f_volume'])
    if selected['f_chapter'] != 'all':
        query = query.filter(SkillCurriculum.chapter == selected['f_chapter'])
    if selected['f_section'] != 'all':
        query = query.filter(SkillCurriculum.section == selected['f_section'])

    skills_data = apply_skill_display_order(query.distinct()).all()
    _log_skills_route_phase(
        "main_skill_query",
        _time.time() - query_started,
        count=len(skills_data),
        filters=selected,
    )

    assembly_started = _time.time()
    skills = []
    for skill_info, curriculum in skills_data:
        skills.append({
            "skill_id": skill_info.skill_id,
            "skill_en_name": skill_info.skill_en_name,
            "skill_ch_name": skill_info.skill_ch_name,
            "category": skill_info.category,
            "description": skill_info.description,
            "input_type": skill_info.input_type,
            "gemini_prompt": skill_info.gemini_prompt,
            "consecutive_correct_required": skill_info.consecutive_correct_required,
            "is_active": skill_info.is_active,
            "order_index": skill_info.order_index,
            "display_order": curriculum.display_order,
            "suggested_prompt_1": skill_info.suggested_prompt_1,
            "suggested_prompt_2": skill_info.suggested_prompt_2,
            "suggested_prompt_3": skill_info.suggested_prompt_3,
            "curriculum": curriculum.curriculum,
            "grade": curriculum.grade,
            "volume": curriculum.volume,
            "chapter": curriculum.chapter,
            "section": curriculum.section,
        })
    _log_skills_route_phase(
        "python_dict_assembly",
        _time.time() - assembly_started,
        count=len(skills),
        filters=selected,
    )

    v3_started = _time.time()
    v3_gencode_status_map = _load_skills_v3_gencode_status_map(
        [str(s["skill_id"]) for s in skills]
    )
    _log_skills_route_phase(
        "v3_gencode_status_map",
        _time.time() - v3_started,
        count=len(v3_gencode_status_map),
        filters=selected,
    )

    type_count_started = _time.time()
    generator_problem_type_count_map = _load_skills_generator_problem_type_count_map(skills)
    _log_skills_route_phase(
        "generator_problem_type_count_map",
        _time.time() - type_count_started,
        count=len(generator_problem_type_count_map),
        filters=selected,
    )

    render_started = _time.time()
    response = render_template('admin_skills.html',
                           skills_data=skills_data,
                           skills=skills,
                           v3_gencode_status_map=v3_gencode_status_map,
                           generator_problem_type_count_map=generator_problem_type_count_map,
                           filters=filters_data,
                           selected_filters=selected,
                           grade_map={str(g):str(g) for g in filters_data['grades']},
                           curriculum_map={
                               'junior_high': '國中',
                               'general': '普高',
                               'vocational': '技高',
                               'vocational_high': '技高',
                               'technical': '技高',
                               'junior': '國中',
                               'senior': '普高',
                               'general_high': '普高',
                               'senior_high': '普高'
                           },
                           username=current_user.username)
    _log_skills_route_phase(
        "render_template",
        _time.time() - render_started,
        count=len(response) if isinstance(response, str) else None,
        filters=selected,
    )
    _log_skills_route_phase(
        "route_total",
        _time.time() - route_started,
        count=len(skills),
        filters=selected,
    )
    return response


def _admin_skill_request_wants_json() -> bool:
    return bool(
        request.is_json
        or request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        or request.args.get('format') == 'json'
    )


def _admin_skill_request_data():
    if request.is_json:
        return request.get_json(silent=True) or {}
    return request.form


@core_bp.route('/skills/add', methods=['POST'])
@login_required
def admin_add_skill():
    data = request.form
    if db.session.get(SkillInfo, data['skill_id']):
        flash('技能 ID 已存在。', 'danger')
        return redirect(url_for('core.admin_skills'))
    try:
        new_skill = SkillInfo(
            skill_id=data['skill_id'],
            skill_en_name=data['skill_en_name'],
            skill_ch_name=data['skill_ch_name'],
            category=data['category'],
            description=data['description'],
            input_type=data.get('input_type', 'text'),
            gemini_prompt=data['gemini_prompt'],
            consecutive_correct_required=int(data['consecutive_correct_required']),
            is_active=data.get('is_active') == 'on',
            order_index=int(data.get('order_index', 999))
        )
        db.session.add(new_skill)
        db.session.commit()
        flash('技能新增成功。', 'success')
    except Exception as e:
        flash(f'新增失敗：{e}', 'danger')
    return redirect(url_for('core.admin_skills'))

@core_bp.route('/skills/edit/<skill_id>', methods=['POST'])
@login_required
def admin_edit_skill(skill_id):
    skill = db.get_or_404(SkillInfo, skill_id)
    data = _admin_skill_request_data()
    wants_json = _admin_skill_request_wants_json()

    def _respond(success: bool, message: str, status: int = 200):
        if wants_json:
            return jsonify({'success': success, 'message': message}), status
        flash(message, 'success' if success else 'danger')
        return redirect(url_for('core.admin_skills'))

    try:
        skill.skill_en_name = data['skill_en_name']
        skill.skill_ch_name = data['skill_ch_name']
        skill.category = data['category']
        skill.description = data['description']
        skill.input_type = data.get('input_type', 'text')
        skill.gemini_prompt = data['gemini_prompt']
        skill.consecutive_correct_required = int(data['consecutive_correct_required'])
        skill.is_active = data.get('is_active') == 'on' or data.get('is_active') in (True, 'true', '1', 1)
        skill.suggested_prompt_1 = data.get('suggested_prompt_1', '')
        skill.suggested_prompt_2 = data.get('suggested_prompt_2', '')
        skill.suggested_prompt_3 = data.get('suggested_prompt_3', '')

        raw_display_order = data.get('display_order')
        if raw_display_order is not None and str(raw_display_order).strip() != '':
            display_order, order_err = parse_display_order_value(raw_display_order)
            if order_err:
                return _respond(False, order_err, 400)

            curriculum_row = find_skill_curriculum_entry(
                skill_id,
                curriculum=data.get('curriculum'),
                grade=data.get('grade'),
                volume=data.get('volume'),
                chapter=data.get('chapter'),
                section=data.get('section'),
            )
            if curriculum_row is None:
                return _respond(False, '找不到對應課程位置的排序紀錄，請確認篩選條件後再試。', 400)
            curriculum_row.display_order = display_order

        db.session.commit()
        return _respond(True, '技能資料已更新。')
    except Exception as e:
        db.session.rollback()
        return _respond(False, f'更新失敗：{e}', 500)

@core_bp.route('/skills/delete/<skill_id>', methods=['POST'])
@login_required
def admin_delete_skill(skill_id):
    skill = db.get_or_404(SkillInfo, skill_id)
    try:
        db.session.delete(skill)
        db.session.commit()
        flash('技能已刪除。', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'刪除失敗（可能仍有關聯資料）：{e}', 'danger')
    return redirect(url_for('core.admin_skills'))


@core_bp.route('/skills/toggle/<skill_id>', methods=['POST'])
@login_required
def admin_toggle_skill(skill_id):
    skill = db.get_or_404(SkillInfo, skill_id)
    skill.is_active = not skill.is_active
    db.session.commit()
    flash(f'技能已{"啟用" if skill.is_active else "停用"}。', 'success')
    return redirect(url_for('core.admin_skills'))

@core_bp.route('/skills/<skill_id>/details', methods=['GET'])
@login_required
def admin_get_skill_details(skill_id):
    skill = db.session.get(SkillInfo, skill_id)
    if not skill:
        return jsonify({'success': False}), 404

    curriculum_row = find_skill_curriculum_entry(
        skill_id,
        curriculum=request.args.get('curriculum'),
        grade=request.args.get('grade'),
        volume=request.args.get('volume'),
        chapter=request.args.get('chapter'),
        section=request.args.get('section'),
    )
    display_order = curriculum_row.display_order if curriculum_row else 0

    return jsonify({
        'success': True,
        'data': {
            'skill_id': skill.skill_id,
            'skill_ch_name': skill.skill_ch_name,
            'skill_en_name': skill.skill_en_name,
            'category': skill.category,
            'description': skill.description,
            'input_type': skill.input_type,
            'consecutive_correct_required': skill.consecutive_correct_required,
            'gemini_prompt': skill.gemini_prompt,
            'suggested_prompt_1': skill.suggested_prompt_1,
            'suggested_prompt_2': skill.suggested_prompt_2,
            'suggested_prompt_3': skill.suggested_prompt_3,
            'is_active': skill.is_active,
            'display_order': display_order,
            'curriculum': curriculum_row.curriculum if curriculum_row else None,
            'grade': curriculum_row.grade if curriculum_row else None,
            'volume': curriculum_row.volume if curriculum_row else None,
            'chapter': curriculum_row.chapter if curriculum_row else None,
            'section': curriculum_row.section if curriculum_row else None,
        }
    })


@core_bp.route('/admin/gencode/skills/<skill_id>/run-auto-pipeline', methods=['POST'])
@login_required
def admin_run_gencode_auto_pipeline(skill_id):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    payload = request.get_json(silent=True) or {}
    dry_run = bool(payload.get("dry_run", True))
    allow_runtime_ready = bool(payload.get("allow_runtime_ready", False))
    try:
        result = run_gencode_auto_pipeline(
            skill_id=skill_id,
            dry_run=dry_run,
            allow_runtime_ready=allow_runtime_ready,
            write_pending_files=True,
        )
        result["ok"] = bool(result.get("ok", True))
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"ok": False, "skill_id": skill_id, "error": str(e)}), 500


@core_bp.route('/admin/gencode/skills/<skill_id>/phase1', methods=['POST'])
@login_required
def admin_run_gencode_phase1(skill_id):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    payload = request.get_json(silent=True) or {}
    dry_run = bool(payload.get("dry_run", True))
    spec_mode = str(payload.get("spec_mode", "ai_first_induce_from_sources")).strip() or "ai_first_induce_from_sources"
    try:
        apply_ai_runtime_settings()
        result = run_gencode_phase1(skill_id=skill_id, dry_run=dry_run, spec_mode=spec_mode)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"ok": False, "phase": "phase1", "skill_id": skill_id, "error": str(e)}), 500


@core_bp.route('/admin/gencode/skills/<skill_id>/phase2', methods=['POST'])
@login_required
def admin_run_gencode_phase2(skill_id):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    payload = request.get_json(silent=True) or {}
    dry_run = bool(payload.get("dry_run", True))
    accepted_problem_types = payload.get("accepted_problem_types", [])
    excluded_example_ids = payload.get("excluded_example_ids", [])
    try:
        result = run_gencode_phase2(
            skill_id=skill_id,
            accepted_problem_types=accepted_problem_types if isinstance(accepted_problem_types, list) else [],
            excluded_example_ids=excluded_example_ids if isinstance(excluded_example_ids, list) else [],
            dry_run=dry_run,
        )
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"ok": False, "phase": "phase2", "skill_id": skill_id, "error": str(e)}), 500


@core_bp.route('/admin/gencode/skills/<skill_id>/phase3', methods=['POST'])
@login_required
def admin_run_gencode_phase3(skill_id):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    payload = request.get_json(silent=True) or {}
    dry_run = bool(payload.get("dry_run", True))
    accepted_generator_keys = payload.get("accepted_generator_keys", [])
    try:
        result = run_gencode_phase3_package(
            skill_id=skill_id,
            accepted_generator_keys=accepted_generator_keys if isinstance(accepted_generator_keys, list) else [],
            dry_run=dry_run,
        )
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"ok": False, "phase": "phase3", "skill_id": skill_id, "error": str(e)}), 200


@core_bp.route('/admin/gencode/skills/<skill_id>/publish-check', methods=['POST'])
@login_required
def admin_run_gencode_publish_check(skill_id):
    # Debug-only endpoint. Official workflow remains Phase 1/2/3 and
    # publish-check is embedded inside Phase 3 response.
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    payload = request.get_json(silent=True) or {}
    dry_run = bool(payload.get("dry_run", True))
    try:
        result = run_gencode_publish_check(skill_id=skill_id, dry_run=dry_run)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"ok": False, "phase": "publish_check", "skill_id": skill_id, "error": str(e)}), 500


@core_bp.route('/admin/gencode/skills/<skill_id>/publish-draft', methods=['POST'])
@login_required
def admin_publish_gencode_draft(skill_id):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    payload = request.get_json(silent=True) or {}
    confirm = bool(payload.get("confirm", False))
    allow_runtime_ready = bool(payload.get("allow_runtime_ready", False))
    try:
        result = publish_gencode_draft_skill(
            skill_id=skill_id,
            confirm=confirm,
            allow_runtime_ready=allow_runtime_ready,
        )
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"ok": False, "phase": "publish", "skill_id": skill_id, "error": str(e)}), 500


@core_bp.route('/admin/gencode/classifier/register', methods=['POST'])
@login_required
def admin_register_gencode_classifier_rulepack():
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"success": False, "register_status": "failed", "error": "forbidden"}), 403
    payload = request.get_json(silent=True) or {}
    skill_id = str(payload.get("skill_id", "")).strip()
    confirm = bool(payload.get("confirm", False))
    if not skill_id:
        return jsonify({
            "success": False,
            "register_status": "failed",
            "skill_id": "",
            "summary_message": "缺少 skill_id。",
            "warnings": [],
            "blockers": ["missing_skill_id"],
            "validation_errors": ["missing_skill_id"],
        }), 400
    try:
        result = register_classifier_rulepack_from_draft(skill_id=skill_id, confirm=confirm)
        ok = bool(result.get("ok", False))
        status = str(result.get("status", "failed"))
        success = ok and status in {"preview", "registered"}
        summary = ""
        if status == "preview" and success:
            summary = "預覽完成：可以註冊 classifier rule pack。尚未覆寫正式 YAML。"
        elif status == "registered" and success:
            summary = "註冊成功：classifier rule pack 已更新。下次 Phase 1 將使用 rule_pack。"
        else:
            summary = str(result.get("error", "")).strip() or "註冊失敗。"
        return jsonify({
            "success": success,
            "register_status": "registered" if status == "registered" and success else ("preview" if status == "preview" and success else "failed"),
            "skill_id": skill_id,
            "draft_path": str(result.get("draft_path", "")).strip(),
            "formal_yaml_path": str(result.get("formal_rulepack_path", "")).strip(),
            "backup_path": str(result.get("backup_path", "")).strip(),
            "summary_message": summary,
            "warnings": [],
            "blockers": [] if success else [str(result.get("error", "register_failed")).strip() or "register_failed"],
            "validation_errors": [] if success else [str(result.get("error", "register_failed")).strip() or "register_failed"],
            "classifier_source_after_register": "rule_pack" if (success and status == "registered") else None,
        }), (200 if success else 400)
    except Exception as e:
        return jsonify({
            "success": False,
            "register_status": "failed",
            "skill_id": skill_id,
            "summary_message": "註冊失敗。",
            "warnings": [],
            "blockers": [str(e)],
            "validation_errors": [str(e)],
            "classifier_source_after_register": None,
        }), 500

@core_bp.route('/api/promote_question', methods=['POST'])
@login_required
def admin_promote_question():
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'success': False, 'message': 'Permission denied'}), 403

    try:
        data = request.get_json()
        question_id = data.get('question_id')
        skill_id = data.get('skill_id')

        # 1. ?鈭歹??蹌阡謢?
        upload_entry = db.session.get(StudentUploadedQuestion, question_id)
        if not upload_entry:
            return jsonify({'success': False, 'message': 'Target skill not found'}), 404

        # 2. ?梁???????
        new_example = TextbookExample(
            skill_id=skill_id,
            source_curriculum="StudentUpload",
            source_volume="N/A",
            source_chapter="N/A",
            source_section="N/A",
            source_description=f"Student Upload (ID: {upload_entry.student_id})",
            problem_text=upload_entry.ocr_content,
            correct_answer=upload_entry.ai_solution, # Using ai_solution as rough draft for correct answer
            difficulty_level=1
        )
        db.session.add(new_example)

        # 3. ?皝?????
        upload_entry.status = 'approved'
        upload_entry.predicted_skill_id = skill_id

        db.session.commit()

        return jsonify({'success': True, 'message': 'Prerequisites updated successfully'})

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

# ==========================================
# Examples Management (?????)
# ==========================================

@core_bp.route('/examples', methods=['GET'])
@login_required
def admin_examples():
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return redirect(url_for('dashboard'))
    
    # ?方撒??V2.0 ????
    selected, filters_data = handle_curriculum_filters(request)
    page = request.args.get('page', 1, type=int)
    
    # ?梁??????SkillCurriculum ????堆撰隤?????
    query = db.session.query(TextbookExample).outerjoin(SkillInfo, TextbookExample.skill_id == SkillInfo.skill_id).join(
        SkillCurriculum,
        and_(
            TextbookExample.skill_id == SkillCurriculum.skill_id,
            # 普高共用 Skill（如 gh_Exercises）有多筆課綱列；以題目自身來源冊別／單元鎖定歸屬，避免跨單元顯示。
            or_(
                func.coalesce(TextbookExample.source_curriculum, '') != 'general',
                and_(
                    or_(func.coalesce(TextbookExample.source_volume, '') == '',
                        TextbookExample.source_volume == SkillCurriculum.volume),
                    or_(func.coalesce(TextbookExample.source_chapter, '') == '',
                        TextbookExample.source_chapter == SkillCurriculum.chapter),
                ),
            ),
        ),
    )
    
    if selected['f_curriculum'] != 'all': 
        aliases = get_curriculum_aliases(selected['f_curriculum'])
        query = query.filter(SkillCurriculum.curriculum.in_(aliases))
    if selected['f_grade'] != 'all' and str(selected['f_grade']).isdigit(): 
        query = query.filter(SkillCurriculum.grade == int(selected['f_grade']))
    if selected['f_volume'] != 'all':
        query = query.filter(SkillCurriculum.volume == selected['f_volume'])
    if selected['f_chapter'] != 'all':
        query = query.filter(SkillCurriculum.chapter == selected['f_chapter'])
    if selected['f_section'] != 'all':
        query = query.filter(SkillCurriculum.section == selected['f_section'])
    
    anchor_source_order = cast(
        func.json_extract(TextbookExample.notes, '$.question_anchor.source_order'),
        Integer,
    )
    pagination = query.order_by(
        TextbookExample.source_volume.asc(),
        TextbookExample.source_chapter.asc(),
        TextbookExample.source_section.asc(),
        case((anchor_source_order.is_(None), 1), else_=0),
        anchor_source_order.asc(),
        SkillCurriculum.display_order.asc(),
        TextbookExample.id.asc(),
    ).paginate(page=page, per_page=50, error_out=False)
    page_formula_stats = {
        "total": len(pagination.items),
        "with_formula_assets": 0,
        "with_formula_image_placeholder": 0,
        "with_formula_missing": 0,
        "missing_no_asset": 0,
        "image_placeholder_no_asset": 0,
        "math_parse_failed_rows": 0,
        "math_parse_failed_tokens": 0,
    }
    for ex in pagination.items:
        meta = {}
        try:
            if getattr(ex, "notes", None):
                meta = json.loads(ex.notes)
        except Exception:
            meta = {}
        ex._image_assets = meta.get("image_assets", []) if isinstance(meta, dict) else []
        ex._has_image = bool(meta.get("has_image")) if isinstance(meta, dict) else False
        ex._needs_image_conversion = any(bool(a.get("needs_image_conversion")) for a in ex._image_assets if isinstance(a, dict))
        ex._has_real_image_asset = any(
            isinstance(a, dict) and bool(a.get("display_path") or (a.get("path") and str(a.get("path")).lower().endswith((".png", ".jpg", ".jpeg", ".webp"))))
            for a in ex._image_assets
        )
        ex._missing_image_asset = ex._has_image and not ex._has_real_image_asset
        ex._formula_assets = meta.get("formula_assets", []) if isinstance(meta, dict) and isinstance(meta.get("formula_assets"), list) else []
        ex._formula_assets_count = len(ex._formula_assets)
        ptxt = str(getattr(ex, "problem_text", "") or "")
        diagnostic_text = "\n".join(str(getattr(ex, field, "") or "") for field in (
            "problem_text", "correct_answer", "detailed_solution"
        ))
        parse_failed_tokens = len(re.findall(r"\[MATH_PARSE_FAILED(?:_[^\]]*|:[^\]]*)\]", diagnostic_text))
        ex._math_parse_failed_tokens = parse_failed_tokens
        ex._has_formula_image_placeholder = bool(re.search(r"\[FORMULA_IMAGE_\d+\]", ptxt))
        ex._has_formula_missing_placeholder = "[FORMULA_MISSING]" in ptxt
        ex._needs_formula_review = bool(meta.get("needs_formula_review")) if isinstance(meta, dict) else False
        ex._formula_missing = bool(meta.get("formula_missing")) if isinstance(meta, dict) else False
        ex._needs_review = bool(meta.get("needs_review")) if isinstance(meta, dict) else False
        ex._formula_status, ex._formula_status_label, ex._formula_status_badge = _derive_formula_status(
            formula_assets_count=ex._formula_assets_count,
            has_formula_image_placeholder=ex._has_formula_image_placeholder,
            has_formula_missing_placeholder=ex._has_formula_missing_placeholder,
            needs_formula_review=ex._needs_formula_review,
        )

        if ex._formula_assets_count > 0:
            page_formula_stats["with_formula_assets"] += 1
        if ex._has_formula_image_placeholder:
            page_formula_stats["with_formula_image_placeholder"] += 1
        if ex._has_formula_missing_placeholder:
            page_formula_stats["with_formula_missing"] += 1
        if ex._formula_status == "missing_no_asset":
            page_formula_stats["missing_no_asset"] += 1
        if ex._formula_status == "image_placeholder_no_asset":
            page_formula_stats["image_placeholder_no_asset"] += 1
        if parse_failed_tokens:
            page_formula_stats["math_parse_failed_rows"] += 1
            page_formula_stats["math_parse_failed_tokens"] += parse_failed_tokens

    gencode_status_map = _load_examples_gencode_status_map(pagination.items)
    
    return render_template('admin_examples.html', 
                           pagination=pagination, 
                           filters=filters_data,
                           selected_filters=selected,
                           page_formula_stats=page_formula_stats,
                           gencode_status_map=gencode_status_map,
                           curriculum_map={
                               'junior_high': '國中',
                               'general': '普高',
                               'vocational': '技高',
                               'vocational_high': '技高',
                               'technical': '技高',
                               'junior': '國中',
                               'senior': '普高',
                               'general_high': '普高',
                               'senior_high': '普高'
                           },
                           grade_map={str(g):str(g) for g in filters_data['grades']}, 
                           skills=_scoped_skill_query(SkillInfo.query).all(),
                           username=current_user.username)


@core_bp.route('/admin/examples/<int:textbook_example_id>/gencode_v3_dryrun', methods=['POST'])
@login_required
def admin_run_example_v3_dryrun(textbook_example_id: int):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return redirect(url_for('dashboard'))

    redirect_query = str(request.form.get("redirect_query", "") or "").strip()
    redirect_target = url_for("core.admin_examples")
    if redirect_query:
        redirect_target = f"{redirect_target}?{redirect_query.lstrip('?')}"

    try:
        skill_id = str(request.form.get("skill_id", "") or "").strip()
        if not skill_id:
            textbook_example = db.session.get(TextbookExample, textbook_example_id)
            if textbook_example is None:
                raise ValueError("textbook_example_not_found")
            skill_id = str(textbook_example.skill_id or "").strip()
        if not skill_id:
            raise ValueError("missing_skill_id")

        from core.gencode.services.admin_gencode_action_service import (
            run_admin_v3_dryrun_for_example,
        )

        raw_conn = db.engine.raw_connection()
        try:
            run_admin_v3_dryrun_for_example(
                conn=raw_conn,
                textbook_example_id=textbook_example_id,
                skill_id=skill_id,
            )
        finally:
            raw_conn.close()

        flash("V3 自動出題草稿已產生", "success")
    except Exception as e:
        flash(f"失敗原因: {e}", "danger")
    return redirect(redirect_target)


@core_bp.route('/admin/examples/<int:textbook_example_id>/gencode_v3_smoke', methods=['POST'])
@login_required
def admin_run_example_v3_smoke(textbook_example_id: int):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return redirect(url_for('dashboard'))

    redirect_query = str(request.form.get("redirect_query", "") or "").strip()
    redirect_target = url_for("core.admin_examples")
    if redirect_query:
        redirect_target = f"{redirect_target}?{redirect_query.lstrip('?')}"

    try:
        skill_id = str(request.form.get("skill_id", "") or "").strip()
        if not skill_id:
            textbook_example = db.session.get(TextbookExample, textbook_example_id)
            if textbook_example is None:
                raise ValueError("textbook_example_not_found")
            skill_id = str(textbook_example.skill_id or "").strip()
        if not skill_id:
            raise ValueError("missing_skill_id")

        from core.gencode.services.admin_gencode_action_service import (
            run_admin_v3_smoke_for_example,
        )

        raw_conn = db.engine.raw_connection()
        try:
            run_admin_v3_smoke_for_example(
                conn=raw_conn,
                textbook_example_id=textbook_example_id,
                skill_id=skill_id,
            )
        finally:
            raw_conn.close()

        flash("V3 Smoke 測試通過", "success")
    except ValueError as e:
        flash(f"失敗原因: {e}", "danger")
    except Exception as e:
        flash(f"失敗原因: {e}", "danger")
    return redirect(redirect_target)


@core_bp.route('/admin/examples/<int:textbook_example_id>/gencode_v3_verify', methods=['POST'])
@login_required
def admin_run_example_v3_verify(textbook_example_id: int):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return redirect(url_for('dashboard'))

    redirect_query = str(request.form.get("redirect_query", "") or "").strip()
    redirect_target = url_for("core.admin_examples")
    if redirect_query:
        redirect_target = f"{redirect_target}?{redirect_query.lstrip('?')}"

    try:
        skill_id = str(request.form.get("skill_id", "") or "").strip()
        if not skill_id:
            textbook_example = db.session.get(TextbookExample, textbook_example_id)
            if textbook_example is None:
                raise ValueError("textbook_example_not_found")
            skill_id = str(textbook_example.skill_id or "").strip()
        if not skill_id:
            raise ValueError("missing_skill_id")

        from core.gencode.services.admin_gencode_action_service import (
            mark_admin_v3_example_verified,
        )

        raw_conn = db.engine.raw_connection()
        try:
            mark_admin_v3_example_verified(
                conn=raw_conn,
                textbook_example_id=textbook_example_id,
                skill_id=skill_id,
            )
        finally:
            raw_conn.close()

        flash("V3 元件已標記為 verified", "success")
    except ValueError as e:
        flash(f"失敗原因: {e}", "danger")
    except Exception as e:
        flash(f"失敗原因: {e}", "danger")
    return redirect(redirect_target)


@core_bp.route('/admin/textbook-examples/<int:textbook_example_id>/v3-details', methods=['GET'])
@login_required
def admin_example_v3_details(textbook_example_id: int):
    if not current_user.is_admin:
        return jsonify({
            "status": "failed",
            "reason": "forbidden",
            "details": "forbidden",
        }), 403

    try:
        textbook_example = db.session.get(TextbookExample, textbook_example_id)
        if not textbook_example:
            return jsonify({
                "status": "failed",
                "reason": "textbook_example_not_found",
                "details": "textbook_example_not_found",
                "textbook_example_id": textbook_example_id,
            }), 404

        from core.gencode.services.gencode_status_query_service import (
            get_gencode_status_for_examples,
            inspect_gencode_files,
            inspect_component_production_sync,
            resolve_teacher_facing_v3_status,
        )

        raw_conn = db.engine.raw_connection()
        try:
            tracker_status = get_gencode_status_for_examples(raw_conn, [textbook_example_id]).get(
                textbook_example_id, {}
            )
        finally:
            raw_conn.close()

        skill_id = str(textbook_example.skill_id or "").strip()
        component_id = str(tracker_status.get("component_id") or "").strip()
        if not component_id:
            from core.gencode.services.component_tracker_service import derive_component_id
            component_id = derive_component_id(textbook_example_id)

        project_root = _resolve_admin_project_root()
        file_status = inspect_gencode_files(
            skill_id=skill_id,
            component_id=component_id,
            project_root=project_root,
        )
        sync_status = inspect_component_production_sync(
            skill_id=skill_id,
            component_id=component_id,
            textbook_example_id=textbook_example_id,
            tracker_payload=tracker_status.get("induced_spec_payload"),
            tracker_updated_at=tracker_status.get("updated_at"),
            project_root=project_root,
        )

        induced_spec_payload, warnings = _parse_admin_v3_induced_spec_payload(
            tracker_status.get("induced_spec_payload")
        )
        metadata = induced_spec_payload.get("metadata") if isinstance(induced_spec_payload.get("metadata"), dict) else {}
        presentation_mode = str(
            induced_spec_payload.get("presentation_mode")
            or metadata.get("presentation_mode")
            or induced_spec_payload.get("mode")
            or tracker_status.get("presentation_mode")
            or ""
        ).strip() or None
        problem_type_id = str(
            induced_spec_payload.get("problem_type_id")
            or metadata.get("problem_type_id")
            or induced_spec_payload.get("problem_type")
            or tracker_status.get("problem_type_id")
            or ""
        ).strip() or None

        answer_contract = induced_spec_payload.get("answer_contract") if isinstance(induced_spec_payload.get("answer_contract"), dict) else {}
        answer_type = str(
            answer_contract.get("answer_type")
            or induced_spec_payload.get("answer_type")
            or tracker_status.get("answer_type")
            or ""
        ).strip() or None

        integrity_gate_passed = induced_spec_payload.get("integrity_gate_passed")
        if integrity_gate_passed is not None:
            integrity_gate_passed = bool(integrity_gate_passed)

        integrity_gate_version = induced_spec_payload.get("integrity_gate_version")
        integrity_gate_blockers = induced_spec_payload.get("integrity_gate_blockers") or []
        if not isinstance(integrity_gate_blockers, list):
            integrity_gate_blockers = [str(integrity_gate_blockers)]

        smoke_status = str(
            induced_spec_payload.get("checker_smoke_status")
            or induced_spec_payload.get("runtime_smoke_status")
            or ""
        ).strip() or None

        response_payload = {
            "status": "success",
            "textbook_example_id": textbook_example_id,
            "component_id": component_id,
            "problem_type_id": problem_type_id,
            "presentation_mode": presentation_mode,
            "answer_type": answer_type,
            "gencode_status": tracker_status.get("status") or "not_created",
            "integrity_gate_passed": integrity_gate_passed,
            "integrity_gate_version": integrity_gate_version,
            "integrity_gate_blockers": integrity_gate_blockers,
            "smoke_status": smoke_status,
            "dryrun_generate_exists": bool(file_status.get("dryrun_generate_exists", False)),
            "production_generate_exists": bool(file_status.get("production_generate_exists", False)),
            "updated_at": tracker_status.get("updated_at"),
            "gencode_error_log": tracker_status.get("error_log"),
            "warnings": warnings,
            "production_contains_latest": sync_status.get("production_contains_latest"),
            "production_sync_method": sync_status.get("production_sync_method"),
            "production_sync_reason": sync_status.get("production_sync_reason"),
            "teacher_status": resolve_teacher_facing_v3_status(
                gencode_status=str(tracker_status.get("status") or "not_created"),
                has_tracker=bool(tracker_status.get("component_id")),
                has_component=bool(file_status.get("dryrun_component_exists") or file_status.get("production_component_exists")),
                has_generated_artifact=bool(file_status.get("dryrun_generate_exists") or file_status.get("production_generate_exists")),
                integrity_gate_passed=integrity_gate_passed,
                has_error=bool(tracker_status.get("error_log")),
                production_contains_latest=bool(sync_status.get("production_contains_latest")),
            ),
        }
        return jsonify(_admin_v3_json_safe(response_payload)), 200
    except Exception as exc:
        return jsonify({
            "status": "failed",
            "reason": "v3_details_error",
            "details": str(exc),
            "textbook_example_id": textbook_example_id,
        }), 500


@core_bp.route('/admin/textbook-examples/<int:textbook_example_id>/v3-regenerate', methods=['POST'])
@login_required
def admin_example_v3_regenerate(textbook_example_id: int):
    if not current_user.is_admin:
        return jsonify({"status": "failed", "details": "forbidden"}), 403

    textbook_example = db.session.get(TextbookExample, textbook_example_id)
    if not textbook_example:
        return jsonify({"status": "failed", "details": "textbook_example_not_found"}), 404

    skill_id = str(textbook_example.skill_id or "").strip()
    if not skill_id:
        return jsonify({"status": "failed", "details": "missing_skill_id"}), 400
    payload = request.get_json(silent=True) or {}
    force = bool(payload.get("force") or request.args.get("force") in {"1", "true", "True"})

    from core.gencode.services.admin_gencode_action_service import run_admin_v3_dryrun_for_example
    from core.gencode.services.component_tracker_service import (
        _fetch_tracker_row,
        derive_component_id,
        save_tracker_record,
    )

    raw_conn = db.engine.raw_connection()
    try:
        dryrun_result = run_admin_v3_dryrun_for_example(
            conn=raw_conn,
            textbook_example_id=textbook_example_id,
            skill_id=skill_id,
            force_regenerate=force,
        )
        result = _run_admin_v3_integrity_gate_for_example(
            conn=raw_conn,
            textbook_example_id=textbook_example_id,
            skill_id=skill_id,
            project_root=Path(_resolve_admin_project_root()),
        )
        raw_conn.commit()
    except Exception as exc:
        try:
            raw_conn.rollback()
        except Exception:
            pass
        component_id = derive_component_id(textbook_example_id)
        tracker = _fetch_tracker_row(raw_conn, textbook_example_id=textbook_example_id)
        if tracker and tracker.get("component_id"):
            component_id = str(tracker.get("component_id"))
        induced_spec_payload, _warnings = _parse_admin_v3_induced_spec_payload(
            (tracker or {}).get("induced_spec_payload") if tracker else None
        )
        blockers = [str(exc)]
        induced_spec_payload["integrity_gate_passed"] = False
        induced_spec_payload["integrity_gate_version"] = "v1"
        induced_spec_payload["integrity_gate_blockers"] = blockers
        try:
            save_tracker_record(
                raw_conn,
                textbook_example_id=textbook_example_id,
                skill_id=skill_id,
                gencode_status="failed",
                induced_spec_payload=induced_spec_payload,
                gencode_error_log="; ".join(blockers),
            )
            raw_conn.commit()
        except Exception:
            pass
        return jsonify({
            "status": "failed",
            "reason": "v3_regenerate_failed",
            "details": str(exc),
            "textbook_example_id": textbook_example_id,
            "skill_id": skill_id,
            "component_id": component_id,
            "blockers": blockers,
        }), 200
    finally:
        raw_conn.close()

    result["dryrun"] = dryrun_result
    return jsonify(_admin_v3_json_safe(result)), 200


@core_bp.route('/admin/textbook-examples/<int:textbook_example_id>/v3-smoke', methods=['POST'])
@login_required
def admin_example_v3_smoke(textbook_example_id: int):
    if not current_user.is_admin:
        return jsonify({"status": "failed", "details": "forbidden"}), 403

    textbook_example = db.session.get(TextbookExample, textbook_example_id)
    if not textbook_example:
        return jsonify({"status": "failed", "details": "textbook_example_not_found"}), 404

    skill_id = str(textbook_example.skill_id or "").strip()
    if not skill_id:
        return jsonify({"status": "failed", "details": "missing_skill_id"}), 400

    from core.gencode.services.component_tracker_service import (
        _fetch_tracker_row,
        save_tracker_record,
    )
    from core.gencode.services.admin_gencode_action_service import (
        _load_module_from_file,
    )
    from core.gencode.services.v3_question_integrity_validator import (
        validate_component_payload,
    )
    import py_compile

    raw_conn = db.engine.raw_connection()
    try:
        tracker = _fetch_tracker_row(raw_conn, textbook_example_id=textbook_example_id)
        if not tracker:
            return jsonify({"status": "failed", "details": "tracker_record_not_found"}), 400

        component_id = str(tracker.get("component_id") or "").strip()
        dryrun_base_dir = "reports/gencode_v3_dryrun"
        project_root = Path(_resolve_admin_project_root())
        component_dir = project_root / dryrun_base_dir / skill_id / "components" / component_id

        required_files = {
            "metadata.py": component_dir / "metadata.py",
            "generate.py": component_dir / "generate.py",
            "get_hint.py": component_dir / "get_hint.py",
        }
        
        missing_files = [name for name, path in required_files.items() if not path.is_file()]
        if missing_files:
            error_msg = f"missing_files:{','.join(missing_files)}"
            save_tracker_record(
                raw_conn,
                textbook_example_id=textbook_example_id,
                skill_id=skill_id,
                gencode_status="failed",
                gencode_error_log=error_msg,
            )
            return jsonify({
                "status": "failed",
                "details": error_msg,
                "component_id": component_id,
                "blockers": ["dryrun_component_missing_files"]
            }), 200

        # Compile, run smoke & validate integrity
        blockers = []
        try:
            for target_path in required_files.values():
                py_compile.compile(str(target_path), doraise=True)

            generate_module = _load_module_from_file(required_files["generate.py"])
            hint_module = _load_module_from_file(required_files["get_hint.py"])

            generate_fn = getattr(generate_module, "generate", None)
            if not callable(generate_fn):
                raise RuntimeError("missing_generate_function")
            payload = generate_fn(seed=42)
            if not isinstance(payload, dict):
                payload = {}

            hint_fn = getattr(hint_module, "get_hint", None)
            if not callable(hint_fn):
                raise RuntimeError("missing_get_hint_function")
            hint_fn(1, payload)

            # Integrity validation
            val_result = validate_component_payload(payload, component_id)
            if not val_result.get("passed"):
                blockers.extend(val_result.get("blockers") or ["integrity_validation_failed"])
        except Exception as exc:
            blockers.append(f"{exc.__class__.__name__}:{exc}")

        # Update spec payload JSON inside tracker
        induced_spec_payload = {}
        payload_raw = tracker.get("induced_spec_payload")
        if payload_raw:
            try:
                induced_spec_payload = json.loads(str(payload_raw))
            except Exception:
                induced_spec_payload = {}

        if not blockers:
            induced_spec_payload["integrity_gate_passed"] = True
            induced_spec_payload["integrity_gate_version"] = "v1"
            induced_spec_payload["integrity_gate_blockers"] = []
            
            save_tracker_record(
                raw_conn,
                textbook_example_id=textbook_example_id,
                skill_id=skill_id,
                gencode_status="verified",
                induced_spec_payload=induced_spec_payload,
                gencode_error_log=None,
            )
            return jsonify({
                "status": "success",
                "textbook_example_id": textbook_example_id,
                "component_id": component_id,
            }), 200
        else:
            induced_spec_payload["integrity_gate_passed"] = False
            induced_spec_payload["integrity_gate_blockers"] = blockers
            
            error_log = "; ".join(blockers)
            save_tracker_record(
                raw_conn,
                textbook_example_id=textbook_example_id,
                skill_id=skill_id,
                gencode_status="failed",
                induced_spec_payload=induced_spec_payload,
                gencode_error_log=error_log,
            )
            return jsonify({
                "status": "failed",
                "details": error_log,
                "component_id": component_id,
                "blockers": blockers,
            }), 200
    finally:
        raw_conn.close()


@core_bp.route('/admin/textbook-examples/<int:textbook_example_id>/v3-sample', methods=['GET'])
@login_required
def admin_example_v3_sample(textbook_example_id: int):
    if not current_user.is_admin:
        return jsonify({"status": "failed", "details": "forbidden"}), 403

    textbook_example = db.session.get(TextbookExample, textbook_example_id)
    if not textbook_example:
        return jsonify({"status": "failed", "details": "textbook_example_not_found"}), 404

    skill_id = str(textbook_example.skill_id or "").strip()
    if not skill_id:
        return jsonify({"status": "failed", "details": "missing_skill_id"}), 400

    from core.gencode.services.component_tracker_service import _fetch_tracker_row
    from core.gencode.services.admin_gencode_action_service import _load_module_from_file
    from core.gencode.services.v3_question_integrity_validator import validate_component_payload

    raw_conn = db.engine.raw_connection()
    try:
        tracker = _fetch_tracker_row(raw_conn, textbook_example_id=textbook_example_id)
    finally:
        raw_conn.close()

    component_id = str((tracker or {}).get("component_id") or "").strip()
    if not component_id:
        from core.gencode.services.component_tracker_service import derive_component_id
        component_id = derive_component_id(textbook_example_id)

    project_root = Path(_resolve_admin_project_root())
    
    # Locate generate.py: check dryrun first, then production/agent_skills_v3
    dryrun_generate = project_root / "reports/gencode_v3_dryrun" / skill_id / "components" / component_id / "generate.py"
    prod_generate = project_root / "agent_skills_v3" / skill_id / "components" / component_id / "generate.py"

    generate_path = None
    if dryrun_generate.is_file():
        generate_path = dryrun_generate
    elif prod_generate.is_file():
        generate_path = prod_generate

    if not generate_path:
        return jsonify({"status": "failed", "details": "generate_file_not_found"}), 404

    try:
        generate_module = _load_module_from_file(generate_path)
        generate_fn = getattr(generate_module, "generate", None)
        if not callable(generate_fn):
            return jsonify({"status": "failed", "details": "generate_function_not_callable"}), 400

        seeds = [7, 42, 101]
        results = []
        for seed in seeds:
            payload = generate_fn(seed=seed)
            if not isinstance(payload, dict):
                payload = {}

            # Retrieve details from payload
            question_text = str(payload.get("question_text") or payload.get("question") or "").strip()
            choices = payload.get("choices")
            
            # Answer contract extraction
            ac = payload.get("answer_contract") or {}
            answer_type = str(ac.get("answer_type") or payload.get("answer_type") or "").strip()
            checker = str(ac.get("checker_key") or ac.get("checker") or payload.get("checker") or "").strip()
            metadata = payload.get("metadata") if isinstance(payload.get("metadata"), dict) else {}
            problem_type_id = str(
                payload.get("problem_type_id")
                or metadata.get("problem_type_id")
                or payload.get("problem_type")
                or ""
            ).strip()

            correct_answer = str(payload.get("correct_answer") or payload.get("answer") or "").strip()
            semantic_answer = str(payload.get("semantic_answer") or (payload.get("metadata") or {}).get("semantic_answer") or "").strip()

            # Run validation for this seed
            val = validate_component_payload(payload, component_id)
            integrity_result = "passed" if val.get("passed") else "; ".join(val.get("blockers") or ["failed"])

            results.append({
                "seed": seed,
                "question_text": question_text,
                "choices": choices,
                "answer": correct_answer,
                "semantic_answer": semantic_answer,
                "problem_type_id": problem_type_id,
                "answer_type": answer_type,
                "checker": checker,
                "integrity_result": integrity_result,
            })
    except Exception as exc:
        return jsonify({
            "status": "failed",
            "details": f"Failed to execute generate function: {exc}"
        }), 200

    return jsonify({
        "status": "success",
        "results": results,
    }), 200


def _parse_admin_force_publish_flag(raw) -> bool:
    return str(raw or "").strip().lower() in {"1", "true", "yes"}


def _resolve_admin_v3_publish_roots() -> tuple[str, str]:
    project_root = str(request.form.get("project_root", "") or "").strip()
    staging_root = str(request.form.get("staging_root", "") or "").strip()
    if not project_root:
        project_root = str(current_app.config.get("GENCODE_V3_PUBLISH_PROJECT_ROOT", "") or "").strip()
    if not staging_root:
        staging_root = str(current_app.config.get("GENCODE_V3_PUBLISH_STAGING_ROOT", "") or "").strip()

    from core.gencode.v3_production_publish_service import resolve_and_validate_v3_publish_roots
    prod_path, stag_path = resolve_and_validate_v3_publish_roots(project_root, staging_root)
    return str(prod_path), str(stag_path)


@core_bp.route('/admin/skills/<skill_id>/gencode_v3_build', methods=['POST'])
@login_required
def admin_run_skill_v3_build(skill_id: str):
    """One-click V3 build: start/resume async by default; poll status endpoint."""
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403

    payload = request.get_json(silent=True) or {}
    force = bool(payload.get("force") or request.args.get("force") in {"1", "true", "True"})
    resume = payload.get("resume", True)
    if isinstance(resume, str):
        resume = resume.strip().lower() not in {"0", "false", "no"}
    mode = str(payload.get("mode") or request.args.get("mode") or "auto").strip() or "auto"
    smoke = bool(payload.get("smoke", True))
    # Default async for UI; sync=true reserved for tests / maintenance.
    async_raw = payload.get("async", request.args.get("async", True))
    if isinstance(async_raw, str):
        async_mode = async_raw.strip().lower() not in {"0", "false", "no"}
    else:
        async_mode = bool(async_raw)
    sync_raw = payload.get("sync", request.args.get("sync"))
    if sync_raw is not None:
        if isinstance(sync_raw, str):
            async_mode = sync_raw.strip().lower() in {"0", "false", "no"}
        else:
            async_mode = not bool(sync_raw)

    skill_key = str(skill_id or "").strip()
    if not skill_key:
        return jsonify({"ok": False, "error": "missing_skill_id"}), 400
    if skill_key.startswith("outline_"):
        return jsonify({
            "ok": False,
            "success": False,
            "error": "outline_skill_not_supported_for_v3_build",
            "error_code": "OUTLINE_SKILL_BLOCKED",
            "final_status": "BLOCKED",
            "message": "outline skill 不可啟動 V3 建立流程",
        }), 400

    from core.gencode.services.v3_build_orchestrator_service import start_v3_build_job
    from core.gencode.v3_production_publish_service import (
        resolve_and_validate_v3_publish_roots,
        V3PublishRootValidationError,
    )

    raw_conn = db.engine.raw_connection()
    try:
        try:
            project_root_raw = str(payload.get("project_root", "") or "").strip()
            staging_root_raw = str(payload.get("staging_root", "") or "").strip()
            if not project_root_raw:
                project_root_raw = str(current_app.config.get("GENCODE_V3_PUBLISH_PROJECT_ROOT", "") or "").strip()
            if not staging_root_raw:
                staging_root_raw = str(current_app.config.get("GENCODE_V3_PUBLISH_STAGING_ROOT", "") or "").strip()
            project_path, staging_path = resolve_and_validate_v3_publish_roots(project_root_raw, staging_root_raw)
        except V3PublishRootValidationError as exc:
            return jsonify({
                "ok": False,
                "success": False,
                "error": exc.error_code,
                "failed_stage": "publish_root_validation",
                "previous_production_preserved": True,
                "details": exc.details,
            }), 400

        result = start_v3_build_job(
            raw_conn,
            skill_key,
            project_root=str(project_path),
            staging_root=str(staging_path),
            mode=mode,
            force=force,
            smoke=smoke,
            resume=bool(resume),
            async_mode=async_mode,
            app=current_app._get_current_object(),
        )
        if async_mode:
            return jsonify(result), 202
        status = str(result.get("status") or "")
        http_status = 200
        if status == "needs_capability":
            http_status = 409
        elif status == "failed":
            http_status = 207
        elif status == "blocked":
            http_status = 400
        return jsonify(result), http_status
    except ValueError as exc:
        return jsonify({"ok": False, "success": False, "error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"ok": False, "success": False, "error": str(exc)}), 500
    finally:
        try:
            raw_conn.close()
        except Exception:
            pass


@core_bp.route('/admin/skills/<skill_id>/gencode_v3_build_status', methods=['GET'])
@login_required
def admin_skill_v3_build_status(skill_id: str):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    skill_key = str(skill_id or "").strip()
    if not skill_key:
        return jsonify({"ok": False, "error": "missing_skill_id"}), 400
    from core.gencode.services.v3_build_orchestrator_service import (
        STAGE_LABELS,
        get_orchestrator_job,
    )

    raw_conn = db.engine.raw_connection()
    try:
        job = get_orchestrator_job(raw_conn, skill_key)
        if not job:
            return jsonify({"ok": True, "job": None}), 200
        stage = str(job.get("stage") or "")
        job["stage_label"] = STAGE_LABELS.get(stage, stage)
        job["ui_status"] = (
            "建置中"
            if job.get("status") == "running"
            else str(job.get("final_status") or job.get("status") or "").upper()
        )
        return jsonify({"ok": True, "job": job}), 200
    finally:
        try:
            raw_conn.close()
        except Exception:
            pass


def _healer_telemetry_filters() -> dict[str, str]:
    return {
        "range_key": request.args.get("range", "all"),
        "mode": request.args.get("mode", ""),
        "environment": request.args.get("environment", ""),
        "data_origin": request.args.get("origin", ""),
    }


@core_bp.route('/admin/gencode/healer-telemetry', methods=['GET'])
@login_required
def admin_gencode_healer_telemetry():
    from core.guest_demo import is_guest_demo

    if not (current_user.is_admin or current_user.role == 'teacher') or is_guest_demo():
        return jsonify({"ok": False, "error": "forbidden"}), 403
    from core.gencode.v3_healer_telemetry import build_dashboard_payload

    raw_conn = db.engine.raw_connection()
    try:
        payload = build_dashboard_payload(raw_conn, **_healer_telemetry_filters())
        return jsonify({"ok": True, **payload}), 200
    except Exception as exc:
        current_app.logger.exception("Failed to build healer telemetry dashboard: %s", exc)
        return jsonify({"ok": False, "error": "healer_telemetry_unavailable"}), 500
    finally:
        try:
            raw_conn.close()
        except Exception:
            pass


@core_bp.route('/admin/gencode/healer-telemetry/export.csv', methods=['GET'])
@login_required
def admin_gencode_healer_telemetry_export():
    from core.guest_demo import is_guest_demo

    if not current_user.is_admin or is_guest_demo():
        return jsonify({"ok": False, "error": "forbidden"}), 403
    from core.gencode.v3_healer_telemetry import (
        export_events_csv,
        export_summary_csv,
        load_events,
        normalize_filters,
    )

    kind = "events" if request.args.get("kind") == "events" else "summary"
    filters = normalize_filters(**_healer_telemetry_filters())
    raw_conn = db.engine.raw_connection()
    try:
        events = load_events(raw_conn, **filters)
    finally:
        try:
            raw_conn.close()
        except Exception:
            pass
    body = export_events_csv(events) if kind == "events" else export_summary_csv(events)
    filename = f"v3_healer_telemetry_{kind}_{filters['range']}.csv"
    return Response(
        "\ufeff" + body,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@core_bp.route('/admin/skills/<skill_id>/gencode_v3_dryrun', methods=['POST'])
@login_required
def admin_run_skill_v3_dryrun(skill_id: str):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403

    payload = request.get_json(silent=True) or {}
    smoke = bool(payload.get("smoke") or request.args.get("smoke") in {"1", "true", "True"})
    verify = bool(payload.get("verify") or request.args.get("verify") in {"1", "true", "True"})
    force = bool(payload.get("force") or request.args.get("force") in {"1", "true", "True"})
    mode = str(payload.get("mode") or request.args.get("mode") or "auto").strip()
    limit_raw = payload.get("limit", request.args.get("limit"))
    limit = int(limit_raw) if str(limit_raw or "").strip().isdigit() else None
    # General UI must not send this. Reserved for controlled maintenance only.
    maintenance_override = bool(payload.get("maintenance_override") is True)

    skill_key = str(skill_id or "").strip()
    if not skill_key:
        return jsonify({"ok": False, "error": "missing_skill_id"}), 400

    from core.gencode.services.admin_gencode_action_service import (
        run_admin_v3_dryrun_publish_closed_loop_for_skill,
    )
    from core.gencode.services.v3_skill_capability_preflight_service import (
        CapabilityPreflightBlocked,
        assert_skill_allows_v3_rebuild,
    )
    from core.gencode.v3_production_publish_service import (
        resolve_and_validate_v3_publish_roots,
        V3PublishRootValidationError,
    )

    raw_conn = db.engine.raw_connection()
    try:
        try:
            capability = assert_skill_allows_v3_rebuild(
                raw_conn,
                skill_key,
                maintenance_override=maintenance_override,
            )
        except CapabilityPreflightBlocked as blocked:
            diagnostic = dict(blocked.diagnostic or {})
            return jsonify(
                {
                    "ok": False,
                    "success": False,
                    "error": "capability_preflight_blocked",
                    "error_code": "CAPABILITY_PREFLIGHT_BLOCKED",
                    "capability_status": diagnostic.get("capability_status"),
                    "allow_v3_rebuild": False,
                    "next_action": diagnostic.get("next_action"),
                    "diagnostic": diagnostic,
                    "message": (
                        "此技能尚未具備可重建的 domain 能力。"
                        "Gencode V3 只會使用既有 domain 能力重新建置，不會自行建立新 API。"
                    ),
                    "generation_started": False,
                    "tracker_written": False,
                    "published": False,
                }
            ), 409

        try:
            project_root_raw = str(payload.get("project_root", "") or "").strip()
            staging_root_raw = str(payload.get("staging_root", "") or "").strip()
            if not project_root_raw:
                project_root_raw = str(current_app.config.get("GENCODE_V3_PUBLISH_PROJECT_ROOT", "") or "").strip()
            if not staging_root_raw:
                staging_root_raw = str(current_app.config.get("GENCODE_V3_PUBLISH_STAGING_ROOT", "") or "").strip()

            project_path, staging_path = resolve_and_validate_v3_publish_roots(project_root_raw, staging_root_raw)
            project_root = str(project_path)
            staging_root = str(staging_path)
        except V3PublishRootValidationError as exc:
            res = {
                "success": False,
                "failed_stage": "publish_root_validation",
                "error": exc.error_code,
                "production_root_configured": exc.details.get("production_root_configured"),
                "staging_root_configured": exc.details.get("staging_root_configured"),
                "production_root_valid": exc.details.get("production_root_valid"),
                "staging_root_valid": exc.details.get("staging_root_valid"),
                "previous_production_preserved": True
            }
            return jsonify(res), 400
        except ValueError as exc:
            err_str = str(exc)
            if "integrity_gate" in err_str:
                return jsonify({
                    "status": "failed",
                    "reason": "integrity_gate_not_passed",
                    "details": err_str
                }), 400
            return jsonify({"ok": False, "error": err_str}), 400

        result = run_admin_v3_dryrun_publish_closed_loop_for_skill(
            conn=raw_conn,
            skill_id=skill_key,
            project_root=project_root,
            staging_root=staging_root,
            smoke=smoke,
            verify=verify,
            force=force,
            mode=mode,
            limit=limit,
        )
        result["capability"] = {
            "capability_status": capability.get("capability_status"),
            "allow_v3_rebuild": capability.get("allow_v3_rebuild"),
            "maintenance_override": bool(capability.get("maintenance_override")),
        }
    except V3PublishRootValidationError as exc:
        res = {
            "success": False,
            "failed_stage": "publish_root_validation",
            "error": exc.error_code,
            "production_root_configured": exc.details.get("production_root_configured"),
            "staging_root_configured": exc.details.get("staging_root_configured"),
            "production_root_valid": exc.details.get("production_root_valid"),
            "staging_root_valid": exc.details.get("staging_root_valid"),
            "previous_production_preserved": True
        }
        return jsonify(res), 400
    except ValueError as exc:
        err_str = str(exc)
        if "integrity_gate" in err_str:
            return jsonify({
                "status": "failed",
                "reason": "integrity_gate_not_passed",
                "details": err_str
            }), 400
        return jsonify({"ok": False, "error": err_str}), 400
    except Exception as exc:
        err_str = str(exc)
        if "integrity_gate" in err_str:
            return jsonify({
                "status": "failed",
                "reason": "integrity_gate_not_passed",
                "details": err_str
            }), 400
        return jsonify({"ok": False, "error": err_str}), 500
    finally:
        raw_conn.close()

    status_code = 200 if result.get("success") else 207
    return jsonify({"ok": bool(result.get("success")), **result}), status_code


@core_bp.route('/admin/skills/<skill_id>/v3_capability_preflight', methods=['GET'])
@login_required
def admin_skill_v3_capability_preflight(skill_id: str):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    from core.gencode.services.v3_skill_capability_preflight_service import (
        evaluate_skill_v3_capability,
    )

    skill_key = str(skill_id or "").strip()
    if not skill_key:
        return jsonify({"ok": False, "error": "missing_skill_id"}), 400
    raw_conn = db.engine.raw_connection()
    try:
        preflight = evaluate_skill_v3_capability(raw_conn, skill_key, probe_examples=True)
    finally:
        raw_conn.close()
    return jsonify({"ok": True, "preflight": preflight})


@core_bp.route('/admin/skills/<skill_id>/v3_capability_handoff', methods=['POST'])
@login_required
def admin_skill_v3_capability_handoff(skill_id: str):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    from core.gencode.services.v3_capability_handoff_service import (
        create_or_reuse_capability_handoff,
    )

    skill_key = str(skill_id or "").strip()
    if not skill_key:
        return jsonify({"ok": False, "error": "missing_skill_id"}), 400
    raw_conn = db.engine.raw_connection()
    try:
        result = create_or_reuse_capability_handoff(raw_conn, skill_key)
    finally:
        raw_conn.close()
    return jsonify(result)


@core_bp.route('/admin/skills/<skill_id>/v3_capability_ai_fill', methods=['POST'])
@login_required
def admin_skill_v3_capability_ai_fill(skill_id: str):
    """Phase-1 system AI capability fill → isolated candidate only (no promotion)."""
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    from core.gencode.services.v3_capability_ai_fill_service import (
        CapabilityAiFillError,
        run_system_ai_capability_fill,
    )

    skill_key = str(skill_id or "").strip()
    if not skill_key:
        return jsonify({"ok": False, "error": "missing_skill_id"}), 400
    payload = request.get_json(silent=True) or {}
    force_new = bool(payload.get("force_new") is True)
    raw_conn = db.engine.raw_connection()
    try:
        result = run_system_ai_capability_fill(
            raw_conn,
            skill_key,
            force_new=force_new,
        )
    except CapabilityAiFillError as exc:
        return jsonify(
            {
                "ok": False,
                "error": exc.code,
                "message": str(exc),
                "details": exc.details,
            }
        ), 409
    finally:
        raw_conn.close()

    status_code = 200 if result.get("ok") or result.get("reused") else 422
    if result.get("status") == "awaiting_admin_confirm":
        status_code = 200
    return jsonify(result), status_code


@core_bp.route('/admin/skills/<skill_id>/gencode_v3_publish', methods=['POST'])
@login_required
def admin_run_skill_v3_publish(skill_id: str):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return redirect(url_for('dashboard'))

    redirect_query = str(request.form.get("redirect_query", "") or "").strip()
    redirect_target = url_for("core.admin_skills")
    if redirect_query:
        redirect_target = f"{redirect_target}?{redirect_query.lstrip('?')}"

    try:
        if not _parse_admin_force_publish_flag(request.form.get("force_publish")):
            flash("正式發布需要明確確認", "danger")
            return redirect(redirect_target)

        skill_key = str(skill_id or "").strip()
        if not skill_key:
            raise ValueError("missing_skill_id")

        project_root, staging_root = _resolve_admin_v3_publish_roots()

        from core.gencode.services.admin_gencode_action_service import (
            run_admin_v3_publish_for_skill,
        )

        raw_conn = db.engine.raw_connection()
        try:
            result = run_admin_v3_publish_for_skill(
                conn=raw_conn,
                skill_id=skill_key,
                project_root=project_root,
                staging_root=staging_root,
                force_publish=True,
                strict_coverage=True,
            )
        finally:
            raw_conn.close()

        if str(result.get("status", "")).strip() == "production_published":
            flash("V3 技能已正式發布", "success")
            for warning in result.get("warnings") or []:
                flash(str(warning), "warning")
        elif str(result.get("status", "")).strip() == "rolled_back_after_failed_production_smoke":
            flash(
                f"正式發布失敗並已自動回滾: {result.get('production_smoke_error', 'production smoke failed')}",
                "danger",
            )
        else:
            flash(f"正式發布未完成: {result.get('status', 'unknown')}", "warning")
    except ValueError as e:
        from core.gencode.v3_production_publish_service import V3PublishRootValidationError
        if isinstance(e, V3PublishRootValidationError):
            flash(f"失敗原因: {e.error_code}", "danger")
        else:
            err_str = str(e)
            if "integrity_gate" in err_str:
                if request.is_json or request.accept_mimetypes.accept_json:
                    return jsonify({
                        "status": "failed",
                        "reason": "integrity_gate_not_passed",
                        "details": err_str
                    }), 400
                flash(f"失敗原因: 題目完整性驗證未通過 ({err_str})", "danger")
            else:
                flash(f"失敗原因: {e}", "danger")
    except Exception as e:
        err_str = str(e)
        if "integrity_gate" in err_str:
            if request.is_json or request.accept_mimetypes.accept_json:
                return jsonify({
                    "status": "failed",
                    "reason": "integrity_gate_not_passed",
                    "details": err_str
                }), 400
        flash(f"失敗原因: {e}", "danger")
    return redirect(redirect_target)


@core_bp.route('/admin/skills/<skill_id>/v3_repackage', methods=['POST'])
@login_required
def admin_run_skill_v3_repackage(skill_id: str):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"status": "failed", "details": "forbidden"}), 403

    skill_key = str(skill_id or "").strip()
    if not skill_key:
        return jsonify({"status": "failed", "details": "missing_skill_id"}), 400

    from core.gencode.services.v3_skill_coverage_service import get_v3_skill_component_coverage
    from core.gencode.services.admin_gencode_action_service import (
        run_admin_v3_publish_for_skill,
        _prepare_publish_staging_components,
    )
    from core.gencode.v3_production_publish_service import (
        resolve_and_validate_v3_publish_roots,
        V3PublishRootValidationError,
    )

    raw_conn = db.engine.raw_connection()
    try:
        coverage = get_v3_skill_component_coverage(raw_conn, skill_key)
        total_count = int(coverage.get("total_examples") or 0)
        verified_count = int(coverage.get("verified_count") or 0)

        if verified_count < 1:
            return jsonify({
                "status": "failed",
                "skill_key": skill_key,
                "verified_component_count": verified_count,
                "total_component_count": total_count,
                "publish_eligible": False,
                "publish_reason": "no_verified_components",
                "generator_specs_count": 0,
                "production_component_count": 0,
                "wrapper_path": None,
                "details": "No verified V3 components are available for repackaging."
            }), 200

        payload = request.get_json(silent=True) or {}
        project_root_raw = str(payload.get("project_root", "") or request.form.get("project_root", "") or "").strip()
        staging_root_raw = str(payload.get("staging_root", "") or request.form.get("staging_root", "") or "").strip()
        if not project_root_raw:
            project_root_raw = str(current_app.config.get("GENCODE_V3_PUBLISH_PROJECT_ROOT", "") or "").strip()
        if not staging_root_raw:
            staging_root_raw = str(current_app.config.get("GENCODE_V3_PUBLISH_STAGING_ROOT", "") or "").strip()

        try:
            project_path, staging_path = resolve_and_validate_v3_publish_roots(project_root_raw, staging_root_raw)
            project_root = str(project_path)
            staging_root = str(staging_path)
        except V3PublishRootValidationError as exc:
            return jsonify({
                "status": "failed",
                "skill_key": skill_key,
                "verified_component_count": verified_count,
                "total_component_count": total_count,
                "publish_eligible": False,
                "publish_reason": exc.error_code,
                "generator_specs_count": 0,
                "production_component_count": 0,
                "wrapper_path": None,
                "details": f"Publish root validation error: {exc.error_code}"
            }), 200

        try:
            _prepare_publish_staging_components(
                skill_id=skill_key,
                dryrun_base_dir=str(project_path / "reports" / "gencode_v3_dryrun"),
                staging_root=staging_root,
            )
        except Exception as exc:
            return jsonify({
                "status": "failed",
                "skill_key": skill_key,
                "verified_component_count": verified_count,
                "total_component_count": total_count,
                "publish_eligible": False,
                "publish_reason": "dryrun_components_missing",
                "generator_specs_count": 0,
                "production_component_count": 0,
                "wrapper_path": None,
                "details": f"Failed to prepare staging components: {exc}"
            }), 200

        try:
            result = run_admin_v3_publish_for_skill(
                conn=raw_conn,
                skill_id=skill_key,
                project_root=project_root,
                staging_root=staging_root,
                force_publish=True,
                strict_coverage=False,
            )
        except Exception as exc:
            err_msg = str(exc)
            publish_reason = err_msg
            if "integrity_gate" in err_msg:
                publish_reason = "integrity_gate_not_passed"
            elif "variation" in err_msg or "static" in err_msg or "collapse" in err_msg:
                publish_reason = "variation_gate_failed"
            elif "coverage" in err_msg:
                publish_reason = "coverage_incomplete"

            return jsonify({
                "status": "failed",
                "skill_key": skill_key,
                "verified_component_count": verified_count,
                "total_component_count": total_count,
                "publish_eligible": False,
                "publish_reason": publish_reason,
                "generator_specs_count": 0,
                "production_component_count": 0,
                "wrapper_path": None,
                "details": err_msg
            }), 200

        compile_data = result.get("compile") or {}
        generator_specs = compile_data.get("generator_specs") or []
        generator_specs_count = len(generator_specs)
        promote_data = result.get("promote") or {}
        wrapper_path = promote_data.get("thin_facade_path")

        return jsonify({
            "status": "success",
            "skill_key": skill_key,
            "verified_component_count": verified_count,
            "total_component_count": total_count,
            "publish_eligible": True,
            "publish_reason": "eligible" if verified_count >= total_count else "partial_coverage_repackaged",
            "generator_specs_count": generator_specs_count,
            "production_component_count": result.get("component_count", 0),
            "wrapper_path": wrapper_path,
            "details": f"Wrapper compiled successfully: {result.get('status')}"
        }), 200
    finally:
        raw_conn.close()


@core_bp.route('/examples/add', methods=['POST'])
@login_required
def admin_add_example():
    try:
        new_ex = TextbookExample(
            skill_id=request.form.get('skill_id'),
            problem_text=request.form.get('problem_text'),
            correct_answer=request.form.get('correct_answer', ''),
            detailed_solution=request.form.get('detailed_solution', ''),
            difficulty_level=int(request.form.get('difficulty_level', 1))
        )
        db.session.add(new_ex)
        db.session.commit()
        flash('????????', 'success')
    except Exception as e:
        flash(f'????剜??: {e}', 'danger')
    return redirect(url_for('core.admin_examples'))

@core_bp.route('/examples/delete/<int:example_id>', methods=['POST'])
@login_required
def admin_delete_example(example_id):
    ex = db.session.get(TextbookExample, example_id)
    if ex:
        db.session.delete(ex)
        db.session.commit()
        flash('??畸????', 'success')
    return redirect(url_for('core.admin_examples'))

@core_bp.route('/examples/<int:example_id>/details', methods=['GET'])
@login_required
def admin_get_example_details(example_id):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'success': False, 'message': 'Permission denied'}), 403
    try:
        ex = db.session.get(TextbookExample, example_id)
        if not ex:
            return jsonify({'success': False, 'message': 'Target unit not found'}), 404
        return jsonify({
            'success': True,
            'data': {
                'id': ex.id,
                'skill_id': ex.skill_id,
                'problem_text': ex.problem_text or '',
                'correct_answer': ex.correct_answer or '',
                'detailed_solution': ex.detailed_solution or '',
                'difficulty_level': ex.difficulty_level or 1,
                'notes': ex.notes or ''
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@core_bp.route('/examples/edit/<int:example_id>', methods=['POST'])
@login_required
def admin_edit_example(example_id):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        flash('Permission denied', 'error')
        return redirect(url_for('core.admin_examples'))
    try:
        ex = db.session.get(TextbookExample, example_id)
        if ex:
            ex.skill_id = request.form.get('skill_id')
            ex.problem_text = request.form.get('problem_text')
            ex.correct_answer = request.form.get('correct_answer', '')
            ex.detailed_solution = request.form.get('detailed_solution', '')
            ex.difficulty_level = int(request.form.get('difficulty_level', 1))
            db.session.commit()
            flash('?皝????', 'success')
    except Exception as e:
        flash(f'?皝??剜??: {e}', 'danger')
    return redirect(url_for('core.admin_examples'))

# ==========================================
# Prompt Management (Prompt ?桀??)
# ==========================================

@core_bp.route('/api/skills/<skill_id>/prompts', methods=['GET'])
@login_required
def api_get_skill_prompts(skill_id):
    prompts = SkillGenCodePrompt.query.filter_by(skill_id=skill_id).all()
    data = [{'id': p.id, 'model_tag': p.model_tag, 'system_prompt': p.system_prompt, 'user_prompt_template': p.user_prompt_template} for p in prompts]
    return jsonify({'success': True, 'data': data})

@core_bp.route('/api/skills/<skill_id>/prompts/save', methods=['POST'])
@login_required
def api_save_skill_prompt(skill_id):
    try:
        data = request.get_json()
        model_tag = data.get('model_tag')
        prompt = SkillGenCodePrompt.query.filter_by(skill_id=skill_id, model_tag=model_tag).first()
        
        if prompt:
            prompt.user_prompt_template = data.get('user_prompt_template')
            prompt.system_prompt = data.get('system_prompt')
            prompt.version += 1
        else:
            prompt = SkillGenCodePrompt(
                skill_id=skill_id, model_tag=model_tag,
                user_prompt_template=data.get('user_prompt_template'),
                system_prompt=data.get('system_prompt'), version=1
            )
            db.session.add(prompt)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Prompt saved'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@core_bp.route('/api/prompts/<int:prompt_id>', methods=['DELETE'])
@login_required
def api_delete_skill_prompt(prompt_id):
    try:
        prompt = db.session.get(SkillGenCodePrompt, prompt_id)
        if prompt:
            db.session.delete(prompt)
            db.session.commit()
        return jsonify({'success': True, 'message': '??畸????'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

# --------------------------------------------------------
# ???鼎????瞏叟???api_delete_skill_prompt ???
# --------------------------------------------------------

# ==========================================
# Prerequisites Management (?????鞈??
# ==========================================

@core_bp.route('/admin/prerequisites')
@login_required
def admin_prerequisites():
    if not (current_user.is_admin or current_user.role == "teacher"):
        flash('Permission denied', 'error')
        return redirect(url_for('dashboard'))
    
    # --- A. ?瞉 V2.0 ????謘潭扔??---
    # ?????????? Session ?殉朵??蹍L ??塗?蹓?????閰制??嚗?
    selected, filters_data = handle_curriculum_filters(request)
    
    # --- B. ?梁?????鈭亙眺 ---
    query = db.session.query(SkillInfo, SkillCurriculum).join(
        SkillCurriculum, SkillInfo.skill_id == SkillCurriculum.skill_id
    ).filter(SkillInfo.is_active.is_(True))
    
    # --- ?乾??????????---
    if selected['f_curriculum'] != 'all': 
        aliases = get_curriculum_aliases(selected['f_curriculum'])
        query = query.filter(SkillCurriculum.curriculum.in_(aliases))
    if selected['f_grade'] != 'all' and str(selected['f_grade']).isdigit(): 
        query = query.filter(SkillCurriculum.grade == int(selected['f_grade']))
    if selected['f_volume'] != 'all': 
        query = query.filter(SkillCurriculum.volume == selected['f_volume'])
    if selected['f_chapter'] != 'all': 
        query = query.filter(SkillCurriculum.chapter == selected['f_chapter'])
    if selected['f_section'] != 'all': # ?乾?謕?
        query = query.filter(SkillCurriculum.section == selected['f_section'])
    
    results = query.order_by(SkillCurriculum.display_order).all()
    
    # (?????? skills_list ??湔???...)
    skills_list = []
    seen_skill_ids = set()
    for skill_info, skill_curriculum in results:
        if skill_info.skill_id in seen_skill_ids: continue
        seen_skill_ids.add(skill_info.skill_id)
        skill_info.grade = skill_curriculum.grade
        skill_info.volume = skill_curriculum.volume
        skill_info.chapter = skill_curriculum.chapter
        skill_info.prereq_count = len(skill_info.prerequisites)
        skills_list.append(skill_info)

    return render_template('admin_prerequisites.html',
                           skills=skills_list,
                           filters=filters_data,
                           selected_filters=selected,
                           curriculum_map={
                               'junior_high': '國中',
                               'general': '普高',
                               'vocational': '技高',
                               'vocational_high': '技高',
                               'technical': '技高',
                               'junior': '國中',
                               'senior': '普高',
                               'general_high': '普高',
                               'senior_high': '普高'
                           },
                           grade_map={str(g):str(g) for g in filters_data['grades']},
                           username=current_user.username)

@core_bp.route('/api/skills/<string:skill_id>/prerequisites', methods=['GET'])
@login_required
def api_get_prerequisites(skill_id):
    try:
        skill = db.session.get(SkillInfo, skill_id)
        if not skill: return jsonify({"success": False, "message": "Skill not found"}), 404
        prereqs = skill.prerequisites
        if guest_demo_curriculum():
            visible = {s.skill_id for s in _scoped_skill_query(SkillInfo.query).filter(
                SkillInfo.skill_id.in_([p.skill_id for p in prereqs])
            )}
            prereqs = [p for p in prereqs if p.skill_id in visible]
        data = [{'skill_id': p.skill_id, 'skill_ch_name': p.skill_ch_name} for p in prereqs]
        return jsonify({"success": True, "data": data})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@core_bp.route('/api/skills/<string:skill_id>/prerequisites', methods=['POST'])
@login_required
def api_add_prerequisite(skill_id):
    if not (current_user.is_admin or current_user.role == "teacher"): return jsonify({"success": False}), 403
    try:
        data = request.get_json()
        prereq_id = data.get('prereq_id')
        target = db.session.get(SkillInfo, skill_id)
        prereq = db.session.get(SkillInfo, prereq_id)
        
        if not target or not prereq: return jsonify({"success": False, "message": "Skill not found"}), 404
        if skill_id == prereq_id: return jsonify({"success": False, "message": "????閮???豢?"}), 400
        
        if prereq not in target.prerequisites:
            target.prerequisites.append(prereq)
            db.session.commit()
        return jsonify({"success": True})
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500

@core_bp.route('/api/skills/<string:skill_id>/prerequisites/<string:prereq_id>', methods=['DELETE'])
@login_required
def api_remove_prerequisite(skill_id, prereq_id):
    if not (current_user.is_admin or current_user.role == "teacher"): return jsonify({"success": False}), 403
    try:
        target = db.session.get(SkillInfo, skill_id)
        prereq = db.session.get(SkillInfo, prereq_id)
        
        if target and prereq and prereq in target.prerequisites:
            target.prerequisites.remove(prereq)
            db.session.commit()
        return jsonify({"success": True})
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500

@core_bp.route('/api/skills/search', methods=['GET'])
@login_required
def api_search_skills():
    term = request.args.get('term', '').strip()
    if not term: return jsonify({"results": []})
    
    query = _scoped_skill_query(db.session.query(SkillInfo)).filter(
        SkillInfo.is_active.is_(True),
        db.or_(
            SkillInfo.skill_id.like(f'%{term}%'),
            SkillInfo.skill_ch_name.like(f'%{term}%')
        )
    ).limit(20)
    
    results = [{'id': s.skill_id, 'text': f"{s.skill_ch_name} ({s.skill_id})"} for s in query.all()]
    return jsonify({"results": results})

@core_bp.route('/admin/init_db', methods=['POST'])
@login_required
def init_db_route():
    try:
        # Explicit admin init may re-seed bridges for skills that already exist.
        init_db(db.engine, seed_bridges=True)
        flash('資料庫結構初始化完成（含主動 bridge sync）', 'success')
    except Exception as e:
        flash(f'初始化失敗: {e}', 'error')
    return redirect(url_for('core.db_maintenance'))

@core_bp.route('/admin/import_skills', methods=['POST'])
@login_required
def import_skills():
    if not current_user.is_admin: return jsonify({"success": False}), 403
    try:
        from core.data_importer import import_skills_from_json
        count = import_skills_from_json()
        return jsonify({"success": True, "message": f"Imported {count} skills."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@core_bp.route('/admin/import_curriculum', methods=['POST'])
@login_required
def import_curriculum():
    if not current_user.is_admin: return jsonify({"success": False}), 403
    try:
        from core.data_importer import import_curriculum_from_json
        count = import_curriculum_from_json()
        return jsonify({"success": True, "message": f"Imported {count} curriculum rows."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

# ==========================================
# Dropdown APIs (????閰制????)
# ==========================================

@core_bp.route('/api/get_grades')
@login_required
def api_get_grades():
    curriculum = _requested_curriculum(request.args.get('curriculum'))
    if not curriculum: return jsonify([])
    aliases = get_curriculum_aliases(curriculum)
    query = db.session.query(distinct(SkillCurriculum.grade)).filter(SkillCurriculum.curriculum.in_(aliases))
    grades = sorted([row[0] for row in query.filter(SkillCurriculum.grade != None).all()])
    return jsonify(grades)

@core_bp.route('/api/get_volumes')
@login_required
def api_get_volumes():
    curriculum = _requested_curriculum(request.args.get('curriculum'))
    grade = request.args.get('grade')
    if not curriculum or not grade: return jsonify([])
    try:
        grade = int(grade)
    except:
        return jsonify([])
        
    aliases = get_curriculum_aliases(curriculum)
    query = db.session.query(distinct(SkillCurriculum.volume)).filter(
        SkillCurriculum.curriculum.in_(aliases),
        SkillCurriculum.grade == grade
    )
    volumes = [row[0] for row in query.all()]
    return jsonify(volumes)

@core_bp.route('/api/get_chapters')
@login_required
def api_get_chapters():
    curriculum = _requested_curriculum(request.args.get('curriculum'))
    grade = request.args.get('grade')
    volume = request.args.get('volume')
    if not all([curriculum, grade, volume]): return jsonify([])
    try:
        grade = int(grade)
    except:
        return jsonify([])

    aliases = get_curriculum_aliases(curriculum)
    query = db.session.query(distinct(SkillCurriculum.chapter)).filter(
        SkillCurriculum.curriculum.in_(aliases),
        SkillCurriculum.grade == grade,
        SkillCurriculum.volume == volume
    )
    chapters = sorted((row[0] for row in query.all()), key=chapter_natural_sort_key)
    return jsonify(chapters)

@core_bp.route('/api/get_sections')
@login_required
def api_get_sections():
    curriculum = _requested_curriculum(request.args.get('curriculum'))
    grade = request.args.get('grade')
    volume = request.args.get('volume')
    chapter = request.args.get('chapter')
    if not all([curriculum, grade, volume, chapter]): return jsonify([])
    try:
        grade = int(grade)
    except:
        return jsonify([])

    aliases = get_curriculum_aliases(curriculum)
    query = db.session.query(distinct(SkillCurriculum.section)).filter(
        SkillCurriculum.curriculum.in_(aliases),
        SkillCurriculum.grade == grade,
        SkillCurriculum.volume == volume,
        SkillCurriculum.chapter == chapter
    )
    sections = [row[0] for row in query.all()]
    return jsonify(sections)

# API: ?潘撓貔?鞈????鞈???
@core_bp.route('/api/check_ghost_skills', methods=['GET'])
@login_required
def api_check_ghost_skills():
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'error': 'Permission denied'}), 403
    try:
        skills_dir = os.path.join(current_app.root_path, 'skills')
        if not os.path.exists(skills_dir): return jsonify([])
        py_files = [f[:-3] for f in os.listdir(skills_dir) if f.endswith('.py') and f != '__init__.py']
        db_skills = [s.skill_id for s in SkillInfo.query.all()]
        ghost_skills = [f for f in py_files if f not in db_skills]
        return jsonify(ghost_skills)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==========================================
# AI Prompt Settings (??? AI Prompt ??塗?桀??)
# ==========================================

@core_bp.route('/admin/ai_prompt_settings')
@login_required
def ai_prompt_settings_page():
    """Show AI settings page."""
    if not (current_user.is_admin or current_user.role == 'teacher'):
        flash('Permission denied', 'error')
        return redirect(url_for('dashboard'))
    snapshot = get_ai_settings_snapshot()
    return render_template(
        'ai_prompt_settings.html',
        username=current_user.username,
        cloud_model=snapshot.get("ai_cloud_model", Config.DEFAULT_CLOUD_MODEL),
        supported_cloud_models=list(Config.SUPPORTED_CLOUD_MODELS),
        google_model_options=get_google_model_options(),
    )


def _sanitize_role_overrides(raw_roles):
    if not isinstance(raw_roles, dict):
        return {}
    valid_presets = set(Config.CODER_PRESETS.keys())
    cleaned = {}
    for role in AI_ROLE_KEYS:
        value = raw_roles.get(role)
        if isinstance(value, str) and value in valid_presets:
            cleaned[role] = value
    return cleaned


def _to_bool(value, default=False):
    if isinstance(value, bool):
        return value
    if value is None:
        return default
    if isinstance(value, (int, float)):
        return bool(value)
    text_value = str(value).strip().lower()
    if text_value in ('true', '1', 'yes', 'on'):
        return True
    if text_value in ('false', '0', 'no', 'off'):
        return False
    return default


def _normalize_cloud_model(model_name):
    return normalize_google_model_id(model_name, allow_fallback=True)


def _cloud_preset_key_from_model(cloud_model):
    cloud_model = _normalize_cloud_model(cloud_model)
    return cloud_model if cloud_model in Config.CODER_PRESETS else Config.DEFAULT_CLOUD_MODEL


def _generate_model_roles(ai_mode, available_models, cloud_model=None):
    roles = {}
    # architect must be in the formal role map (Edge local / Hybrid cloud-oriented).
    # system_coder remains UI-compat only and is stripped by AI_ROLE_KEYS sanitize.
    ROLE_LIST = ['architect', 'vision_analyzer', 'coder', 'tutor', 'classifier', 'system_coder', 'default']
    selected_cloud_preset = _cloud_preset_key_from_model(cloud_model)
    
    def pick_gemini_model():
        keys = [m['key'] for m in available_models]
        if selected_cloud_preset in keys:
            return selected_cloud_preset
        if selected_cloud_preset in Config.CODER_PRESETS:
            return selected_cloud_preset
        if Config.DEFAULT_CLOUD_MODEL in keys:
            return Config.DEFAULT_CLOUD_MODEL
        for k in keys:
            if 'gemini' in k.lower():
                return k
        return selected_cloud_preset
        
    def pick_edge_model():
        if not available_models: return ''
        keys = [m['key'] for m in available_models]
        if 'qwen3-vl-8b' in keys: return 'qwen3-vl-8b'
        for k in keys:
            if 'qwen3-vl-8b' in k.lower(): return k
        for k in keys:
            lk = k.lower()
            if 'qwen' in lk and 'vl' in lk: return k
        for k in keys:
            if 'qwen3-8b' in k.lower(): return k
        for k in keys:
            if 'qwen' in k.lower(): return k
        return keys[0]
        
    def pick_qwen_text_model():
        if not available_models: return ''
        keys = [m['key'] for m in available_models]
        if 'qwen3-8b' in keys: return 'qwen3-8b'
        for k in keys:
            lk = k.lower()
            if 'qwen3-8b' in lk and 'vl' not in lk: return k
        for k in keys:
            if 'qwen3' in k.lower(): return k
        for k in keys:
            if 'qwen' in k.lower(): return k
        return keys[0]

    if ai_mode == 'cloud':
        g_model = pick_gemini_model()
        for r in ROLE_LIST:
            roles[r] = g_model
    elif ai_mode == 'edge':
        e_model = pick_edge_model()
        for r in ROLE_LIST:
            roles[r] = e_model
    else: # hybrid — role split at resolve time; no failure-time Cloud upgrade
        g_model = pick_gemini_model()
        q_model = pick_qwen_text_model()
        roles['architect'] = g_model
        roles['vision_analyzer'] = g_model
        roles['coder'] = q_model
        roles['tutor'] = g_model
        roles['classifier'] = q_model
        roles['system_coder'] = q_model
        roles['default'] = q_model

    return roles


def _build_ai_settings_payload(prompt, updated_at):
    from models import SystemSetting
    ai_mode_setting = SystemSetting.query.filter_by(key='ai_mode').first()
    ai_mode = ai_mode_setting.value if ai_mode_setting else 'cloud'
    cloud_model_setting = SystemSetting.query.filter_by(key=SETTING_AI_CLOUD_MODEL).first()
    cloud_model = _normalize_cloud_model(cloud_model_setting.value if cloud_model_setting else Config.DEFAULT_CLOUD_MODEL)

    available_models = get_available_model_presets()
    model_roles = _generate_model_roles(ai_mode, available_models, cloud_model=cloud_model)
    gemini_api_key, _gemini_key_source = resolve_gemini_api_key()
    has_gemini_api_key = bool(gemini_api_key)

    return {
        'success': True,
        'prompt': prompt,
        'updated_at': updated_at,
        'ai_mode': ai_mode,
        'cloud_model': cloud_model,
        'supported_cloud_models': list(Config.SUPPORTED_CLOUD_MODELS),
        'google_model_options': get_google_model_options(),
        'ai_model_roles': model_roles,
        'available_models': available_models,
        'has_gemini_api_key': has_gemini_api_key,
        'masked_gemini_api_key': mask_api_key_last4(gemini_api_key),
    }


def _parse_required_variables(raw_value):
    if not raw_value:
        return []
    val_str = str(raw_value).strip()
    if val_str == '[]':
        return []
    import json
    try:
        if val_str.startswith('[') and val_str.endswith(']'):
            parsed = json.loads(val_str)
            if isinstance(parsed, list):
                return [str(item).strip() for item in parsed if item and str(item).strip()]
    except Exception:
        pass
    return [item.strip() for item in val_str.split(',') if item and item.strip()]


@core_bp.route('/admin/ai_prompt_settings/list')
@login_required
def list_prompt_templates():
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'success': False, 'message': 'Permission denied'}), 403
    try:
        templates = (
            PromptTemplate.query.order_by(PromptTemplate.prompt_key.asc()).all()
        )
        rows = []
        from datetime import timezone, timedelta
        tw_tz = timezone(timedelta(hours=8))
        
        for item in templates:
            updated_str = None
            if item.updated_at:
                try:
                    utc_dt = item.updated_at.replace(tzinfo=timezone.utc)
                    tw_dt = utc_dt.astimezone(tw_tz)
                    updated_str = tw_dt.strftime('%Y-%m-%d %H:%M:%S')
                except Exception:
                    updated_str = item.updated_at.strftime('%Y-%m-%d %H:%M:%S')

            rows.append({
                'prompt_key': item.prompt_key,
                'title': item.title,
                'category': item.category,
                'description': item.description,
                'usage_context': item.usage_context,
                'used_in': item.used_in,
                'example_trigger': item.example_trigger,
                'content': item.content,
                'default_content': item.default_content,
                'required_variables': item.required_variables or '',
                'is_active': bool(item.is_active),
                'updated_at': updated_str,
            })
        return jsonify({'success': True, 'prompts': rows, 'items': rows})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@core_bp.route('/admin/ai_prompt_settings/prompt/update', methods=['POST'])
@login_required
def update_prompt_template_content():
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'success': False, 'message': 'Permission denied'}), 403
    try:
        import logging
        logger = logging.getLogger(__name__)

        data = request.get_json(silent=True)
        if not data:
            data = request.form.to_dict()
            if not data:
                logger.error("[admin debug] /prompt/update 400: Payload is completely missing or unparseable")
                return jsonify({'success': False, 'message': 'Payload is missing or unparseable. Did you forget application/json?'}), 400

        prompt_key = str(data.get('prompt_key', '')).strip()
        content = str(data.get('content', '')).strip()
        
        logger.info(f"[admin debug] /prompt/update received: key='{prompt_key}', content length={len(content)}")

        if not prompt_key:
            logger.error("[admin debug] /prompt/update 400: prompt_key is missing")
            return jsonify({'success': False, 'message': 'prompt_key is required'}), 400
        if not content:
            logger.error("[admin debug] /prompt/update 400: content is empty")
            return jsonify({'success': False, 'message': 'content cannot be empty'}), 400

        template = PromptTemplate.query.filter_by(prompt_key=prompt_key).first()
        is_new = False
        if not template:
            logger.warning(f"[admin debug] /prompt/update: '{prompt_key}' not found in DB. Creating new entry.")
            template = PromptTemplate(prompt_key=prompt_key, is_active=True, title=prompt_key)
            db.session.add(template)
            is_new = True

        required_vars = []
        if template.required_variables:
            required_vars = _parse_required_variables(template.required_variables)
            
        if not required_vars:
            logger.info("[admin debug] /prompt/update skip required variable validation (empty list)")
        else:
            missing = [var_name for var_name in required_vars if f'{{{var_name}}}' not in content]
            if missing:
                err_msg = f"Missing required variables in prompt: {', '.join(missing)}"
                logger.error(f"[admin debug] /prompt/update 400: {err_msg}")
                return jsonify({'success': False, 'message': err_msg}), 400

        template.content = content
        template.updated_at = datetime.utcnow()
        db.session.commit()
        logger.info(f"[admin debug] /prompt/update success: {'Created' if is_new else 'Updated'} key='{prompt_key}', category='{template.category}', commit success")
        return jsonify({'success': True, 'message': f'Prompt template {"created" if is_new else "updated"}'})
    except Exception as e:
        db.session.rollback()
        import traceback
        import logging
        logging.getLogger(__name__).error(f"[admin debug] /prompt/update 500: {e}\n{traceback.format_exc()}")
        return jsonify({'success': False, 'message': str(e)}), 500


@core_bp.route('/admin/ai_prompt_settings/prompt/reset', methods=['POST'])
@login_required
def reset_prompt_template_content():
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'success': False, 'message': 'Permission denied'}), 403
    try:
        data = request.get_json(silent=True) or {}
        prompt_key = str(data.get('prompt_key', '')).strip()
        if not prompt_key:
            return jsonify({'success': False, 'message': 'prompt_key is required'}), 400

        template = PromptTemplate.query.filter_by(prompt_key=prompt_key).first()
        if not template:
            return jsonify({'success': False, 'message': f'Prompt not found: {prompt_key}'}), 404

        template.content = template.default_content
        template.updated_at = datetime.utcnow()
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Prompt template reset',
            'content': template.content,
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@core_bp.route('/admin/ai_prompt_settings/get')
@login_required
def get_ai_prompt_setting():
    """API: Return prompt + AI control center settings."""
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'success': False, 'message': 'Permission denied'}), 403
    try:
        from core.prompts.registry import get_prompt_with_source
        apply_ai_runtime_settings()
        content, source = get_prompt_with_source("handwriting_feedback_prompt", "ai_analyzer_prompt")
        return jsonify(_build_ai_settings_payload(
            prompt=content, 
            updated_at=None
        ))
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@core_bp.route('/admin/ai_prompt_settings/check_api_key', methods=['GET'])
@login_required
def check_gemini_api_key_status():
    """API: Return Gemini API key availability without exposing key content."""
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'success': False, 'message': 'Permission denied'}), 403
    try:
        api_key, source = resolve_gemini_api_key()
        has_api_key = bool(api_key)
        return jsonify({
            'has_api_key': has_api_key,
            'source': source,
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@core_bp.route('/admin/check_api_key', methods=['GET'])
@login_required
def admin_check_api_key():
    """API: Return API key status with masked key for safe verification."""
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'success': False, 'message': 'Permission denied'}), 403
    try:
        api_key, source = resolve_gemini_api_key()
        return jsonify({
            "has_api_key": bool(api_key),
            "masked_key": mask_api_key(api_key),
            "source": source,
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@core_bp.route('/admin/ai_prompt_settings/check_api_key_masked', methods=['GET'])
@login_required
def check_gemini_api_key_masked_status():
    """API: Return masked Gemini API key for safe verification."""
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'success': False, 'message': 'Permission denied'}), 403
    try:
        api_key, source = resolve_gemini_api_key()
        has_api_key = bool(api_key)
        masked_key = mask_api_key(api_key)

        return jsonify({
            'has_api_key': has_api_key,
            'source': source,
            'masked_key': masked_key,
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@core_bp.route('/admin/ai_prompt_settings/clear_api_key', methods=['POST'])
@login_required
def clear_gemini_api_key():
    """Clear the project-local environment key without touching database settings."""
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'success': False, 'message': 'Permission denied'}), 403
    try:
        from core.env_secrets import update_gemini_api_key
        update_gemini_api_key(None)
        return jsonify({'success': True, 'has_api_key': False, 'masked_key': None})
    except Exception:
        current_app.logger.exception("Failed to clear environment-managed Gemini API key")
        return jsonify({'success': False, 'message': 'Failed to clear API key'}), 500


@core_bp.route('/admin/ai_prompt_settings/update', methods=['POST'])
@login_required
def update_ai_prompt_setting():
    """API: Update prompt + AI control center settings."""
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'success': False, 'message': 'Permission denied'}), 403
    try:
        from models import SystemSetting
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {}
        form_data = request.form if request.form else {}

        if 'prompt' in data:
            new_prompt = str(data.get('prompt', '')).strip()
            if not new_prompt:
                return jsonify({'success': False, 'message': 'Prompt cannot be empty'}), 400
            if '{context}' not in new_prompt or '{prereq_text}' not in new_prompt:
                return jsonify({'success': False, 'message': 'Prompt must include {context} and {prereq_text}'}), 400
            set_system_setting_value('ai_analyzer_prompt', new_prompt, 'AI analyzer prompt')

        cloud_model_input = data.get('cloud_model')
        if cloud_model_input is None:
            cloud_model_input = form_data.get('cloud_model')
        if ('cloud_model' in data) or ('cloud_model' in form_data):
            try:
                cloud_model = normalize_google_model_id(cloud_model_input)
            except ValueError:
                return jsonify({'success': False, 'message': 'Unknown or unsupported Gemini model id'}), 400
            set_system_setting_value(SETTING_AI_CLOUD_MODEL, cloud_model, 'Cloud Gemini model for cloud/hybrid runtime')
        else:
            cloud_model = _normalize_cloud_model(cloud_model_input or Config.DEFAULT_CLOUD_MODEL)

        ai_mode_raw = data.get('ai_mode')
        if ai_mode_raw is None:
            ai_mode_raw = form_data.get('ai_mode')
        ai_mode = str(ai_mode_raw or '').strip()
        if ai_mode:
            if ai_mode not in ('cloud', 'edge', 'hybrid'):
                return jsonify({'success': False, 'message': 'Invalid ai_mode'}), 400
            set_system_setting_value('ai_mode', ai_mode, 'Global AI Mode')

            # Backwards compatibility / map updates
            if ai_mode == 'cloud':
                set_system_setting_value(SETTING_AI_GLOBAL_STRATEGY, 'cloud_first', 'Global AI strategy')
            elif ai_mode == 'edge':
                set_system_setting_value(SETTING_AI_GLOBAL_STRATEGY, 'local_first', 'Global AI strategy')
            elif ai_mode == 'hybrid':
                set_system_setting_value(SETTING_AI_GLOBAL_STRATEGY, 'hybrid_balanced', 'Global AI strategy')

            model_roles = _generate_model_roles(ai_mode, get_available_model_presets(), cloud_model=cloud_model)
            cleaned_roles = _sanitize_role_overrides(model_roles)
            set_system_setting_value(SETTING_AI_MODEL_ROLES, cleaned_roles, 'AI role model map (JSON)')

        db.session.commit()
        apply_ai_runtime_settings()
        return jsonify({'success': True, 'message': 'AI settings updated'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@core_bp.route('/admin/ai_prompt_settings/reset', methods=['POST'])
@login_required
def reset_ai_prompt_setting():
    """API: Reset prompt only or all AI settings."""
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({'success': False, 'message': 'Permission denied'}), 403
    try:
        from models import SystemSetting
        from core.ai_analyzer import DEFAULT_PROMPT

        data = request.get_json(silent=True) or {}
        reset_scope = str(data.get('scope', 'prompt_only')).strip().lower()
        if reset_scope not in ('prompt_only', 'all'):
            return jsonify({'success': False, 'message': 'Invalid reset scope'}), 400

        setting = SystemSetting.query.filter_by(key='ai_analyzer_prompt').first()
        if setting:
            setting.value = DEFAULT_PROMPT
            setting.updated_at = datetime.utcnow()
        else:
            db.session.add(SystemSetting(
                key='ai_analyzer_prompt',
                value=DEFAULT_PROMPT,
                description='AI analyzer prompt',
            ))

        if reset_scope == 'all':
            set_system_setting_value('ai_mode', 'cloud', 'Global AI Mode')
            set_system_setting_value(SETTING_AI_GLOBAL_STRATEGY, 'cloud_first', 'Global AI strategy')
            set_system_setting_value(SETTING_AI_CLOUD_MODEL, Config.DEFAULT_CLOUD_MODEL, 'Cloud Gemini model for cloud/hybrid runtime')
            model_roles = _generate_model_roles('cloud', get_available_model_presets(), cloud_model=Config.DEFAULT_CLOUD_MODEL)
            set_system_setting_value(SETTING_AI_MODEL_ROLES, _sanitize_role_overrides(model_roles), 'AI role model map')

        db.session.commit()
        apply_ai_runtime_settings()
        if reset_scope == 'all':
            return jsonify({'success': True, 'message': 'Prompt and AI settings reset'})
        return jsonify({'success': True, 'message': 'Prompt reset'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@core_bp.route('/admin/textbook-examples/<int:id>/v3-preview', methods=['GET'])
@login_required
def admin_example_v3_preview_page(id: int):
    from flask import abort, render_template
    if not current_user.is_admin:
        abort(403)

    example_id = id
    textbook_example = db.session.get(TextbookExample, example_id)
    if not textbook_example:
        abort(404)

    from core.gencode.services.v3_component_preview_service import resolve_preview_component

    try:
        resolved = resolve_preview_component(example_id)
    except Exception as e:
        from core.gencode.services.component_tracker_service import _fetch_tracker_row, derive_component_id
        from models import SkillInfo

        skill_id = str(textbook_example.skill_id or "").strip()
        skill_info = db.session.get(SkillInfo, skill_id)
        skill_name = skill_info.skill_ch_name if skill_info else skill_id

        raw_conn = db.engine.raw_connection()
        try:
            tracker = _fetch_tracker_row(raw_conn, textbook_example_id=example_id)
        except Exception:
            tracker = None
        finally:
            raw_conn.close()

        component_id = str((tracker or {}).get("component_id") or "").strip() or derive_component_id(example_id)

        resolved = {
            "textbook_example_id": example_id,
            "skill_id": skill_id,
            "skill_name": skill_name,
            "component_id": component_id,
            "artifact_source": "unknown",
            "artifact_path": "未生成",
            "updated_at": (tracker or {}).get("updated_at") if tracker else None,
            "production_contains_latest": False,
        }

    return render_template("admin_v3_example_preview.html", **resolved)


@core_bp.route('/admin/textbook-examples/<int:id>/v3-preview/generate', methods=['POST'])
@login_required
def admin_example_v3_preview_generate(id: int):
    from flask import jsonify
    if not current_user.is_admin:
        return jsonify({
            "success": False,
            "error_code": "forbidden",
            "message": "權限不足"
        }), 403

    example_id = id
    textbook_example = db.session.get(TextbookExample, example_id)
    if not textbook_example:
        return jsonify({
            "success": False,
            "error_code": "example_not_found",
            "message": "教材例題不存在"
        }), 404

    import random
    seed = random.randint(1, 1000000)

    from core.gencode.services.v3_component_preview_service import generate_component_preview

    try:
        result = generate_component_preview(example_id, seed=seed, persist=False)
        return jsonify(result), 200
    except ValueError as e:
        return jsonify({
            "success": False,
            "error_code": "invalid_parameters",
            "message": str(e),
            "detail": str(e)
        }), 400
    except FileNotFoundError as e:
        return jsonify({
            "success": False,
            "error_code": "generate_file_not_found",
            "message": "找不到生成例題檔案",
            "detail": f"請先執行重新生成：{e}"
        }), 404
    except TimeoutError as e:
        return jsonify({
            "success": False,
            "error_code": "component_generate_timeout",
            "message": "例題生成超時",
            "detail": str(e)
        }), 408
    except Exception as e:
        import traceback
        return jsonify({
            "success": False,
            "error_code": "component_generate_failed",
            "message": "生成例題失敗",
            "detail": f"{e.__class__.__name__}: {e}\n{traceback.format_exc()}"
        }), 400


@core_bp.route('/admin/domain-bootstrap/gaps/<gap_id>', methods=['GET'])
@login_required
def admin_domain_bootstrap_get_gap(gap_id: str):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    from core.gencode.services.domain_bootstrap_action_service import get_domain_gap_report

    try:
        return jsonify({"ok": True, **get_domain_gap_report(gap_id)})
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 404


@core_bp.route('/admin/domain-bootstrap/gaps/<gap_id>/cost-estimate', methods=['GET'])
@login_required
def admin_domain_bootstrap_cost_estimate(gap_id: str):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    from core.gencode.services.domain_bootstrap_action_service import estimate_domain_bootstrap_cost

    allow_ai = request.args.get("allow_ai") in {"1", "true", "True"}
    return jsonify({"ok": True, "cost_estimate": estimate_domain_bootstrap_cost(gap_id, allow_ai=allow_ai)})


@core_bp.route('/admin/domain-bootstrap/gaps/<gap_id>/start', methods=['POST'])
@login_required
def admin_domain_bootstrap_start(gap_id: str):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    from core.gencode.services.domain_bootstrap_action_service import start_domain_bootstrap

    payload = request.get_json(silent=True) or {}
    allow_ai = bool(payload.get("allow_ai"))
    result = start_domain_bootstrap(gap_id, allow_ai=allow_ai)
    return jsonify({"ok": True, **result})


@core_bp.route('/admin/domain-bootstrap/gaps/<gap_id>/status', methods=['GET'])
@login_required
def admin_domain_bootstrap_status(gap_id: str):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    from core.gencode.services.domain_bootstrap_action_service import get_bootstrap_status

    try:
        return jsonify({"ok": True, **get_bootstrap_status(gap_id)})
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 404


@core_bp.route('/admin/domain-bootstrap/gaps/<gap_id>/preview', methods=['GET'])
@login_required
def admin_domain_bootstrap_preview(gap_id: str):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    from core.gencode.services.domain_bootstrap_action_service import get_candidate_preview

    try:
        return jsonify({"ok": True, "preview": get_candidate_preview(gap_id)})
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 404


@core_bp.route('/admin/domain-bootstrap/gaps/<gap_id>/approve', methods=['POST'])
@login_required
def admin_domain_bootstrap_approve(gap_id: str):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    from core.gencode.services.domain_bootstrap_action_service import approve_domain_bootstrap

    payload = request.get_json(silent=True) or {}
    result = approve_domain_bootstrap(gap_id, teacher_answers=payload)
    return jsonify({"ok": bool(result.get("approved")), **result})


@core_bp.route('/admin/domain-bootstrap/gaps/<gap_id>/reject', methods=['POST'])
@login_required
def admin_domain_bootstrap_reject(gap_id: str):
    if not (current_user.is_admin or current_user.role == 'teacher'):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    from core.gencode.services.domain_bootstrap_action_service import reject_domain_bootstrap

    return jsonify({"ok": True, **reject_domain_bootstrap(gap_id)})

