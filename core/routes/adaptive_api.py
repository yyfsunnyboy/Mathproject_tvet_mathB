# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import re
import base64
import hashlib
import uuid
from datetime import datetime, timezone
from pathlib import Path

from flask import jsonify, request, session, current_app
from flask_login import current_user, login_required

from core.adaptive.judge import judge_answer_with_feedback
from core.ai_conversation_context import add_turn as add_ai_context_turn
from core.ai_conversation_context import format_for_prompt as format_ai_context_for_prompt
from core.gencode.answer_grading import build_correct_answer_display
from core.gencode.choice_math_display import normalize_choice_displays
from core.handwriting_ai_check import (
    BLANK_CANVAS_FEEDBACK,
    HandwritingCheckContext,
    _looks_blank_image,
    build_handwriting_check_response,
)
from core.guest_demo import guest_demo_allowed, is_guest_demo
from . import practice_bp
from core.adaptive.session_engine import submit_and_get_next
from core.vocational_math_b4.adaptive.b4_chapter1_deterministic_allowlist import (
    ordered_b4_chapter1_skills,
)
# Phase 6N: B4 Chapter 2 chapter-mode handler
from core.vocational_math_b4.services.b4_chap2_chapter_mode import (
    build_b4_chap2_chapter_response,
    build_b4_chap2_chapter_runtime_store_entry,
)


_MAX_RUNTIME_SESSIONS = 2
_MAX_TEXT_LEN = 240
_MAX_ANSWER_LEN = 80
_MAX_SUBSKILLS = 6
_MAX_RECENT_RESULTS = 4
_MAX_ROUTING_TIMELINE = 12
_ROUTING_STATE_ALLOWLIST = {
    "mode",
    "current_skill",
    "current_mode",
    "in_remediation",
    "origin_skill",
    "origin_family",
    "remediation_skill",
    "remediation_subskill",
    "bridge_remaining",
    "lock_min_steps",
    "steps_taken",
    "recent_results",
    "remediation_mastery",
    "last_result",
    "return_to_mainline",
    "scenario_stage",
    "demo_start_forced",
    "demo_first_remediation_forced",
    "demo_first_return_forced",
    "milestone_event",
    "milestone_flash_available",
    "unit_completed",
    "local_remediation_completed",
    "assessment_completed",
    "routing_summary",
    "routing_timeline",
}


def _trim_text(value: object, *, max_len: int) -> str:
    text = str(value or "").strip()
    if len(text) <= max_len:
        return text
    return text[:max_len]


def _to_bool_list(value: object, *, max_len: int) -> list[bool]:
    if not isinstance(value, list):
        return []
    out: list[bool] = []
    for item in value:
        out.append(bool(item))
    return out[-max_len:]


def _to_float(value: object, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return float(default)


def _to_int(value: object, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return int(default)


def _runtime_for_ai_handwriting(payload: dict[str, object]) -> dict[str, object]:
    runtime_store = _adaptive_runtime_store()
    session_id = str(payload.get("session_id") or "").strip()
    question_uid = str(payload.get("question_uid") or "").strip()
    if session_id and isinstance(runtime_store.get(session_id), dict):
        run = runtime_store[session_id]
        if not question_uid or question_uid == str(run.get("question_uid") or "").strip():
            return dict(run)
        return {}
    if question_uid:
        from core.practice_question_store import get_question_by_uid
        stored = get_question_by_uid(question_uid)
        if stored:
            return stored
        for item in runtime_store.values():
            if isinstance(item, dict) and str(item.get("question_uid") or "").strip() == question_uid:
                return dict(item)
        # Compatibility for a server-generated standard question still held in
        # the signed legacy session. The supplied UID must match exactly; POST
        # question/answer fields are never used.
        try:
            from core.session import get_current

            current = get_current()
            if (
                isinstance(current, dict)
                and str(current.get("question_uid") or "").strip() == question_uid
            ):
                return dict(current)
        except Exception:
            current_app.logger.exception(
                "[AI handwriting recognition] current question lookup failed"
            )
    return {}


def _call_ai_handwriting_checker(payload: dict[str, object], ctx: HandwritingCheckContext) -> dict[str, object]:
    from core.ai_analyzer import analyze

    from core.handwriting_ai_check import is_math2_handwriting_component

    # A rescan replaces the previous ink even when question_uid is unchanged.
    parts = (ctx.answer_contract or {}).get("parts") or []
    series_area = (str(ctx.problem_type_id or "").startswith("elective_a1_u01_")
                   and [p.get("key") for p in parts] == ["a2", "a3", "an", "sum"])
    shared_context = "" if series_area or is_math2_handwriting_component(ctx.skill_id, ctx.component_id) else format_ai_context_for_prompt(ctx.question_uid)
    checker_context = ctx.question_text
    if series_area:
        checker_context += ("\n【辨識要求】只抄錄本次筆跡，不參考先前對話。"
                            "recognized_answer 使用 a2、a3、an、sum 四個欄位。"
                            "抄錄各自最後明確寫出的值，S 或面積總和對應 sum。"
                            "分數的分母及指數範圍必須完整保留，分辨 2^(n-1) 與 2^n-1。"
                            "看不清或沒寫的欄位留空，不自行推算，不把中間計算當作末答。")
    if shared_context:
        checker_context = f"{checker_context}\n\n{shared_context}"
    return analyze(
        image_data_url=str(payload.get("image_base64") or payload.get("image_data_url") or ""),
        context=checker_context,
        api_key=None,
        prerequisite_skills=[],
        correct_answer=str(ctx.correct_answer or ctx.semantic_answer or ""),
        **({"remainder_ink": True} if ctx.skill_id == "gh_RemainderTheorem" else {}),
    )


RECOGNITION_UNAVAILABLE_FEEDBACK = "AI 辨識這次沒有成功回覆（不是你寫得不好），請再按一次 AI 檢查。"
_RECOGNITION_FAILURE_PREFIXES = ("Error:", "AI 分析失敗", "AI 回應格式錯誤")


def _recognition_model_failed(ai_result: object) -> bool:
    """The vision wrapper reports failures as text, not exceptions."""
    if not isinstance(ai_result, dict):
        return True
    if any(ai_result.get(key) for key in ("recognized_answer", "normalized_answer", "recognized_steps",
                                          "recognized_latex", "is_blank")):
        return False
    message = str(ai_result.get("reply") or ai_result.get("feedback") or "").strip()
    return message.startswith(_RECOGNITION_FAILURE_PREFIXES)


def _persist_drawing_feedback(ctx: HandwritingCheckContext, response: dict[str, object]) -> None:
    """Store recognized work and a non-reversible image reference, never image bytes."""
    feedback = _trim_text(response.get("feedback"), max_len=400)
    if not ctx.question_uid or not feedback:
        return
    verdict = response.get("final_answer_correct")
    from core.handwriting_ai_check import join_recognized_work
    work = join_recognized_work(response.get("recognized_answer") or response.get("normalized_answer"),
                                response.get("recognized_steps"))[:1000]
    assessment = _trim_text(response.get("error_type") or response.get("mode"), max_len=100)
    audit = response.get("handwriting_submission_audit") or response.get("submission_audit") or {}
    image_ref = str(audit.get("image_sha256") or "") if isinstance(audit, dict) else ""
    add_ai_context_turn(
        ctx.question_uid,
        role="student",
        kind="drawing_feedback",
        content=f"student_action=drawing_check\nrecognized_work={work}\nfeedback_summary={feedback}",
        student_message="檢查目前手寫作答",
        handwriting_summary=work,
        handwriting_image_reference=image_ref,
        ai_assessment=assessment,
        ai_reply=feedback,
        suggested_questions=response.get("suggested_questions") or [],
        submission_id=str(response.get("handwriting_submission_id") or ""),
        authoritative_correct=verdict if isinstance(verdict, bool) else None,
        authoritative_status=(
            "correct" if verdict is True else "incorrect" if verdict is False else "unknown"
        ),
    )


def _debug_save_handwriting_capture(image_data_url: str, metadata: object) -> None:
    """DEBUG-only snapshot of the exact PNG received for the vision call."""
    if not current_app.debug:
        return
    try:
        encoded = str(image_data_url or "").split(",", 1)[-1]
        image_bytes = base64.b64decode(encoded, validate=False)
        debug_dir = Path(current_app.root_path) / "reports" / "runtime_tests" / "handwriting_debug"
        debug_dir.mkdir(parents=True, exist_ok=True)
        (debug_dir / "latest_capture.png").write_bytes(image_bytes)
        meta = metadata if isinstance(metadata, dict) else {}
        current_app.logger.info(
            "[HANDWRITING CAPTURE DEBUG] captured_at=%s server_received_at=%s "
            "canvas=%s bytes=%s sha256=%s reused_cache=%s stroke_count=%s history_depth=%s",
            str(meta.get("captured_at") or "unknown"),
            datetime.now(timezone.utc).isoformat(),
            str(meta.get("canvas_selector") or "unknown"),
            len(image_bytes),
            hashlib.sha256(image_bytes).hexdigest(),
            bool(meta.get("reused_cache", False)),
            meta.get("stroke_count"),
            meta.get("history_depth"),
        )
    except Exception:
        current_app.logger.exception("[HANDWRITING CAPTURE DEBUG] snapshot_failed")


def _handwriting_image_sha256(image_data_url: str) -> str:
    text = str(image_data_url or "")
    encoded = text.split(",", 1)[-1]
    try:
        image_bytes = base64.b64decode(encoded, validate=False)
    except Exception:
        image_bytes = text.encode("utf-8")
    return hashlib.sha256(image_bytes).hexdigest()


def _attach_handwriting_submission_audit(
    response: dict[str, object],
    *,
    payload: dict[str, object],
    ctx: HandwritingCheckContext,
    image_base64: str,
    ai_result: dict[str, object] | None,
    previous_state_cleared: bool,
) -> dict[str, object]:
    out = dict(response)
    submission_id = str(payload.get("handwriting_submission_id") or uuid.uuid4())
    capture_debug = payload.get("capture_debug") if isinstance(payload.get("capture_debug"), dict) else {}
    captured_at = str(capture_debug.get("captured_at") or datetime.now(timezone.utc).isoformat())
    raw = ai_result if isinstance(ai_result, dict) else {}
    recognized_raw = (
        raw.get("recognized_answer")
        if raw.get("recognized_answer") not in (None, "")
        else raw.get("recognized_expression")
        or raw.get("expression")
        or raw.get("recognized_text")
        or out.get("recognized_answer")
        or ""
    )
    normalized = out.get("normalized_answer")
    structured = normalized if isinstance(normalized, dict) else {}
    audit = {
        "submission_id": submission_id,
        "question_uid": ctx.question_uid,
        "image_sha256": _handwriting_image_sha256(image_base64),
        "capture_timestamp": captured_at,
        "server_received_at": datetime.now(timezone.utc).isoformat(),
        "recognized_raw_text": recognized_raw,
        "normalized_answer": normalized,
        "structured_answer": structured,
        "part_1": structured.get("part_1") if isinstance(structured, dict) else None,
        "part_2": structured.get("part_2") if isinstance(structured, dict) else None,
        "completion_state": out.get("completion_state"),
        "checker_input": normalized,
        "checker_result": out.get("final_answer_correct"),
        "previous_handwriting_state_reused": False,
        "previous_authoritative_state_cleared": previous_state_cleared,
        "structured_analysis_from_current_request": True,
        "tutor_authoritative_result": session.get("chat_tutor_authoritative_result"),
    }
    out["handwriting_submission_id"] = submission_id
    out["submission_audit"] = audit
    current_app.logger.info(
        "[HANDWRITING SUBMISSION] submission_id=%s question_uid=%s image_sha256=%s "
        "capture_timestamp=%s recognized_raw=%r normalized=%r structured=%r "
        "part_1=%r part_2=%r completion=%s checker_input=%r checker_result=%r "
        "previous_reused=false structured_current=true tutor_authoritative=%r",
        submission_id,
        ctx.question_uid,
        audit["image_sha256"],
        captured_at,
        recognized_raw,
        normalized,
        structured,
        audit["part_1"],
        audit["part_2"],
        audit["completion_state"],
        audit["checker_input"],
        audit["checker_result"],
        audit["tutor_authoritative_result"],
    )
    return out


@practice_bp.route("/api/practice/ai-check-handwriting", methods=["POST"])
@guest_demo_allowed
def ai_check_handwriting():
    payload = request.get_json(silent=True) or {}
    image_base64 = str(
        payload.get("image_base64")
        or payload.get("image_data_url")
        or payload.get("handwriting_image")
        or ""
    )
    _debug_save_handwriting_capture(image_base64, payload.get("capture_debug"))
    runtime = _runtime_for_ai_handwriting(payload)
    if not runtime or (payload.get("question_uid") and
                       str(payload["question_uid"]) != str(runtime.get("question_uid") or "")):
        return jsonify({"error": "stale_or_unknown_question"}), 409

    from core.math3a_u10_candidate_runtime import grade as grade_u10, is_verified_question as is_u10

    verified_u10 = current_user.is_authenticated and is_u10(runtime)

    from core.math4a_u01_candidate_runtime import grade as grade_m4a_u01, is_verified_question as is_m4a_u01

    verified_m4a_u01 = current_user.is_authenticated and is_m4a_u01(runtime)
    if verified_m4a_u01 and runtime.get("graded") is False:
        return jsonify({"graded": False, "completion_state": "in_progress",
                        "message": "本題為徒手作圖，保留自學，不自動評分。"}), 400
    if verified_m4a_u01:
        verified_u10 = True

        def grade_u10(question, recognized):
            return grade_m4a_u01(question, recognized)

    from core.math4a_u02_candidate_runtime import grade as grade_m4a_u02, is_verified_question as is_m4a_u02

    verified_m4a_u02 = current_user.is_authenticated and is_m4a_u02(runtime)
    if verified_m4a_u02 and runtime.get("graded") is False:
        return jsonify({"graded": False, "completion_state": "in_progress",
                        "message": "本題為徒手作圖參考，保留自學，不自動評分。"}), 400
    if verified_m4a_u02:
        verified_u10 = True

        def grade_u10(question, recognized):
            return grade_m4a_u02(question, recognized)

    from core.math4a_u04_candidate_runtime import grade as grade_m4a_u04, is_verified_question as is_m4a_u04

    if current_user.is_authenticated and is_m4a_u04(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            return grade_m4a_u04(question, recognized)

    from core.math4a_u05_candidate_runtime import grade as grade_m4a_u05, is_verified_question as is_m4a_u05

    if current_user.is_authenticated and is_m4a_u05(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            return grade_m4a_u05(question, recognized)

    from core.math4a_u06_candidate_runtime import grade as grade_m4a_u06, is_verified_question as is_m4a_u06

    if current_user.is_authenticated and is_m4a_u06(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            return grade_m4a_u06(question, recognized)

    from core.math4a_u07_candidate_runtime import grade as grade_m4a_u07, is_verified_question as is_m4a_u07

    if current_user.is_authenticated and is_m4a_u07(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            return grade_m4a_u07(question, recognized)

    from core.math4a_u08_candidate_runtime import grade as grade_m4a_u08, is_verified_question as is_m4a_u08
    from core.math4a_u09_candidate_runtime import grade as grade_m4a_u09, is_verified_question as is_m4a_u09
    from core.math4a_u10_candidate_runtime import grade as grade_m4a_u10, is_verified_question as is_m4a_u10
    from core.elective_a1_u01_candidate_runtime import grade as grade_elective_a1_u01, is_verified_question as is_elective_a1_u01

    if current_user.is_authenticated and is_elective_a1_u01(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            if isinstance(recognized, str):
                try:
                    decoded = json.loads(recognized)
                except (TypeError, ValueError):
                    decoded = None
                if isinstance(decoded, (dict, list)):
                    recognized = decoded
            return grade_elective_a1_u01(question, recognized)

    from core.elective_a1_u02_candidate_runtime import grade as grade_elective_a1_u02, is_verified_question as is_elective_a1_u02

    if current_user.is_authenticated and is_elective_a1_u02(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            if isinstance(recognized, str):
                try:
                    decoded = json.loads(recognized)
                except (TypeError, ValueError):
                    decoded = None
                if isinstance(decoded, (dict, list)):
                    recognized = decoded
            return grade_elective_a1_u02(question, recognized)
    from core.elective_a1_u03_candidate_runtime import grade as grade_elective_a1_u03, is_verified_question as is_elective_a1_u03

    if current_user.is_authenticated and is_elective_a1_u03(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            if isinstance(recognized, str):
                try:
                    decoded = json.loads(recognized)
                except (TypeError, ValueError):
                    decoded = None
                if isinstance(decoded, (dict, list)):
                    recognized = decoded
            return grade_elective_a1_u03(question, recognized)
    from core.elective_a1_u04_candidate_runtime import grade as grade_elective_a1_u04, is_verified_question as is_elective_a1_u04

    if current_user.is_authenticated and is_elective_a1_u04(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            if isinstance(recognized, str):
                try:
                    decoded = json.loads(recognized)
                except (TypeError, ValueError):
                    decoded = None
                if isinstance(decoded, (dict, list)):
                    recognized = decoded
            return grade_elective_a1_u04(question, recognized)
    from core.elective_a1_u05_candidate_runtime import grade as grade_elective_a1_u05, is_verified_question as is_elective_a1_u05

    if current_user.is_authenticated and is_elective_a1_u05(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            if isinstance(recognized, str):
                try:
                    decoded = json.loads(recognized)
                except (TypeError, ValueError):
                    decoded = None
                if isinstance(decoded, (dict, list)):
                    recognized = decoded
            return grade_elective_a1_u05(question, recognized)
    from core.elective_a1_u06_candidate_runtime import grade as grade_elective_a1_u06, is_verified_question as is_elective_a1_u06

    if current_user.is_authenticated and is_elective_a1_u06(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            if isinstance(recognized, str):
                try:
                    decoded = json.loads(recognized)
                except (TypeError, ValueError):
                    decoded = None
                if isinstance(decoded, (dict, list)):
                    recognized = decoded
            return grade_elective_a1_u06(question, recognized)
    from core.elective_a2_u01_candidate_runtime import grade as grade_elective_a2_u01, is_verified_question as is_elective_a2_u01

    if current_user.is_authenticated and is_elective_a2_u01(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            if isinstance(recognized, str):
                try:
                    decoded = json.loads(recognized)
                except (TypeError, ValueError):
                    decoded = None
                if isinstance(decoded, (dict, list)):
                    recognized = decoded
            return grade_elective_a2_u01(question, recognized)
    from core.elective_a2_u02_candidate_runtime import grade as grade_elective_a2_u02, is_verified_question as is_elective_a2_u02

    if current_user.is_authenticated and is_elective_a2_u02(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            if isinstance(recognized, str):
                try:
                    decoded = json.loads(recognized)
                except (TypeError, ValueError):
                    decoded = None
                if isinstance(decoded, (dict, list)):
                    recognized = decoded
            return grade_elective_a2_u02(question, recognized)
    from core.elective_a2_u03_candidate_runtime import grade as grade_elective_a2_u03, is_verified_question as is_elective_a2_u03

    if current_user.is_authenticated and is_elective_a2_u03(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            if isinstance(recognized, str):
                try:
                    decoded = json.loads(recognized)
                except (TypeError, ValueError):
                    decoded = None
                if isinstance(decoded, (dict, list)):
                    recognized = decoded
            return grade_elective_a2_u03(question, recognized)
    from core.elective_a2_u04_candidate_runtime import grade as grade_elective_a2_u04, is_verified_question as is_elective_a2_u04

    if current_user.is_authenticated and is_elective_a2_u04(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            if isinstance(recognized, str):
                try:
                    decoded = json.loads(recognized)
                except (TypeError, ValueError):
                    decoded = None
                if isinstance(decoded, (dict, list)):
                    recognized = decoded
            return grade_elective_a2_u04(question, recognized)
    from core.elective_a2_u05_candidate_runtime import grade as grade_elective_a2_u05, is_verified_question as is_elective_a2_u05

    if current_user.is_authenticated and is_elective_a2_u05(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            if isinstance(recognized, str):
                try:
                    decoded = json.loads(recognized)
                except (TypeError, ValueError):
                    decoded = None
                if isinstance(decoded, (dict, list)):
                    recognized = decoded
            return grade_elective_a2_u05(question, recognized)
    from core.elective_a2_u06_candidate_runtime import grade as grade_elective_a2_u06, is_verified_question as is_elective_a2_u06

    if current_user.is_authenticated and is_elective_a2_u06(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            if isinstance(recognized, str):
                try:
                    decoded = json.loads(recognized)
                except (TypeError, ValueError):
                    decoded = None
                if isinstance(decoded, (dict, list)):
                    recognized = decoded
            return grade_elective_a2_u06(question, recognized)
    from core.elective_a2_u07_candidate_runtime import grade as grade_elective_a2_u07, is_verified_question as is_elective_a2_u07

    if current_user.is_authenticated and is_elective_a2_u07(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            if isinstance(recognized, str):
                try:
                    decoded = json.loads(recognized)
                except (TypeError, ValueError):
                    decoded = None
                if isinstance(decoded, (dict, list)):
                    recognized = decoded
            return grade_elective_a2_u07(question, recognized)
    if current_user.is_authenticated and is_m4a_u10(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            # Grade only the stored scored fields. The S4 drawing is not judged by handwriting recognition.
            if isinstance(recognized, str):
                try:
                    decoded = json.loads(recognized)
                except (TypeError, ValueError):
                    decoded = None
                if isinstance(decoded, (dict, list)):
                    recognized = decoded
            return grade_m4a_u10(question, recognized)
    if current_user.is_authenticated and is_m4a_u09(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            if isinstance(recognized, str):
                try:
                    decoded = json.loads(recognized)
                except (TypeError, ValueError):
                    decoded = None
                if isinstance(decoded, (dict, list)):
                    recognized = decoded
            return grade_m4a_u09(question, recognized)
    if current_user.is_authenticated and is_m4a_u08(runtime):
        verified_u10 = True

        def grade_u10(question, recognized):
            return grade_m4a_u08(question, recognized)


    from core.math4a_u03_candidate_runtime import grade as grade_m4a_u03, is_verified_question as is_m4a_u03

    verified_m4a_u03 = current_user.is_authenticated and is_m4a_u03(runtime)
    if verified_m4a_u03 and runtime.get("graded") is False:
        return jsonify({"graded": False, "completion_state": "in_progress",
                        "message": "本題為證明題，保留原題與解答參考，請在手寫區作答，不自動評分。"}), 400
    if verified_m4a_u03:
        verified_u10 = True

        def grade_u10(question, recognized):
            return grade_m4a_u03(question, recognized)

    def check_u10(recognized):
        verdict = grade_u10(runtime, recognized)
        return None if verdict is None else verdict["correct"]

    from core.math3a_u09_candidate_runtime import grade as grade_u09, is_verified_question as is_u09

    verified_u09 = current_user.is_authenticated and is_u09(runtime)
    if (runtime.get("textbook_example_id") in {2101654, 2101669}
            and runtime.get("check_mode") == "ungraded_self_study"
            and runtime.get("skill_id") == "gh_VectorDotProduct"):
        return jsonify({"graded": False, "completion_state": "in_progress",
                        "message": "證明題不自動評分；可對照參考解法。"}), 400

    def check_u09(recognized):
        verdict = grade_u09(runtime, recognized)
        return None if verdict is None else verdict["correct"]

    from core.math3a_u08_candidate_runtime import grade as grade_u08, is_verified_question as is_u08

    verified_u08 = current_user.is_authenticated and is_u08(runtime)
    u08_src = runtime.get("textbook_example_id")
    if ((verified_u08 and u08_src in {2101621, 2101629})
            or (u08_src in {2101613, 2101617, 2101605, 2101633}
                and runtime.get("check_mode") == "ungraded_self_study"
                and str(runtime.get("skill_id") or "").startswith("gh_Vector"))):
        return jsonify({"graded": False, "completion_state": "in_progress",
                        "message": "這題不用 AI 批改手寫；請以題目說明為準。"}), 400

    def check_u08(recognized):
        verdict = grade_u08(runtime, recognized)
        return None if verdict is None else verdict["correct"]

    answer_contract = runtime.get("answer_contract")
    if not isinstance(answer_contract, dict):
        answer_contract = {}

    correct_answer = runtime.get("correct_answer", runtime.get("answer"))

    from core.math3a_u02_candidate_runtime import is_verified_released_question

    from core.math3a_u03_candidate_runtime import grade as grade_u03, is_verified_question as is_u03

    def check_u03(recognized):
        verdict = grade_u03(runtime, recognized)
        return None if verdict is None else verdict["correct"]

    from core.math3a_u04_candidate_runtime import grade as grade_u04, is_verified_question as is_u04

    def check_u04(recognized):
        verdict = grade_u04(runtime, recognized)
        return None if verdict is None else verdict["correct"]

    from core.math3a_u05_candidate_runtime import grade as grade_u05, is_verified_question as is_u05

    def check_u05(recognized):
        verdict = grade_u05(runtime, recognized)
        return None if verdict is None else verdict["correct"]

    from core.math3a_u06_candidate_runtime import grade as grade_u06, is_verified_question as is_u06

    def check_u06(recognized):
        verdict = grade_u06(runtime, recognized)
        return None if verdict is None else verdict["correct"]

    from core.math3a_u07_candidate_runtime import grade as grade_u07, is_verified_question as is_u07

    def check_u07(recognized):
        verdict = grade_u07(runtime, recognized)
        return None if verdict is None else verdict["correct"]

    ctx = HandwritingCheckContext(
        verified_math3a_u10_grader=check_u10 if verified_u10 else None,
        verified_math3a_u09_grader=check_u09 if verified_u09 else None,
        verified_math3a_u08_grader=check_u08 if verified_u08 else None,
        verified_math3a_u07_grader=check_u07 if current_user.is_authenticated and is_u07(runtime) else None,
        verified_math3a_u06_grader=check_u06 if current_user.is_authenticated and is_u06(runtime) else None,
        verified_math3a_u05_grader=check_u05 if current_user.is_authenticated and is_u05(runtime) else None,
        verified_math3a_u04_grader=check_u04 if current_user.is_authenticated and is_u04(runtime) else None,
        verified_math3a_u03_grader=check_u03 if current_user.is_authenticated and is_u03(runtime) else None,
        verified_math3a_u02=bool(current_user.is_authenticated and is_verified_released_question(runtime)),
        question_uid=str(runtime.get("question_uid") or ""),
        component_id=str(runtime.get("component_id") or ""),
        skill_id=str(runtime.get("skill_id") or runtime.get("skill") or ""),
        question_text=str(runtime.get("question_text") or runtime.get("question") or ""),
        problem_type_id=str(runtime.get("problem_type_id") or ""),
        presentation_mode=str(runtime.get("presentation_mode") or ""),
        answer_type=str(runtime.get("answer_type") or answer_contract.get("answer_type", "")),
        correct_answer=correct_answer,
        semantic_answer=runtime.get("semantic_answer"),
        answer_contract=answer_contract,
        checker=str(runtime.get("checker") or runtime.get("checker_type") or answer_contract.get("checker", "")),
        equivalence=str(runtime.get("equivalence") or runtime.get("equivalence_type") or answer_contract.get("answer_equivalence", "")),
        choices=list(runtime.get("choices") or []),
        rubric=str(runtime.get("rubric") or ""),
    )
    transient_keys = (
        "chat_tutor_authoritative_result",
        "chat_tutor_temporary_state",
        "handwriting_temporary_analysis",
    )
    previous_state_cleared = any(key in session for key in transient_keys)
    for key in transient_keys:
        session.pop(key, None)
    if previous_state_cleared:
        session.modified = True

    # Blank canvas short-circuit: never invoke vision when there are no strokes.
    if _looks_blank_image(image_base64):
        blank_response = _attach_handwriting_submission_audit(
            {
                "completion_state": "blank",
                "mode": "unrecognized",
                "is_correct": False,
                "final_answer_correct": None,
                "process_correct": None,
                "recognized_answer": "",
                "normalized_answer": "",
                "recognized_latex": "",
                "recognized_steps": [],
                "first_error_step": None,
                "error_type": "blank",
                "feedback": BLANK_CANVAS_FEEDBACK,
                "confidence": 0.0,
                "should_record_attempt": False,
                "is_blank": True,
                "vision_invoked": False,
                "image_payload_nonempty": bool(str(image_base64 or "").strip()),
            },
            payload=payload,
            ctx=ctx,
            image_base64=image_base64,
            ai_result=None,
            previous_state_cleared=previous_state_cleared,
        )
        if not is_guest_demo():
            _persist_drawing_feedback(ctx, blank_response)
        return jsonify(blank_response), 200

    try:
        ai_result = _call_ai_handwriting_checker(payload, ctx)
        if _recognition_model_failed(ai_result):
            raise RuntimeError("recognition model returned no transcription")
    except Exception as exc:
        current_app.logger.warning("[AI handwriting check] failed: %s", exc)
        error_response = _attach_handwriting_submission_audit(
            {
                "mode": "unrecognized",
                "completion_state": "in_progress",
                "is_correct": False,
                "final_answer_correct": None,
                "process_correct": None,
                "recognized_answer": "",
                "normalized_answer": "",
                "recognized_latex": "",
                "recognized_steps": [],
                "first_error_step": None,
                "error_type": "ai_timeout_or_error",
                "feedback": RECOGNITION_UNAVAILABLE_FEEDBACK,
                "ai_unavailable": True,
                "retryable": True,
                "confidence": 0.0,
                "should_record_attempt": False,
                "is_blank": False,
                "vision_invoked": True,
            },
            payload=payload,
            ctx=ctx,
            image_base64=image_base64,
            ai_result=None,
            previous_state_cleared=previous_state_cleared,
        )
        return jsonify(error_response), 503

    response = build_handwriting_check_response(
        image_base64=image_base64,
        ctx=ctx,
        ai_result=ai_result,
    )
    if (ctx.verified_math3a_u02 or ctx.verified_math3a_u03_grader is not None
            or ctx.verified_math3a_u04_grader is not None or ctx.verified_math3a_u05_grader is not None
            or ctx.verified_math3a_u06_grader is not None or ctx.verified_math3a_u07_grader is not None
            or ctx.verified_math3a_u08_grader is not None or ctx.verified_math3a_u09_grader is not None or ctx.verified_math3a_u10_grader is not None) and response.get("completion_state") == "in_progress":
        from core.routes.analysis import _handwriting_labeled_parts, _handwriting_missing_part_feedback

        fields = _handwriting_labeled_parts(response.get("normalized_answer"), runtime)
        missing_feedback = _handwriting_missing_part_feedback(fields, runtime)
        if missing_feedback:
            response.update(feedback=missing_feedback, completion_feedback_only=True)
    # Pure OCR / AI 檢查辨識不視為 assisted。
    # 學生自行手寫、首次檢查全對 → 後續 /check_answer 可取得 MASTERED。
    # AI 助教提示／診斷（/chat_ai、/analyze_handwriting）才 mark assisted。
    from core.handwriting_ai_check import ink_band_count, join_recognized_work, recognition_is_last_line_only
    recognized_work = join_recognized_work(
        response.get("recognized_answer") or response.get("normalized_answer"),
        response.get("recognized_steps"),
    )
    encoded = str(image_base64 or "").split(",", 1)[-1]
    try:
        image_bytes = base64.b64decode(encoded, validate=False)
    except Exception:
        image_bytes = b""
    response["recognition_incomplete"] = recognition_is_last_line_only(
        recognized_work, ink_band_count(image_bytes), problem_type_id=ctx.problem_type_id
    )
    response["image_payload_nonempty"] = True
    response["vision_invoked"] = True if response.get("vision_invoked") is None else response.get("vision_invoked")
    # Do not leak hidden answer/rubric/checker internals to the browser.
    for forbidden in ("correct_answer", "semantic_answer", "answer_contract", "rubric", "checker"):
        response.pop(forbidden, None)
    response = _attach_handwriting_submission_audit(
        response,
        payload=payload,
        ctx=ctx,
        image_base64=image_base64,
        ai_result=ai_result if isinstance(ai_result, dict) else None,
        previous_state_cleared=previous_state_cleared,
    )
    from core.ai_conversation_context import normalize_suggested_questions
    from core.handwriting_ai_check import join_recognized_work
    work = join_recognized_work(response.get("recognized_answer") or response.get("normalized_answer"),
                                response.get("recognized_steps"))
    response["reply"] = str(response.get("reply") or response.get("feedback") or "")
    response["suggested_questions"] = normalize_suggested_questions(
        response.get("suggested_questions") or response.get("follow_up_prompts"),
        question_text=ctx.question_text, student_work=work, ai_reply=response["reply"],
        correct_answer=str(ctx.correct_answer or ""),
    )
    response["follow_up_prompts"] = response["suggested_questions"]
    if not is_guest_demo():
        _persist_drawing_feedback(ctx, response)
    return jsonify(response), 200


def _normalize_str_list(value: object) -> list[str]:
    if isinstance(value, list):
        out: list[str] = []
        for item in value:
            text = str(item or "").strip()
            if text:
                out.append(text)
        return out
    if isinstance(value, str):
        raw = value.strip()
        if not raw:
            return []
        return [part.strip() for part in raw.replace(",", ";").split(";") if part.strip()]
    return []


def _strip_choice_leading_label(text: str) -> str:
    s = str(text or "").strip()
    s = re.sub(r"^\s*[（(]\s*([A-Za-z])\s*[)）]\s*", "", s)
    s = re.sub(r"^\s*([A-Za-z])\s*[.)．、]\s*", "", s)
    return s.strip()


def _choice_alias_to_index(token: str) -> int | None:
    t = str(token or "").strip()
    if not t:
        return None
    t = t.replace("（", "(").replace("）", ")")
    m = re.match(r"^\(?\s*([A-Za-z])\s*\)?[.)．、]?$", t)
    if m:
        return ord(m.group(1).upper()) - ord("A")
    m = re.match(r"^([1-9]\d*)$", t)
    if m:
        return int(m.group(1)) - 1
    return None


def _choice_display_label_and_text(correct_value: object, choices: list) -> str:
    idx = _choice_alias_to_index(str(correct_value or ""))
    if idx is not None and 0 <= idx < len(choices):
        text = _strip_choice_leading_label(str(choices[idx]))
        return f"({chr(ord('A') + idx)}) {text}"
    raw = _strip_choice_leading_label(str(correct_value or ""))
    for i, ch in enumerate(choices):
        text = _strip_choice_leading_label(str(ch))
        if raw == text:
            return f"({chr(ord('A') + i)}) {text}"
    return str(correct_value or "").strip()


def _slim_routing_state(raw: object) -> dict:
    if not isinstance(raw, dict):
        return {}
    slim: dict = {}
    for key in _ROUTING_STATE_ALLOWLIST:
        if key not in raw:
            continue
        value = raw.get(key)
        if key in {"mode", "current_skill", "origin_skill", "remediation_skill", "remediation_subskill", "origin_family", "scenario_stage", "current_mode", "milestone_event"}:
            slim[key] = _trim_text(value, max_len=96)
        elif key in {"in_remediation", "last_result", "return_to_mainline", "demo_start_forced", "demo_first_remediation_forced", "demo_first_return_forced", "milestone_flash_available", "unit_completed", "local_remediation_completed", "assessment_completed"}:
            slim[key] = bool(value)
        elif key in {"bridge_remaining", "lock_min_steps", "steps_taken"}:
            slim[key] = _to_int(value, 0)
        elif key == "recent_results":
            slim[key] = _to_bool_list(value, max_len=_MAX_RECENT_RESULTS)
        elif key == "remediation_mastery":
            slim[key] = _to_float(value, 0.0)
        elif key == "routing_summary" and isinstance(value, dict):
            slim[key] = {
                "total_routing_decisions": _to_int(value.get("total_routing_decisions"), 0),
                "ppo_routing_decisions": _to_int(value.get("ppo_routing_decisions"), 0),
                "fallback_routing_decisions": _to_int(value.get("fallback_routing_decisions"), 0),
                "remediation_entries": _to_int(value.get("remediation_entries"), 0),
                "successful_returns": _to_int(value.get("successful_returns"), 0),
                "bridge_completions": _to_int(value.get("bridge_completions"), 0),
            }
        elif key == "routing_timeline" and isinstance(value, list):
            # The browser session is intentionally bounded, but decision history
            # must survive the next request so aggregate routing remains truthful.
            slim[key] = [item for item in value if isinstance(item, dict)][-_MAX_ROUTING_TIMELINE:]
    return slim


def _slim_subskills(raw: object) -> list[str]:
    if not isinstance(raw, list):
        return []
    out: list[str] = []
    for item in raw:
        text = _trim_text(item, max_len=64)
        if text:
            out.append(text)
        if len(out) >= _MAX_SUBSKILLS:
            break
    return out


def _handwriting_rubric_fields(question: dict) -> dict:
    """Keep bounded server-generated rubric fields in adaptive runtime state."""
    out: dict = {}
    for field in ("expected_paths", "expected_row", "expected_terms"):
        value = question.get(field)
        if isinstance(value, list):
            out[field] = value[:64]
    for field, limit in (("variant", 80), ("expected_expansion", 1200)):
        value = str(question.get(field) or "").strip()
        if value:
            out[field] = value[:limit]
    for field in ("expected_count", "n"):
        if question.get(field) is not None:
            out[field] = question.get(field)
    return out


def _prune_runtime_store(runtime_store: dict, *, current_session_id: str) -> dict:
    if len(runtime_store) <= _MAX_RUNTIME_SESSIONS:
        return runtime_store
    pruned: dict = {}
    if current_session_id and current_session_id in runtime_store:
        pruned[current_session_id] = runtime_store[current_session_id]
    for key in reversed(list(runtime_store.keys())):
        if key in pruned:
            continue
        pruned[key] = runtime_store[key]
        if len(pruned) >= _MAX_RUNTIME_SESSIONS:
            break
    return pruned


def _adaptive_runtime_store() -> dict:
    store = session.get("adaptive_runtime", {})
    if not isinstance(store, dict):
        store = {}
    else:
        store = _prune_runtime_store(store, current_session_id="")
    return store


def _response_for_frontend(response: dict, *, submitted_is_correct: object = None) -> dict:
    """Expose one stable, browser-safe adaptive API contract.

    Engine branches may finish early (completion, assessment breakpoint) or
    continue with a question.  This adapter lifts shared state consistently
    without inventing learning outcomes.
    """
    sanitized = dict(response)
    q = dict(sanitized.get("new_question_data", {}) or {})
    if isinstance(q.get("choices"), list):
        q["choices"] = normalize_choice_displays(q["choices"])
    q.pop("answer", None)
    q.pop("correct_answer", None)
    sanitized["new_question_data"] = q
    routing_state = sanitized.get("routing_state") if isinstance(sanitized.get("routing_state"), dict) else {}
    completion_stats = sanitized.get("completion_stats") if isinstance(sanitized.get("completion_stats"), dict) else {}
    sanitized.setdefault("is_correct", submitted_is_correct if isinstance(submitted_is_correct, bool) else None)
    sanitized.setdefault("learning_mode", "remediation" if routing_state.get("in_remediation") else "main")
    sanitized.setdefault("in_remediation", bool(routing_state.get("in_remediation", False)))
    sanitized.setdefault("return_ready", bool(sanitized.get("return_rule_ready", False)))
    sanitized.setdefault("return_to_mainline", bool(routing_state.get("return_to_mainline", False)))
    sanitized.setdefault("route_action", sanitized.get("ppo_route_action"))
    sanitized.setdefault("ppo_route_action", sanitized.get("route_action"))
    sanitized.setdefault("routing_summary", routing_state.get("routing_summary", {}))
    sanitized.setdefault("routing_timeline", routing_state.get("routing_timeline", []))
    sanitized.setdefault("remediation_review_ready", False)
    sanitized.setdefault("local_remediation_completed", bool(routing_state.get("local_remediation_completed", False)))
    sanitized.setdefault("unit_completed", bool(completion_stats.get("unit_completed", sanitized.get("completed", False))))
    sanitized.setdefault("assessment_completed", bool(completion_stats.get("assessment_completed", False)))
    sanitized.setdefault("diagnostic_report", None)
    sanitized.setdefault("stable_breakpoint_detected", str(sanitized.get("assessment_stop_reason") or "") == "stable_breakpoint_detected")
    for key in (
        "required_core_families",
        "covered_core_families",
        "passed_core_families",
        "completed_core_families",
        "used_apr_for_completion",
    ):
        if key in completion_stats:
            sanitized.setdefault(key, completion_stats[key])
    return sanitized


def _pick_first_text(*values: object) -> str:
    for value in values:
        text = str(value or "").strip()
        if text:
            return text
    return ""


def _build_demo_route_msg(response: dict, payload: dict) -> str:
    """Build a teacher-friendly one-line routing explanation for demo display."""
    try:
        summary = response.get("summary") if isinstance(response.get("summary"), dict) else {}
        routing_state = response.get("routing_state") if isinstance(response.get("routing_state"), dict) else {}
        mode = str(response.get("mode") or payload.get("mode") or routing_state.get("mode") or "").strip().lower()

        target_family = _pick_first_text(
            response.get("display_family"),
            response.get("selected_family_for_render"),
            response.get("target_family_id"),
            routing_state.get("origin_family"),
            summary.get("origin_family"),
            summary.get("origin_family_id"),
        )
        target_subskill = _pick_first_text(
            response.get("display_subskill"),
            response.get("detected_subskill_node"),
            response.get("display_subskill_label"),
        )
        target_subskills = response.get("target_subskills")
        if not target_subskill and isinstance(target_subskills, list) and target_subskills:
            target_subskill = str(target_subskills[0] or "").strip()
        remediation_skill = _pick_first_text(
            response.get("display_skill"),
            response.get("remediation_skill"),
            summary.get("remediation_skill"),
            routing_state.get("remediation_skill"),
        )
        remediation_subskill = _pick_first_text(
            response.get("remediation_subskill"),
            summary.get("remediation_subskill"),
            routing_state.get("remediation_subskill"),
            target_subskill,
        )

        completed = bool(response.get("completed"))
        unit_completed = bool(response.get("unit_completed") or summary.get("unit_completed") or routing_state.get("unit_completed"))
        local_remediation_completed = bool(
            response.get("local_remediation_completed")
            or summary.get("local_remediation_completed")
            or routing_state.get("local_remediation_completed")
        )
        assessment_completed = bool(
            response.get("assessment_completed")
            or summary.get("assessment_completed")
            or routing_state.get("assessment_completed")
        )
        teaching_completed = bool(completed and mode == "teaching")
        display_mode = str(response.get("display_mode") or "").strip().lower()
        milestone_state = str(response.get("milestone_state") or "").strip().lower()
        current_mode = str(response.get("current_mode") or routing_state.get("current_mode") or "").strip().lower()
        post_mode = str(response.get("post_mode") or "").strip().lower()
        in_remediation = bool(response.get("in_remediation") or routing_state.get("in_remediation"))
        return_to_mainline = bool(
            response.get("return_to_mainline")
            or summary.get("return_to_mainline")
            or summary.get("has_returned_to_main")
            or routing_state.get("return_to_mainline")
            or milestone_state == "remediation_returned_success"
            or (current_mode == "remediation" and post_mode == "mainline")
        )

        if completed or unit_completed or assessment_completed or (local_remediation_completed and completed):
            if assessment_completed or mode == "assessment":
                return "本次診斷已完成，系統已整理出本單元掌握情況與後續建議。"
            if unit_completed or teaching_completed:
                return "本單元主線已完成，系統已結束本次教學流程。"
            if local_remediation_completed:
                return "本次補救階段已完成，系統已整理目前掌握情況與下一步建議。"
            return "本次流程已完成，系統已整理出本單元掌握情況與後續建議。"

        if return_to_mainline:
            if target_family:
                return f"補救題表現已穩定，系統現在返回主線，重新檢核【{target_family}】。"
            return "補救題表現已穩定，系統現在返回主線，重新檢核原本卡住的題型。"

        remediation_active = bool(
            display_mode == "remediation"
            or in_remediation
            or current_mode == "remediation"
            or post_mode == "remediation"
        )
        if remediation_active:
            family_text = f"【{target_family}】" if target_family else "主線題型"
            subskill_text = f"【{target_subskill}】" if target_subskill else "關鍵子技能"
            remed_text = remediation_skill or remediation_subskill
            if remed_text:
                return f"偵測到你在{family_text}持續失誤，系統判定卡在{subskill_text}；先切到補救模式加強【{remed_text}】。"
            return f"偵測到你在{family_text}持續失誤，系統判定卡在{subskill_text}；先切到補救模式加強相關前置能力。"

        if target_family:
            return f"目前主線表現穩定，系統維持在【{target_family}】持續檢核。"
        return "目前主線表現穩定，系統維持在本題型持續檢核。"
    except Exception:
        return "系統已更新目前學習狀態。"


@practice_bp.route("/api/adaptive/submit_and_get_next", methods=["POST"])
@login_required
def adaptive_submit_and_get_next():
    payload = request.get_json(silent=True) or {}
    if "student_id" not in payload:
        payload["student_id"] = current_user.id

    try:
        raw_mode = str(payload.get("mode") or "").strip().lower()
        raw_curriculum = str(payload.get("curriculum") or "").strip().lower()
        raw_volume = str(payload.get("volume") or "").strip()
        raw_chapter_id = str(payload.get("chapter_id") or "").strip()
        raw_chapter_name = str(payload.get("chapter_name") or payload.get("chapter") or "").strip()
        raw_entry_mode = str(payload.get("entry_mode") or "").strip().lower()
        raw_step_number = _to_int(payload.get("step_number"), 0)
        raw_session_id = str(payload.get("session_id") or "").strip()
        b4_chapter1_hit = raw_chapter_id == "1" or raw_chapter_name.startswith("1 排列組合")
        # Phase 6N: B4 Chapter 2 chapter-mode detection
        b4_chapter2_hit = raw_chapter_id == "2" or raw_chapter_name.startswith("2 機率")
        is_b4_chapter2_entry = (
            (raw_entry_mode == "chapter" or raw_mode == "chapter")
            and raw_curriculum == "vocational"
            and raw_volume == "數學B4"
            and b4_chapter2_hit
        )

        is_b4_chapter_entry = (
            (raw_entry_mode == "chapter" or raw_mode == "chapter")
            and raw_curriculum == "vocational"
            and raw_volume == "數學B4"
            and b4_chapter1_hit
        )
        is_b4_chapter_bootstrap = is_b4_chapter_entry and raw_step_number == 0 and not raw_session_id

        if is_b4_chapter_bootstrap:
            # Bootstrap first-question path: should not be treated as answer-submission path.
            payload.pop("session_id", None)
            payload.pop("user_answer", None)
            payload.pop("is_correct", None)
            payload.pop("answer_feedback", None)
            payload["entry_mode"] = "chapter"
            payload["mode"] = "teaching"
            if "learning_mode" not in payload:
                payload["learning_mode"] = "main"
            if "practice_kind" not in payload:
                payload["practice_kind"] = "unit_practice"
            if not str(payload.get("skill_id") or "").strip():
                payload["skill_id"] = str(payload.get("starter_skill_id") or "").strip()
            target_skill_ids = _normalize_str_list(payload.get("target_skill_ids"))
            skill_ids = _normalize_str_list(payload.get("skill_ids"))
            unit_skill_ids = _normalize_str_list(payload.get("unit_skill_ids"))
            if not target_skill_ids:
                target_skill_ids = skill_ids or unit_skill_ids
            if not skill_ids:
                skill_ids = target_skill_ids or unit_skill_ids
            if not unit_skill_ids:
                unit_skill_ids = target_skill_ids or skill_ids
            target_skill_ids = ordered_b4_chapter1_skills(target_skill_ids)
            skill_ids = ordered_b4_chapter1_skills(skill_ids)
            unit_skill_ids = ordered_b4_chapter1_skills(unit_skill_ids)
            payload["target_skill_ids"] = target_skill_ids
            payload["skill_ids"] = skill_ids
            payload["unit_skill_ids"] = unit_skill_ids
            try:
                current_app.logger.info(
                    "[Phase5B-FixC][b4_chapter_bootstrap] detected entry_mode=%s mode=%s step_number=%s session_id=%s skill_id=%s target_skill_ids_count=%s unit_skill_ids_count=%s received_keys=%s",
                    payload.get("entry_mode"),
                    payload.get("mode"),
                    payload.get("step_number"),
                    bool(raw_session_id),
                    payload.get("skill_id"),
                    len(target_skill_ids),
                    len(unit_skill_ids),
                    sorted(payload.keys()),
                )
            except Exception:
                pass

        if (
            raw_mode == "chapter"
            and raw_curriculum == "vocational"
            and raw_volume == "數學B4"
            and b4_chapter1_hit
        ):
            # Payload bridge: keep chapter context fields but normalize runtime mode for session_engine.
            payload["entry_mode"] = "chapter"
            payload["mode"] = "teaching"
            if "learning_mode" not in payload:
                payload["learning_mode"] = "main"
            if "practice_kind" not in payload:
                payload["practice_kind"] = "unit_practice"

        runtime_store = _adaptive_runtime_store()
        session_id = str(payload.get("session_id") or "")
        runtime = runtime_store.get(session_id, {}) if session_id else {}

        grading_analysis = None

        # ── Phase 6N: B4 Chapter 2 chapter mode — lightweight deterministic handler ──
        if is_b4_chapter2_entry:
            response = build_b4_chap2_chapter_response(payload, runtime=runtime)
            grading_analysis = response.get("grading_analysis")
            if grading_analysis is not None:
                # grading_analysis already embedded in response; also surface at top level
                response["grading_analysis"] = grading_analysis
            next_session_id = response["session_id"]
            chap2_step_index = int(response.get("chapter_current_step") or 0)
            if response.get("completed"):
                runtime_store.pop(next_session_id, None)
            else:
                runtime_entry = build_b4_chap2_chapter_runtime_store_entry(
                    response, chap2_step_index
                )
                next_question = response.get("new_question_data") or {}
                runtime_entry["question_uid"] = str(next_question.get("question_uid") or "")
                runtime_entry["presentation_mode"] = str(next_question.get("presentation_mode") or "")
                runtime_entry["answer_contract"] = dict(next_question.get("answer_contract") or {})
                runtime_entry.update(_handwriting_rubric_fields(next_question))
                runtime_store[next_session_id] = runtime_entry
                runtime_store = _prune_runtime_store(runtime_store, current_session_id=next_session_id)
            session["adaptive_runtime"] = runtime_store
            session.modified = True
            try:
                current_app.logger.info(
                    "[Phase6N][b4_chap2_chapter_mode] chapter_id=2 step=%s session_id=%s completed=%s stage=%s",
                    chap2_step_index,
                    next_session_id,
                    response.get("completed"),
                    response.get("chapter_stage"),
                )
            except Exception:
                pass
            if not str(response.get("demo_route_msg") or "").strip():
                response["demo_route_msg"] = "B4 第二章診斷進行中。"
            return jsonify(_response_for_frontend(response))
        # ── End Phase 6N Chap2 branch ──

        if runtime:
            payload["last_family_id"] = runtime.get("family_id", payload.get("last_family_id"))
            payload["last_subskills"] = runtime.get("subskill_nodes", payload.get("last_subskills"))
            payload["routing_state"] = _slim_routing_state(runtime.get("routing_state", payload.get("routing_state")))
            payload["last_expected_answer"] = runtime.get("correct_answer", payload.get("last_expected_answer"))
            payload["last_question_text"] = runtime.get("question_text", payload.get("last_question_text"))
            if "user_answer" in payload and "is_correct" not in payload:
                judged = judge_answer_with_feedback(
                    payload.get("user_answer"),
                    runtime.get("correct_answer"),
                    question_text=runtime.get("question_text", ""),
                    family_id=runtime.get("family_id"),
                    choices=runtime.get("choices", []),
                    answer_type=runtime.get("answer_type", ""),
                    checker_type=runtime.get("checker_type", ""),
                )
                payload["is_correct"] = bool(judged.get("is_correct", False))
                payload["answer_feedback"] = str(judged.get("feedback") or "")
                choices = list(runtime.get("choices") or [])
                answer_type = str(runtime.get("answer_type") or "").strip().lower()
                checker_type = str(runtime.get("checker_type") or "").strip().lower()
                if (not payload["is_correct"]) and choices and (answer_type == "choice" or checker_type == "choice_checker"):
                    payload["answer_feedback"] = f"答錯了，正確答案是 {_choice_display_label_and_text(runtime.get('correct_answer'), choices)}"
                fam = _trim_text(runtime.get("family_id"), max_len=24)
                grading_analysis = {
                    "family_id": fam,
                    "error_mechanism": "unknown",
                    "step_focus": "",
                    "main_issue": str(payload.get("answer_feedback") or ""),
                    "status": "correct" if payload["is_correct"] else "incorrect",
                    "expected_answer": _trim_text(runtime.get("correct_answer"), max_len=_MAX_ANSWER_LEN),
                    "answer_feedback": str(payload.get("answer_feedback") or ""),
                    "analysis_source": str(judged.get("analysis_source") or "generic_text_answer_judge"),
                    "is_correct": bool(payload["is_correct"]),
                    "grading_step": int(payload.get("step_number") or 0),
                }
            payload["last_user_answer"] = payload.get("user_answer", payload.get("last_user_answer"))
        else:
            payload["routing_state"] = _slim_routing_state(payload.get("routing_state"))

        response = submit_and_get_next(payload)
        if runtime and payload.get("is_correct") is False:
            display_context = dict(runtime)
            display_context.setdefault("skill_id", str(payload.get("skill_id") or ""))
            correct_answer_display = build_correct_answer_display(display_context)
            if correct_answer_display is not None:
                response["correct_answer_display"] = correct_answer_display
        if grading_analysis is not None:
            response["grading_analysis"] = grading_analysis
            try:
                print(
                    f"[adaptive_submit] grading_analysis_source={grading_analysis.get('analysis_source')} "
                    f"family_id={grading_analysis.get('family_id')} status={grading_analysis.get('status')}",
                    flush=True,
                )
            except Exception:
                pass
        if payload.get("answer_feedback"):
            response["answer_feedback"] = str(payload.get("answer_feedback"))
        next_session_id = response["session_id"]
        if response.get("completed"):
            runtime_store.pop(next_session_id, None)
        else:
            next_question = response["new_question_data"]
            runtime_store[next_session_id] = {
                "family_id": _trim_text(response.get("target_family_id"), max_len=24),
                "subskill_nodes": _slim_subskills(response.get("target_subskills")),
                "question_uid": str(next_question.get("question_uid") or ""),
                "skill_id": str(next_question.get("skill_id") or payload.get("skill_id") or ""),
                "problem_type_id": str(next_question.get("problem_type_id") or ""),
                "presentation_mode": str(next_question.get("presentation_mode") or ""),
                "correct_answer": _trim_text(
                    next_question.get("correct_answer") or next_question.get("answer") or "",
                    max_len=_MAX_ANSWER_LEN,
                ),
                "question_text": _trim_text(
                    next_question.get("question_text") or next_question.get("question") or "",
                    max_len=_MAX_TEXT_LEN,
                ),
                "choices": list(next_question.get("choices") or []),
                "answer_type": str(next_question.get("answer_type") or ""),
                "checker_type": str(next_question.get("checker_type") or ""),
                "answer_contract": dict(next_question.get("answer_contract") or {}),
                "routing_state": _slim_routing_state(response.get("routing_state", {})),
                **_handwriting_rubric_fields(next_question),
            }
            runtime_store = _prune_runtime_store(runtime_store, current_session_id=next_session_id)
        session["adaptive_runtime"] = runtime_store
        try:
            runtime_size = len(json.dumps(runtime_store, ensure_ascii=False))
            print(
                f"[adaptive_runtime_session] entries={len(runtime_store)} approx_json_bytes={runtime_size}",
                flush=True,
            )
        except Exception:
            pass
        session.modified = True
    except ValueError as exc:
        required_any_skill_scope = bool(
            str(payload.get("skill_id") or "").strip()
            or (isinstance(payload.get("unit_skill_ids"), list) and len(payload.get("unit_skill_ids")) > 0)
            or (isinstance(payload.get("target_skill_ids"), list) and len(payload.get("target_skill_ids")) > 0)
            or (isinstance(payload.get("skill_ids"), list) and len(payload.get("skill_ids")) > 0)
        )
        missing_fields: list[str] = []
        if "step_number" not in payload:
            missing_fields.append("step_number")
        if "student_id" not in payload:
            missing_fields.append("student_id")
        if not required_any_skill_scope:
            missing_fields.append("skill_scope(skill_id|unit_skill_ids|target_skill_ids|skill_ids)")
        return jsonify(
            {
                "error": str(exc),
                "received_keys": sorted(payload.keys()),
                "missing_fields": missing_fields,
                "mode": str(payload.get("mode") or ""),
                "entry_mode": str(payload.get("entry_mode") or ""),
                "step_number": payload.get("step_number"),
                "skill_id": str(payload.get("skill_id") or ""),
                "target_skill_ids_count": (
                    len(payload.get("target_skill_ids"))
                    if isinstance(payload.get("target_skill_ids"), list)
                    else 0
                ),
                "unit_skill_ids_count": (
                    len(payload.get("unit_skill_ids"))
                    if isinstance(payload.get("unit_skill_ids"), list)
                    else 0
                ),
                "internal_exception_type": type(exc).__name__,
                "internal_exception_message": str(exc),
            }
        ), 400
    except Exception as exc:
        return jsonify({"error": f"adaptive engine failure: {exc}"}), 500
    response["demo_route_msg"] = _build_demo_route_msg(response, payload)
    if not str(response.get("demo_route_msg") or "").strip():
        response["demo_route_msg"] = "系統已更新目前學習狀態。"
    return jsonify(_response_for_frontend(response, submitted_is_correct=payload.get("is_correct")))
