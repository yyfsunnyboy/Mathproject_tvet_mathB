# -*- coding: utf-8 -*-
"""
=============================================================================
模組名稱 (Module Name): core/routes/analysis.py

說明 (Description):
  練習與測驗相關之 AI 分析路由：手寫辨識／批改、Chat AI 對話、考卷影像分析等。

用法 (Usage):
  由 Flask 應用程式註冊 blueprint 後載入。

版本 (Version): V2.0
日期 (Date): 2026-01-13
維護者 (Maintainer): Math AI Project Team
=============================================================================
"""

from flask import request, jsonify, render_template, current_app, url_for, session, redirect
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename

import os
import base64
import re
import tempfile
import uuid
import traceback

from . import core_bp, practice_bp
from core.session import get_current
from config import Config
from core.ai_analyzer import (
    build_chat_prompt,
    get_chat_response,
    analyze,
    diagnose_error,
    diversify_follow_up_prompts,
    clean_and_parse_json,
    enforce_strict_mode,
)
from core.ai_client import call_ai, call_google_model
from core.ai_conversation_context import add_turn as add_ai_context_turn
from core.ai_conversation_context import current_teaching_round
from core.ai_conversation_context import format_for_prompt as format_ai_context_for_prompt
from core.ai_conversation_context import normalize_suggested_questions
from core.ai_tutor_disclosure import find_answer_disclosure
from core.arithmetic_sequence_handwriting import diagnose_nth_term_off_by_one
from core.ai_tutor_pedagogy import (
    TUTOR_PEDAGOGICAL_CONTRACT,
    classify_tutor_intent,
    enforce_teaching_round_disclosure,
    full_solution_allowed,
    quoted_math_is_unseen,
    teaching_round_block,
)
from core.adaptive.judge import (
    judge_answer_with_feedback,
    _as_symbolic_tolerant,
    _normalize_math_text,
    _parse_quotient_remainder,
    _symbolic_equal,
    _extract_divisor_from_question,
)
from core.exam_analyzer import analyze_exam_image, save_analysis_result
from core.diagnosis_analyzer import perform_weakness_analysis
from models import db, MistakeNotebookEntry, ExamAnalysis, SkillInfo, SkillCurriculum
from core.mistake_notebook_service import active_review_mistake
from core.mistake_notebook_answer_display import format_mistake_answer
from core.utils import format_vocational_b_section_display


ALLOWED_EXAM_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}


def _handwriting_not_recognized_response():
    """缺圖、payload 無效、OCR 無法讀取或運算式不可用時的回應；不呼叫教學用 LLM。"""
    return jsonify({"success": False, "reason": "handwriting_not_recognized"})


HANDWRITING_TUTOR_TIMEOUT_SECONDS = 45
HANDWRITING_TUTOR_UNAVAILABLE_REPLY = "AI 助教這次沒有成功回覆（不是你寫得不好），請再按一次 AI 檢查。"


def _handwriting_tutor_unavailable_response(reason):
    """Model failure is not a recognition failure; nothing is recorded, so a retry is a fresh round."""
    current_app.logger.warning("[analyze_handwriting] tutor model unavailable reason=%s", reason)
    return jsonify({
        "success": False,
        "ai_unavailable": True,
        "retryable": True,
        "reason": "tutor_unavailable",
        "reply": HANDWRITING_TUTOR_UNAVAILABLE_REPLY,
        "suggested_questions": [],
        "follow_up_prompts": [],
    }), 503


def _model_call_failed(response):
    text = str(getattr(response, "text", "") or "").strip()
    return not text or text.startswith("Error:")


def _finish_handwriting_tutor_result(result, *, question_uid, question_text,
                                     image_bytes, submission_id, correct_answer="",
                                     teaching_round=1, answer_items=None):
    work = str((result.get("handwriting_analysis") or {}).get("recognized_expression") or
               result.get("recognized_expression") or
               (result.get("handwriting_analysis") or {}).get("feedback") or "").strip()
    reply = str(result.get("reply") or "")
    if not result.get("correct"):
        reply, redacted = enforce_teaching_round_disclosure(
            reply, correct_answer=correct_answer, teaching_round=teaching_round,
            intent="check_work", student_work=work, answer_items=answer_items,
        )
        if redacted:
            current_app.logger.info("[analyze_handwriting] final answer redacted round=%s", teaching_round)
            result["reply"] = reply
    result["suggested_questions"] = normalize_suggested_questions(
        result.get("suggested_questions") or result.get("follow_up_prompts"),
        question_text=question_text, student_work=work, ai_reply=reply,
        correct_answer=correct_answer,
    )
    result["follow_up_prompts"] = result["suggested_questions"]
    if question_uid:
        import hashlib
        add_ai_context_turn(
            question_uid, role="student", kind="handwriting_feedback",
            content=f"辨識式：{work}\n回饋摘要：{reply}", handwriting_summary=work,
            student_message="檢查目前手寫作答",
            handwriting_image_reference=hashlib.sha256(image_bytes).hexdigest(),
            ai_assessment=str(result.get("handwriting_status") or result.get("error_type") or ""),
            ai_reply=reply, suggested_questions=result["suggested_questions"],
            submission_id=submission_id,
            teaching_round=None if result.get("recognition_incomplete") else teaching_round,
        )
    result["teaching_round"] = teaching_round
    return jsonify(result)


def _handwriting_expression_from_parsed(parsed):
    if not isinstance(parsed, dict):
        return ""
    v = parsed.get("expression")
    if v is None:
        v = parsed.get("transcribed_expression") or parsed.get("text")
    if v is None:
        return ""
    return str(v).strip()


def _handwriting_expression_is_usable(expr):
    if not expr:
        return False
    low = expr.lower().strip()
    bogus_exact = {
        "n/a", "na", "none", "null", "empty",
        "?", "??", "???",
        "no text", "unreadable", "illegible",
    }
    if low in bogus_exact or low in {".", "-", "?"}:
        return False
    if len(expr) <= 16 and (
        "unreadable" in low or "illegible" in low or "no text" in low
    ):
        return False
    mathish = set("+-*/=^()[]0123456789")
    if any((c in mathish or c.isdigit()) for c in expr):
        return True
    if any("a" <= c.lower() <= "z" for c in expr if c.isalpha()):
        return True
    if "\\" in expr or "$" in expr:
        return True
    if len(expr) >= 4 and any("\u4e00" <= c <= "\u9fff" for c in expr):
        return True
    return len(expr) >= 8


def _resolve_trusted_tutor_question(question_uid):
    """Resolve a server-issued question only within this owner/session."""
    uid = str(question_uid or "").strip()
    if not uid:
        return None, ("question_uid_required", 400)

    from core.practice_question_store import STATUS_EXPIRED, get_question_by_uid

    trusted = get_question_by_uid(uid)
    if trusted:
        if str(trusted.get("status") or "").strip() == STATUS_EXPIRED:
            return None, ("question_expired", 409)
        return trusted, None

    runs = session.get("adaptive_runtime") or {}
    if isinstance(runs, dict):
        trusted = next(
            (
                dict(row)
                for row in runs.values()
                if isinstance(row, dict)
                and str(row.get("question_uid") or "").strip() == uid
            ),
            None,
        )
    if trusted:
        return trusted, None
    return None, ("stale_or_unknown_question", 409)


def _handwriting_expected_answer(trusted_question):
    """Return only the answer attached to the server-validated question."""
    if not isinstance(trusted_question, dict):
        return ""
    raw = trusted_question.get("correct_answer")
    if raw in (None, ""):
        raw = trusted_question.get("answer")
    # Multipart contracts keep a dict of part answers; never str(dict) into prompts.
    if isinstance(raw, dict):
        contract = trusted_question.get("answer_contract") if isinstance(trusted_question.get("answer_contract"), dict) else {}
        parts = contract.get("parts") if isinstance(contract.get("parts"), list) else []
        lines: list[str] = []
        if parts:
            for index, part in enumerate(parts, start=1):
                if not isinstance(part, dict):
                    continue
                key = str(part.get("key") or "").strip()
                label = str(
                    part.get("display_label") or part.get("label") or f"({index})"
                ).strip()
                value = part.get("expected_answer")
                if value is None and key:
                    value = raw.get(key)
                if value is None:
                    continue
                lines.append(f"{label}: {value}")
        if not lines:
            for index, (key, value) in enumerate(raw.items(), start=1):
                lines.append(f"({index}) {key}: {value}")
        return "\n".join(lines).strip()
    if isinstance(raw, (list, tuple)):
        return "\n".join(f"({index}) {item}" for index, item in enumerate(raw, start=1)).strip()
    return str(raw or "").strip()


def _handwriting_final_answer_candidates(expr):
    """Prefer last line / RHS of = as final answer when transcription has steps."""
    raw = (expr or "").strip()
    if not raw:
        return []
    chunks = []
    for part in re.split(r"[;\n\r]+", raw):
        p = part.strip()
        if not p:
            continue
        chunks.append(p)
        if "=" in p:
            rhs = p.split("=")[-1].strip()
            if rhs:
                chunks.append(rhs)
    if not chunks:
        return [raw]
    ordered = []
    seen = set()
    for c in reversed(chunks):
        key = c.lower()
        if key not in seen:
            seen.add(key)
            ordered.append(c)
    if raw.lower() not in seen:
        ordered.append(raw)
    return ordered


def _handwriting_pick_final_expression(expr):
    raw = str(expr or "").strip()
    if not raw:
        return ""
    parts = [p.strip() for p in re.split(r"[;\n\r]+", raw) if p.strip()]
    if not parts:
        return raw
    # Vision OCR sometimes appends a JSON object dump; never treat that as the final math.
    usable = [
        part
        for part in parts
        if not (
            (part.startswith("{") and part.endswith("}"))
            or (part.startswith("[") and part.endswith("]"))
        )
    ]
    last = (usable or parts)[-1]
    if "=" in last:
        rhs = last.split("=")[-1].strip()
        if rhs and not (rhs.startswith('"') and ":" in last):
            return rhs
        # Equation answers keep the full line; JSON fragments do not.
        if usable:
            return last
    return last


def _handwriting_skill_focus(family_id):
    fid = str(family_id or "").strip()
    by_id = {
        "F1": "同類項合併與符號整理",
        "F2": "去括號與負號分配，再合併同類項",
        "F3": "單項式對每一項完整分配",
        "F4": "運算順序與等值化簡",
        "F5": "多項式展開時每一項都要相乘",
        "F6": "公式辨識與正確套用",
        "F7": "逐項相除並保持次方規則",
        "F8": "商與餘式關係判斷",
        "F9": "長除法步驟與對齊",
        "F10": "反推除式與被除式關係",
        "F11": "混合式化簡與結果整理",
        "F12": "幾何公式代入與化簡",
        "F13": "複合情境建式與計算",
    }
    by_en = {
        "poly_add_sub_flat": "同類項合併與符號整理",
        "poly_add_sub_nested": "去括號與負號分配，再合併同類項",
        "poly_add_sub_unknown": "符號與同類項整理",
        "poly_mul_monomial": "單項式對每一項完整分配",
        "poly_mul_poly": "多項式展開時每一項都要相乘",
        "poly_mul_special_identity": "公式辨識與正確套用",
        "poly_div_monomial_eval": "逐項相除並保持次方規則",
        "poly_div_monomial_qr": "商與餘式關係判斷",
        "poly_div_poly_qr": "長除法步驟與對齊",
        "poly_div_reverse": "反推除式與被除式關係",
        "poly_mixed_simplify": "混合式化簡與結果整理",
        "poly_geom_formula_direct": "幾何公式代入與化簡",
        "poly_geom_region_composite": "複合情境建式與計算",
    }
    return by_id.get(fid) or by_en.get(fid) or ""


def _handwriting_expr_partially_close(user_segment, correct_answer):
    """True if sympy parses both and difference is a non-zero constant (typical small slip)."""
    try:
        from sympy import simplify

        su = _as_symbolic_tolerant(user_segment)
        sc = _as_symbolic_tolerant(correct_answer)
        if su is None or sc is None:
            return False
        diff = simplify(su - sc)
        if diff == 0:
            return False
        return not diff.free_symbols
    except Exception:
        return False


ERROR_MECHANISMS = (
    "structure_error",
    "sign_error",
    "combine_error",
    "operation_error",
    "substitution_error",
    "notation_error",
    "unknown",
)

ERROR_MECHANISM_FEEDBACK = {
    "structure_error": "前一步的結構轉換不正確，請先確認去括號或展開是否做對。",
    "sign_error": "正負號處理有誤，請再檢查負號如何分配到各項。",
    "combine_error": "同類項或常數項合併錯誤，請再檢查最後整理。",
    "operation_error": "運算規則使用有誤，請先確認這一步應用的運算關係。",
    "substitution_error": "代值或抄值可能有誤，請先核對代入的數值與位置。",
    "notation_error": "式子格式或記號不完整，請先補齊括號、變數與表示方式。",
    "unknown": "最後整理結果不正確，請再檢查最終答案。",
}

# 白板 second-stage / rule-based fallback 用的「具體下一步」（不揭露數值答案）
ERROR_MECHANISM_ACTION_STEP = {
    "structure_error": "請先重寫去括號或展開後的式子，逐項核對符號是否正確，再重新合併同類項。",
    "sign_error": "請把負號或減號如何分配到括號內「每一項」寫清楚，再重新加減係數與常數項。",
    "combine_error": "請把同類項分組列出，確認次方相同的項才合併，再重算一次係數加總。",
    "operation_error": "請對照題目這一步應使用的運算規則，逐步寫出中間式再接到下一步。",
    "substitution_error": "請把代入或抄寫的數字與位置逐一核對，再重算代入後的運算。",
    "notation_error": "請先補齊括號、變數與等號兩側的式子結構，再依題意繼續化簡。",
    "unknown": "請從題目要求的最簡形式往回對照：括號、符號與同類項是否都處理完畢，再整理一次。",
}

FAMILY_ERROR_PRIORITY = {
    "F1": ["sign_error", "combine_error", "notation_error", "unknown"],
    "poly_add_sub_flat": ["sign_error", "combine_error", "notation_error", "unknown"],
    "F2": ["structure_error", "sign_error", "combine_error", "unknown"],
    "poly_add_sub_nested": ["structure_error", "sign_error", "combine_error", "unknown"],
    "F3": ["structure_error", "combine_error", "notation_error", "unknown"],
    "poly_add_sub_unknown": ["structure_error", "combine_error", "notation_error", "unknown"],
    "F4": ["operation_error", "sign_error", "combine_error", "unknown"],
    "poly_mul_monomial": ["operation_error", "sign_error", "combine_error", "unknown"],
    "F5": ["structure_error", "operation_error", "sign_error", "combine_error", "unknown"],
    "poly_mul_poly": ["structure_error", "operation_error", "sign_error", "combine_error", "unknown"],
    "F9": ["structure_error", "sign_error", "operation_error", "notation_error", "unknown"],
    "poly_div_poly_qr": ["structure_error", "sign_error", "operation_error", "notation_error", "unknown"],
}

F9_ERROR_MAIN_ISSUE = {
    "structure_error": "長除法各列的對齊與次序關係不清楚，請先釐清商、乘回、相減三種列。",
    "sign_error": "相減時整行變號有誤，請逐項檢查正負。",
    "operation_error": "乘回除式或上下相減的規則有誤，請對照每一步係數。",
    "notation_error": "長除法書寫不完整，請補齊商與餘數的標示。",
}

_F9_TUTOR_ROWS = (
    # (mechanism, step_focus or "" for default, hint_focus, guided_question, micro_step)
    ("structure_error", "subtract_row_1", "對齊相減後各列", "次方直欄是否對齊？", "缺項可補零再減"),
    ("structure_error", "quotient_term_1", "對齊商與被除式", "第一次商對到哪一階項？", "先寫第一次商"),
    ("structure_error", "final_remainder", "最後一列要對齊", "餘式與除式次方？", "確認最底行寫完"),
    ("structure_error", "", "長除法列要對齊", "商、乘回、相減順序？", "由上到下逐步核對"),
    ("sign_error", "final_remainder", "相減後餘項變號", "最底行每項符號？", "整行相減逐項改"),
    ("sign_error", "subtract_row_1", "相減要逐項變號", "這列減上列每項？", "先改符號再加"),
    ("sign_error", "", "相減逐項變號", "上下相減有漏負？", "整行取反再相加"),
    ("operation_error", "final_remainder", "最後餘數要檢查", "餘式還能再除？", "看餘式次方"),
    ("operation_error", "quotient_term_2", "下一項商核對", "降次後再除一次？", "對齊再取下一商"),
    ("operation_error", "subtract_row_2", "第二次相減核對", "乘回列是否完整？", "先乘回再相減"),
    ("operation_error", "quotient_term_1", "第一次相除核對", "首項除以除式首項？", "只決定第一項商"),
    ("operation_error", "", "乘回與相減規則", "商的每項都乘除式？", "一步一步寫乘回"),
    ("notation_error", "final_remainder", "餘數要寫清楚", "最後有沒有標餘？", "用商餘格式彙整"),
    ("notation_error", "", "長除法書寫", "商與餘數標示？", "依題目格式整理"),
)


def _f9_long_division_layout_heuristic(expr: object) -> bool:
    """True when OCR-flattened work still looks like polynomial long division (not a single line)."""
    raw = str(expr or "").strip()
    if not raw:
        return False
    parts = [p.strip() for p in re.split(r"[;\n\r]+", raw) if p.strip()]
    if len(parts) >= 3:
        return True
    if raw.count(";") >= 2:
        return True
    if ")" in raw and len(parts) >= 2:
        return True
    if "..." in raw or "…" in raw:
        return True
    return False


def _f9_find_student_quotient_remainder(parts: list[str]):
    """Best-effort QR parse from semicolon-separated OCR lines (single segment only)."""
    for p in reversed(parts):
        qr = _parse_quotient_remainder(p)
        if qr:
            return qr
    joined = " ".join(parts)
    return _parse_quotient_remainder(joined)


def _f9_remainder_is_sign_flip(ur: str, cr: str) -> bool:
    try:
        from sympy import simplify

        su = _as_symbolic_tolerant(ur)
        sc = _as_symbolic_tolerant(cr)
        if su is None or sc is None:
            return False
        return simplify(su + sc) == 0
    except Exception:
        return False


def _f9_default_step_focus(parts: list[str]) -> str:
    n = len(parts)
    if n >= 5:
        return "subtract_row_1"
    if n >= 3:
        return "quotient_term_1"
    return ""


def analyze_polynomial_long_division_layout(
    recognized_expression: object,
    expected_answer: object,
    question_text: object,
) -> dict:
    """
    Rule-based F9 / poly_div_poly_qr layout analysis. Does not call LLMs.
    Returns error_mechanism, main_issue, step_focus for merging into structured_analysis.
    """
    rec = str(recognized_expression or "").strip()
    exp = str(expected_answer or "").strip()
    parts = [p.strip() for p in re.split(r"[;\n\r]+", rec) if p.strip()]

    def pack(mech: str, step: str) -> dict:
        return {
            "error_mechanism": mech,
            "main_issue": F9_ERROR_MAIN_ISSUE.get(mech, ERROR_MECHANISM_FEEDBACK.get(mech, "")),
            "step_focus": step,
        }

    exp_qr = _parse_quotient_remainder(exp)
    st_qr = _f9_find_student_quotient_remainder(parts) if parts else _parse_quotient_remainder(rec)

    # No expected QR: still avoid blanket notation_error when multiline layout exists.
    if not exp_qr:
        if len(parts) >= 3:
            return pack("structure_error", _f9_default_step_focus(parts))
        if len(parts) >= 2:
            return pack("structure_error", "quotient_term_1")
        return pack("notation_error", "")

    cq, cr = exp_qr

    if st_qr:
        uq, ur = st_qr
        q_ok = _symbolic_equal(uq, cq)
        r_ok = _symbolic_equal(ur, cr)
        if q_ok and r_ok:
            return {
                "error_mechanism": "structure_error",
                "main_issue": "長除法演算與最後答案欄位對應不一致，請確認分號後最後一行是否為完整商餘格式。",
                "step_focus": "final_remainder",
            }

        q_step = "quotient_term_2" if len(parts) >= 5 else "quotient_term_1"
        if not q_ok and r_ok:
            return pack("operation_error", q_step)
        if q_ok and not r_ok:
            if _f9_remainder_is_sign_flip(ur, cr):
                return pack("sign_error", "final_remainder")
            return pack("operation_error", "final_remainder")
        # both differ: prefer structure when many rows (OCR layout noise), else operation
        if len(parts) >= 4:
            return pack("structure_error", "subtract_row_1")
        return pack("operation_error", q_step)

    # Multiline work but final answer not in QR — treat as layout / step trace issue first.
    if len(parts) >= 3:
        return pack("structure_error", _f9_default_step_focus(parts))
    if len(parts) == 2:
        return pack("structure_error", "quotient_term_1")

    # Single blob: try labeled divisor row hint
    div_hint = _extract_divisor_from_question(question_text)
    if div_hint and div_hint.replace(" ", "") and parts:
        row0 = parts[0].replace(" ", "")
        if div_hint.replace(" ", "") in row0:
            return pack("structure_error", "quotient_term_1")

    return pack("notation_error", "")


def _f9_tutor_guidance_pick(error_mechanism: str, step_focus: str):
    mech = str(error_mechanism or "").strip()
    step = str(step_focus or "").strip()
    for m, s, h, g, ms in _F9_TUTOR_ROWS:
        if m == mech and s == step:
            return h, g, ms
    for m, s, h, g, ms in _F9_TUTOR_ROWS:
        if m == mech and s == "":
            return h, g, ms
    return None


def _handwriting_has_unflipped_negative_parenthesis(question_text, user_segment):
    """Detect F2-specific mistake: '-(...)' kept original inner signs in student's expansion."""
    q = re.sub(r"\s+", "", str(question_text or "")).lower()
    u = re.sub(r"\s+", "", str(user_segment or "")).lower()
    if not q or not u:
        return False
    inners = re.findall(r"-\(([^()]+)\)", q)
    if not inners:
        return False
    for inner in inners:
        inner_clean = re.sub(r"\s+", "", inner).lower()
        if not inner_clean:
            continue
        # Student still keeps original inner term direction (e.g. -x+1) in work line.
        if inner_clean in u:
            return True
    return False


def _handwriting_infer_error_mechanism(user_segment, expected_answer, family_id, question_text=""):
    fid = str(family_id or "").strip()
    priorities = FAMILY_ERROR_PRIORITY.get(fid, ["sign_error", "combine_error", "unknown"])
    detected = set()

    # F2: highest-value deterministic structure/sign check.
    if fid in ("F2", "poly_add_sub_nested"):
        if _handwriting_has_unflipped_negative_parenthesis(question_text, user_segment):
            detected.add("structure_error")
            detected.add("sign_error")

    try:
        from sympy import Symbol, degree, expand, simplify, Poly

        x = Symbol("x")
        su = _as_symbolic_tolerant(user_segment)
        sc = _as_symbolic_tolerant(expected_answer)
        if su is None or sc is None:
            for mech in priorities:
                if mech in detected:
                    return mech
            return "notation_error"
        eu = expand(su)
        ec = expand(sc)
        diff = simplify(eu - ec)
        if diff == 0:
            return ""

        if ec.has(x):
            deg_c = int(degree(ec, x))
            deg_u = int(degree(eu, x)) if eu != 0 else -1
            if fid in ("F4", "poly_mul_monomial", "F5", "poly_mul_poly"):
                if deg_c > 0 and 0 <= deg_u < deg_c:
                    detected.add("operation_error")
                if deg_c > 0 and deg_u > deg_c:
                    detected.add("structure_error")

            try:
                pc = Poly(ec, x)
                pu = Poly(eu, x)
                exp_coeff = {int(k[0]): v for k, v in pc.as_dict().items()}
                usr_coeff = {int(k[0]): v for k, v in pu.as_dict().items()}
                if set(exp_coeff.keys()) != set(usr_coeff.keys()):
                    detected.add("structure_error")
                else:
                    # same term degrees but coefficients differ -> combine/sign
                    coeff_mismatch = any(exp_coeff[d] != usr_coeff[d] for d in exp_coeff.keys())
                    if coeff_mismatch:
                        detected.add("combine_error")
            except Exception:
                detected.add("notation_error")

        # Simple sign heuristic if expression contains opposite-signed counterpart.
        n_user = re.sub(r"\s+", "", str(user_segment or ""))
        n_exp = re.sub(r"\s+", "", str(expected_answer or ""))
        if ("-" in n_exp or "-(" in n_exp) and ("-" in n_user or "-(" in n_user):
            if n_user.startswith("-") != n_exp.startswith("-"):
                detected.add("sign_error")

        q = str(question_text or "")
        if re.search(r"[a-zA-Z]\s*=", q) and re.search(r"\d", str(user_segment or "")):
            detected.add("substitution_error")

        # F2/F5 additional structure preference when mechanism still ambiguous.
        if fid in ("F2", "poly_add_sub_nested") and "combine_error" in detected and "sign_error" in detected:
            detected.add("structure_error")
        if fid in ("F5", "poly_mul_poly") and "structure_error" in detected:
            detected.add("operation_error")
    except Exception:
        detected.add("unknown")

    for mech in priorities:
        if mech in detected:
            return mech
    return "unknown"


_POLY_REFINE_TARGET_FAMILIES = frozenset(
    {
        "F1",
        "F2",
        "F11",
        "poly_add_sub_flat",
        "poly_add_sub_nested",
        "poly_mixed_simplify",
    }
)


def _poly_refine_poly_in_x(expr: object):
    """Return sympy Poly in x, or None."""
    try:
        from sympy import Poly, Symbol, expand

        x = Symbol("x")
        su = _as_symbolic_tolerant(expr)
        if su is None:
            return None
        return Poly(expand(su), x)
    except Exception:
        return None


def _poly_refine_degree_coeff_dict(poly) -> dict | None:
    if poly is None:
        return None
    try:
        return {int(k[0]): v for k, v in poly.as_dict().items()}
    except Exception:
        return None


def _poly_refine_expr_has_x(expr: object) -> bool:
    try:
        from sympy import Symbol, expand

        x = Symbol("x")
        su = _as_symbolic_tolerant(expr)
        if su is not None:
            return expand(su).has(x)
    except Exception:
        pass
    return "x" in _normalize_math_text(expr)


def _poly_refine_expected_has_no_x(expected_answer: object) -> bool:
    try:
        from sympy import Symbol, expand

        x = Symbol("x")
        se = _as_symbolic_tolerant(expected_answer)
        if se is not None:
            return not expand(se).has(x)
    except Exception:
        pass
    return "x" not in _normalize_math_text(expected_answer)


def _question_has_opposite_linear_x_terms(question_text: object) -> bool:
    """True when question text shows at least one pair of x-terms that can cancel (e.g. 6x and -6x)."""
    t = _normalize_math_text(question_text)
    if "x" not in t:
        return False
    # _normalize_math_text inserts implicit '*' (6x -> 6*x); allow optional * before x
    pairs = re.findall(r"([+-]?)(\d*)\*?x", t)
    coeffs: list[int] = []
    for sign, digs in pairs:
        v = int(digs) if digs else 1
        if sign == "-":
            v = -v
        coeffs.append(v)
    if len(coeffs) < 2:
        return False
    for i in range(len(coeffs)):
        for j in range(i + 1, len(coeffs)):
            if coeffs[i] + coeffs[j] == 0:
                return True
    return False


def _poly_refine_global_sign_flip(user_txt: object, exp_txt: object) -> bool:
    try:
        from sympy import expand, simplify

        su = _as_symbolic_tolerant(user_txt)
        se = _as_symbolic_tolerant(exp_txt)
        if su is None or se is None:
            return False
        return simplify(expand(su) + expand(se)) == 0
    except Exception:
        return False


def _poly_refine_all_coeffs_negated(d_exp: dict, d_usr: dict) -> bool:
    if not d_exp or set(d_exp) != set(d_usr):
        return False
    try:
        from sympy import simplify

        for d in d_exp:
            if simplify(d_usr[d] + d_exp[d]) != 0:
                return False
        return True
    except Exception:
        return False


def _f11_question_suggests_expansion(question_text: object) -> bool:
    qt = str(question_text or "")
    if "(" in qt or ")" in qt:
        return True
    t = _normalize_math_text(qt)
    return "^2" in t or "²" in qt or "**2" in t


def _refine_polynomial_unknown_mechanism(
    family_id,
    recognized_expression,
    final_expression,
    expected_answer,
    question_text,
):
    """
    When generic handwriting inference yields unknown, narrow F1/F2/F11 errors using
    deterministic checks on expressions and question text (no LLM).
    Returns dict with error_mechanism, main_issue, step_focus or None.
    """
    fid = str(family_id or "").strip()
    if fid not in _POLY_REFINE_TARGET_FAMILIES:
        return None

    rec = str(recognized_expression or "").strip()
    fin = str(final_expression or "").strip()
    exp = str(expected_answer or "").strip()
    qt = str(question_text or "").strip()

    if not exp:
        return None

    d_exp = _poly_refine_degree_coeff_dict(_poly_refine_poly_in_x(exp))
    d_fin = _poly_refine_degree_coeff_dict(_poly_refine_poly_in_x(fin))
    d_rec = _poly_refine_degree_coeff_dict(_poly_refine_poly_in_x(rec))

    # Prefer final line for "student answer" structure checks; fall back to full OCR.
    d_usr = d_fin if d_fin is not None else d_rec

    if fid in ("F1", "poly_add_sub_flat"):
        # A1: constant expected but work still shows x, and question has cancellable x-terms
        if (
            _poly_refine_expected_has_no_x(exp)
            and (_poly_refine_expr_has_x(fin) or _poly_refine_expr_has_x(rec))
            and _question_has_opposite_linear_x_terms(qt)
        ):
            return {
                "error_mechanism": "combine_error",
                "step_focus": "like_terms",
                "main_issue": "同類項合併錯誤，請先檢查可互相抵消的項是否已正確消去。",
            }
        # A2: same set of term degrees but wrong coefficients -> combine
        if (
            d_exp is not None
            and d_usr is not None
            and set(d_exp) == set(d_usr)
            and d_exp
            and not _poly_refine_all_coeffs_negated(d_exp, d_usr)
            and any(d_exp[k] != d_usr[k] for k in d_exp)
        ):
            return {
                "error_mechanism": "combine_error",
                "step_focus": "like_terms",
                "main_issue": "同類項合併錯誤，請再檢查可合併項的係數加減。",
            }

    if fid in ("F2", "poly_add_sub_nested"):
        if "(" not in qt and ")" not in qt:
            return None
        # B2: missing term degrees after expansion vs expected
        if (
            d_exp is not None
            and d_usr is not None
            and set(d_usr) < set(d_exp)
            and set(d_exp)
        ):
            return {
                "error_mechanism": "structure_error",
                "step_focus": "bracket_scope",
                "main_issue": "去括號或重寫式子的結構有誤，請先確認每一項是否都有正確保留下來。",
            }
        # B1: sign distribution / global flip
        if _handwriting_has_unflipped_negative_parenthesis(qt, rec) or _handwriting_has_unflipped_negative_parenthesis(
            qt, fin
        ):
            return {
                "error_mechanism": "sign_error",
                "step_focus": "sign_distribution",
                "main_issue": "去括號時的正負號處理有誤，請檢查括號前符號是否正確分配到每一項。",
            }
        chk_u, chk_e = (fin or rec), exp
        if _poly_refine_global_sign_flip(chk_u, chk_e):
            return {
                "error_mechanism": "sign_error",
                "step_focus": "sign_distribution",
                "main_issue": "去括號時的正負號處理有誤，請檢查括號前符號是否正確分配到每一項。",
            }
        if (
            d_exp is not None
            and d_usr is not None
            and set(d_exp) == set(d_usr)
            and d_exp
            and _poly_refine_all_coeffs_negated(d_exp, d_usr)
        ):
            return {
                "error_mechanism": "sign_error",
                "step_focus": "sign_distribution",
                "main_issue": "去括號時的正負號處理有誤，請檢查括號前符號是否正確分配到每一項。",
            }

    if fid in ("F11", "poly_mixed_simplify"):
        # C2: expansion context but student polynomial is missing expected degrees
        if (
            _f11_question_suggests_expansion(qt)
            and d_exp is not None
            and d_usr is not None
            and set(d_usr) < set(d_exp)
            and set(d_exp)
        ):
            return {
                "error_mechanism": "structure_error",
                "step_focus": "expansion_structure",
                "main_issue": "展開或重寫式子的結構有誤，請先確認每個括號中的項是否都有正確處理。",
            }
        # C1: same term structure, coefficient merge wrong
        if (
            d_exp is not None
            and d_usr is not None
            and set(d_exp) == set(d_usr)
            and d_exp
            and not _poly_refine_all_coeffs_negated(d_exp, d_usr)
            and any(d_exp[k] != d_usr[k] for k in d_exp)
        ):
            return {
                "error_mechanism": "combine_error",
                "step_focus": "simplify_combine",
                "main_issue": "展開後的同類項整理有誤，請重新檢查哪些項可以合併。",
            }
        # C3: sign flip on matched terms
        if (
            d_exp is not None
            and d_usr is not None
            and set(d_exp) == set(d_usr)
            and d_exp
            and _poly_refine_all_coeffs_negated(d_exp, d_usr)
        ):
            return {
                "error_mechanism": "sign_error",
                "step_focus": "expansion_sign",
                "main_issue": "展開後的正負號處理有誤，請重新檢查負號或減號是否有正確套用到各項。",
            }
        if _poly_refine_global_sign_flip(fin or rec, exp):
            return {
                "error_mechanism": "sign_error",
                "step_focus": "expansion_sign",
                "main_issue": "展開後的正負號處理有誤，請重新檢查負號或減號是否有正確套用到各項。",
            }

    return None


def _clean_math_expr(expr: str) -> str:
    """清理常見格式干擾：空白、全半形、乘號替換"""
    if not expr: return ""
    import unicodedata
    # 轉半形
    cleaned = unicodedata.normalize('NFKC', str(expr))
    # 移除空白與轉換 x 的小寫和乘號
    cleaned = cleaned.replace(" ", "").replace("\t", "").replace("．", ".").replace("X", "x")
    return cleaned


def _handwriting_multipart_oracle_match(recognized_expression, trusted_question) -> bool | None:
    """Use the formal multi_part checker when the trusted question has part contracts."""
    if not isinstance(trusted_question, dict):
        return None
    contract = trusted_question.get("answer_contract")
    if not isinstance(contract, dict):
        return None
    parts = contract.get("parts")
    if not isinstance(parts, list) or not parts:
        return None
    if str(contract.get("answer_type") or "").strip().lower() not in {"multi_part", ""}:
        # Still allow when parts exist even if answer_type omitted.
        if str(trusted_question.get("answer_type") or "").strip().lower() != "multi_part":
            if not any(isinstance(p, dict) and p.get("expected_answer") is not None for p in parts):
                return None
    try:
        from core.handwriting_ai_check import (
            HandwritingCheckContext,
            deterministic_final_answer_check,
            normalize_multi_part_handwriting_answer,
        )
    except Exception:
        return None
    correct = trusted_question.get("correct_answer")
    if correct in (None, ""):
        correct = trusted_question.get("answer")
    ctx = HandwritingCheckContext(
        skill_id=str(trusted_question.get("skill_id") or trusted_question.get("skill") or ""),
        question_text=str(trusted_question.get("question_text") or trusted_question.get("question") or ""),
        problem_type_id=str(trusted_question.get("problem_type_id") or ""),
        answer_type="multi_part",
        correct_answer=correct,
        answer_contract=contract,
        checker=str(contract.get("checker") or "multi_part_answer_checker"),
        equivalence=str(contract.get("answer_equivalence") or contract.get("equivalence_type") or "multi_part_answer"),
    )
    mapped = normalize_multi_part_handwriting_answer(recognized_expression, ctx)
    if not isinstance(mapped, dict) or not any(str(v or "").strip() for v in mapped.values()):
        return None
    return deterministic_final_answer_check(mapped, ctx)


def _handwriting_labeled_parts(answer, trusted_question):
    """Preserve only recognized fields from the server-issued multipart contract."""
    if not isinstance(answer, dict):
        return []
    contract = trusted_question.get("answer_contract")
    parts = contract.get("parts") if isinstance(contract, dict) else None
    if not isinstance(parts, list):
        return []
    fields = []
    for part in parts:
        if not isinstance(part, dict):
            continue
        key = part.get("key") or part.get("id") or part.get("field_key")
        if not isinstance(key, str) or not key:
            continue
        group = str(part.get("group_label") or "").strip()
        label = str(part.get("display_label") or part.get("label") or key).strip()
        if group and label.startswith(group):
            label = label[len(group):].strip()
        value = answer.get(key)
        if not isinstance(value, (str, int, float)):
            value = ""
        fields.append((key, group, label or key, str(value).strip()))
    return fields


def _handwriting_missing_part_feedback(fields, trusted_question):
    """For identified unfinished fields, report omissions using the formal checker."""
    if not fields or not any(value for _, _, _, value in fields):
        return None
    if not any(not value for _, _, _, value in fields):
        return None
    contract = trusted_question["answer_contract"]
    from core.math3a_u04_candidate_runtime import grade as grade_u04, is_verified_question as is_u04

    from core.math3a_u05_candidate_runtime import grade as grade_u05, is_verified_question as is_u05

    from core.math3a_u06_candidate_runtime import grade as grade_u06, is_verified_question as is_u06

    from core.math3a_u07_candidate_runtime import grade as grade_u07, is_verified_question as is_u07

    from core.math3a_u08_candidate_runtime import grade as grade_u08, is_verified_question as is_u08

    from core.math3a_u09_candidate_runtime import grade as grade_u09, is_verified_question as is_u09

    from core.math3a_u10_candidate_runtime import grade as grade_u10, is_verified_question as is_u10

    from core.math4a_u01_candidate_runtime import grade as grade_m4a_u01, is_verified_question as is_m4a_u01
    from core.math4a_u02_candidate_runtime import grade as grade_m4a_u02, is_verified_question as is_m4a_u02
    from core.math4a_u03_candidate_runtime import grade as grade_m4a_u03, is_verified_question as is_m4a_u03
    from core.math4a_u04_candidate_runtime import grade as grade_m4a_u04, is_verified_question as is_m4a_u04
    from core.math4a_u05_candidate_runtime import grade as grade_m4a_u05, is_verified_question as is_m4a_u05
    from core.math4a_u06_candidate_runtime import grade as grade_m4a_u06, is_verified_question as is_m4a_u06
    from core.math4a_u07_candidate_runtime import grade as grade_m4a_u07, is_verified_question as is_m4a_u07
    from core.math4a_u08_candidate_runtime import grade as grade_m4a_u08, is_verified_question as is_m4a_u08
    from core.math4a_u09_candidate_runtime import grade as grade_m4a_u09, is_verified_question as is_m4a_u09
    from core.math4a_u10_candidate_runtime import grade as grade_m4a_u10, is_verified_question as is_m4a_u10
    from core.elective_a1_u01_candidate_runtime import grade as grade_elective_a1_u01, is_verified_question as is_elective_a1_u01
    from core.elective_a1_u02_candidate_runtime import grade as grade_elective_a1_u02, is_verified_question as is_elective_a1_u02
    from core.elective_a1_u03_candidate_runtime import grade as grade_elective_a1_u03, is_verified_question as is_elective_a1_u03
    from core.elective_a1_u04_candidate_runtime import grade as grade_elective_a1_u04, is_verified_question as is_elective_a1_u04
    from core.elective_a1_u05_candidate_runtime import grade as grade_elective_a1_u05, is_verified_question as is_elective_a1_u05
    from core.elective_a1_u06_candidate_runtime import grade as grade_elective_a1_u06, is_verified_question as is_elective_a1_u06
    from core.elective_a2_u01_candidate_runtime import grade as grade_elective_a2_u01, is_verified_question as is_elective_a2_u01
    from core.elective_a2_u02_candidate_runtime import grade as grade_elective_a2_u02, is_verified_question as is_elective_a2_u02
    from core.elective_a2_u03_candidate_runtime import grade as grade_elective_a2_u03, is_verified_question as is_elective_a2_u03
    from core.elective_a2_u04_candidate_runtime import grade as grade_elective_a2_u04, is_verified_question as is_elective_a2_u04
    from core.elective_a2_u05_candidate_runtime import grade as grade_elective_a2_u05, is_verified_question as is_elective_a2_u05
    from core.elective_a2_u06_candidate_runtime import grade as grade_elective_a2_u06, is_verified_question as is_elective_a2_u06
    from core.elective_a2_u07_candidate_runtime import grade as grade_elective_a2_u07, is_verified_question as is_elective_a2_u07

    verified_grade = next((grade for check, grade in ((is_elective_a2_u07, grade_elective_a2_u07), (is_elective_a2_u06, grade_elective_a2_u06), (is_elective_a2_u05, grade_elective_a2_u05), (is_elective_a2_u04, grade_elective_a2_u04), (is_elective_a2_u03, grade_elective_a2_u03), (is_elective_a2_u02, grade_elective_a2_u02), (is_elective_a2_u01, grade_elective_a2_u01), (is_elective_a1_u06, grade_elective_a1_u06), (is_elective_a1_u05, grade_elective_a1_u05), (is_elective_a1_u04, grade_elective_a1_u04), (is_elective_a1_u03, grade_elective_a1_u03), (is_elective_a1_u02, grade_elective_a1_u02), (is_elective_a1_u01, grade_elective_a1_u01), (is_m4a_u10, grade_m4a_u10), (is_m4a_u09, grade_m4a_u09), (is_m4a_u08, grade_m4a_u08), (is_m4a_u07, grade_m4a_u07), (is_m4a_u06, grade_m4a_u06), (is_m4a_u05, grade_m4a_u05), (is_m4a_u04, grade_m4a_u04), (is_m4a_u03, grade_m4a_u03), (is_m4a_u02, grade_m4a_u02), (is_m4a_u01, grade_m4a_u01), (is_u10, grade_u10), (is_u09, grade_u09), (is_u08, grade_u08), (is_u07, grade_u07), (is_u06, grade_u06),
                                                     (is_u05, grade_u05), (is_u04, grade_u04))
                           if check(trusted_question)), None)
    # Do not treat drawings or table rows as scalar fields.
    if verified_grade is None and contract.get("checker_key", contract.get("checker")) != "multi_part_answer_checker":
        from core.math3a_u02_candidate_runtime import is_verified_released_question

        if (contract.get("source_checker") != "multi_part_answer_checker"
                or not is_verified_released_question(trusted_question)):
            return None
        contract = dict(contract, checker="multi_part_answer_checker", checker_key="multi_part_answer_checker")
    from core.checkers.multi_part_answer_checker import check_multi_part_answer

    from core.math3a_u03_candidate_runtime import grade as grade_u03, is_verified_question as is_u03

    submitted = {key: value for key, _, _, value in fields}
    if verified_grade is not None or is_u03(trusted_question):
        verdict = (verified_grade or grade_u03)(trusted_question, submitted)
        if verdict is None:
            return None
        rows = verdict.get("per_part_results") or []
    else:
        correct = trusted_question.get("correct_answer")
        if correct in (None, ""):
            correct = trusted_question.get("answer")
        verdict = check_multi_part_answer(submitted, correct, answer_contract=contract, payload=trusted_question)
        rows = verdict["per_part_results"]
        if any(row.get("expected_answer") in (None, "", "[expected_drawing_spec]") for row in rows):
            return None
    if len(rows) != len(fields) or any(row["reason"] not in {"correct", "missing_part", "incorrect"} for row in rows):
        return None

    def describe(keys):
        selected = []
        for key, group, label, _ in fields:
            if key not in keys:
                continue
            whole_group = group and all(k in keys for k, g, _, _ in fields if g == group)
            name = f"第 {group} 小題" if whole_group else f"{group} {label}".strip()
            if name not in selected:
                selected.append(name)
        return "、".join(selected)

    missing = describe({row["key"] for row in rows if row["reason"] == "missing_part"})
    if not missing:
        return None
    incorrect = describe({row["key"] for row in rows if row["reason"] == "incorrect"})
    if incorrect:
        return f"還沒辨識到{missing}的答案。請補上，並核對{incorrect}的寫法或數值。"
    return f"已辨識到的答案都對。還沒辨識到{missing}的答案，請補上再檢查。"


def _handwriting_has_unjoined_absolute_value_branches(expression, expected, question, family):
    """Recognize two completed outer branches without crediting a final answer."""
    import unicodedata
    from fractions import Fraction

    from sympy import Interval, S, Union
    from core.checkers.inequality_solution_checker import parse_real_solution_set

    if family != "absolute_value" or "|" not in unicodedata.normalize("NFKC", question):
        return False
    # Only the two-ray case uses OR. Do not apply this shortcut to bounded
    # intersections, other families, or incompletely solved single branches.
    goal = parse_real_solution_set(expected)
    if not isinstance(goal, Union) or len(goal.args) != 2:
        return False
    if not all(isinstance(ray, Interval) for ray in goal.args):
        return False
    if not any(ray.start == S.NegativeInfinity for ray in goal.args):
        return False
    if not any(ray.end == S.Infinity for ray in goal.args):
        return False

    # Accept only a narrow, verifiable sequence of x+b comparisons. Every
    # supplied line must match one of the actual rays, and both rays must
    # appear in solved x form. An incorrect intermediate or final line fails.
    text = unicodedata.normalize("NFKC", str(expression))
    lines = [re.sub(r"\s+", "", line).replace("−", "-")
             for line in re.split(r"[;；\r\n]+", text) if line.strip()]
    number = r"(?:[0-9]{1,12}(?:/[1-9][0-9]{0,11}|\.[0-9]{1,12})?)"
    pattern = rf"[xX](?P<shift>[+-]{number})?(?P<operator><=|>=|[<>≤≥])(?P<limit>[+-]?{number})"
    solved_branches = set()
    for line in lines:
        match = re.fullmatch(pattern, line)
        if match is None:
            return False
        shift = match["shift"]
        limit = Fraction(match["limit"]) - Fraction(shift or "0")
        ray = parse_real_solution_set(f"x{match['operator']}{limit}")
        if ray not in goal.args:
            return False
        if shift is None:
            solved_branches.add(ray)
    return solved_branches == set(goal.args)


def _handwriting_structured_analysis(
    recognized_expression,
    expected_answer,
    question_text,
    family_id,
    trusted_question=None,
):
    exp = (expected_answer or "").strip() if not isinstance(expected_answer, (dict, list)) else ""
    if isinstance(expected_answer, (dict, list)) and not exp:
        exp = _handwriting_expected_answer({"correct_answer": expected_answer, "answer_contract": (trusted_question or {}).get("answer_contract") if isinstance(trusted_question, dict) else {}})
    qt = (question_text or "").strip()
    skill_focus = _handwriting_skill_focus(family_id)
    family_label_zh, family_description_zh = _handwriting_family_meta(family_id)

    final_expr = _handwriting_pick_final_expression(recognized_expression)
    base = {
        "recognized_expression": recognized_expression,
        "final_expression": final_expr,
        "expected_answer": exp,
        "is_correct": False,
        "process_correct": False,
        "status": "unknown",
        "main_issue": "",
        "skill_focus": skill_focus,
        "issue_tag": "",
        "error_mechanism": "unknown",
        "family_id": family_id or "",
        "family_label_zh": family_label_zh,
        "family_description_zh": family_description_zh,
        "step_focus": "",
        "analysis_source": "generic_handwriting_analysis",
    }

    if not recognized_expression or str(recognized_expression).strip() == "":
        base["main_issue"] = "系統未能辨識出您的手寫內容，請檢查筆跡是否清晰，或重新書寫一次。"
        base["status"] = "ocr_failed"
        return base

    multipart_match = _handwriting_multipart_oracle_match(recognized_expression, trusted_question)
    if multipart_match is True:
        base.update({
            "is_correct": True,
            "process_correct": True,
            "status": "correct",
            "main_issue": "",
            "skill_focus": skill_focus or "你已掌握本題重點",
            "issue_tag": "multipart_oracle_matched",
            "analysis_source": "multipart_oracle_checker",
        })
        return base

    if not exp:
        base["main_issue"] = "目前缺少可對照的標準答案，無法完成穩定批改。"
        base["skill_focus"] = skill_focus or "依題目重點進行化簡與整理"
        base["analysis_source"] = "generic_handwriting_analysis"
        return base

    nth_term_diagnosis = diagnose_nth_term_off_by_one(
        recognized_expression, exp, trusted_question
    )
    if nth_term_diagnosis:
        base.update(nth_term_diagnosis)
        # This hint does not need the answer, even in the client analysis payload.
        base.pop("expected_answer", None)
        return base

    candidates = [final_expr] if final_expr else []
    if not candidates:
        candidates = _handwriting_final_answer_candidates(recognized_expression)
    if not candidates:
        candidates = [str(recognized_expression).strip()]

    # 在進入複雜邏輯前，先進行穩定格式比較 (字串去白/全半形正規化)
    # Multipart expected display strings are not a single math expression; skip
    # whole-string equality against the joined labeled expected text.
    exp_clean = _clean_math_expr(exp) if "\n" not in exp and ":" not in exp else ""
    for cand in candidates:
        cand_clean = _clean_math_expr(cand)
        if cand_clean and exp_clean and cand_clean == exp_clean:
            base.update({
                "is_correct": True,
                "process_correct": True,
                "status": "correct",
                "main_issue": "",
                "skill_focus": skill_focus or "你已掌握本題重點",
                "issue_tag": "format_matched",
                "analysis_source": "generic_handwriting_analysis",
            })
            return base

    for cand in candidates:
        judged = judge_answer_with_feedback(
            cand, exp, question_text=qt, family_id=family_id
        )
        if judged.get("is_correct"):
            base.update(
                {
                    "is_correct": True,
                    "process_correct": True,
                    "status": "correct",
                    "main_issue": "",
                    "skill_focus": skill_focus or "你已掌握本題重點",
                    "issue_tag": "",
                    "error_mechanism": "unknown",
                    "step_focus": "",
                    "analysis_source": "generic_handwriting_analysis",
                }
            )
            return base

    if _handwriting_has_unjoined_absolute_value_branches(
        recognized_expression, exp, qt, str(family_id or "").strip()
    ):
        base.update({
            "process_correct": True,
            "status": "partially_correct",
            "main_issue": "兩個分支都算對了，請用「或」把它們合寫成最後答案。",
            "issue_tag": "missing_final_union",
            "step_focus": "combine_solution_branches",
        })
        return base

    primary = candidates[0]
    status = "incorrect"
    main_issue = (
        "最後一行還不是題目要的最後結果；需逐行確認是還沒算完，還是中間有一步要修正。"
    )
    if _handwriting_expr_partially_close(primary, exp):
        status = "partially_correct"
        main_issue = (
            "方向正確，但有一個關鍵小錯需要修正。"
        )

    mechanism = ""
    step_focus = ""
    analysis_src = "generic_handwriting_analysis"
    fid = str(family_id or "").strip()
    ua_full = str(recognized_expression or "").strip()
    if status in ("incorrect", "partially_correct"):
        if fid in ("F9", "poly_div_poly_qr") and _f9_long_division_layout_heuristic(ua_full):
            f9_res = analyze_polynomial_long_division_layout(ua_full, exp, qt)
            mechanism = f9_res.get("error_mechanism") or "notation_error"
            main_issue = f9_res.get("main_issue") or ERROR_MECHANISM_FEEDBACK.get(
                mechanism, ERROR_MECHANISM_FEEDBACK["unknown"]
            )
            step_focus = str(f9_res.get("step_focus") or "")
            analysis_src = "f9_layout_heuristic"
        else:
            mechanism = _handwriting_infer_error_mechanism(
                primary, exp, family_id, question_text=qt
            )
            main_issue = ERROR_MECHANISM_FEEDBACK.get(
                mechanism, ERROR_MECHANISM_FEEDBACK["unknown"]
            )

        if str(mechanism or "").strip() == "unknown" and status in (
            "incorrect",
            "partially_correct",
        ):
            refined = _refine_polynomial_unknown_mechanism(
                fid, ua_full, final_expr, exp, qt
            )
            if refined:
                mechanism = refined["error_mechanism"]
                main_issue = refined["main_issue"]
                step_focus = str(refined.get("step_focus") or "")

    base.update(
        {
            "is_correct": False,
            "status": status,
            "main_issue": main_issue,
            "skill_focus": skill_focus or "依題目重點進行化簡與整理",
            "issue_tag": mechanism,
            "error_mechanism": mechanism,
            "step_focus": step_focus,
            "analysis_source": analysis_src,
        }
    )
    return base


def _handwriting_family_meta(family_id):
    fid = str(family_id or "").strip()
    alias = {
        "poly_add_sub_basic": "F1",
        "poly_add_sub_nested": "F2",
        "poly_mul_monomial": "F3",
        "poly_mul_poly": "F5",
        "poly_div_monomial": "F11",
        "poly_div_poly_qr": "F9",
    }
    fid = alias.get(fid, fid)
    mapping = {
        "F1": ("多項式加減", "同類項合併與符號整理"),
        "F2": ("巢狀多項式加減", "先處理括號與符號，再合併同類項"),
        "F3": ("多項式乘以單項式", "分配律與係數次方正確分配"),
        "F5": ("多項式乘法展開", "每一項都要完整分配相乘"),
        "F9": ("多項式長除法（商餘）", "長除法對齊、乘回與相減"),
        "F11": ("多項式綜合化簡", "包含展開、乘法公式與同類項合併的混合型化簡"),
    }
    return mapping.get(fid, ("一般題型", "請根據題目內容判斷關鍵步驟與常見錯誤"))


_HW_SECOND_STAGE_CORRECTIVE_LANGUAGE = re.compile(
    r"(答錯|算錯|寫錯|抄錯|錯誤|有誤|不正確|不對|需要修正|再算|重算|重寫|重新作答|少了|多了|漏掉)"
)
# Wider wording for "names the error" on incorrect work (e.g. 看錯了、請修正常數項、應代入 -5).
_HW_SECOND_STAGE_NAMES_ERROR = re.compile(
    r"((?<!沒)(?<!沒有)(?<!不)錯|修正|改成|改為|應該是|應改|應寫|應代入|應為)"
)
_HW_SECOND_STAGE_PROBLEM_CUE = re.compile(
    r"(但|不過|可能|還沒|少了|多了|漏了|不同|對不上|不合|哪一|哪個|是否|還是|要不要)"
)
_HW_SECOND_STAGE_ACTION_CUE = re.compile(
    r"(先|把|從|看看|想想|比較|代回|算算|找找|核對|檢查|試著|代入|計算|寫出|接著|接下來|下一步|再用)"
)
_HW_SECOND_STAGE_CONFIRMS_PROGRESS = re.compile(r"(正確|對的|沒有錯|沒錯|算對|都對)")
_HW_SECOND_STAGE_NEXT_STEP = re.compile(r"(下一步|接著|接下來|然後|再用|再把|代入|公式)")


def _handwriting_reply_has_meaningful_question(text: str) -> bool:
    """Return whether the reply asks a concrete, student-answerable question."""
    questions = re.findall(r"(?:^|[。！!\n])\s*([^。！？!?\n]*[？?])", str(text or ""))
    generic = ("懂了嗎", "知道嗎", "明白嗎", "會了嗎", "再想想嗎")
    return any(len(item.strip(" ？?")) >= 5 and not any(g in item for g in generic) for item in questions)


def _handwriting_reply_has_actionable_hint(text: str) -> bool:
    """Accept natural guidance without requiring labels or prescribed phrases."""
    value = str(text or "").strip()
    if _handwriting_reply_has_meaningful_question(value):
        return True
    return bool(_HW_SECOND_STAGE_ACTION_CUE.search(value))


def _hw_second_stage_reply_suggests_final_answer(text: str, expected: str) -> bool:
    """偵測是否像在公布標準答案（避免暴雷）；允許『你目前算成…』類 framing。"""
    exp = _clean_math_expr(str(expected or ""))
    if not exp:
        return False
    compact = _clean_math_expr(str(text or ""))
    if exp not in compact:
        return False
    idx = compact.find(exp)
    prefix = compact[max(0, idx - 48) : idx]
    student_frame = any(
        x in prefix
        for x in (
            "你目前",
            "你寫",
            "你算",
            "辨識",
            "這裡寫",
            "寫成",
            "算成",
            "寫的是",
            "得到",
            "變成",
        )
    )
    leak_markers = (
        "答案是",
        "正確答案",
        "最終答案",
        "所以答案",
        "結果應該",
        "應該等於",
        "故得",
        "因此得",
        "正解為",
        "答為",
        "所以為",
        "因此答案",
    )
    window = compact[max(0, idx - 48) : idx + len(exp) + 36]
    if any(m in window for m in leak_markers):
        return True
    if student_frame and not any(m in window for m in leak_markers):
        return False
    if len(exp) >= 5 and idx + len(exp) >= len(compact) - 2 and len(compact) <= len(exp) + 24:
        return True
    return False


def _handwriting_second_stage_compliance_flags(reply, status, expected_answer=""):
    """
    白板 second-stage：語意合規（不要求固定標題／段數）。
    須同時：指出錯誤或問題點、給出可操作的下一步、且未直接公布完整答案。
    """
    text = str(reply or "").strip()
    st = str(status or "unknown").strip()
    reject_reasons = []
    non_empty = bool(text)
    exp_ans = str(expected_answer or "").strip()

    if st == "correct":
        continues_correction = bool(_HW_SECOND_STAGE_CORRECTIVE_LANGUAGE.search(text))
        ok = non_empty and not continues_correction
        if not non_empty:
            reject_reasons.append("empty_reply")
        if continues_correction:
            reject_reasons.append("correct_status_continues_correction")
        return {
            "compliance_ok": ok,
            "non_empty_reply": non_empty,
            "has_error_explanation": True,
            "has_guidance": True,
            "gives_final_answer": False,
            "status": st,
            "reject_reasons": reject_reasons,
        }

    if st not in ("partially_correct", "incorrect"):
        ok = non_empty
        if not non_empty:
            reject_reasons.append("empty_reply")
        return {
            "compliance_ok": ok,
            "non_empty_reply": non_empty,
            "has_error_explanation": ok,
            "has_guidance": ok,
            "gives_final_answer": False,
            "status": st,
            "reject_reasons": reject_reasons,
        }

    gives_final = _hw_second_stage_reply_suggests_final_answer(text, exp_ans)
    has_question = _handwriting_reply_has_meaningful_question(text)
    has_guide = _handwriting_reply_has_actionable_hint(text)
    # The checker only compares the last line, so "every written step is right,
    # here is the next formula" is a valid diagnosis of unfinished work.
    confirms_then_advances = bool(
        _HW_SECOND_STAGE_CONFIRMS_PROGRESS.search(text) and _HW_SECOND_STAGE_NEXT_STEP.search(text)
    )
    has_err = non_empty and (
        has_question
        or bool(_HW_SECOND_STAGE_PROBLEM_CUE.search(text))
        or bool(_HW_SECOND_STAGE_CORRECTIVE_LANGUAGE.search(text))
        or bool(_HW_SECOND_STAGE_NAMES_ERROR.search(text))
        or confirms_then_advances
    )

    if not non_empty:
        reject_reasons.append("empty_reply")
    if non_empty and not has_err:
        reject_reasons.append("missing_error_explanation")
    if non_empty and not has_guide:
        reject_reasons.append("missing_guidance")
    if gives_final:
        reject_reasons.append("gave_final_answer")

    compliance_ok = non_empty and has_err and has_guide and not gives_final
    return {
        "compliance_ok": compliance_ok,
        "non_empty_reply": non_empty,
        "has_error_explanation": has_err,
        "has_guidance": has_guide,
        "gives_final_answer": gives_final,
        "status": st,
        "reject_reasons": reject_reasons,
    }


_HW_STAGE_STATUS_MEANING = (
    "【第一階段判定的意思】status 只比對學生最後一行與標準答案。incorrect／partially_correct 代表最後一行還不是題目要的最後結果："
    "可能是中間算錯，也可能只是還沒算完。請先逐行驗算【學生作答】：每一行都正確時，reply 第一句要引用並肯定這些正確步驟，"
    "再寫出下一步要用的公式與代入本題數字的算式；只有驗算出錯的那一行才可說錯。"
    "【已知核心問題】與【可能錯誤機制】是自動推測，驗算後不成立就忽略，不可照抄成學生的錯誤。"
)


def _handwriting_feedback_second_prompt(
    analysis_result,
    question_text,
    question_context,
    prereq_text,
    family_id,
    conversation_context="",
    teaching_round=1,
):
    status = str((analysis_result or {}).get("status") or "unknown")
    round_block = teaching_round_block(teaching_round, "check_work")
    question = (question_text or question_context or "").strip()
    student_expression = (analysis_result or {}).get("recognized_expression") or ""
    expected_answer = (analysis_result or {}).get("expected_answer") or ""
    family_description_zh = (analysis_result or {}).get("family_description_zh") or (prereq_text or "")
    main_issue = (analysis_result or {}).get("main_issue") or ""
    error_mechanism = (analysis_result or {}).get("error_mechanism") or ""
    import logging
    logger = logging.getLogger(__name__)

    json_format_str = (
        "只輸出 JSON（不要 markdown、不要多餘文字），格式固定為："
        "{\"reply\":\"...您的教學回饋放入這裡...\",\"is_process_correct\":true/false,\"correct\":true/false,"
        "\"next_question\":\"\",\"suggested_questions\":[\"...\",\"...\",\"...\"],"
        "\"follow_up_prompts\":[\"...\",\"...\",\"...\"],"
        "\"error_type\":\"handwriting_ok|handwriting_partial|handwriting_wrong|handwriting_unknown\"}。"
        "suggested_questions 必須恰好三題，依目前題目、學生本輪手寫步驟、近期同題對話與本次 reply 動態生成；"
        "使用簡短學生口吻，不得固定套用問題1／問題2／問題3等標籤，不得洩漏正確答案。"
        "follow_up_prompts 必須與 suggested_questions 相同。"
    )

    try:
        from core.prompts.composer import compose_prompt
        extra_blocks = [
            "覆寫：reply 只能引用【學生作答】裡實際出現的文字。"
            "不要宣稱學生寫了兩個條件，除非那段文字就在學生作答裡。"
            "不要寫出標準答案，也不要把整題重算完。",
            _HW_STAGE_STATUS_MEANING,
            TUTOR_PEDAGOGICAL_CONTRACT,
            round_block,
            json_format_str,
        ]
        if conversation_context:
            extra_blocks.insert(0, conversation_context)
        full_prompt, source = compose_prompt(
            base_key=None,
            task_key="handwriting_feedback_prompt",
            extra_blocks=extra_blocks,
            question=question,
            student_expression=student_expression,
            expected_answer=expected_answer,
            status=status,
            family_description_zh=family_description_zh,
            error_mechanism=error_mechanism,
            main_issue=main_issue
        )

        logger.info(f"[handwriting second stage] prompt_key=handwriting_feedback_prompt source={source} has_expected_answer={bool(expected_answer)} fallback_to_hardcoded=False")
        return full_prompt
    except Exception as e:
        logger.warning(f"[handwriting second stage] render failed, fallback to hardcoded: {e}")
        logger.info(f"[handwriting second stage] prompt_key=handwriting_feedback_prompt source=fallback has_expected_answer={bool(expected_answer)} fallback_to_hardcoded=True")

        return (
            "你是國中數學評量系統的批改回饋模組，不是直接把整題算完的答案機。\n\n"
            "你只根據以下資訊撰寫 JSON 內的 reply 欄位（其餘欄位依語意填寫）：\n\n"
            f"題目：{question}\n"
            f"學生手寫結果：{student_expression}\n"
            f"正確答案：{expected_answer}\n"
            f"判定狀態：{status}\n"
            f"本題重點：{family_description_zh}\n"
            f"錯誤機制：{error_mechanism}\n"
            f"已知錯誤重點：{main_issue}\n\n"
            "請嚴格遵守（輸出僅能是下方指定的 JSON，不要 markdown、不要多餘文字）：\n"
            "- 先依題目和學生現有書寫選最適合的方法；不可假設固定章節、公式或題型。\n"
            "- 若 status 為 partially_correct 或 incorrect：reply 只處理第一個錯誤或遺漏；指出錯在哪一行，"
            "寫出修正後的那一行，最後說明下一步運算。避免只說『再想想』或重講整題；"
            "優先銜接「已知錯誤重點」與錯誤機制。\n"
            "- 若 status 為 correct：reply 直接指出學生接下來可做的下一步；不須刻意找錯。\n"
            "- 不要直接寫出或暗示題目的最終數值／最終化簡答案；不要替學生把整題解完。\n"
            "- 若內容看不清楚，reply 直接要求學生把該行寫大一點再試一次；不要猜。\n"
            "- 回覆依序寫目前問題（或正確處）、修正後那一行（若需要）、下一步；語氣簡潔，不要聊天。\n\n"
            + (f"\n\n{conversation_context}" if conversation_context else "")
            + f"\n\n{_HW_STAGE_STATUS_MEANING}\n\n{TUTOR_PEDAGOGICAL_CONTRACT}\n\n{round_block}"
            + "\n\n" + json_format_str
        )


def _handwriting_rule_based_reply(analysis_result):
    """白板 second-stage fallback：最多三句白話提示，不直接給答案。"""
    from core.handwriting_ai_check import RECOGNITION_INCOMPLETE_REPLY

    ar = analysis_result or {}
    if ar.get("recognition_incomplete"):
        return RECOGNITION_INCOMPLETE_REPLY
    st = ar.get("status")
    mech = str(ar.get("error_mechanism") or "").strip()
    expr_raw = str(ar.get("recognized_expression") or ar.get("final_expression") or "").strip()

    if st == "correct":
        return "答對了，你抓到重點了！"

    issue_by_mechanism = {
        "structure_error": "拆開括號時可能漏了一項。",
        "sign_error": "有一個正負號需要再想想。",
        "combine_error": "有兩項可能不能直接合在一起。",
        "operation_error": "第一步用的算法可能不適合這裡。",
        "substitution_error": "有一個數可能放錯位置。",
        "notation_error": "有一個符號還沒把意思說清楚。",
        "unknown": "你最後一行還不是題目最後要的結果：可能是還沒算完，也可能中間有一步要修正。",
    }
    question_by_mechanism = {
        "structure_error": "括號外的數或負號，要不要分給括號裡的每一項呢？",
        "sign_error": "這個負號放進括號後，每一項的正負會怎麼變呢？",
        "combine_error": "這兩項的變數和次方都一樣，真的可以合在一起嗎？",
        "operation_error": "題目這一步要用加減、乘除，還是哪一個規則呢？",
        "substitution_error": "把題目中的數一個一個對回去，這個位置應該放哪個數呢？",
        "notation_error": "這一行的符號，和題目要的意思一致嗎？",
        "unknown": "對照題目最後要求的量，下一步要用哪個公式或算式把它算出來？",
    }
    key = mech if mech in issue_by_mechanism else "unknown"
    lines = []
    if st == "partially_correct":
        lines.append("你前面的方向是對的。")
    elif expr_raw:
        lines.append("你已經把想法寫出來了。")
    lines.append(issue_by_mechanism[key])
    lines.append(question_by_mechanism[key])
    return "\n".join(lines[:3])


def _handwriting_issue_is_clear(analysis_result):
    mechanism = str((analysis_result or {}).get("error_mechanism") or "").strip()
    if mechanism in ERROR_MECHANISMS:
        return True
    issue_tag = str((analysis_result or {}).get("issue_tag") or "").strip()
    main_issue = str((analysis_result or {}).get("main_issue") or "").strip()
    if issue_tag:
        return True
    if len(main_issue) < 10:
        return False
    generic = (
        "請檢查",
        "再看看",
        "注意運算順序",
        "檢查係數",
        "檢查符號",
    )
    return not any(g in main_issue for g in generic)


TUTOR_FORBIDDEN_PHRASES = (
    "你錯了", "你對了", "有道理", "不對", "很棒", "沒關係", "再試試",
    "答案是", "我覺得", "我是AI",
)


def _tutor_extract_structured_analysis(data):
    """Prefer explicit structured_analysis; else handwriting_analysis; else flat request fields."""
    if not isinstance(data, dict):
        data = {}
    raw_sa = data.get("structured_analysis")
    raw_ha = data.get("handwriting_analysis")
    if isinstance(raw_sa, dict) and raw_sa:
        src = dict(raw_sa)
    elif isinstance(raw_ha, dict) and raw_ha:
        src = dict(raw_ha)
    else:
        src = {}
    return {
        "status": str(src.get("status") or data.get("status") or "unknown"),
        "main_issue": str(src.get("main_issue") or data.get("main_issue") or ""),
        "issue_tag": str(src.get("issue_tag") or data.get("issue_tag") or ""),
        # Expected answers are resolved later from the trusted server question.
        "expected_answer": "",
        "error_mechanism": str(src.get("error_mechanism") or data.get("error_mechanism") or "unknown"),
        "step_focus": str(src.get("step_focus") or data.get("step_focus") or ""),
        "family_id": str(src.get("family_id") or data.get("family_id") or ""),
        "analysis_source": str(src.get("analysis_source") or data.get("analysis_source") or ""),
    }


def _tutor_authoritative_correct(authoritative_correct, authoritative_status):
    """Only the checker verdict may select the completed tutor state."""
    return (
        authoritative_correct is True
        or str(authoritative_status or "").strip().lower() == "correct"
    )


def _tutor_correct_response():
    """Deterministic terminal response; no LLM guardrail may turn it into a prompt."""
    return {
        "reply": "答對了，做得很好！",
        "hint_focus": "",
        "guided_question": "",
        "micro_step": "",
        "follow_up_prompts": [],
        "forbidden": False,
    }


def _tutor_deterministic_fallback(structured_analysis):
    mech = str(structured_analysis.get("error_mechanism") or "unknown")
    issue = str(structured_analysis.get("main_issue") or "")
    fid = str(structured_analysis.get("family_id") or "").strip()
    step = str(structured_analysis.get("step_focus") or "").strip()
    if fid in ("F9", "poly_div_poly_qr"):
        picked = _f9_tutor_guidance_pick(mech, step)
        if picked:
            hint_focus, guided_question, micro_step = picked
            return {
                "hint_focus": hint_focus[:18],
                "guided_question": guided_question[:28],
                "micro_step": micro_step[:22],
                "forbidden": False,
            }
    by_mech = {
        "sign_error": (
            "先看括號前的符號",
            "去括號後每一項符號有變嗎？",
            "先把括號內每項重寫一次",
        ),
        "combine_error": (
            "先找同類項",
            "哪些項的字母和次方完全一樣？",
            "先把可合併的項圈出來",
        ),
        "structure_error": (
            "先確認式子結構",
            "這一步有沒有改變原本括號範圍？",
            "先逐行對照原式重寫",
        ),
        "operation_error": (
            "先確認運算規則",
            "這一步是加減還是分配展開？",
            "先只做一個運算動作",
        ),
        "substitution_error": (
            "先核對代入值",
            "每個代入值放到正確位置了嗎？",
            "先把代入位置標記出來",
        ),
        "notation_error": (
            "先補齊記號格式",
            "括號、變數、次方都寫完整了嗎？",
            "先修正式子書寫格式",
        ),
        "unknown": (
            "先回到題目關鍵條件",
            "哪一步開始與題目條件不一致？",
            "先重寫第一步再往下",
        ),
    }
    hint_focus, guided_question, micro_step = by_mech.get(mech, by_mech["unknown"])
    if issue and mech == "unknown":
        hint_focus = issue[:18]
    return {
        "hint_focus": hint_focus[:18],
        "guided_question": guided_question[:28],
        "micro_step": micro_step[:22],
        "forbidden": False,
    }


def _tutor_guidance_to_reply(g):
    return f"這題的關鍵是：{g['hint_focus']}\n\n想一下：\n{g['guided_question']}\n\n👉 {g['micro_step']}"


def _tutor_has_answer_leak(text):
    t = str(text or "")
    if "答案是" in t:
        return True
    # very simple leak check: direct assignment pattern in tutor text
    return bool(re.search(r"[a-zA-Z]\s*=\s*[-+]?\d", t))


def _tutor_guidance_is_compliant(g, structured_analysis):
    if not isinstance(g, dict):
        return False
    for k in ("hint_focus", "guided_question", "micro_step", "forbidden"):
        if k not in g:
            return False
    if bool(g.get("forbidden")):
        return False
    hint_focus = str(g.get("hint_focus") or "").strip()
    guided_question = str(g.get("guided_question") or "").strip()
    micro_step = str(g.get("micro_step") or "").strip()
    if (not hint_focus) or (not guided_question) or (not micro_step):
        return False
    if len(hint_focus) > 18 or len(guided_question) > 28 or len(micro_step) > 22:
        return False
    merged = f"{hint_focus} {guided_question} {micro_step}"
    if any(p in merged for p in TUTOR_FORBIDDEN_PHRASES):
        return False
    if _tutor_has_answer_leak(merged):
        return False
    status = str(structured_analysis.get("status") or "")
    if status in ("correct", "incorrect", "partially_correct"):
        banned_judge = ("答對", "答錯", "正確", "錯誤")
        if any(p in merged for p in banned_judge):
            return False
    main_issue = str(structured_analysis.get("main_issue") or "").strip()
    if main_issue and (main_issue[:4] not in merged) and (main_issue[:6] not in merged):
        # not strictly required but should stay aligned with truth source
        key_tokens = [w for w in re.findall(r"[\u4e00-\u9fff]{2,}", main_issue) if len(w) >= 2]
        if key_tokens and not any(tok in merged for tok in key_tokens[:2]):
            return False
    return True

def allowed_exam_file(filename):







    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXAM_EXTENSIONS















# ==========================================







# AI Chat & Handwriting（AI 對話與手寫）







# ==========================================















_TUTOR_MISSING_WORK_FALLBACK = "目前看不到足夠的計算內容，沒辦法指出是哪一行。"


def _asks_where_wrong(text):
    return "哪裡錯" in str(text or "")


def _tutor_cites_unseen_work(reply, student_work):
    """Quoted student math must occur in the recognized work. This is not a math check."""
    text = str(reply or "")
    for marker in ("你寫了", "你寫成", "你寫的是", "你寫的"):
        start = 0
        while True:
            idx = text.find(marker, start)
            if idx < 0:
                break
            fragment = text[idx + len(marker):]
            for sep in ("。", "\n", "？", "?"):
                fragment = fragment.split(sep)[0]
            if quoted_math_is_unseen(fragment, student_work):
                return True
            start = idx + len(marker)
    return False


_MATH3A_U01_TUTOR_SKILLS = {
    "gh_DefinitionOfRadianMeasure", "gh_ArcLengthAndAreaOfASector", "gh_TrigonometricRatiosInRadians",
}
_MATH3A_U01_ANSWER_FALLBACK = "先寫出這個小題用到的公式，把題目給的量代進去；先保留算式，不用算出最後結果。"
_MATH3A_U01_SAFE_PROMPTS = (
    "這個小題會用到哪個公式？",
    "題目給的量要代到公式的哪裡？",
    "我可以怎麼檢查代入的式子？",
)


def _math3a_u01_tutor_answers(question):
    """Use only registered U01 parts from the server-issued question."""
    source = str(question.get("component_id") or "")
    match = re.fullmatch(r"src_(21013[4-7][0-9])", source)
    if not (
        question.get("skill_id") in _MATH3A_U01_TUTOR_SKILLS
        and match and 2101343 <= int(match[1]) <= 2101379
        and re.fullmatch(r"m3a_u01_[a-z0-9_]+", str(question.get("problem_type_id") or ""))
    ):
        return ()
    contract = question.get("answer_contract")
    parts = contract.get("parts") if isinstance(contract, dict) else None
    raw = question.get("correct_answer")
    if not isinstance(raw, dict) or not isinstance(parts, list) or len(parts) < 2:
        return ()
    return tuple(
        str(raw[part["key"]])
        for part in parts
        if isinstance(part, dict)
        and (part.get("checker_key") or part.get("checker")) in {
            "expression_checker", "integer_checker", "numeric_checker",
        }
        and isinstance(part.get("key"), str)
        and isinstance(raw.get(part["key"]), (str, int, float))
        and not isinstance(raw[part["key"]], bool)
        and str(raw[part["key"]]).strip()
    )


def _math3a_u03_tutor_answers(question):
    """Read multipart expected values only from verified candidate questions."""
    from core.math3a_u03_candidate_runtime import is_verified_question

    if not is_verified_question(question):
        return ()
    expected = question.get("correct_answer")
    if not isinstance(expected, dict):
        return ()
    collected = []
    for part in (question.get("answer_contract") or {}).get("parts") or ():
        if part.get("checker") == "choice_label_checker":
            continue
        value = expected.get(part.get("key"))
        if isinstance(value, (list, tuple)):
            collected.extend(str(item) for item in value if isinstance(item, (str, int, float)))
        elif isinstance(value, (str, int, float)) and not isinstance(value, bool):
            collected.append(str(value))
    return tuple(collected)


def _math3a_u04_tutor_answers(question):
    """Collect only canonical answer values from a verified isolated U04 question."""
    from core.math3a_u04_candidate_runtime import is_verified_question

    if not is_verified_question(question):
        return ()
    expected = question.get("correct_answer")
    if not isinstance(expected, dict):
        return ()
    scoped = []
    for part in (question.get("answer_contract") or {}).get("parts") or ():
        if part.get("checker") in {"single_choice", "multi_choice"}:
            continue
        value = expected.get(part.get("key"))
        for item in value if isinstance(value, (list, tuple)) else (value,):
            if isinstance(item, (str, float, int)) and not isinstance(item, bool):
                scoped.append(str(item))
    return tuple(scoped)


def _math3a_u05_tutor_answers(question):
    """Protect verified written answers from first-turn tutor disclosure."""
    from core.math3a_u05_candidate_runtime import is_verified_question

    if not is_verified_question(question):
        return ()
    expected = question.get("correct_answer")
    if not isinstance(expected, dict):
        return ()
    hidden = []
    for part in (question.get("answer_contract") or {}).get("parts") or ():
        if part.get("choices") or part.get("checker") in {
            "single_choice", "multi_choice", "choice_label_checker", "ordered_matching", "true_false", "manual_drawing",
        }:
            continue
        value = expected.get(part.get("key"))
        for item in value if isinstance(value, (list, tuple)) else (value,):
            if isinstance(item, (str, int, float)) and not isinstance(item, bool) and str(item).strip():
                hidden.append(str(item))
    return tuple(hidden)


def _math3a_u06_tutor_answers(question):
    """Keep unsolved logarithm parts behind the normal tutor disclosure gate."""
    from core.math3a_u06_candidate_runtime import is_verified_question

    if not is_verified_question(question):
        return ()
    expected = question.get("correct_answer")
    if not isinstance(expected, dict):
        return ()
    return tuple(str(expected[p["key"]]) for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if p.get("checker") in {"line", "scalar"} and isinstance(expected.get(p["key"]), (str, int, float))
                 and not isinstance(expected[p["key"]], bool) and str(expected[p["key"]]).strip())


def _math3a_u07_tutor_answers(question):
    """Protect verified written parts before students choose to see a solution."""
    from core.math3a_u07_candidate_runtime import is_verified_question
    from core.math3a_u08_candidate_runtime import is_verified_question as is_u08

    from core.math3a_u09_candidate_runtime import is_verified_question as is_u09

    from core.math3a_u10_candidate_runtime import is_verified_question as is_u10

    from core.math4a_u01_candidate_runtime import is_verified_question as is_m4a_u01
    from core.math4a_u02_candidate_runtime import is_verified_question as is_m4a_u02
    from core.math4a_u03_candidate_runtime import is_verified_question as is_m4a_u03
    from core.math4a_u04_candidate_runtime import is_verified_question as is_m4a_u04
    from core.math4a_u05_candidate_runtime import is_verified_question as is_m4a_u05
    from core.math4a_u06_candidate_runtime import is_verified_question as is_m4a_u06
    from core.math4a_u07_candidate_runtime import is_verified_question as is_m4a_u07
    from core.math4a_u08_candidate_runtime import is_verified_question as is_m4a_u08
    from core.math4a_u09_candidate_runtime import is_verified_question as is_m4a_u09
    from core.math4a_u10_candidate_runtime import is_verified_question as is_m4a_u10
    from core.elective_a1_u01_candidate_runtime import is_verified_question as is_elective_a1_u01
    from core.elective_a1_u02_candidate_runtime import is_verified_question as is_elective_a1_u02
    from core.elective_a1_u03_candidate_runtime import is_verified_question as is_elective_a1_u03
    from core.elective_a1_u04_candidate_runtime import is_verified_question as is_elective_a1_u04
    from core.elective_a1_u05_candidate_runtime import is_verified_question as is_elective_a1_u05
    from core.elective_a1_u06_candidate_runtime import is_verified_question as is_elective_a1_u06
    from core.elective_a2_u01_candidate_runtime import is_verified_question as is_elective_a2_u01
    from core.elective_a2_u02_candidate_runtime import is_verified_question as is_elective_a2_u02
    from core.elective_a2_u03_candidate_runtime import is_verified_question as is_elective_a2_u03
    from core.elective_a2_u04_candidate_runtime import is_verified_question as is_elective_a2_u04
    from core.elective_a2_u05_candidate_runtime import is_verified_question as is_elective_a2_u05
    from core.elective_a2_u06_candidate_runtime import is_verified_question as is_elective_a2_u06
    from core.elective_a2_u07_candidate_runtime import is_verified_question as is_elective_a2_u07

    if not (is_verified_question(question) or is_u08(question) or is_u09(question) or is_u10(question) or is_m4a_u01(question) or is_m4a_u02(question) or is_m4a_u03(question) or is_m4a_u04(question) or is_m4a_u05(question) or is_m4a_u06(question) or is_m4a_u07(question) or is_m4a_u08(question) or is_m4a_u09(question) or is_m4a_u10(question) or is_elective_a1_u01(question) or is_elective_a1_u02(question) or is_elective_a1_u03(question) or is_elective_a1_u04(question) or is_elective_a1_u05(question) or is_elective_a1_u06(question) or is_elective_a2_u01(question) or is_elective_a2_u02(question) or is_elective_a2_u03(question) or is_elective_a2_u04(question) or is_elective_a2_u05(question) or is_elective_a2_u06(question) or is_elective_a2_u07(question)):
        return ()
    expected = question.get("correct_answer")
    if not isinstance(expected, dict):
        return ()
    hidden = []
    for part in (question.get("answer_contract") or {}).get("parts") or ():
        if part.get("choices") or part.get("checker") in {"single_choice", "multi_choice", "true_false", "yes_no", "ordered_matching"}:
            continue
        value = expected.get(part.get("key"))
        for scalar in value if isinstance(value, (list, tuple)) else (value,):
            if isinstance(scalar, (str, int, float)) and not isinstance(scalar, bool) and str(scalar).strip():
                hidden.append(str(scalar))
    return tuple(hidden)


_MATH3A_U04_COEFFICIENT_HINT = "\u5148\u627e\u632f\u5e45\uff1a\u5c07\u6b63\u5f26\u8207\u9918\u5f26\u7684\u4fc2\u6578\u5404\u81ea\u5e73\u65b9\u5f8c\u76f8\u52a0\uff0c\u518d\u958b\u6839\u865f\u3002"


def _math3a_u04_phase_starter(question, user_question, *, teaching_round, student_work,
                              recognition_incomplete=False, has_diagnosis=False):
    """Ground a verified U04 phase first hint in the *displayed* expression."""
    if teaching_round != 1 or student_work or recognition_incomplete or has_diagnosis:
        return None
    if (question.get("skill_id") != "gh_SineAndCosineFunctionSuperposition"
            or question.get("problem_type_id") not in {
                "m3a_u04_positive_phase", "m3a_u04_negative_phase", "m3a_u04_b1",
            }):
        return None
    # A request such as "找振幅，不要給答案" is a hint request, not a request
    # for a full solution. Preserve unrelated questions and diagnostic turns.
    intent_text = re.split(r"\u4e0d\u8981|\u5148\u4e0d\u7528|\u4e0d\u7528\u7d66", user_question, maxsplit=1)[0]
    if (_asks_where_wrong(intent_text) or classify_tutor_intent(intent_text) == "full_solution"
            or not re.search(
                r"\u7b2c\u4e00\u6b65|\u600e\u9ebc\u958b\u59cb|\u5982\u4f55\u958b\u59cb|\u627e\u632f\u5e45|\u6c42\u632f\u5e45|"
                r"\u632f\u5e45.{0,5}(?:\u600e\u9ebc|\u5982\u4f55)|\u4e00\u500b\u63d0\u793a",
                intent_text)):
        return None
    from core.math3a_u04_candidate_runtime import is_verified_question

    if not is_verified_question(question):
        return None
    contract = question.get("answer_contract") or {}
    from core.domain.promoted.math3a_u04_superposition.domain import CHECKER

    # The trusted store keeps the verified answer contract, not public source
    # labels or optional generator-provided hint copy.
    parts = contract.get("parts") or []
    if contract.get("checker_key") != CHECKER or not parts or any(part.get("checker") != "sine_form" for part in parts):
        return None
    equations = re.findall(r"\\\(\s*y\s*=\s*(.*?)\\\)", question.get("question_text") or "", re.S)
    if len(equations) != len(parts):
        return None
    second = bool(re.search(r"\u7b2c\s*[2\u4e8c]\s*(?:\u5c0f)?\u984c|[（(]\s*2\s*[）)]", intent_text))
    index = 1 if second else 0
    if index >= len(equations):
        return None
    expression = equations[index]
    trig = re.findall(r"(?:\\)?(sin|cos)(?=\s|x|\\|\(|\{)", expression)
    if len(trig) == 1:
        # Some existing generated variants already show a single shifted
        # term. Never invent a second coefficient or evaluate the amplitude.
        reply = (
            "\u9019\u5c0f\u984c\u5df2\u7d93\u53ea\u6709\u4e00\u500b\u4e09\u89d2\u51fd\u6578\u9805\u3002"
            "\u5148\u5708\u51fa\u62ec\u865f\u5916\u4e58\u5728\u51fd\u6578\u524d\u9762\u7684\u4fc2\u6578\uff1b"
            "\u632f\u5e45\u662f\u9019\u500b\u4fc2\u6578\u7684\u7d55\u5c0d\u503c\u3002"
            "\u4f60\u5148\u627e\u51fa\u4fc2\u6578\uff0c\u4e0d\u7528\u6025\u8457\u7b97\u503c\u3002"
        )
    elif sorted(trig) == ["cos", "sin"]:
        reply = (
            "\u5148\u628a\u6b63\u5f26\u9805\u548c\u9918\u5f26\u9805\u524d\u9762\u7684\u4fc2\u6578\u5206\u958b\u5708\u8d77\u4f86\u3002"
            + _MATH3A_U04_COEFFICIENT_HINT +
            "\u4f60\u53ef\u4ee5\u5148\u628a\u5e73\u65b9\u548c\u5beb\u51fa\u4f86\uff0c\u4e0d\u7528\u7b97\u51fa\u7d50\u679c\u3002"
        )
    else:
        return None
    return {
        "reply": reply,
        "follow_up_prompts": [
            "\u6211\u8981\u600e\u9ebc\u627e\u51fa\u4fc2\u6578\uff1f",
            "\u9019\u984c\u7684\u632f\u5e45\u548c\u76f8\u4f4d\u6709\u4f55\u4e0d\u540c\uff1f",
            "\u6211\u53ef\u4ee5\u600e\u9ebc\u6aa2\u67e5\u6211\u7684\u5f0f\u5b50\uff1f",
        ],
    }


def _math3a_u06_line_starter(question, user_question, *, teaching_round, student_work,
                             recognition_incomplete=False, has_diagnosis=False):
    """Supply only the first step on the exact verified U06 E10 source."""
    if teaching_round != 1 or student_work or recognition_incomplete or has_diagnosis:
        return None
    contract = question.get("answer_contract") or {}
    if (question.get("skill_id") != "gh_CommonLogarithmsAndApplications"
            or question.get("textbook_example_id") != 2101553
            or question.get("component_id") != "src_2101553"
            or question.get("problem_type_id") != "m3a_u06_src_2101553"
            or contract.get("checker_key") != "math3a_u06_verified_answer_checker"
            or [(part.get("key"), part.get("checker")) for part in contract.get("parts", ())]
            != [("line", "line"), ("choice", "single_choice")]):
        return None
    intent = re.split(r"\u4e0d\u8981|\u5148\u4e0d\u7528|\u4e0d\u7528\u7d66", user_question, maxsplit=1)[0]
    if (_asks_where_wrong(intent) or classify_tutor_intent(intent) == "full_solution"
            or re.search(r"\u7b2c\s*[2\u4e8c]\s*(?:\u5c0f)?\u984c|[（(]\s*2\s*[）)]", intent)
            or not re.search(r"\u7b2c\u4e00\u6b65|\u600e\u9ebc\u958b\u59cb|\u5982\u4f55\u958b\u59cb|\u4e00\u500b\u63d0\u793a|\u7d66(?:\u6211)?(?:\u4e00\u500b)?\u63d0\u793a", intent)):
        return None
    from core.math3a_u06_candidate_runtime import is_verified_question

    if not is_verified_question(question):
        return None
    return {
        "reply": "\u5148\u5f9e\u984c\u76ee\u627e\u659c\u7387\u548c y \u8ef8\u622a\u8ddd\uff0c\u628a\u5b83\u5011\u653e\u9032 \\(y=mx+b\\)\uff1b\u9019\u4e00\u6b65\u5148\u4e0d\u7528\u8655\u7406\u5c0d\u6578\u3002",
        "follow_up_prompts": [
            "\u659c\u7387\u8981\u770b\u984c\u76ee\u7684\u54ea\u88e1\uff1f",
            "\u600e\u9ebc\u5f9e\u9ede\u627e\u5230 y \u8ef8\u622a\u8ddd\uff1f",
            "\u5beb\u5b8c\u76f4\u7dda\u5f8c\uff0c\u600e\u9ebc\u8f49\u56de s \u548c t\uff1f",
        ],
    }


def _tutor_exposes_part(text, answers, *, student_work="", require_marker=True):
    return any(
        find_answer_disclosure(
            text, value, student_work=student_work, require_marker=require_marker,
        ).disclosed for value in answers
    )


def _tutor_reply_compliance(user_message, reply, correct_answer, student_work, recognition_incomplete,
                            teaching_round=1, *, scoped_answers=()):
    if _asks_where_wrong(user_message) and (
        recognition_incomplete or not str(student_work or "").strip()
    ):
        return "recognition_incomplete"
    if _tutor_cites_unseen_work(reply, student_work):
        return "missing_work"
    if not full_solution_allowed(teaching_round, classify_tutor_intent(user_message)) and (
        find_answer_disclosure(reply, correct_answer, student_work=student_work).disclosed
        or _tutor_exposes_part(reply, scoped_answers, student_work=student_work)
    ):
        return "over_reveal"
    return "display"


def _rewrite_tutor_reply_once(user_message, reply, question_text, correct_answer, student_work, reason,
                              teaching_round=1):
    prompt = (
        "請只重寫 reply，輸出 JSON {\"reply\":\"...\"}。\n"
        f"原因：{reason}\n"
        f"題目：{question_text}\n"
        f"學生已寫（只能引用這裡面實際出現的文字）：{student_work or '（沒有）'}\n"
        f"學生問題：{user_message}\n"
        f"不可寫出的標準答案（含任何等價寫法）：{correct_answer}\n"
        f"原回覆：{reply}\n"
        f"{teaching_round_block(teaching_round, classify_tutor_intent(user_message))}\n"
        "若原因是過度透露答案：保留公式、肯定正確步驟與下一步的代入算式，只刪掉最後算出的結果。\n"
        "若原因是引用了學生沒寫的內容：不要說學生寫了那些內容；老師自己提出的公式或下一步算式可以保留。\n"
        "不要捏造學生寫過的算式，也不要改成只叫學生再想一想的空泛句子。"
    )
    rewritten = get_chat_response(prompt, user_question=user_message, question_context=question_text)
    if isinstance(rewritten, dict) and not rewritten.get("ai_unavailable"):
        return str(rewritten.get("reply") or "").strip()
    return ""


def _apply_tutor_disclosure(reply, user_message, question_text, correct_answer, student_work, recognition_incomplete,
                            teaching_round=1, *, scoped_answers=()):
    from core.handwriting_ai_check import RECOGNITION_INCOMPLETE_REPLY

    verdict = _tutor_reply_compliance(
        user_message, reply, correct_answer, student_work, recognition_incomplete, teaching_round,
        scoped_answers=scoped_answers,
    )
    if verdict == "display":
        return reply
    if verdict == "recognition_incomplete":
        return RECOGNITION_INCOMPLETE_REPLY if recognition_incomplete else _TUTOR_MISSING_WORK_FALLBACK
    rewritten = _rewrite_tutor_reply_once(
        user_message, reply, question_text, correct_answer, student_work, verdict, teaching_round
    )
    second = _tutor_reply_compliance(
        user_message, rewritten, correct_answer, student_work, recognition_incomplete, teaching_round,
        scoped_answers=scoped_answers,
    )
    if second == "display" and rewritten:
        return rewritten
    if second == "missing_work" or (verdict == "missing_work" and not rewritten):
        return _TUTOR_MISSING_WORK_FALLBACK
    if second == "recognition_incomplete":
        return RECOGNITION_INCOMPLETE_REPLY if recognition_incomplete else _TUTOR_MISSING_WORK_FALLBACK
    if _tutor_exposes_part(rewritten or reply, scoped_answers, student_work=student_work):
        # Replacing only the first marked scalar could leave another in the same sentence.
        return _MATH3A_U01_ANSWER_FALLBACK
    redacted, _changed = enforce_teaching_round_disclosure(
        rewritten or reply, correct_answer=correct_answer, teaching_round=teaching_round,
        intent=classify_tutor_intent(user_message), student_work=student_work,
    )
    return redacted


@practice_bp.route('/chat_ai', methods=['POST'])







def chat_ai():







    """AI chat API."""







    data = request.get_json()







    user_question = data.get('question', '').strip()







    context = data.get('context', '')







    student_answer = str(data.get('student_answer') or '').strip()
    recognized_steps = data.get("recognized_steps") if isinstance(data.get("recognized_steps"), list) else []
    from core.handwriting_ai_check import join_recognized_work
    if recognized_steps:
        student_answer = join_recognized_work(student_answer, recognized_steps)
    recognition_incomplete = bool(data.get("recognition_incomplete"))
    requested_question_uid = str(data.get('question_uid') or '').strip()
    adaptive_tutor = requested_question_uid.startswith("ch1-")
    if adaptive_tutor:
        from core.adaptive_chapter_runtime import tutor_question
        trusted_question=tutor_question(requested_question_uid,request.headers.get("X-Adaptive-Mode",""),request.headers.get("X-Adaptive-Pilot",""))
        trust_error=None
    else:
        trusted_question, trust_error = _resolve_trusted_tutor_question(requested_question_uid)
    if trust_error:
        error, status_code = trust_error
        return jsonify({"error": error}), status_code
    # B1 mastery: any successful AI-tutor turn on this question blocks independent MASTERED credit.
    try:
        from core.practice_type_mastery import mark_question_assisted

        if not adaptive_tutor:mark_question_assisted(session, requested_question_uid)
    except Exception:
        current_app.logger.exception(
            "[B1 type mastery] mark assisted failed question_uid=%s",
            requested_question_uid,
        )
    question_text = str(
        trusted_question.get('question_text')
        or trusted_question.get('question')
        or ''
    )
    correct_answer = _handwriting_expected_answer(trusted_question)
    teaching_round = current_teaching_round(requested_question_uid)
    scoped_answers = () if full_solution_allowed(teaching_round, classify_tutor_intent(user_question)) else (
        _math3a_u01_tutor_answers(trusted_question) or _math3a_u03_tutor_answers(trusted_question)
        or _math3a_u04_tutor_answers(trusted_question) or _math3a_u05_tutor_answers(trusted_question)
        or _math3a_u06_tutor_answers(trusted_question) or _math3a_u07_tutor_answers(trusted_question)
    )
    conversation_context = format_ai_context_for_prompt(requested_question_uid)
    from core.ai_conversation_context import get_context as get_ai_context
    stored_handwriting = next((str(turn.get('handwriting_summary') or '')
                               for turn in reversed(get_ai_context(requested_question_uid))
                               if turn.get('handwriting_summary')), '')
    if stored_handwriting:
        student_answer = stored_handwriting
    requested_submission_id = str(data.get('handwriting_submission_id') or '').strip()
    checker_result = session.get('chat_tutor_authoritative_result')
    if not isinstance(checker_result, dict):
        checker_result = {}
    checker_question_uid = str(checker_result.get('question_uid') or '').strip()
    checker_submission_id = str(checker_result.get('handwriting_submission_id') or '').strip()
    submission_matches = (
        not requested_submission_id
        or requested_submission_id == checker_submission_id
    )
    if requested_question_uid and requested_question_uid == checker_question_uid and submission_matches:
        authoritative_correct = checker_result.get('correct')
        authoritative_status = str(checker_result.get('status') or 'unknown').strip().lower()
    else:
        authoritative_correct = None
        authoritative_status = 'unknown'







    family_id = str(trusted_question.get('family_id') or '').strip()







    question_context = str(trusted_question.get('context_string') or question_text).strip()
    context = question_context







    subskill_nodes = trusted_question.get('subskill_nodes') or []















    if not user_question:







        return jsonify({"reply": "缺少必要參數：question"}), 400

    if not requested_question_uid:
        return jsonify({"error": "question_uid_required"}), 400















    current = trusted_question if adaptive_tutor else (get_current() or {})







    skill_id = (trusted_question or {}).get('skill_id') or (trusted_question or {}).get('skill') or current.get("skill")







    prereq_skills = current.get('prereq_skills', [])







    if not family_id:







        family_id = (current.get('family_id') or current.get('skill') or skill_id or '').strip()















    full_question_context = question_text if question_text else (current.get("question") or question_context)
    structured_analysis = _tutor_extract_structured_analysis(data)
    # Structured analysis may describe the student's work, but browser fields
    # cannot replace the canonical question or expected answer.
    structured_analysis["expected_answer"] = ""
    structured_analysis["question_text"] = question_text
    structured_analysis["family_id"] = family_id
    _raw_ha = data.get("handwriting_analysis") if isinstance(data, dict) else None
    _has_handwriting = isinstance(_raw_ha, dict) and bool(_raw_ha)
    _sa_empty = (
        str(structured_analysis.get("status") or "") == "unknown"
        and not str(structured_analysis.get("main_issue") or "").strip()
        and str(structured_analysis.get("error_mechanism") or "") == "unknown"
    )
    payload_keys = list(data.keys()) if isinstance(data, dict) else []
    current_app.logger.info(f"[chat_ai] payload keys={payload_keys}")

    if not _has_handwriting and _sa_empty:
        current_app.logger.info("[chat_ai] structured_analysis empty, using fallback")
        structured_analysis = {
            "status": "unknown",
            "main_issue": user_question,
            "issue_tag": "",
            "expected_answer": "",
            "error_mechanism": "unknown",
            "step_focus": "",
            "family_id": family_id,
            "analysis_source": "fallback",
            "question_text": full_question_context,
            "student_message": user_question,
            "analysis": ""
        }
        current_app.logger.info("[chat_ai] calling AI with fallback context")
    structured_summary = (
        f"status={structured_analysis.get('status','unknown')}; "
        f"main_issue={structured_analysis.get('main_issue','')}; "
        f"issue_tag={structured_analysis.get('issue_tag','')}; "
        f"error_mechanism={structured_analysis.get('error_mechanism','unknown')}; "
        f"step_focus={structured_analysis.get('step_focus','')}; "
        f"family_id={structured_analysis.get('family_id','')}; "
        f"analysis_source={structured_analysis.get('analysis_source','')}; "
        f"expected_answer={structured_analysis.get('expected_answer','')}"
    )
    if structured_summary:
        full_question_context = (
            f"{full_question_context}\n\n"
            "[structured_analysis：只比對最後一行的自動推測，可能只是還沒算完；須自行逐行驗算後才可指出錯誤]\n"
            f"{structured_summary}"
        )
    if conversation_context:
        full_question_context = f"{full_question_context}\n\n{conversation_context}"

    # Sector tutoring: bind guidance to the current stem parameters / formulas.
    # Do not paste the numeric canonical answer (disclosure policy); do forbid
    # common whole-circle formula mix-ups that produce 450π / 60π style errors.
    skill_text = str(skill_id or "")
    if "ArcLengthAndAreaOfSector" in skill_text or "扇形" in str(full_question_context or ""):
        full_question_context = (
            f"{full_question_context}\n\n"
            "[扇形公式約束：只使用本題題幹中的半徑與等分數／圓心角。"
            "等分 n 塊時 θ=2π/n；面積 A=(1/2)r²θ；弧長 S=rθ。"
            "禁止把整圓面積 πr² 或圓周 2πr 直接當成扇形答案；"
            "引導時逐步代入本題參數，不要發明與題幹不符的數值。]"
        )















    if not skill_id and context:







        # 依內文關鍵字推測 skill_id（Fallback）







        if '餘式' in context: skill_id = 'remainder'







        elif '因式' in context: skill_id = 'factor_theorem'















    full_prompt = build_chat_prompt(







        skill_id=skill_id,







        user_question=user_question,







        full_question_context=full_question_context,







        context=context,
        prereq_skills=prereq_skills,
        correct_answer=correct_answer,
        student_answer=student_answer,
        recognition_incomplete=recognition_incomplete,
        authoritative_correct=authoritative_correct,
        authoritative_status=authoritative_status,
        teaching_round=teaching_round,
    )

    # The checker is the sole completion authority. A correct verdict terminates
    # tutoring before the LLM/compliance pipeline can add questions or more work.
    if _tutor_authoritative_correct(authoritative_correct, authoritative_status):
        terminal = _tutor_correct_response()
        terminal['suggested_questions'] = normalize_suggested_questions(
            [], question_text=question_text, student_work=student_answer,
            ai_reply=terminal.get('reply', ''), correct_answer=correct_answer,
        )
        terminal['follow_up_prompts'] = terminal['suggested_questions']
        add_ai_context_turn(
            requested_question_uid, role="student", kind="chat_message", content=user_question
        )
        add_ai_context_turn(
            requested_question_uid,
            role="tutor",
            kind="tutor_reply",
            content=terminal.get("reply", ""),
            ai_reply=terminal.get("reply", ""),
            ai_assessment="correct",
            suggested_questions=terminal['suggested_questions'],
            authoritative_correct=True,
            authoritative_status=authoritative_status,
            teaching_round=teaching_round,
        )
        terminal['teaching_round'] = teaching_round
        return jsonify(terminal)














    current_app.logger.info(
        "[chat_ai] analysis_source=%s family_id=%s error_mechanism=%s step_focus=%s",
        structured_analysis.get("analysis_source", ""),
        structured_analysis.get("family_id", ""),
        structured_analysis.get("error_mechanism", ""),
        structured_analysis.get("step_focus", ""),
    )
    current_app.logger.info(







        "[chat_ai] received question='%s' context_head='%s'",







        user_question[:120],







        (full_question_context or '')[:120]







    )















    result = None
    from core.math4a_u01_candidate_runtime import is_verified_question as is_m4a_u01_hint
    from core.math4a_u02_candidate_runtime import is_verified_question as is_m4a_u02_hint
    from core.math4a_u03_candidate_runtime import is_verified_question as is_m4a_u03_hint
    from core.math4a_u04_candidate_runtime import is_verified_question as is_m4a_u04_hint
    from core.math4a_u05_candidate_runtime import is_verified_question as is_m4a_u05_hint
    from core.math4a_u06_candidate_runtime import is_verified_question as is_m4a_u06_hint
    from core.math4a_u07_candidate_runtime import is_verified_question as is_m4a_u07_hint
    from core.math4a_u08_candidate_runtime import is_verified_question as is_m4a_u08_hint
    from core.math4a_u09_candidate_runtime import is_verified_question as is_m4a_u09_hint
    from core.math4a_u10_candidate_runtime import is_verified_question as is_m4a_u10_hint
    from core.elective_a1_u01_candidate_runtime import is_verified_question as is_elective_a1_u01_hint
    from core.elective_a1_u02_candidate_runtime import is_verified_question as is_elective_a1_u02_hint
    from core.elective_a1_u03_candidate_runtime import is_verified_question as is_elective_a1_u03_hint
    from core.elective_a1_u04_candidate_runtime import is_verified_question as is_elective_a1_u04_hint
    from core.elective_a1_u05_candidate_runtime import is_verified_question as is_elective_a1_u05_hint
    from core.elective_a1_u06_candidate_runtime import is_verified_question as is_elective_a1_u06_hint
    from core.elective_a2_u01_candidate_runtime import is_verified_question as is_elective_a2_u01_hint
    from core.elective_a2_u02_candidate_runtime import is_verified_question as is_elective_a2_u02_hint
    from core.elective_a2_u03_candidate_runtime import is_verified_question as is_elective_a2_u03_hint
    from core.elective_a2_u04_candidate_runtime import is_verified_question as is_elective_a2_u04_hint
    from core.elective_a2_u05_candidate_runtime import is_verified_question as is_elective_a2_u05_hint
    from core.elective_a2_u06_candidate_runtime import is_verified_question as is_elective_a2_u06_hint
    from core.elective_a2_u07_candidate_runtime import is_verified_question as is_elective_a2_u07_hint

    if (is_m4a_u01_hint(trusted_question) or is_m4a_u02_hint(trusted_question) or is_m4a_u03_hint(trusted_question) or is_m4a_u04_hint(trusted_question) or is_m4a_u05_hint(trusted_question) or is_m4a_u06_hint(trusted_question) or is_m4a_u07_hint(trusted_question) or is_m4a_u08_hint(trusted_question) or is_m4a_u09_hint(trusted_question) or is_m4a_u10_hint(trusted_question) or is_elective_a1_u01_hint(trusted_question) or is_elective_a1_u02_hint(trusted_question) or is_elective_a1_u03_hint(trusted_question) or is_elective_a1_u04_hint(trusted_question) or is_elective_a1_u05_hint(trusted_question) or is_elective_a1_u06_hint(trusted_question) or is_elective_a2_u01_hint(trusted_question) or is_elective_a2_u02_hint(trusted_question) or is_elective_a2_u03_hint(trusted_question) or is_elective_a2_u04_hint(trusted_question) or is_elective_a2_u05_hint(trusted_question) or is_elective_a2_u06_hint(trusted_question) or is_elective_a2_u07_hint(trusted_question)) and 1 <= teaching_round <= 3 and classify_tutor_intent(user_question) != "full_solution":
        hint_source = "handwriting_hints" if data.get("handwriting_analysis") or recognized_steps else "tutor_hints"
        hints = [str(item).strip() for item in list(trusted_question.get(hint_source) or [])[:3] if str(item).strip()]
        if len(hints) == 3:
            result = {"reply": "下一步：" + hints[teaching_round - 1]}
    if result is None:
        result = _math3a_u04_phase_starter(
            trusted_question, user_question, teaching_round=teaching_round, student_work=student_answer,
        recognition_incomplete=recognition_incomplete,
        has_diagnosis=bool(data.get("handwriting_analysis") or authoritative_correct is not None),
    )
    if result is None:
        result = _math3a_u06_line_starter(
            trusted_question, user_question, teaching_round=teaching_round, student_work=student_answer,
            recognition_incomplete=recognition_incomplete,
            has_diagnosis=bool(data.get("handwriting_analysis") or authoritative_correct is not None),
        )
    if result is None:
        result = get_chat_response(
            full_prompt, user_question=user_question, question_context=full_question_context,
        )

    if isinstance(result, dict) and result.get("ai_unavailable"):
        current_app.logger.warning(
            "[chat_ai] tutor model unavailable reason=%s", result.get("failure_reason", "")
        )
        return jsonify({
            "success": False,
            "ai_unavailable": True,
            "retryable": True,
            "reply": result.get("reply", ""),
            "suggested_questions": [],
            "follow_up_prompts": [],
        }), 503

    # Preserve a direct student-facing reply.  The older guidance layer only
    # understood hint_focus/guided_question/micro_step and overwrote every
    # model reply with the same generic Socratic template.
    structured_analysis = _tutor_extract_structured_analysis(data)
    structured_analysis["expected_answer"] = ""
    structured_analysis["family_id"] = family_id
    direct_reply = str(result.get("reply") or "").strip() if isinstance(result, dict) else ""

    if direct_reply:
        result = dict(result)
        result["reply"] = _apply_tutor_disclosure(
            direct_reply,
            user_question,
            question_text,
            correct_answer,
            student_answer,
            recognition_incomplete,
            teaching_round,
            scoped_answers=scoped_answers,
        )
        result.setdefault("hint_focus", "")
        result.setdefault("guided_question", "")
        result.setdefault("micro_step", "")
        result["forbidden"] = False
    elif not isinstance(result, dict) or not result:
        current_app.logger.info("[chat_ai] tutor output non-compliant; fallback to deterministic guidance")
        guidance = _tutor_deterministic_fallback(structured_analysis)
    else:
        guidance = {
            "hint_focus": str(result.get("hint_focus") or "").strip(),
            "guided_question": str(result.get("guided_question") or "").strip(),
            "micro_step": str(result.get("micro_step") or "").strip(),
            "forbidden": result.get("forbidden") if "forbidden" in result else False
        }

        has_focus = bool(guidance["hint_focus"])
        has_question = bool(guidance["guided_question"])
        has_step = bool(guidance["micro_step"])

        if not has_focus and not has_question and not has_step:
            current_app.logger.info("[chat_ai] tutor output non-compliant; fallback to deterministic guidance")
            guidance = _tutor_deterministic_fallback(structured_analysis)
        else:
            current_app.logger.info("[chat_ai] tutor output partial but accepted")
            if not has_focus or not has_question or not has_step:
                current_app.logger.info("[chat_ai] tutor output missing fields auto-filled")
                fb = _tutor_deterministic_fallback(structured_analysis)
                if not has_focus: guidance["hint_focus"] = fb["hint_focus"]
                if not has_question: guidance["guided_question"] = fb["guided_question"]
                if not has_step: guidance["micro_step"] = fb["micro_step"]

    if not direct_reply:
        result = result if isinstance(result, dict) else {}
        result["hint_focus"] = guidance["hint_focus"]
        result["guided_question"] = guidance["guided_question"]
        result["micro_step"] = guidance["micro_step"]
        result["forbidden"] = False
        result["reply"], _ = enforce_teaching_round_disclosure(
            _tutor_guidance_to_reply(guidance), correct_answer=correct_answer,
            teaching_round=teaching_round, intent=classify_tutor_intent(user_question),
            student_work=student_answer,
        )
    if scoped_answers and any(
        _tutor_exposes_part(result.get(key, ""), scoped_answers, student_work=student_answer)
        for key in ("reply", "hint_focus", "guided_question", "micro_step")
    ):
        result.update(reply=_MATH3A_U01_ANSWER_FALLBACK, hint_focus="", guided_question="", micro_step="")
    if (
        (is_elective_a1_u02_hint(trusted_question) or is_elective_a1_u03_hint(trusted_question) or is_elective_a1_u04_hint(trusted_question) or is_elective_a1_u05_hint(trusted_question) or is_elective_a1_u06_hint(trusted_question) or is_elective_a2_u01_hint(trusted_question) or is_elective_a2_u02_hint(trusted_question) or is_elective_a2_u03_hint(trusted_question) or is_elective_a2_u04_hint(trusted_question) or is_elective_a2_u05_hint(trusted_question) or is_elective_a2_u06_hint(trusted_question) or is_elective_a2_u07_hint(trusted_question))
        and isinstance(result, dict)
        and 1 <= teaching_round <= 3
        and (
            str(result.get("reply") or "").strip() == _MATH3A_U01_ANSWER_FALLBACK
            or not str(result.get("reply") or "").strip().startswith("下一步：")
        )
    ):
        safe_hints = [str(item).strip() for item in list(trusted_question.get("tutor_hints") or [])[:3] if str(item).strip()]
        candidate = "下一步：" + safe_hints[teaching_round - 1] if len(safe_hints) == 3 else ""
        expected_parts = trusted_question.get("correct_answer")
        answer_values = [
            str(value).strip()
            for value in (expected_parts.values() if isinstance(expected_parts, dict) else [expected_parts])
            if value is not None and len(str(value).strip()) >= 1
        ]
        compact = candidate.replace(" ", "")
        states_answer = any(
            f"={value.replace(' ', '')}" in compact
            or (len(value) >= 2 and (
                f"為{value.replace(' ', '')}" in compact
                or f"是{value.replace(' ', '')}" in compact
            ))
            for value in answer_values
        )
        if candidate and not states_answer:
            result["reply"] = candidate
        else:
            result["reply"] = "下一步：先找出這個小題適用的極限性質，寫出代入或化簡前的算式，再自行計算結果。"
    add_ai_context_turn(
        requested_question_uid, role="student", kind="chat_message", content=user_question,
        student_message=user_question, handwriting_summary=stored_handwriting,
    )















    # 讀寫 session 中的延伸問答狀態（與題目脈絡綁定）。







    chat_state = session.get('chat_followup_state', {}) if isinstance(session.get('chat_followup_state', {}), dict) else {}







    last_prompts = chat_state.get('last_prompts', [])







    turn_index = int(chat_state.get('turn_index', 0))







    last_context = chat_state.get('last_context', '')















    if last_context != full_question_context:







        last_prompts = []







        turn_index = 0















    # 題目脈絡變更時重置回合索引；正規化 LLM 回傳的 follow_up_prompts。
    llm_prompts = result.get('follow_up_prompts', []) if isinstance(result, dict) else []
    result['follow_up_prompts'] = diversify_follow_up_prompts(
        llm_prompts,
        last_prompts,
        user_question=user_question,
        question_context=full_question_context,
        ai_reply=result.get('reply', ''),
        turn_index=turn_index
    )















    if scoped_answers:
        result["follow_up_prompts"] = [
            prompt for prompt in result["follow_up_prompts"]
            if not _tutor_exposes_part(prompt, scoped_answers, require_marker=False)
        ]

    current_app.logger.info(







        "[chat_ai] generated follow_up_prompts=%s",







        result.get('follow_up_prompts', [])







    )















    session['chat_followup_state'] = {







        'last_prompts': result.get('follow_up_prompts', [])[:3],







        'turn_index': turn_index + 1,







        'last_question': user_question[:120],







        'last_context': full_question_context







    }















    subskill_map = {







        'sign_handling': '符號處理',







        'add_sub': '加減運算',







        'mul_div': '乘除運算',







        'mixed_ops': '四則混合',







        'absolute_value': '絕對值',







        'parentheses': '括號運算',







        'divide_terms': '分項除法',







        'conjugate_rationalize': '有理化',







    }







    focus_points = []







    for item in subskill_nodes:







        label = subskill_map.get(str(item), str(item).replace('_', ' '))







        if label and label not in focus_points:







            focus_points.append(label)







    if not focus_points:







        focus_points.append('依題目關鍵步驟進行檢查')







    result['subskill_labels'] = focus_points















    result['question_text'] = question_text







    result['family_id'] = family_id







    result['question_context'] = question_context or question_text















    result['suggested_questions'] = normalize_suggested_questions(
        result.get('follow_up_prompts'), question_text=question_text,
        student_work=student_answer, ai_reply=result.get('reply', ''),
        correct_answer=correct_answer,
    )
    if scoped_answers:
        # Normalization can interpolate model text or student work into its fallback chips.
        safe = [
            prompt for prompt in result["suggested_questions"]
            if not _tutor_exposes_part(prompt, scoped_answers, require_marker=False)
        ]
        result["suggested_questions"] = list(dict.fromkeys([*safe, *_MATH3A_U01_SAFE_PROMPTS]))[:3]
        session["chat_followup_state"] = {
            **session.get("chat_followup_state", {}), "last_prompts": result["suggested_questions"],
        }
    result['follow_up_prompts'] = result['suggested_questions']
    add_ai_context_turn(
        requested_question_uid, role="tutor", kind="tutor_reply", content=result.get('reply', ''),
        ai_reply=result.get('reply', ''), suggested_questions=result['suggested_questions'],
        ai_assessment=str(structured_analysis.get('status') or 'unknown'),
        authoritative_correct=authoritative_correct if isinstance(authoritative_correct, bool) else None,
        authoritative_status=authoritative_status,
        teaching_round=teaching_round,
    )
    result['teaching_round'] = teaching_round
    return jsonify(result)















@practice_bp.route('/analyze_handwriting', methods=['POST'])







@login_required







def analyze_handwriting():







    """Student diagnosis page."""







    data = request.get_json(silent=True) or {}
    requested_uid = str(data.get("question_uid") or "").strip()
    trusted_question, trust_error = _resolve_trusted_tutor_question(requested_uid)
    if trust_error:
        error, status_code = trust_error
        return jsonify({"error": error}), status_code
    handwriting_submission_id = str(data.get("handwriting_submission_id") or "").strip()
    teaching_round = current_teaching_round(requested_uid, handwriting_submission_id)
    authoritative_result = session.get("chat_tutor_authoritative_result")
    authoritative_result = authoritative_result if isinstance(authoritative_result, dict) else {}
    if handwriting_submission_id:
        requested_uid = str(data.get("question_uid") or "").strip()
        authoritative_uid = str(authoritative_result.get("question_uid") or "").strip()
        authoritative_submission_id = str(
            authoritative_result.get("handwriting_submission_id") or ""
        ).strip()
        if (
            not authoritative_submission_id
            or handwriting_submission_id != authoritative_submission_id
            or (requested_uid and requested_uid != authoritative_uid)
        ):
            return jsonify(
                {
                    "success": False,
                    "stale_handwriting_submission": True,
                    "handwriting_submission_id": handwriting_submission_id,
                    "reason": "checker_result_not_for_current_submission",
                }
            ), 409

    # Handwriting tutor feedback counts as assisted help for type-mastery independence.
    try:
        from core.practice_type_mastery import mark_question_assisted

        mark_question_assisted(session, str(data.get("question_uid") or "").strip())
    except Exception:
        current_app.logger.exception(
            "[type mastery] mark assisted failed on analyze_handwriting question_uid=%s",
            data.get("question_uid"),
        )

    print("payload keys:", list(data.keys()))
    print("has image:", bool(data.get("image_base64")))
    if data.get("image_base64"):
        print("image prefix:", str(data["image_base64"])[:80])
    img = (
        data.get('image_data_url')
        or data.get('image_base64')
        or data.get('handwriting_image')
        or data.get('scratchpad_image')
    )
    print("has any image field:", bool(img))
    if img:
        print("effective image prefix:", str(img)[:80])







    if not img:
        return _handwriting_not_recognized_response()















    state = get_current()







    prereq_skills = state.get('prereq_skills', [])
    ai_provider = (data.get('provider') or 'local').strip().lower()
    if ai_provider not in ('local', 'google'):
        ai_provider = 'local'
    question_text = str(
        trusted_question.get('question_text')
        or trusted_question.get('question')
        or ""
    ).strip()
    question_context = str(
        trusted_question.get('context_string')
        or question_text
    ).strip()
    expected_answer = _handwriting_expected_answer(trusted_question)
    family_id = str(
        trusted_question.get('family_id')
        or state.get('family_id')
        or trusted_question.get('skill_id')
        or trusted_question.get('skill')
        or ""
    ).strip()
    skill_labels = {
        'sign_handling': '符號處理',
        'add_sub': '加減運算',
        'mul_div': '乘除運算',
        'mixed_ops': '四則混合',
        'absolute_value': '絕對值',
        'parentheses': '括號運算',
        'divide_terms': '分項除法',
        'conjugate_rationalize': '有理化',
    }
    prereq_text = ", ".join(
        f"{skill_labels.get(item.get('id'), item.get('name', item.get('id', '')))}"
        for item in prereq_skills
        if isinstance(item, dict)
    )
    b64 = str(img)
    if "," in b64:
        b64 = b64.split(",", 1)[1]
    b64 = b64.strip()
    temp_path = None
    result = None
    try:
        try:
            img_data = base64.b64decode(b64)
        except Exception:
            return _handwriting_not_recognized_response()
        if not img_data:
            return _handwriting_not_recognized_response()
        with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as f:
            f.write(img_data)
            temp_path = f.name

        problem_type = str(
            trusted_question.get('problem_type_id')
            or trusted_question.get('problem_type')
            or ""
        ).strip()
        if problem_type == "tree_diagram_listing":
            expected_paths = trusted_question.get('expected_paths')
            expected_count = trusted_question.get('expected_count')
            variant = str(trusted_question.get('variant') or "").strip()
            if not isinstance(expected_paths, list) or not expected_paths or expected_count is None:
                return jsonify({"error": "trusted_question_rubric_missing"}), 409

            prompt = (
                "You are an AI teacher grading a student's tree diagram or listing answer. "
                "The student has drawn or written their answer on the provided whiteboard image.\n"
                f"Question: {question_text}\n"
                f"The correct expected paths are: {expected_paths}\n"
                f"Total expected paths count: {expected_count}\n\n"
                "Rubric:\n"
                "- If the student has drawn a tree diagram or listed paths that completely match all expected paths, return status 'correct'.\n"
                "- If the student wrote the final count (e.g. '6種') but didn't draw the tree or list the paths, return status 'partial'.\n"
                "- If the student missed some paths (e.g. missing '甲乙乙'), return status 'partial'.\n"
                "- If the variant is 'early_stopping_game' and the student lists fixed 3-round paths (e.g. '甲甲甲', '乙乙乙'), return status 'incorrect' or 'partial' because they didn't stop early.\n"
                "- If the image is illegible or has no paths, return status 'needs_review'.\n\n"
                "Respond in valid JSON with these keys:\n"
                "  \"status\": \"correct\" | \"partial\" | \"incorrect\" | \"needs_review\",\n"
                "  \"feedback\": \"Your short explanation to the student\"\n\n"
                "The feedback is written in Traditional Chinese and follows this teaching policy; "
                "unless it allows a full solution, do not list the complete set of expected paths:\n"
                f"{teaching_round_block(teaching_round, 'check_work')}\n"
            )

            if ai_provider == 'google':
                vision_cfg = dict(Config.LEGACY_MODEL_ROLES.get('vision_analyzer') or {})
                tree_response = call_google_model(
                    vision_cfg,
                    prompt,
                    image_path=temp_path,
                    max_retries=2,
                    retry_delay=1,
                    verbose=False,
                )
            else:
                tree_response = call_ai(
                    role="vision_analyzer",
                    prompt=prompt,
                    image_path=temp_path,
                    max_retries=2,
                    retry_delay=1,
                    verbose=False,
                )
            if _model_call_failed(tree_response):
                return _handwriting_tutor_unavailable_response("tree_model_failed")
            raw_text = (getattr(tree_response, 'text', '') or '').strip()
            cleaned = re.sub(r'^```json\s*|\s*```$', '', raw_text, flags=re.MULTILINE)
            parsed = clean_and_parse_json(cleaned)

            st = parsed.get("status", "needs_review") if isinstance(parsed, dict) else "needs_review"
            feedback = parsed.get("feedback", "無法判讀答案。") if isinstance(parsed, dict) else "無法判讀答案。"

            _hw_err = {
                "correct": "handwriting_ok",
                "partial": "handwriting_partial",
                "incorrect": "handwriting_wrong",
                "needs_review": "handwriting_unknown",
            }

            result = {
                "reply": enforce_strict_mode(feedback),
                "is_process_correct": st in ("correct", "partial"),
                "correct": st == "correct",
                "next_question": st == "correct",
                "follow_up_prompts": [],
                "error_type": _hw_err.get(st, "handwriting_unknown"),
                "success": True,
                "auto_next": st == "correct",
                "handwriting_analysis": {"status": st, "feedback": feedback},
                "handwriting_status": st,
            }

            if temp_path and os.path.exists(temp_path):
                os.unlink(temp_path)
            return _finish_handwriting_tutor_result(
                result, question_uid=str(data.get("question_uid") or "").strip(),
                question_text=question_text, image_bytes=img_data,
                submission_id=handwriting_submission_id,
                correct_answer=expected_answer,
                teaching_round=teaching_round, answer_items=expected_paths,
            )
        if problem_type == "pascal_triangle_handwriting":
            variant = str(trusted_question.get("variant") or "").strip()
            n_value = trusted_question.get("n")
            expected_row = trusted_question.get("expected_row")
            expected_terms = trusted_question.get("expected_terms")
            expected_expansion = str(trusted_question.get("expected_expansion") or "").strip()
            has_row_rubric = isinstance(expected_row, list) and bool(expected_row)
            has_expansion_rubric = (
                (isinstance(expected_terms, list) and bool(expected_terms))
                or bool(expected_expansion)
            )
            if not variant or not (has_row_rubric or has_expansion_rubric):
                return jsonify({"error": "trusted_question_rubric_missing"}), 409
            expected_row = expected_row if isinstance(expected_row, list) else []
            expected_terms = expected_terms if isinstance(expected_terms, list) else []

            prompt = (
                "You are an AI math teacher grading a student's handwritten answer about Pascal triangle / binomial expansion.\n"
                f"Question: {question_text}\n"
                f"Variant: {variant}\n"
                f"n: {n_value}\n"
                f"Expected Pascal row: {expected_row}\n"
                f"Expected terms: {expected_terms}\n"
                f"Expected expansion: {expected_expansion}\n\n"
                "Rubric:\n"
                "- status='correct': coefficients, order, powers, and signs are all correct.\n"
                "- status='partial': partially correct (missing terms, order mistakes, one/few sign or coefficient errors).\n"
                "- status='incorrect': mostly wrong or unrelated answer.\n"
                "- status='needs_review': blank/illegible handwriting, cannot read reliably.\n"
                "- For variant pascal_row_listing: check complete row listing and correct row index understanding.\n"
                "- For variant pascal_binomial_expansion: check each term's coefficient, x/y powers, and +/- signs.\n"
                "- If student writes only Pascal row numbers without full expansion for binomial variant, usually partial.\n\n"
                "Return valid JSON with keys:\n"
                "  \"status\": \"correct\" | \"partial\" | \"incorrect\" | \"needs_review\",\n"
                "  \"feedback\": \"short Traditional Chinese feedback\"\n\n"
                "The feedback follows this teaching policy; unless it allows a full solution, "
                "do not write out the complete expected row or expansion:\n"
                f"{teaching_round_block(teaching_round, 'check_work')}"
            )

            if ai_provider == 'google':
                vision_cfg = dict(Config.LEGACY_MODEL_ROLES.get('vision_analyzer') or {})
                pascal_response = call_google_model(
                    vision_cfg,
                    prompt,
                    image_path=temp_path,
                    max_retries=2,
                    retry_delay=1,
                    verbose=False,
                )
            else:
                pascal_response = call_ai(
                    role="vision_analyzer",
                    prompt=prompt,
                    image_path=temp_path,
                    max_retries=2,
                    retry_delay=1,
                    verbose=False,
                )
            if _model_call_failed(pascal_response):
                return _handwriting_tutor_unavailable_response("pascal_model_failed")
            raw_text = (getattr(pascal_response, 'text', '') or '').strip()
            cleaned = re.sub(r'^```json\s*|\s*```$', '', raw_text, flags=re.MULTILINE)
            parsed = clean_and_parse_json(cleaned)
            st = parsed.get("status", "needs_review") if isinstance(parsed, dict) else "needs_review"
            feedback = parsed.get("feedback", "無法判讀答案。") if isinstance(parsed, dict) else "無法判讀答案。"

            _hw_err = {
                "correct": "handwriting_ok",
                "partial": "handwriting_partial",
                "incorrect": "handwriting_wrong",
                "needs_review": "handwriting_unknown",
            }
            result = {
                "reply": enforce_strict_mode(feedback),
                "is_process_correct": st in ("correct", "partial"),
                "correct": st == "correct",
                "next_question": st == "correct",
                "follow_up_prompts": [],
                "error_type": _hw_err.get(st, "handwriting_unknown"),
                "success": True,
                "auto_next": st == "correct",
                "handwriting_analysis": {"status": st, "feedback": feedback, "variant": variant},
                "handwriting_status": st,
            }
            if temp_path and os.path.exists(temp_path):
                os.unlink(temp_path)
            return _finish_handwriting_tutor_result(
                result, question_uid=str(data.get("question_uid") or "").strip(),
                question_text=question_text, image_bytes=img_data,
                submission_id=handwriting_submission_id,
                correct_answer=expected_answer or expected_expansion,
                teaching_round=teaching_round, answer_items=expected_row or expected_terms,
            )

        print("calling handwriting analyzer (recognition then analysis)")
        print("question_text:", question_text)
        print("image length:", len(b64) if b64 else 0)
        from core.handwriting_ai_check import (
            RECOGNITION_INCOMPLETE_REPLY,
            is_ellipse_equation_transcript,
            is_math2_handwriting_component,
            ink_band_count,
            join_recognized_work,
            recognition_is_last_line_only,
        )
        recognized_steps = data.get("recognized_steps") if isinstance(data.get("recognized_steps"), list) else []
        supplied_answer = data.get("normalized_answer")
        fields = _handwriting_labeled_parts(supplied_answer, trusted_question)
        if isinstance(supplied_answer, dict):
            supplied_normalized_answer = "\n".join(
                f"{group} {label}：{value}".strip()
                for _, group, label, value in fields
                if value
            )
        else:
            supplied_normalized_answer = str(supplied_answer or "").strip()
        student_work = join_recognized_work(supplied_normalized_answer, recognized_steps)
        # For this verified multipart series, trust a matching authoritative
        # checker receipt rather than asking a language model to invent an error.
        series_area = (str(trusted_question.get("problem_type_id") or "").startswith("elective_a1_u01_")
                       and [p.get("key") for p in (trusted_question.get("answer_contract") or {}).get("parts", [])]
                       == ["a2", "a3", "an", "sum"])
        if series_area and handwriting_submission_id and authoritative_result.get("status") == "correct":
            result = {
                "reply": "已辨識的四個末答都正確。", "success": True, "correct": True,
                "is_process_correct": None, "next_question": True, "auto_next": True,
                "error_type": "handwriting_ok", "handwriting_status": "correct",
                "handwriting_submission_id": handwriting_submission_id,
                "handwriting_analysis": {"status": "correct", "recognized_expression": student_work,
                                         "analysis_source": "verified_series_area_final_answers"},
            }
            return _finish_handwriting_tutor_result(
                result, question_uid=requested_uid, question_text=question_text,
                image_bytes=img_data, submission_id=handwriting_submission_id,
                correct_answer=expected_answer, teaching_round=teaching_round,
            )
        partial_reply = _handwriting_missing_part_feedback(fields, trusted_question)
        if partial_reply:
            if series_area:
                partial_reply += " 這是辨識結果，不代表你原本寫錯；請確認答題欄，或再辨識一次。"

            result = {
                "reply": partial_reply,
                "success": True,
                "correct": False,
                "is_process_correct": False,
                "next_question": False,
                "auto_next": False,
                "error_type": "handwriting_partial",
                "handwriting_status": "partially_correct",
                "handwriting_submission_id": handwriting_submission_id,
                "handwriting_analysis": {
                    "status": "partially_correct",
                    "recognized_expression": student_work,
                    "analysis_source": "multipart_missing_fields",
                },
            }
            return _finish_handwriting_tutor_result(
                result, question_uid=requested_uid, question_text=question_text,
                image_bytes=img_data, submission_id=handwriting_submission_id,
                correct_answer=expected_answer, teaching_round=teaching_round,
            )
        if recognition_is_last_line_only(
            student_work, ink_band_count(img_data),
            problem_type_id=str(trusted_question.get("problem_type_id") or ""),
        ):
            if temp_path and os.path.exists(temp_path):
                os.unlink(temp_path)
            result = {
                "reply": RECOGNITION_INCOMPLETE_REPLY,
                "recognition_incomplete": True,
                "success": True,
                "correct": False,
                "is_process_correct": False,
                "next_question": False,
                "follow_up_prompts": [],
                "error_type": "handwriting_unknown",
                "handwriting_status": "unknown",
                "handwriting_analysis": {
                    "status": "unknown",
                    "recognition_incomplete": True,
                    "recognized_expression": student_work,
                },
                "handwriting_submission_id": handwriting_submission_id,
            }
            return _finish_handwriting_tutor_result(
                result, question_uid=str(data.get("question_uid") or "").strip(),
                question_text=question_text, image_bytes=img_data,
                submission_id=handwriting_submission_id,
                correct_answer=expected_answer,
                teaching_round=teaching_round,
            )
        recognition_prompt = (
            "Transcribe all visible handwritten mathematical content from this student whiteboard image. "
            "Return ONLY valid JSON, no markdown, no extra text. "
            "The JSON must be one object with key \"expression\" (string). "
            "Put equations, numbers, and step-by-step work in that string; separate lines with semicolons. "
            "If the image is blank, illegible, or has no mathematical writing, set \"expression\" to \"\". "
            "Do not invent symbols or steps that are not clearly visible."
        )
        if student_work:
            expr = student_work
        elif ai_provider == 'google':
            vision_cfg = dict(Config.LEGACY_MODEL_ROLES.get('vision_analyzer') or {})
            rec_response = call_google_model(
                vision_cfg,
                recognition_prompt,
                image_path=temp_path,
                max_retries=2,
                retry_delay=1,
                verbose=False,
            )
        else:
            rec_response = call_ai(
                role="vision_analyzer",
                prompt=recognition_prompt,
                image_path=temp_path,
                max_retries=2,
                retry_delay=1,
                verbose=False,
            )
        if not student_work:
            if _model_call_failed(rec_response):
                return _handwriting_tutor_unavailable_response("recognition_model_failed")
            rec_raw = (getattr(rec_response, 'text', '') or '').strip()
            rec_cleaned = re.sub(r'^```json\s*|\s*```$', '', rec_raw, flags=re.MULTILINE)
            rec_parsed = clean_and_parse_json(rec_cleaned)
            expr = _handwriting_expression_from_parsed(rec_parsed)
        if not _handwriting_expression_is_usable(expr):
            current_app.logger.info("analyze_handwriting: no usable expression after recognition pass")
            return _handwriting_not_recognized_response()

        current_app.logger.info(
            f"[Handwriting Grade Debug] \n"
            f" - current_question: {question_text}\n"
            f" - expected_answer: {expected_answer}\n"
            f" - recognized_expression: {expr}\n"
            f" - final grading input: (expr='{expr}', expected_answer='{expected_answer}', question_text='{question_text}', family_id='{family_id}')"
        )

        # This exercise contains two different ellipse equations. An unlabeled
        # single equation must not be attributed to (1) just because it appears
        # first in the transcript (the student may be working on (2)).
        if (
            trusted_question.get("problem_type_id") == "elective_a2_u06_origin_foci_axis_equation"
            and len((trusted_question.get("answer_contract") or {}).get("parts") or []) == 2
            and not fields
            and len([line for line in re.split(r"[\n;；]+", expr) if line.strip()]) == 1
            and is_ellipse_equation_transcript(expr)
            and not re.search(r"(?:^|\s)(?:[（(]\s*[12]\s*[）)]|[①②]|第\s*[12一二]\s*小?題)", expr)
        ):
            if temp_path and os.path.exists(temp_path):
                os.unlink(temp_path)
            result = {
                "reply": (
                    "我已辨識到你寫的橢圓方程式。若你正在做第 (2) 小題，先把短軸長除以 2 得到 b，"
                    "焦點距原點為 c，再用 a²=b²+c²；別把 c 當作 b。若是第 (1) 小題，焦點在 x 軸，"
                    "較大的分母應在 x² 下。標註題號後就能逐題核對。"
                ),
                "success": True, "correct": False, "is_process_correct": False,
                "next_question": False, "auto_next": False, "follow_up_prompts": [],
                "error_type": "handwriting_unknown", "handwriting_status": "unknown",
                "handwriting_analysis": {
                    "status": "unknown", "recognized_expression": expr,
                    "analysis_source": "ellipse_unlabeled_equation",
                },
                "handwriting_submission_id": handwriting_submission_id,
            }
            return _finish_handwriting_tutor_result(
                result, question_uid=requested_uid, question_text=question_text,
                image_bytes=img_data, submission_id=handwriting_submission_id,
                correct_answer=expected_answer, teaching_round=teaching_round,
            )
        analysis_result = _handwriting_structured_analysis(
            expr,
            expected_answer,
            question_text,
            family_id,
            trusted_question=trusted_question,
        )
        if handwriting_submission_id:
            analysis_result["checker_status"] = str(
                authoritative_result.get("status") or "unknown"
            ).strip().lower()
            if not analysis_result.get("process_correct"):
                analysis_result["status"] = analysis_result["checker_status"]
            elif analysis_result["checker_status"] != "correct":
                analysis_result.update({
                    "status": "partially_correct",
                    "is_correct": False,
                    "issue_tag": "notation_error",
                    "error_mechanism": "notation_error",
                    "main_issue": (
                        "最後一行的數值看起來和標準答案一致，但正式批改沒有通過；"
                        "可能是答案的寫法（形式、化簡或單位）還不符合題目要求。"
                    ),
                })
            analysis_result["checker_authoritative"] = True
        current_app.logger.info(
            "analyze_handwriting: analysis_source=%s family_id=%s status=%s",
            analysis_result.get("analysis_source"),
            family_id,
            analysis_result.get("status"),
        )
        _hw_err = {
            "correct": "handwriting_ok",
            "partially_correct": "handwriting_partial",
            "incorrect": "handwriting_wrong",
            "unknown": "handwriting_unknown",
        }

        hw_status = analysis_result.get("status")
        exact_nth_hint = (
            analysis_result.get("analysis_source") == "arithmetic_nth_term_rule"
            and hw_status in ("incorrect", "partially_correct")
        )
        if hw_status in ("unknown", "correct") or exact_nth_hint:
            # Do not let a model overrule an exact diagnosis of the written work.
            reply_text = (
                analysis_result["main_issue"] if exact_nth_hint
                else _handwriting_rule_based_reply(analysis_result)
            )
            is_hw_correct = hw_status == "correct"
            result = {
                "reply": enforce_strict_mode(reply_text),
                "is_process_correct": bool(analysis_result.get("process_correct")) or hw_status in ("correct", "partially_correct"),
                "correct": is_hw_correct,
                # 與 /check_answer 語意對齊：答對時為 True，供前端與 textbox 相同流程判斷
                "next_question": is_hw_correct,
                "follow_up_prompts": [],
                "error_type": _hw_err.get(hw_status, "handwriting_unknown"),
                "success": True,
                "auto_next": is_hw_correct,
                "handwriting_analysis": analysis_result,
                "handwriting_status": hw_status,
            }
            print("analyzer result:", result)
        else:
            current_app.logger.info(f"[analyze_handwriting] routing_to_second_stage status={hw_status}")
            prompt = _handwriting_feedback_second_prompt(
                analysis_result,
                question_text,
                question_context,
                prereq_text,
                family_id,
                "" if is_math2_handwriting_component(
                    trusted_question.get("skill_id") or trusted_question.get("skill"),
                    trusted_question.get("component_id"),
                ) else format_ai_context_for_prompt(str(data.get("question_uid") or "").strip()),
                teaching_round=teaching_round,
            )
            if ai_provider == 'google':
                tutor_cfg = dict(Config.MODEL_ROLES.get('architect') or {})
                response = call_google_model(
                    tutor_cfg,
                    prompt,
                    image_path=None,
                    max_retries=2,
                    retry_delay=1,
                    verbose=False,
                    timeout=HANDWRITING_TUTOR_TIMEOUT_SECONDS,
                )
            else:
                response = call_ai(
                    role="tutor",
                    prompt=prompt,
                    image_path=None,
                    max_retries=2,
                    retry_delay=1,
                    verbose=False,
                    timeout=HANDWRITING_TUTOR_TIMEOUT_SECONDS,
                )
            if _model_call_failed(response):
                return _handwriting_tutor_unavailable_response("second_stage_model_failed")
            raw_text = (getattr(response, "text", "") or "").strip()
            cleaned = re.sub(r"^```json\s*|\s*```$", "", raw_text, flags=re.MULTILINE)
            parsed = clean_and_parse_json(cleaned)
            reply_stripped = ""
            if isinstance(parsed, dict):
                reply_stripped = str(parsed.get("reply", "") or "").strip()
            reply_stripped, _hw_redacted = enforce_teaching_round_disclosure(
                reply_stripped, correct_answer=expected_answer, teaching_round=teaching_round,
                intent="check_work", student_work=expr,
            )
            if _hw_redacted:
                current_app.logger.info(
                    "[handwriting second stage] final answer redacted round=%s", teaching_round
                )

            current_app.logger.info(
                "[handwriting second stage] raw reply start\n%s\n[handwriting second stage] raw reply end",
                raw_text,
            )
            current_app.logger.info(
                "[handwriting second stage] meta prompt_key=handwriting_feedback_prompt status=%s "
                "raw_total_len=%s reply_field_len=%s",
                hw_status,
                len(raw_text or ""),
                len(reply_stripped or ""),
            )

            _hw_exp = str((analysis_result or {}).get("expected_answer") or "")
            _hw_flags = _handwriting_second_stage_compliance_flags(
                reply_stripped, analysis_result.get("status"), _hw_exp
            )
            _hw_ok = _hw_flags.get("compliance_ok")
            current_app.logger.info(
                "[handwriting second stage] compliance flags=%r",
                _hw_flags,
            )

            if _tutor_cites_unseen_work(reply_stripped, expr):
                current_app.logger.info(
                    "[handwriting second stage] rejected: cited text is not in student work"
                )
                reply_stripped = _TUTOR_MISSING_WORK_FALLBACK
            elif (not reply_stripped) or (not _hw_ok):
                if _hw_flags.get("reject_reasons"):
                    current_app.logger.info(
                        "[handwriting second stage] rejected: %s; using rule-based reply",
                        "; ".join(_hw_flags["reject_reasons"]),
                    )
                else:
                    current_app.logger.info(
                        "[handwriting second stage] rejected: unknown; using rule-based reply"
                    )
                reply_stripped = _handwriting_rule_based_reply(analysis_result)
            else:
                current_app.logger.info(
                    "[handwriting second stage] accepted (semantic compliance)"
                )
            result = {
                "reply": "目前無法產生穩定批改回饋，請再試一次。",
                "is_process_correct": False,
                "correct": False,
                "next_question": "",
                "follow_up_prompts": [],
                "error_type": "handwriting_analyzer_failed",
            }
            if isinstance(parsed, dict):
                result.update(parsed)
            result["reply"] = enforce_strict_mode(reply_stripped)
            result["handwriting_analysis"] = analysis_result
            result["handwriting_status"] = analysis_result.get("status", "unknown")
            st = analysis_result.get("status")
            result["correct"] = st == "correct"
            result["is_process_correct"] = bool(analysis_result.get("process_correct")) or st in ("correct", "partially_correct")
            result["error_type"] = _hw_err.get(st, "handwriting_unknown")
            result["success"] = True
            if result.get("correct"):
                result["auto_next"] = True
                result["next_question"] = True
            else:
                result["auto_next"] = False
                result["next_question"] = False
            if not isinstance(result.get("follow_up_prompts"), list):
                result["follow_up_prompts"] = []
            print("analyzer result:", result)
    except Exception as analyzer_exc:
        current_app.logger.exception("analyze_handwriting analyzer failed: %s", analyzer_exc)
        return _handwriting_tutor_unavailable_response("analyzer_exception")
    finally:
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)















    # [Start of modification] Diagnosis for handwriting







    if False and result.get("correct") is False and result.get("handwriting_status") == "incorrect":







        try:







            current_app.logger.info(f"[Handwriting Check] Incorrect answer detected, diagnosing...")







            question_text = state.get('question_text', '')







            correct_answer = state.get('correct_answer', '')







            student_answer = f"【手寫批改回覆】：{result.get('reply', '')}"















            # [Phase 6] Diagnosis







            diagnosis = diagnose_error(







                question_text=question_text,







                correct_answer=correct_answer,







                student_answer=student_answer,







                prerequisite_units=prereq_skills







            )















            if diagnosis.get('related_prerequisite_id'):







                prereq_id = diagnosis['related_prerequisite_id']







                # Find name







                prereq_name = "未知先備課題"







                if prereq_skills:







                    for p in prereq_skills:







                        # prereq_skills structure: [{'id':..., 'name':...}]







                        if str(p.get('id')) == str(prereq_id) or str(p.get('skill_id')) == str(prereq_id):







                            prereq_name = p.get('name') or p.get('skill_ch_name')







                            break















                result['suggested_prerequisite'] = {







                    'id': prereq_id,







                    'name': prereq_name,







                    'reason': diagnosis.get('prerequisite_explanation', '建議先複習相關先備概念。')







                }







        except Exception as e:







            current_app.logger.error(f"Handwriting diagnosis failed: {e}")







    # [End of modification]















    # 進度更新交由其他路由／helper；此處不直接呼叫 update_progress















    if handwriting_submission_id:
        result["handwriting_submission_id"] = handwriting_submission_id
        result["structured_analysis_from_current_request"] = True
        result["tutor_authoritative_result"] = authoritative_result
        current_app.logger.info(
            "[HANDWRITING SUBMISSION] submission_id=%s question_uid=%s image_sha256=%s "
            "structured_current=true tutor_authoritative=%r",
            handwriting_submission_id,
            str(data.get("question_uid") or ""),
            str(data.get("handwriting_image_sha256") or ""),
            result["tutor_authoritative_result"],
        )
    return _finish_handwriting_tutor_result(
        result, question_uid=str(data.get("question_uid") or "").strip(),
        question_text=question_text, image_bytes=img_data,
        submission_id=handwriting_submission_id,
        correct_answer=expected_answer,
        teaching_round=teaching_round,
    )































# ==========================================







# Mistake Notebook & Diagnosis（錯題本與診斷）







# ==========================================















@core_bp.route('/mistake-notebook')







@login_required







def mistake_notebook():







    return render_template('mistake_notebook.html', username=current_user.username)















@core_bp.route('/api/mistake-notebook', methods=['GET'])







@login_required







def api_mistake_notebook():
    """Legacy manual-notebook API retained for existing integrations."""
    entries = db.session.query(MistakeNotebookEntry).filter_by(
        student_id=current_user.id
    ).order_by(MistakeNotebookEntry.created_at.desc()).all()
    return jsonify([entry.to_dict() for entry in entries])


def _notebook_location(entry):
    """Prefer the immutable entry snapshot; only legacy blanks consult catalog data."""
    if entry.volume and entry.chapter and entry.section:
        return entry.curriculum, entry.volume, entry.chapter, entry.section
    if entry.skill_id:
        query = db.session.query(SkillCurriculum).filter_by(skill_id=entry.skill_id)
        if entry.curriculum:
            row = query.filter_by(curriculum=entry.curriculum).order_by(
                SkillCurriculum.display_order, SkillCurriculum.id
            ).first()
        else:
            row = query.order_by(SkillCurriculum.display_order, SkillCurriculum.id).first()
        if row:
            return row.curriculum, row.volume, row.chapter, row.section
    return None, "未分類", "未分類", "未分類"


def _notebook_display_location(curriculum, volume, chapter, section):
    """Apply the same vocational chapter display rule used by student views."""
    if str(curriculum or "").strip().lower() == "vocational":
        return volume, format_vocational_b_section_display(chapter, section), section
    return volume, chapter, section


def _notebook_curriculum_display_name(curriculum):
    """Use the student-facing curriculum label while retaining the raw key."""
    labels = {"vocational": "技高", "general": "普高"}
    return labels.get(str(curriculum or "").strip().lower(), curriculum)


def _active_notebook_tree():
    entries = db.session.query(MistakeNotebookEntry).filter_by(
        student_id=current_user.id, resolved_at=None
    ).order_by(MistakeNotebookEntry.created_at.desc()).all()
    curricula = {}
    for entry in entries:
        curriculum, volume, chapter, section = _notebook_location(entry)
        curriculum = curriculum or "未分類"
        raw_volume, raw_chapter, raw_section = volume, chapter, section
        volume, chapter, section = _notebook_display_location(curriculum, volume, chapter, section)
        skill_name = entry.skill.skill_ch_name if entry.skill else "未分類"
        leaf_key = "\x1f".join([str(curriculum), str(raw_volume), str(raw_chapter), str(raw_section), str(entry.skill_id or "")])
        curriculum_node = curricula.setdefault(str(curriculum), {
            "name": _notebook_curriculum_display_name(curriculum),
            "latest": entry.created_at,
            "volumes": {},
        })
        curriculum_node["latest"] = max(curriculum_node["latest"], entry.created_at)
        volume_node = curriculum_node["volumes"].setdefault(str(raw_volume), {"name": volume, "latest": entry.created_at, "chapters": {}})
        volume_node["latest"] = max(volume_node["latest"], entry.created_at)
        chapter_node = volume_node["chapters"].setdefault(str(chapter), {"name": chapter, "latest": entry.created_at, "sections": {}})
        chapter_node["latest"] = max(chapter_node["latest"], entry.created_at)
        section_node = chapter_node["sections"].setdefault(str(section), {"name": section, "latest": entry.created_at, "skills": {}})
        section_node["latest"] = max(section_node["latest"], entry.created_at)
        skill_node = section_node["skills"].setdefault(leaf_key, {
            "key": leaf_key, "name": skill_name, "skill_id": entry.skill_id, "latest": entry.created_at, "entry_ids": []
        })
        skill_node["latest"] = max(skill_node["latest"], entry.created_at)
        skill_node["entry_ids"].append(entry.id)

    def serialize_skill(node):
        return {"key": node["key"], "name": node["name"], "skill_id": node["skill_id"], "count": len(node["entry_ids"])}
    def serialize_section(node):
        children = sorted(node["skills"].values(), key=lambda item: item["latest"], reverse=True)
        return {"name": node["name"], "count": sum(len(item["entry_ids"]) for item in children), "skills": [serialize_skill(item) for item in children]}
    def serialize_chapter(node):
        children = sorted(node["sections"].values(), key=lambda item: item["latest"], reverse=True)
        return {"name": node["name"], "count": sum(sum(len(item["entry_ids"]) for item in section["skills"].values()) for section in children), "sections": [serialize_section(item) for item in children]}
    def serialize_volume(node):
        chapters = sorted(node["chapters"].values(), key=lambda item: item["latest"], reverse=True)
        return {
            "name": node["name"],
            "count": sum(sum(sum(len(item["entry_ids"]) for item in section["skills"].values()) for section in chapter["sections"].values()) for chapter in chapters),
            "chapters": [serialize_chapter(item) for item in chapters],
        }
    serialized = []
    for node in sorted(curricula.values(), key=lambda item: item["latest"], reverse=True):
        volumes = sorted(node["volumes"].values(), key=lambda item: item["latest"], reverse=True)
        serialized.append({
            "name": node["name"],
            "count": sum(sum(sum(sum(len(item["entry_ids"]) for item in section["skills"].values()) for section in chapter["sections"].values()) for chapter in volume["chapters"].values()) for volume in volumes),
            "volumes": [serialize_volume(item) for item in volumes],
        })
    return serialized


@core_bp.route('/api/mistake-notebook/tree', methods=['GET'])
@login_required
def api_mistake_notebook_tree():
    return jsonify({"curricula": _active_notebook_tree()})


@core_bp.route('/api/mistake-notebook/entries', methods=['GET'])
@login_required
def api_mistake_notebook_entries():
    key = str(request.args.get("key") or "")
    # Tree payload deliberately does not expose records; re-derive the owned ids
    # from the canonical active query rather than accepting ids from the browser.
    parts = key.split("\x1f")
    if len(parts) != 5:
        return jsonify({"entries": []})
    entries = db.session.query(MistakeNotebookEntry).filter_by(
        student_id=current_user.id, resolved_at=None, skill_id=parts[4] or None
    ).order_by(MistakeNotebookEntry.created_at.desc()).all()
    payload = []
    for entry in entries:
        curriculum, volume, chapter, section = _notebook_location(entry)
        if [str(curriculum or "未分類"), str(volume), str(chapter), str(section)] != parts[:4]:
            continue
        snapshot = entry.question_data if isinstance(entry.question_data, dict) else {}
        payload.append({
            "id": entry.id,
            "created_at": entry.created_at.strftime('%Y-%m-%d %H:%M'),
            "question_text": entry.question_text,
            "question": snapshot,
            "student_wrong_answer": entry.user_answer,
            "student_wrong_answer_display": format_mistake_answer(entry.user_answer),
            "legacy_note": entry.to_dict()["notes"] if entry.notes else None,
            "review_url": url_for('core.mistake_notebook_review', mistake_id=entry.id),
        })
    return jsonify({"entries": payload})


@core_bp.route('/mistake-notebook/review/<int:mistake_id>')
@login_required
def mistake_notebook_review(mistake_id):
    entry = active_review_mistake(mistake_id=mistake_id, student_id=current_user.id)
    if entry is None:
        return redirect(url_for('core.mistake_notebook'))
    metadata = entry.generator_metadata if isinstance(entry.generator_metadata, dict) else {}
    params = {"mistake_id": entry.id}
    if entry.problem_type_id or metadata.get("problem_type_id") or metadata.get("problem_type"):
        params["problem_type"] = entry.problem_type_id or metadata.get("problem_type_id") or metadata.get("problem_type")
    if entry.component_id or metadata.get("component_id"):
        params["component_id"] = entry.component_id or metadata["component_id"]
    if entry.variant or metadata.get("variant"):
        params["variant"] = entry.variant or metadata.get("variant")
    # A retry deliberately uses a fresh production seed; no notebook-specific
    # generator is introduced and the original payload remains immutable.
    retry_seed = uuid.uuid4().int % 10_000_000
    if str(retry_seed) == str(metadata.get("seed") or ""):
        retry_seed = (retry_seed + 1) % 10_000_000
    params["gen_seed"] = retry_seed
    if metadata.get("difficulty") or metadata.get("current_level"):
        params["level"] = metadata.get("difficulty") or metadata.get("current_level")
    return redirect(url_for('practice.practice', skill_id=entry.skill_id, **params))















@core_bp.route('/mistake-notebook/add', methods=['POST'])







@login_required







def add_mistake_entry():







    try:







        data = request.get_json()







        db.session.add(MistakeNotebookEntry(







            student_id=current_user.id,







            exam_image_path=data.get('exam_image_path'),







            question_data=data.get('question_data'),







            notes=data.get('notes'),







            skill_id=data.get('skill_id')







        ))







        db.session.commit()







        return jsonify({'success': True, 'message': '已儲存'})







    except Exception as e:







        db.session.rollback()







        return jsonify({'success': False, 'message': str(e)}), 500















@core_bp.route('/student/analyze_weakness', methods=['POST'])







@login_required







def analyze_weakness():







    """Analyze student weakness data for radar chart."""







    try:







        force_refresh = request.json.get('force_refresh', False) if request.json else False







        result = perform_weakness_analysis(current_user.id, force_refresh)







        return jsonify(result)







    except Exception as e:







        current_app.logger.error(f"錯題本寫入失敗: {e}")







        return jsonify({'success': False, 'error': str(e)}), 500















# ==========================================







# Mistake Notebook 相關輔助函式







# ==========================================















@core_bp.route('/add_mistake_page')







@login_required







def add_mistake_page():







    """Render the mistake notebook page."""







    skills = db.session.query(SkillInfo).filter_by(is_active=True).order_by(SkillInfo.skill_ch_name).all()







    return render_template('add_mistake.html', skills=skills, username=current_user.username)















@core_bp.route('/mistake-notebook/upload-image', methods=['POST'])







@login_required







def upload_mistake_image():







    """Upload a mistake notebook image."""







    if 'file' not in request.files: return jsonify({'success': False, 'message': '未找到上傳檔案'}), 400







    file = request.files['file']







    if file.filename == '' or not allowed_exam_file(file.filename):







        return jsonify({'success': False, 'message': '不允許的檔案類型'}), 400















    try:







        upload_dir = os.path.join(current_app.static_folder, 'mistake_uploads', str(current_user.id))







        os.makedirs(upload_dir, exist_ok=True)















        filename = secure_filename(file.filename)







        unique_filename = f"{uuid.uuid4().hex}_{filename}"







        path = os.path.join(upload_dir, unique_filename)







        file.save(path)















        rel_path = os.path.join('mistake_uploads', str(current_user.id), unique_filename).replace('\\', '/')







        return jsonify({'success': True, 'path': rel_path})







    except Exception as e:







        return jsonify({'success': False, 'message': str(e)}), 500















# ==========================================







# Student Diagnosis（學生診斷頁）







# ==========================================















@core_bp.route('/student/diagnosis')







@login_required







def student_diagnosis():
    """Show the authenticated student's teacher-equivalent learning analysis."""
    from core.teacher_analysis_service import (
        build_student_analysis_context,
        parse_time_range,
    )

    time_range = parse_time_range(request.args.get("range"))
    context = build_student_analysis_context(
        current_user,
        volume=request.args.get("volume"),
        chapter=request.args.get("chapter"),
        skill_unit=request.args.get("skill_unit"),
        time_range=time_range,
        unit_order="recent",
    )
    context.update({"time_range": time_range, "username": current_user.username})
    return render_template('student_diagnosis.html', **context)















# ==========================================
