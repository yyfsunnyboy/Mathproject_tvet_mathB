from __future__ import annotations

from dataclasses import dataclass
import logging
import re
from typing import Any, Callable

_LOGGER = logging.getLogger(__name__)

LOW_CONFIDENCE_THRESHOLD = 0.70
RECOGNITION_INCOMPLETE_REPLY = "我目前沒有看完整前面的計算，請再按一次 AI檢查，或把每行寫開一點。"

HANDWRITING_MODES = {
    "final_answer_only",
    "solution_with_steps",
    "process_only",
    "unrecognized",
}


def join_recognized_work(recognized_answer, recognized_steps=None) -> str:
    """Keep every recognized line. A later line does not replace earlier ones."""
    lines: list[str] = []
    for step in recognized_steps or []:
        text = str(step or "").strip()
        if text and text not in lines:
            lines.append(text)
    final = str(recognized_answer or "").strip()
    if final and final not in lines:
        lines.append(final)
    return "\n".join(lines)


def ink_band_count(image_bytes: bytes) -> int:
    """Count separated horizontal ink bands. This is not a reading of the math."""
    try:
        import io

        from PIL import Image

        image = Image.open(io.BytesIO(image_bytes)).convert("L")
    except Exception:
        return 0
    width, height = image.size
    if width <= 0 or height <= 0:
        return 0
    pixels = image.load()
    step = max(1, width // 80)
    ink_rows: list[bool] = []
    for y in range(height):
        dark = 0
        row_has_ink = False
        for x in range(0, width, step):
            if pixels[x, y] < 200:
                dark += 1
                if dark >= 2:
                    row_has_ink = True
                    break
        ink_rows.append(row_has_ink)
    bands = 0
    gap = 0
    in_band = False
    min_gap = max(3, height // 40)
    for ink in ink_rows:
        if ink:
            if not in_band:
                bands += 1
                in_band = True
            gap = 0
        else:
            gap += 1
            if in_band and gap >= min_gap:
                in_band = False
    return bands


def is_ellipse_equation_transcript(work: str) -> bool:
    """Recognize the shape of a transcribed equation, not its correctness."""
    equation = re.sub(r"\s+|[{}]", "", str(work or "")).replace("²", "^2").lower()
    return bool(re.search(r"x\^2", equation) and re.search(r"y\^2", equation)
                and re.search(r"=[^=]+$", equation))

def recognition_is_last_line_only(work: str, ink_bands: int, *, problem_type_id: str = "") -> bool:
    """Conservatively identify a likely lost calculation line, not visual rows of a formula."""
    parts = [part.strip() for part in re.split(r"[\n;；]+", str(work or "")) if part.strip()]
    if str(problem_type_id or "").startswith("elective_a2_u06_"):
        # Ellipse work commonly includes a coordinate sketch and vertically stacked
        # fractions. Their separated ink bands are NOT evidence of missing steps.
        # A complete transcribed x/y quadratic equation can be checked for correctness
        # as written; this only removes the pixel heuristic, never changes the grade.
        if not parts:
            # The tutor's image-recognition pass must be allowed to try first.
            return False
        if len(parts) == 1 and is_ellipse_equation_transcript(parts[0]):
            return False
    return len(parts) <= 1 and int(ink_bands or 0) >= 2


@dataclass(frozen=True)
class HandwritingCheckContext:
    question_uid: str = ""
    skill_id: str = ""
    question_text: str = ""
    problem_type_id: str = ""
    presentation_mode: str = ""
    answer_type: str = ""
    correct_answer: Any = None
    semantic_answer: Any = None
    answer_contract: dict[str, Any] | None = None
    checker: str = ""
    equivalence: str = ""
    choices: list[Any] | None = None
    rubric: str = ""
    component_id: str = ""
    verified_math3a_u02: bool = False
    verified_math3a_u03_grader: Callable[[Any], bool | None] | None = None
    verified_math3a_u04_grader: Callable[[Any], bool | None] | None = None
    verified_math3a_u05_grader: Callable[[Any], bool | None] | None = None
    verified_math3a_u06_grader: Callable[[Any], bool | None] | None = None
    verified_math3a_u10_grader: Callable[[Any], bool | None] | None = None
    verified_math3a_u09_grader: Callable[[Any], bool | None] | None = None
    verified_math3a_u08_grader: Callable[[Any], bool | None] | None = None
    verified_math3a_u07_grader: Callable[[Any], bool | None] | None = None


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _to_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return float(default)


def _to_bool_or_none(value: Any) -> bool | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    text = _clean_text(value).lower()
    if text in {"true", "1", "yes", "y", "correct"}:
        return True
    if text in {"false", "0", "no", "n", "incorrect"}:
        return False
    return None


BLANK_CANVAS_FEEDBACK = "請先在白板作答。"


def _decode_image_bytes(image_base64: str) -> bytes | None:
    text = _clean_text(image_base64)
    if not text:
        return None
    if "," in text and text.lower().startswith("data:image/"):
        text = text.split(",", 1)[1]
    try:
        import base64

        return base64.b64decode(text, validate=False)
    except Exception:
        return None


def _png_bytes_look_blank(image_bytes: bytes) -> bool:
    """Pixel-level blank check for captured handwriting images."""
    try:
        import io

        from PIL import Image

        img = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
        alpha_bbox = img.getchannel("A").getbbox()
        # Fully transparent canvas with no ink.
        if alpha_bbox is None:
            return True
        rgb = img.convert("RGB")
        dark_pixels = 0
        opaque_pixels = 0
        for r, g, b, a in img.getdata():
            if a < 8:
                continue
            opaque_pixels += 1
            if r <= 95 and g <= 95 and b <= 95:
                dark_pixels += 1
                if dark_pixels >= 12:
                    return False
            elif min(r, g, b) <= 210 and max(r, g, b) - min(r, g, b) >= 20:
                # Non-gray / colored ink also counts as strokes.
                dark_pixels += 1
                if dark_pixels >= 12:
                    return False
        if opaque_pixels == 0:
            return True
        colors = rgb.getcolors(maxcolors=256)
        if colors and len(colors) == 1 and colors[0][1] == (255, 255, 255):
            return True
        return dark_pixels < 12
    except Exception:
        # If decoding fails, do not pretend the canvas is blank.
        return False


def _looks_blank_image(image_base64: str) -> bool:
    text = _clean_text(image_base64)
    if not text:
        return True
    # Test-friendly sentinels; real canvas blank checks are also done in frontend.
    lowered = text.lower()
    if lowered in {"blank", "empty", "data:image/png;base64,"}:
        return True
    image_bytes = _decode_image_bytes(text)
    if image_bytes is None:
        # Non-decodable placeholders (unit-test ink markers) are not blank canvases.
        return False
    try:
        import io

        from PIL import Image

        Image.open(io.BytesIO(image_bytes)).load()
    except Exception:
        # Corrupt/non-image payloads should not short-circuit as blank canvas.
        return False
    return _png_bytes_look_blank(image_bytes)


def _answer_is_structurally_complete(answer: Any) -> bool:
    if isinstance(answer, dict):
        return bool(answer) and all(_answer_is_structurally_complete(v) for v in answer.values())
    if isinstance(answer, list):
        return bool(answer) and all(_answer_is_structurally_complete(v) for v in answer)
    text = _clean_text(answer)
    if not text:
        return False
    text = re.sub(r"(?:\\\)|\\\]|\$)+$", "", text).strip()
    # An answer ending at an operator/relation (for example ``x=``) is work in
    # progress. A compact answer such as ``x=±11`` is complete.
    if re.search(r"(?:=|≤|≥|<|>|\+|-|±|×|÷|\*|/|\^|,|;|:)\s*$", text):
        return False
    if re.search(r"(?:\bor\b|\band\b|或|且)\s*$", text, flags=re.IGNORECASE):
        return False
    # A numeric left boundary followed by a relation and a bare variable is an
    # unfinished chained inequality. Complete equations and bounded chains are
    # unaffected by this general mathematical-shape rule.
    if re.fullmatch(r"[+-]?(?:\d+(?:\.\d+)?|\d+/\d+)\s*(?:≤|≥|<|>)\s*[A-Za-z]", text):
        return False
    return True


def handwriting_completion_state(normalized: dict[str, Any]) -> str:
    answer = normalized.get("normalized_answer")
    steps = normalized.get("recognized_steps") or []
    mode = str(normalized.get("mode") or "").strip().lower()
    if not _clean_text(answer) and not steps:
        return "blank"
    if mode == "process_only" or not _answer_is_structurally_complete(answer):
        return "in_progress"
    return "completed"


def normalize_ai_handwriting_result(raw: dict[str, Any] | None) -> dict[str, Any]:
    data = raw if isinstance(raw, dict) else {}
    steps = data.get("recognized_steps")
    if not isinstance(steps, list):
        steps = data.get("steps") if isinstance(data.get("steps"), list) else []
    steps = [_clean_text(step) for step in steps if _clean_text(step)]

    mode = _clean_text(data.get("mode")).lower()
    raw_recognized_answer = (
        data.get("recognized_answer")
        if data.get("recognized_answer") not in (None, "")
        else data.get("recognized_expression")
        or data.get("answer")
        or data.get("final_answer")
        or data.get("recognized_text")
        or data.get("expression")
        or data.get("normalized_answer")
        or data.get("recognized_latex")
        or data.get("latex")
    )
    recognized_answer = (
        raw_recognized_answer
        if isinstance(raw_recognized_answer, (dict, list))
        else _clean_text(raw_recognized_answer)
    )
    if mode not in HANDWRITING_MODES:
        has_process = bool(steps) or bool(data.get("has_process") or data.get("contains_steps"))
        has_final = bool(recognized_answer) or bool(data.get("has_final_answer"))
        if has_process and has_final:
            mode = "solution_with_steps"
        elif has_process:
            mode = "process_only"
        elif has_final:
            mode = "final_answer_only"
        else:
            mode = "unrecognized"

    confidence = _to_float(data.get("confidence"), 0.0)
    first_error_step = data.get("first_error_step")
    try:
        first_error_step = int(first_error_step) if first_error_step is not None else None
    except Exception:
        first_error_step = None

    return {
        "mode": mode,
        "recognized_answer": recognized_answer,
        "normalized_answer": recognized_answer,
        "recognized_latex": _clean_text(data.get("recognized_latex") or data.get("latex")),
        "recognized_steps": steps,
        "first_error_step": first_error_step,
        "error_type": _clean_text(data.get("error_type")) or None,
        "process_correct": _to_bool_or_none(data.get("process_correct", data.get("is_process_correct"))),
        "final_answer_correct": _to_bool_or_none(data.get("final_answer_correct")),
        "feedback": _clean_text(data.get("feedback") or data.get("reply")),
        "confidence": confidence,
    }


def _multi_part_keys(ctx: HandwritingCheckContext) -> list[str]:
    contract = ctx.answer_contract if isinstance(ctx.answer_contract, dict) else {}
    parts = contract.get("parts")
    keys: list[str] = []
    elective_u04 = str(ctx.problem_type_id or "").startswith(("elective_a1_u04_", "elective_a1_u05_", "elective_a1_u06_", "elective_a2_u01_", "elective_a2_u02_", "elective_a2_u03_", "elective_a2_u04_", "elective_a2_u05_", "elective_a2_u06_", "elective_a2_u07_")) or contract.get("checker_key") in {
        "elective_a1_u04_source_contract", "elective_a1_u04_verified_answer_checker", "elective_a1_u05_source_contract", "elective_a1_u05_verified_answer_checker", "elective_a1_u06_source_contract", "elective_a1_u06_verified_answer_checker", "elective_a2_u01_source_contract", "elective_a2_u01_verified_answer_checker", "elective_a2_u02_source_contract", "elective_a2_u02_verified_answer_checker", "elective_a2_u03_source_contract", "elective_a2_u03_verified_answer_checker", "elective_a2_u04_source_contract", "elective_a2_u04_verified_answer_checker", "elective_a2_u05_source_contract", "elective_a2_u05_verified_answer_checker", "elective_a2_u06_source_contract", "elective_a2_u06_verified_answer_checker", "elective_a2_u07_source_contract", "elective_a2_u07_verified_answer_checker",
    }
    if isinstance(parts, list):
        for part in parts:
            if isinstance(part, dict):
                if elective_u04 and part.get("scored", True) is False:
                    continue
                key = _clean_text(part.get("key") or part.get("id") or part.get("name"))
                if key and key not in keys:
                    keys.append(key)
    expected = ctx.correct_answer if ctx.correct_answer not in (None, "") else ctx.semantic_answer
    if not keys and isinstance(expected, dict):
        keys = [_clean_text(key) for key in expected.keys() if _clean_text(key)]
    return keys


def _extract_jsonlike_numbered_parts(text: str) -> dict[str, str] | None:
    """Extract '(1)'/'part_1' string values without json.loads.

    Vision OCR often emits JSON-shaped text containing LaTeX such as ``\\frac``.
    Standard JSON parsing treats ``\\f`` as a form-feed escape and corrupts math.
    """
    pairs: dict[str, str] = {}
    patterns = (
        re.compile(r'"[（(](\d+)[）)]"\s*:\s*"([^"]*)"'),
        re.compile(r'"part[_\s-]*(\d+)"\s*:\s*"([^"]*)"', flags=re.IGNORECASE),
        re.compile(r'"(\d+)"\s*:\s*"([^"]*)"'),
    )
    for pattern in patterns:
        for match in pattern.finditer(text):
            number = match.group(1)
            key = f"({number})" if pattern is patterns[0] else (
                f"part_{number}" if pattern is patterns[1] else number
            )
            if key not in pairs:
                pairs[key] = match.group(2)
    return pairs or None


def _coerce_multipart_ocr_value(value: Any) -> Any:
    """Preserve structured OCR; parse JSON-like object/array strings from vision models."""
    if isinstance(value, (dict, list, tuple)):
        return value
    text = _clean_text(value)
    if not text:
        return text
    if text.startswith("{") and text.endswith("}"):
        extracted = _extract_jsonlike_numbered_parts(text)
        if extracted:
            return extracted
        try:
            import json

            parsed = json.loads(text)
        except Exception:
            return text
        return parsed if isinstance(parsed, dict) else text
    if text.startswith("[") and text.endswith("]"):
        try:
            import json

            parsed = json.loads(text)
        except Exception:
            return text
        return parsed if isinstance(parsed, list) else text
    return text


def _multipart_dict_candidates(index: int, key: str) -> tuple[str, ...]:
    return (
        key,
        str(index),
        f"part_{index}",
        f"part{index}",
        f"({index})",
        f"（{index}）",
    )


def _extract_part_variable_names(ctx: HandwritingCheckContext, keys: list[str]) -> dict[str, str]:
    """Return {lowercase_var_name: part_key} when contract parts label single variables like a, b, c."""
    contract = ctx.answer_contract if isinstance(ctx.answer_contract, dict) else {}
    parts = contract.get("parts") if isinstance(contract.get("parts"), list) else []
    var_to_key: dict[str, str] = {}
    for part in parts:
        if not isinstance(part, dict):
            continue
        key = _clean_text(part.get("key") or part.get("id") or part.get("name"))
        if key not in keys:
            continue
        label = _clean_text(part.get("display_label") or part.get("label") or part.get("prompt") or key)
        cleaned_label = label.replace("$", "").strip()
        m = re.match(r"^([a-zA-Z])(?:\s*(?:之值|的值|值|=.*))?$", cleaned_label)
        if m:
            var = m.group(1).lower()
            if var not in var_to_key:
                var_to_key[var] = key
    return var_to_key


def _parse_named_assignments(text: str) -> list[tuple[str, str]]:
    """Parse natural variable assignments like 'a=-6, b=5' or 'a = -6\\nb = 5'."""
    cleaned = _clean_text(text).replace("$", "")
    if not cleaned or "=" not in cleaned:
        return []
    # Split on comma / Chinese comma / semicolon / newline / Chinese dunhao
    raw_chunks = [
        chunk.strip(" \t\r\n;；,，、。.")
        for chunk in re.split(r"[\n\r;；,，、]+", cleaned)
        if chunk.strip(" \t\r\n;；,，、。.")
    ]
    if not raw_chunks:
        return []
    pairs: list[tuple[str, str]] = []
    for chunk in raw_chunks:
        m = re.match(r"^([a-zA-Z])\s*=\s*(.+)$", chunk)
        if not m:
            return []
        var = m.group(1).lower()
        val = m.group(2).strip()
        if not val:
            return []
        pairs.append((var, val))
    return pairs


def _map_named_pairs_to_keys(
    pairs: list[tuple[str, str]],
    keys: list[str],
    ctx: HandwritingCheckContext,
) -> dict[str, str] | None:
    if not pairs or not keys:
        return None
    var_to_key = _extract_part_variable_names(ctx, keys)
    mapped: dict[str, str] = {key: "" for key in keys}
    if _has_b1_notation_parts(ctx):
        # Labeled fields never infer a different variable by positional order.
        if not var_to_key or len({var for var,_ in pairs}) != len(pairs) or any(var not in var_to_key for var,_ in pairs):
            return mapped
        for var, val in pairs:
            mapped[var_to_key[var]] = f"{var}={val}"
        return mapped
    if var_to_key:
        matched = 0
        for var, val in pairs:
            target = var_to_key.get(var)
            if target:
                mapped[target] = val
                matched += 1
        if matched == len(keys):
            return mapped
    if len(pairs) == len(keys):
        # Fallback: preserve student order (or canonical a, b, c order when keys are part_1..part_N).
        for key, (_var, val) in zip(keys, pairs):
            mapped[key] = val
        return mapped
    return None


def _has_quotient_remainder_parts(ctx: HandwritingCheckContext) -> bool:
    contract = ctx.answer_contract if isinstance(ctx.answer_contract, dict) else {}
    parts = contract.get("parts") if isinstance(contract.get("parts"), list) else []
    labels = " ".join(
        _clean_text(p.get("display_label") or p.get("label") or p.get("prompt"))
        for p in parts
        if isinstance(p, dict)
    )
    if "商式" in labels and "餘式" in labels:
        return True
    q_text = _clean_text(ctx.question_text)
    return ("商式" in q_text and "餘式" in q_text)


def _map_quotient_remainder_text(
    text: str, keys: list[str], ctx: HandwritingCheckContext
) -> dict[str, str] | None:
    """Map Chinese quotient/remainder labels like '商式=-4x+1; 餘式=6x+1' onto part keys."""
    if not text or len(keys) != 2 or not _has_quotient_remainder_parts(ctx):
        return None
    q_match = re.search(
        r"(?:商式|商)\s*[:：=＝為是]\s*([^\n\r;；,，]+?)(?=\s*(?:[,，;；\n\r]|餘式|餘|$))",
        text,
    )
    r_match = re.search(
        r"(?:餘式|餘)\s*[:：=＝為是]\s*([^\n\r;；,，]+?)(?=\s*(?:[,，;；\n\r]|商式|商|$))",
        text,
    )
    if not (q_match and r_match):
        return None
    q_val = q_match.group(1).strip(" \t\r\n;；,，.")
    r_val = r_match.group(1).strip(" \t\r\n;；,，.")
    if not q_val or not r_val:
        return None
    contract = ctx.answer_contract if isinstance(ctx.answer_contract, dict) else {}
    parts = contract.get("parts") if isinstance(contract.get("parts"), list) else []
    q_key, r_key = keys[0], keys[1]
    for p in parts:
        if not isinstance(p, dict):
            continue
        k = _clean_text(p.get("key") or p.get("id") or p.get("name"))
        lbl = _clean_text(p.get("display_label") or p.get("label") or p.get("prompt"))
        if k in keys:
            if "商" in lbl:
                q_key = k
            elif "餘" in lbl:
                r_key = k
    if q_key == r_key:
        q_key, r_key = keys[0], keys[1]
    return {q_key: q_val, r_key: r_val}


def _is_complete_multipart_dict(val: Any, keys: list[str]) -> bool:
    return (
        isinstance(val, dict)
        and bool(keys)
        and all(_clean_text(val.get(k)) != "" for k in keys)
    )


_FORMULA_PREFIX_RE = re.compile(
    r"^\s*(?:"
    r"[a-zA-Z]\s*(?:\\left)?\(\s*[a-zA-Z]\s*(?:\\right)?\)"
    r"|(?:商式|餘式|商|餘|答案|答)"
    r"|[a-zA-Z]"
    r")\s*(?:=|＝|:|：)\s*",
)


def _expected_answer_for_part(ctx: HandwritingCheckContext, key: str) -> str:
    contract = ctx.answer_contract if isinstance(ctx.answer_contract, dict) else {}
    parts = contract.get("parts")
    if isinstance(parts, list):
        for part in parts:
            if isinstance(part, dict) and _clean_text(part.get("key") or part.get("field_key")) == key:
                exp = part.get("expected_answer")
                if exp is not None:
                    return _clean_text(exp)
    if isinstance(ctx.correct_answer, dict) and key in ctx.correct_answer:
        return _clean_text(ctx.correct_answer.get(key))
    return ""


def _strip_leading_formula_prefix(value: Any, expected: Any = "") -> Any:
    if not isinstance(value, str):
        return value
    text = value.strip()
    if not text:
        return text
    exp_text = _clean_text(expected)
    if "=" in exp_text or "＝" in exp_text:
        return text
    stripped = _FORMULA_PREFIX_RE.sub("", text, count=1).strip()
    return stripped if stripped else text


def _has_b1_notation_parts(ctx: HandwritingCheckContext) -> bool:
    from core.gencode.b1_division_answer_notation import notation_for

    parts = (ctx.answer_contract or {}).get("parts") or []
    return any(isinstance(part,dict) and (
        part.get("b1_32_notation") or notation_for(ctx.skill_id,ctx.component_id,part.get("key",""))
    ) for part in parts)


# These are OCR presentation labels, not mathematical assignments.
_B1_OCR_ANSWER_PREFIX = re.compile(r"^\s*(答案|答|餘式|餘)\s*[=＝:：]\s*")
_B1_OCR_REMAINDER_FIELDS = {
    "src_4616": {"part_2", "part_4"},
    "src_4626": {"part_2", "part_4"},
    "src_4637": {"part_2", "part_4"},
    "src_4639": {"part_1", "part_2"},
    "src_4642": {"part_1", "part_2"},
    "src_4643": {"part_2"},
    "src_4649": {"part_1"},
    "src_4654": {"part_1"},
    "src_4656": {"part_1"},
    "src_4665": {"part_1", "part_2"},
    "src_4667": {"part_1"},
}


def _clean_b1_ocr_numeric(value: Any, component_id: str, key: str) -> Any:
    if not isinstance(value, str):
        return value
    from core.gencode.b1_division_answer_notation import _outer_math

    text = _outer_math(value.strip())
    match = _B1_OCR_ANSWER_PREFIX.match(text)
    if not match:
        return value
    if match[1] in {"餘式", "餘"} and key not in _B1_OCR_REMAINDER_FIELDS.get(component_id, ()):
        return value
    rhs = text[match.end():].strip()
    # Never strip a malformed or chained label: leave it for strict rejection.
    return rhs if rhs and not re.search(r"[=＝:：]", rhs) else value


def _clean_multipart_values(mapped: dict[str, Any], ctx: HandwritingCheckContext) -> dict[str, Any]:
    from core.gencode.b1_division_answer_notation import is_scoped_numeric_field

    preserve_notation = _has_b1_notation_parts(ctx)
    return {
        key: (
            _clean_b1_ocr_numeric(val, ctx.component_id, key)
            if is_scoped_numeric_field(ctx.skill_id, ctx.component_id, key)
            else val if preserve_notation
            else _strip_leading_formula_prefix(val, _expected_answer_for_part(ctx, key))
        )
        for key, val in mapped.items()
    }


_OCR_NUMBER_WIDTH = str.maketrans("０１２３４５６７８９", "0123456789")
_OCR_CIRCLE_FIELD = re.compile(r"(圓心|圆心|半徑|半径)\s*(?:(?:[OCrR]\s*)?[：:=＝]\s*|為\s*|是\s*)?")
_OCR_CIRCLE_COORDINATE = re.compile(r"^\s*([（(][^()（）]*[,，][^()（）]*[）)])\s*(.*)$", re.DOTALL)


# Require an explicit line boundary before splitting a bundled OCR field.
# Inline (2), coordinate pairs, and LaTeX parentheses are not new subquestions.
_OCR_LINE_PART = re.compile(r"^[ \t]*[（(][ \t]*([0-9]+)[ \t]*[）)][ \t]*", re.MULTILINE)
_OCR_ESCAPED_PART_BREAK = re.compile(r"\\n(?=[ \t]*[（(][ \t]*[0-9]+[ \t]*[）)])")


def _explicit_numbered_lines(value: str, keys: list[str], *, owner: int | None = None) -> dict[str, str] | None:
    """Recover unambiguous line-labelled answers without inventing missing parts."""
    text = value.translate(_OCR_NUMBER_WIDTH).replace("\r\n", "\n").strip()
    text = _OCR_ESCAPED_PART_BREAK.sub("\n", text)
    marks = list(_OCR_LINE_PART.finditer(text))
    if not marks:
        return None
    prefix = text[:marks[0].start()].strip()
    indices = [int(mark[1]) - 1 for mark in marks]
    if any(not 0 <= index < len(keys) for index in indices) or len(indices) != len(set(indices)):
        return None
    if owner is None and prefix:
        return None
    if owner is not None:
        if (prefix and owner in indices) or (not prefix and indices[0] != owner):
            return None
        if len(indices) == 1 and not prefix:
            return None
    out = {keys[owner]: prefix} if owner is not None and prefix else {}
    for pos, mark in enumerate(marks):
        end = marks[pos + 1].start() if pos + 1 < len(marks) else len(text)
        segment = text[mark.end():end].strip()
        if segment:
            out[keys[indices[pos]]] = segment
    return out or None


def _unbundle_numbered_fields(mapped: dict[str, Any], keys: list[str]) -> dict[str, Any]:
    result = dict(mapped)
    for owner, key in enumerate(keys):
        value = mapped.get(key)
        if not isinstance(value, str):
            continue
        recovered = _explicit_numbered_lines(value, keys, owner=owner)
        if not recovered or key not in recovered:
            continue
        # Never overwrite a distinct answer already recognized for another field.
        if any(other != key and _clean_text(result.get(other)) not in ("", answer)
               for other, answer in recovered.items()):
            continue
        result.update(recovered)
    return result


def _circle_grouped_transcript(value: Any, keys: list[str]) -> dict[str, Any] | None:
    """Use the subquestion number AND the field meaning for grouped circle answers."""
    groups: dict[int, dict[str, str]] = {}
    for key in keys:
        match = re.fullmatch(r"\((\d+)\)\s*(圓心|半徑)", key)
        if not match:
            return None
        groups.setdefault(int(match[1]), {})[match[2]] = key
    if not groups or any(set(fields) != {"圓心", "半徑"} for fields in groups.values()):
        return None

    if isinstance(value, dict):
        # Fully qualified keys should take precedence over grouped values.
        if any(re.fullmatch(r"[（(]\d+[）)]\s*(圓心|圆心|半徑|半径)", str(k).translate(_OCR_NUMBER_WIDTH)) for k in value):
            return None
        entries = []
        for raw_key, raw_answer in value.items():
            label = str(raw_key).translate(_OCR_NUMBER_WIDTH).strip()
            match = re.fullmatch(r"(?:[（(](\d+)[）)]|(?:part[_ -]?)?(\d+))", label, re.I)
            if match:
                entries.append((int(match[1] or match[2]), raw_answer))
        if not entries:
            return None
    elif isinstance(value, str):
        text = value.translate(_OCR_NUMBER_WIDTH)
        markers = list(re.finditer(r"(?:(?<![A-Za-z_^*/\\])（\s*(\d+)\s*）|(?<![A-Za-z0-9_^*/\\])\(\s*(\d+)\s*\))", text))
        if not markers or text[:markers[0].start()].strip():
            return None
        entries = [
            (int(mark[1] or mark[2]), text[mark.end():markers[i+1].start() if i+1 < len(markers) else len(text)])
            for i, mark in enumerate(markers)
        ]
    else:
        return None

    out: dict[str, Any] = dict.fromkeys(keys, "")
    seen: set[int] = set()
    for number, answer in entries:
        fields = groups.get(number)
        if not fields or number in seen:
            # Duplicate/unknown labels can't be resolved by shifting later answers.
            return dict.fromkeys(keys, "")
        seen.add(number)
        if isinstance(answer, dict):
            for name, item in answer.items():
                label = {"圆心": "圓心", "半径": "半徑"}.get(str(name), str(name))
                if label in fields:
                    out[fields[label]] = item
            continue
        text = _clean_text(answer).strip(" ,，、;；:：")
        labels = list(_OCR_CIRCLE_FIELD.finditer(text))
        if labels:
            leading = _OCR_CIRCLE_COORDINATE.fullmatch(text[:labels[0].start()].strip(" ,，、;；:："))
            if leading and not leading[2]:
                out[fields["圓心"]] = leading[1]
            for i, mark in enumerate(labels):
                end = labels[i+1].start() if i+1 < len(labels) else len(text)
                label = "圓心" if mark[1] in {"圓心", "圆心"} else "半徑"
                out[fields[label]] = text[mark.end():end].strip(" ,，、;；")
        else:
            coord = _OCR_CIRCLE_COORDINATE.fullmatch(text)
            if coord:
                out[fields["圓心"]] = coord[1]
                out[fields["半徑"]] = coord[2].strip(" ,，、;；")
    return out


def _b4_transform_grouped_answers(value, keys, ctx):
    """Map numbered subquestions to the two trusted fields in each B4 group."""
    if ctx.skill_id != "vh_數學B4_LinearTransformationOfData" or len(keys) != 6:
        return None
    parts = (ctx.answer_contract or {}).get("parts") or []
    groups = {}
    for part in parts:
        if not isinstance(part, dict):
            return None
        label = str(part.get("group_label") or "").strip()
        match = re.fullmatch(r"[（(]([1-3])[）)]", label)
        key = str(part.get("key") or part.get("field_key") or "")
        if match and key in keys:
            groups.setdefault(int(match[1]), []).append(key)
    if sorted(groups) != [1, 2, 3] or any(len(g) != 2 for g in groups.values()):
        return None
    if {k for group in groups.values() for k in group} != set(keys):
        return None
    numbered = []
    if isinstance(value, str):
        txt = value.translate(_OCR_NUMBER_WIDTH)
        txt = _OCR_ESCAPED_PART_BREAK.sub("\n", txt)
        marks = list(re.finditer(r"(?:^|[\s;；])[（(]\s*([1-3])\s*[）)]", txt))
        if not marks or txt[:marks[0].start()].strip():
            return None
        for i, mark in enumerate(marks):
            end = marks[i + 1].start() if i + 1 < len(marks) else len(txt)
            numbered.append((int(mark[1]), txt[mark.end():end].strip(" \t\r\n;；")))
    elif isinstance(value, dict):
        for k, v in value.items():
            match = re.fullmatch(r"(?:[（(]([1-3])[）)]|([1-3]))", str(k).translate(_OCR_NUMBER_WIDTH).strip())
            if not match:
                return None
            numbered.append((int(match[1] or match[2]), v))
    else:
        return None
    if not numbered:
        return None
    mapped = dict.fromkeys(keys, "")
    if len({n for n, _ in numbered}) != len(numbered):
        return mapped
    number = re.compile(r"[+-]?\d+(?:\.\d+|/\d+)?")
    for n, entry in numbered:
        pair = entry if isinstance(entry, (list, tuple)) else re.split(r"[,，、]", str(entry))
        pair = [str(v).strip().replace("−", "-") for v in pair]
        if len(pair) == 2 and all(number.fullmatch(v) for v in pair):
            mapped.update(zip(groups[n], pair, strict=True))
    return mapped


def is_math2_handwriting_component(skill_id, component_id):
    """Math2 source anchors in the active textbook imports and their projections."""
    match = re.fullmatch(r"src_(\d{5})(?:_\w+)?", str(component_id or ""))
    return str(skill_id or "").startswith("gh_") and bool(match and 12667 <= int(match[1]) <= 12972)


def _math2_sequence_grouped_answers(value, keys, ctx):
    """Map textbook question (1) to a1 and d, and (2) to the term index."""
    if (ctx.skill_id, ctx.component_id, ctx.problem_type_id) != (
        "gh_Sequence", "src_12681", "arithmetic_from_terms",
    ) or keys != ["part_1", "part_2", "part_3"]:
        return None
    parts = (ctx.answer_contract or {}).get("parts") or []
    if [str(part.get("label", ""))[:3] for part in parts] != ["(1)", "(1)", "(2)"]:
        return None
    if isinstance(value, str):
        text = value.translate(_OCR_NUMBER_WIDTH).replace("\u2212", "-")
        text = text.replace("\uff08", "(").replace("\uff09", ")")
        text = _OCR_ESCAPED_PART_BREAK.sub("\n", text)
        marks = list(re.finditer(r"(?:^|[\s;\uff1b])\(([12])\)", text))
        if not marks:
            # OCR also returns an ordinary labeled final line. Accept labels,
            # not order, and never infer a value from an intermediate equation.
            labels = {"a1": "part_1", "d": "part_2", "n": "part_3"}
            named_answers = dict.fromkeys(keys, "")
            assignments = re.split(r"[,，、;；\n]+", text.strip())
            for assignment in assignments:
                found = re.fullmatch(
                    r"\s*(a_?\{?1\}?|a₁|d|n)\s*=\s*([+-]?[0-9]{1,9}(?:/[0-9]{1,9}|\.[0-9]{1,9})?)\s*",
                    assignment, re.I,
                )
                if found is None:
                    return None
                name = found[1].lower().translate(str.maketrans({"_": "", "{": "", "}": "", "₁": "1"}))
                key = labels[name]
                if named_answers[key]:
                    return dict.fromkeys(keys, "")
                named_answers[key] = found[2]
            return named_answers
        if text[:marks[0].start()].strip():
            return None
        grouped = [(int(m[1]), text[m.end():marks[i+1].start() if i+1<len(marks) else len(text)])
                   for i,m in enumerate(marks)]
    elif isinstance(value, dict) and value and all(re.fullmatch(r"\(?[12]\)?", str(k)) for k in value):
        grouped = [(int(str(k).strip("()")), entry) for k,entry in value.items()]
    else:
        return None
    mapped = dict.fromkeys(keys, "")
    if len({n for n,_ in grouped}) != len(grouped):
        return mapped
    for n,entry in grouped:
        values = entry if isinstance(entry, (list,tuple)) else re.split(r"[,，、]", str(entry).strip(" \t\r\n;；"))
        for key,val in zip(keys[:2] if n == 1 else keys[2:], values):
            token = str(val).strip().replace("\u2212", "-")
            explicit = re.fullmatch(r"(a_?\{?1\}?|a\u2081|d|n)\s*=\s*(.*)", token, re.I)
            if explicit:
                named = explicit[1].lower()
                specified = "part_2" if named == "d" else "part_3" if named == "n" else "part_1"
                if specified not in (keys[:2] if n == 1 else keys[2:]) or mapped[specified]:
                    return dict.fromkeys(keys, "")
                key, token = specified, explicit[2]
            if re.fullmatch(r"[+-]?[0-9]{1,9}(?:/[0-9]{1,9}|\.[0-9]{1,9})?", token):
                mapped[key] = token
        if len(values) > (2 if n == 1 else 1):
            for key in keys[:2] if n == 1 else keys[2:]:
                mapped[key] = ""
    return mapped


def _matrix_cell_groups(ctx: HandwritingCheckContext) -> list[list[dict[str, Any]]]:
    contract = ctx.answer_contract if isinstance(ctx.answer_contract, dict) else {}
    parts = contract.get("parts") if isinstance(contract.get("parts"), list) else []
    groups: dict[str, list[dict[str, Any]]] = {}
    for part in parts:
        if isinstance(part, dict) and part.get("role") == "matrix_cell" and part.get("matrix_group"):
            groups.setdefault(str(part["matrix_group"]), []).append(part)
    return list(groups.values())


def _parse_matrix_transcription(text: str) -> list[list[list[str]]]:
    """Return every matrix written as nested brackets or a LaTeX matrix environment."""
    matrices: list[list[list[str]]] = []
    latex = re.compile(
        r"\\begin\{(?:bmatrix|pmatrix|matrix|array|vmatrix)\}(?:\{[^{}]*\})?(.*?)\\end\{(?:bmatrix|pmatrix|matrix|array|vmatrix)\}",
        re.DOTALL,
    )
    for match in latex.finditer(text):
        body = match.group(1).replace(r"\hline", "")
        rows = [row for row in re.split(r"\\\\", body) if row.strip()]
        matrices.append([[cell.strip() for cell in row.split("&")] for row in rows])
    if matrices:
        return matrices
    nested = re.compile(r"\[\s*(\[[^\[\]]*\](?:\s*,\s*\[[^\[\]]*\])*)\s*\]")
    for match in nested.finditer(text):
        rows = re.findall(r"\[([^\[\]]*)\]", match.group(1))
        matrices.append([[cell.strip() for cell in row.split(",")] for row in rows])
    return matrices


def _map_single_matrix_handwriting(value: Any, ctx: HandwritingCheckContext) -> dict[str, str] | None:
    """Map one written matrix onto its cells without requiring (1), (2) labels."""
    if not str(ctx.problem_type_id or "").startswith(("m4a_u09_", "m4a_u10_")):
        return None
    groups = _matrix_cell_groups(ctx)
    if len(groups) != 1:
        return None
    cells = groups[0]
    contract = ctx.answer_contract if isinstance(ctx.answer_contract, dict) else {}
    parts = [p for p in contract.get("parts") or [] if isinstance(p, dict)]
    if len(parts) != len(cells):
        # Other answer fields need their own labels; do not guess them.
        return None
    try:
        rows = int(cells[0].get("matrix_rows"))
        cols = int(cells[0].get("matrix_cols"))
    except (TypeError, ValueError):
        return None
    if rows * cols != len(cells):
        return None

    matrix: list[list[Any]] | None = None
    if isinstance(value, (list, tuple)) and value and all(isinstance(row, (list, tuple)) for row in value):
        matrix = [list(row) for row in value]
    elif isinstance(value, dict):
        keys = [str(cell.get("key") or "") for cell in cells]
        if all(key in value for key in keys):
            return {key: _clean_text(value[key]) for key in keys}
        return None
    else:
        found = _parse_matrix_transcription(_clean_text(value))
        if len(found) == 1:
            matrix = found[0]
        elif len(found) > 1:
            # Several matrices can be intermediate calculations. Only the last
            # one is a candidate final answer when it has the required shape.
            matrix = found[-1]
    if matrix is None:
        return None
    if len(matrix) != rows or any(len(row) != cols for row in matrix):
        return {str(cell.get("key")): "" for cell in cells}
    by_position = {(int(cell["matrix_row"]), int(cell["matrix_col"])): str(cell["key"]) for cell in cells}
    mapped = {}
    for r, row in enumerate(matrix, start=1):
        for c, cell_value in enumerate(row, start=1):
            mapped[by_position[(r, c)]] = _clean_text(cell_value)
    return mapped


_SCALING_SQUARE_KEYS = (
    "Pp_x", "Pp_y", "Qp_x", "Qp_y", "Rp_x", "Rp_y", "Sp_x", "Sp_y", "area",
)
_SCALING_PRIME = r"(?:'\s*|′|’|＇|\\prime|\^\s*\{\s*\\prime\s*\}|\^\s*\\prime)"
_SCALING_NUMBER = (
    r"(?:[+-]?\s*\\(?:d|t)?frac\s*\{\s*[+-]?\d+\s*\}\s*\{\s*[+-]?\d+\s*\}"
    r"|[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:\s*/\s*[+-]?\d+)?"
    r"|[A-Za-z]+)"
)
_SCALING_POINT = re.compile(
    rf"(?<![A-Za-z\\])(?P<name>[PQRS])\s*{_SCALING_PRIME}"
    rf"(?:\s*_?\s*\{{\s*(?P<axis_braced>[xy])\s*\}}|\s*_\s*(?P<axis>[xy])|"
    rf"\s*的\s*(?P<axis_zh>[xy])\s*(?:坐標|座標))?"
    rf"\s*(?P<assign>=|＝|:|：|為|是)?"
)
_SCALING_AREA = re.compile(
    r"(?:四邊形\s*(?:[PQRS]\s*" + _SCALING_PRIME + r"\s*){4}\s*的\s*)?"
    r"(?P<label>面積|(?<![A-Za-z])area(?![A-Za-z]))"
    r"\s*(?P<assign>=|＝|:|：|為|是)?",
    re.IGNORECASE,
)
_SCALING_PAIR = re.compile(
    rf"^\s*(?:\\left)?\s*[（(]\s*(?P<x>{_SCALING_NUMBER})\s*[,，]\s*"
    rf"(?P<y>{_SCALING_NUMBER})\s*(?:\\right)?\s*[）)]"
)
_SCALING_SCALAR = re.compile(rf"^\s*(?P<value>{_SCALING_NUMBER})(?![\d.])")
_SCALING_SECTION = re.compile(r"[（(]\s*[12]\s*[）)]")


def _is_scaling_square_handwriting(ctx: HandwritingCheckContext) -> bool:
    return (
        str(ctx.problem_type_id or "") == "m4a_u10_scaling_square_vertices_and_area"
        and tuple(_multi_part_keys(ctx)) == _SCALING_SQUARE_KEYS
    )


def _scaling_square_text(value: Any) -> str:
    if isinstance(value, dict):
        lines = []
        for key, item in value.items():
            if isinstance(item, (dict, list, tuple)):
                # Nested groups such as {"(1)": {"P'": "(9, 27)", ...}, "(2)": "972"}
                # keep the labels inside the group.
                lines.append(f"{key}\n{_scaling_square_text(item)}")
            else:
                lines.append(f"{key} = {item}")
        return "\n".join(lines)
    if isinstance(value, (list, tuple)):
        return "\n".join(_scaling_square_text(item) for item in value)
    text = str(value or "")
    text = text.translate(str.maketrans({
        "０": "0", "１": "1", "２": "2", "３": "3", "４": "4",
        "５": "5", "６": "6", "７": "7", "８": "8", "９": "9",
        "−": "-", "－": "-", "＋": "+",
    }))
    text = re.sub(r"\\text\s*\{\s*([^{}]*)\s*\}", r"\1", text)
    text = re.sub(r"\\(?:left|right|,|;|!|quad|qquad)", " ", text)
    # LaTeX line breaks and alignment markers are layout, as in
    # "(1)\ P'=(6, 2)", "S' = (16, -2)\\  (2)" and "P' &= (16, 2)".
    text = re.sub(r"\\begin\s*\{(?:aligned|align\*?|array|gather\*?)\}(?:\s*\{[^{}]*\})?", " ", text)
    text = re.sub(r"\\end\s*\{(?:aligned|align\*?|array|gather\*?)\}", " ", text)
    text = text.replace("\\\\", "\n")
    text = re.sub(r"\\(?=\s)", " ", text)
    text = re.sub(r"&(?=\s*(?:=|＝))", " ", text)
    text = text.replace(r"\(", " ").replace(r"\)", " ").replace(r"\[", " ").replace(r"\]", " ")
    text = text.replace("$", " ")
    return text


def _scaling_square_value_key(value: str) -> str:
    return re.sub(r"\s+", "", value).lstrip("+")


def _map_scaling_square_handwriting(value: Any) -> tuple[dict[str, str], str]:
    """Map labelled P′, Q′, R′, S′ coordinates and the area onto nine fields.

    Returns the mapping and a status: complete, incomplete, or ambiguous.
    Values come only from the transcription. Conflicting or unreadable labels
    leave their fields blank so they are not graded.
    """
    keys = list(_SCALING_SQUARE_KEYS)
    mapped = {key: "" for key in keys}
    if isinstance(value, dict) and set(map(str, value)) <= set(keys) and value:
        seen_conflict = False
        for key, item in value.items():
            text = _scaling_square_text(item).strip()
            scalar = _SCALING_SCALAR.match(text)
            if scalar and scalar.end() == len(text):
                mapped[str(key)] = scalar.group("value").replace(" ", "")
            elif text:
                seen_conflict = True
        if seen_conflict:
            return {key: "" for key in keys}, "ambiguous"
        if all(mapped.values()):
            return mapped, "complete"
        return mapped, "incomplete"

    text = _scaling_square_text(value)
    if not text.strip():
        return mapped, "incomplete"

    found: dict[str, list[str]] = {key: [] for key in keys}
    consumed: list[tuple[int, int]] = []
    ambiguous = False

    area_matches = list(_SCALING_AREA.finditer(text))
    area_spans = [(match.start(), match.end()) for match in area_matches]

    def inside_area_label(position: int) -> bool:
        return any(start <= position < end for start, end in area_spans)

    events: list[tuple[int, int, str, Any]] = []
    for match in _SCALING_POINT.finditer(text):
        if inside_area_label(match.start()):
            continue
        events.append((match.start(), match.end(), "point", match))
    for match in area_matches:
        events.append((match.start(), match.end(), "area", match))

    # Subquestion (2) is the area question in this contract. A scalar written
    # directly after "(2)" identifies the area even when the word 面積 is absent.
    section_number = (
        r"(?:[+-]?\s*\\(?:d|t)?frac\s*\{\s*[+-]?\d+\s*\}\s*\{\s*[+-]?\d+\s*\}"
        r"|[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:\s*/\s*[+-]?\d+)?)"
    )
    section_area = re.compile(
        rf"[（(]\s*2\s*[）)]\s*(?:=|＝|:|：|為|是)?\s*(?P<value>{section_number})(?![\d.])"
    )
    for match in section_area.finditer(text):
        if any(start <= match.start("value") < end for start, end in area_spans):
            continue
        prefix = text[match.start():match.start("value")]
        if re.search(r"面積|(?<![A-Za-z])area(?![A-Za-z])", prefix, re.IGNORECASE):
            continue
        events.append((match.start(), match.end(), "section_area", match))
    events.sort(key=lambda item: item[0])

    for index, (start, end, kind, match) in enumerate(events):
        next_start = events[index + 1][0] if index + 1 < len(events) else len(text)
        segment = text[end:next_start]
        section = _SCALING_SECTION.search(segment)
        if section:
            segment = segment[:section.start()]
        segment_end = end + len(segment)
        if kind == "section_area":
            tail = text[end:next_start]
            next_section = _SCALING_SECTION.search(tail)
            if next_section:
                tail = tail[:next_section.start()]
            if tail.strip(" \t\r\n,，;；。."):
                ambiguous = True
            found["area"].append(match.group("value").replace(" ", ""))
            consumed.append((start, end))
            continue
        if not match.group("assign"):
            # A label without an assignment does not identify a written value.
            if kind == "point" and re.match(r"\s*(?:\\left)?\s*[（(]", segment):
                pass
            else:
                ambiguous = True
                consumed.append((start, segment_end))
                continue
        if kind == "area":
            scalar = _SCALING_SCALAR.match(segment)
            if not scalar:
                ambiguous = True
                consumed.append((start, segment_end))
                continue
            tail = segment[scalar.end():]
            if tail.strip(" \t\r\n,，;；。."):
                ambiguous = True
            found["area"].append(scalar.group("value").replace(" ", ""))
            consumed.append((start, end + scalar.end()))
            continue

        axis = match.group("axis_braced") or match.group("axis") or match.group("axis_zh")
        prefix = match.group("name") + "p"
        if axis:
            scalar = _SCALING_SCALAR.match(segment)
            if not scalar:
                ambiguous = True
                consumed.append((start, segment_end))
                continue
            if segment[scalar.end():].strip(" \t\r\n,，;；。."):
                ambiguous = True
            found[f"{prefix}_{axis}"].append(scalar.group("value").replace(" ", ""))
            consumed.append((start, end + scalar.end()))
            continue
        pair = _SCALING_PAIR.match(segment)
        if not pair:
            ambiguous = True
            consumed.append((start, segment_end))
            continue
        if segment[pair.end():].strip(" \t\r\n,，;；。."):
            ambiguous = True
        found[f"{prefix}_x"].append(pair.group("x").replace(" ", ""))
        found[f"{prefix}_y"].append(pair.group("y").replace(" ", ""))
        consumed.append((start, end + pair.end()))

    # Point names without a prime can refer to the original vertices.
    bare = re.compile(r"(?<![A-Za-z\\'])\b[PQRS]\b(?!\s*(?:'|′|’|＇|\\prime|\^))")
    for match in bare.finditer(text):
        if inside_area_label(match.start()):
            continue
        if any(start <= match.start() < end for start, end in consumed):
            continue
        following = text[match.end():match.end() + 12]
        if re.match(r"\s*(?:=|＝|:|：)", following):
            ambiguous = True

    other_point = re.compile(rf"(?<![A-Za-z\\])[A-OTto-z]\s*{_SCALING_PRIME}\s*(?:=|＝)")
    if other_point.search(text):
        ambiguous = True

    for key, values in found.items():
        distinct = {_scaling_square_value_key(item) for item in values}
        if len(distinct) > 1:
            ambiguous = True
            continue
        if values:
            mapped[key] = values[0]

    if ambiguous:
        return {key: "" for key in keys}, "ambiguous"
    if all(mapped[key] for key in keys):
        return mapped, "complete"
    return mapped, "incomplete"


def _elective_a1_u01_handwriting_text(value: Any, keys: list[str] | None = None) -> str:
    keys = keys or []
    if isinstance(value, dict):
        if set(map(str, value)) & set(keys):
            return "\n".join(str(item) for item in value.values())
        return "\n".join(f"{key} {item}" for key, item in value.items())
    if isinstance(value, (list, tuple)):
        return "\n".join(str(item) for item in value)
    text = _clean_text(value)
    if text.startswith("{") and text.endswith("}"):
        pairs = re.findall(r'"((?:[^"\\]|\\.)*)"\s*:\s*"((?:[^"\\]|\\.)*)"', text)
        if pairs:
            if {key for key, _ in pairs} & set(keys):
                return "\n".join(item.replace(chr(92) * 2, chr(92)) for _, item in pairs)
            return "\n".join(f"{key} {item.replace(chr(92) * 2, chr(92))}" for key, item in pairs)
    return text


def _elective_a1_u01_plain(text: str) -> str:
    text = text.translate(_OCR_NUMBER_WIDTH).replace("（", "(").replace("）", ")")
    text = text.replace("\\left", "").replace("\\right", "")
    text = text.replace("\\(", " ").replace("\\)", " ").replace("$", "")
    text = text.replace("−", "-").replace("＝", "=")
    text = re.sub(r"\\lim(?![A-Za-z])", "lim", text)
    text = re.sub(r"(\\infty|∞)(?=[A-Za-z])", lambda match: match.group(1) + " ", text)
    text = re.sub(r"\\(?:limits|displaystyle|mathop)\b", "", text)
    text = re.sub(r"([A-Za-z])_\s*\{\s*([^{}]+?)\s*\}", r"\1_\2", text)
    text = re.sub(r"\\n", "\n", text)
    return text


_ELECTIVE_SYMBOL_LABEL = re.compile(
    r"(?P<lim>lim(?:\s*_?\s*\{?\s*n\s*(?:\\to|→|->)\s*(?:\\infty|∞)\s*\}?)?\s*)?"
    r"(?P<name>[SsaAdD])\s*_?\s*(?P<index>[0-9]+|n)(?![0-9A-Za-z])"
    r"|(?P<sum>總和|總數量)"
)


def _elective_a1_u01_symbol_key(match: re.Match, keys: list[str]) -> str | None:
    if match.group("sum"):
        return "sum" if "sum" in keys else None
    name = match.group("name").lower()
    index = match.group("index")
    if match.group("lim"):
        return "limit" if "limit" in keys else None
    candidate = f"{name}{index}"
    return candidate if candidate in keys else None


def _elective_a1_u01_assignments(text: str, keys: list[str]) -> dict[str, str] | None:
    """Read answers written as S_1 = ..., a_n = ..., or lim S_n = ..."""
    labels = []
    for match in _ELECTIVE_SYMBOL_LABEL.finditer(text):
        tail = text[match.end():]
        equals = re.match(r"\s*(?:=|:|：)", tail)
        if not equals:
            continue
        key = _elective_a1_u01_symbol_key(match, keys)
        if key is None:
            continue
        labels.append((match.start(), match.end() + equals.end(), key))
    if not labels:
        return None
    found: dict[str, list[str]] = {}
    for index, (_start, value_start, key) in enumerate(labels):
        end = labels[index + 1][0] if index + 1 < len(labels) else len(text)
        value = text[value_start:end]
        value = re.split(r"[\n;；]", value)[0]
        value = re.sub(r"(?:\\[,;:!]|[,，、])+\s*$", "", value.strip()).strip(" ,，、")
        value = re.sub(r"(?:\\[,;:!])+\s*$", "", value).strip()
        value = re.sub(r"^\s*\\\(|\\\)\s*$", "", value).strip()
        if value:
            found.setdefault(key, []).append(value)
    mapped = dict.fromkeys(keys, "")
    for key, values in found.items():
        distinct = {re.sub(r"\s+", "", value) for value in values}
        if len(distinct) == 1:
            mapped[key] = values[-1]
    return mapped


def _elective_a1_u01_grouped(text: str) -> list[tuple[int, str]]:
    marks = list(re.finditer(r"\(\s*([1-9])\s*\)", text))
    if not marks:
        return []
    return [
        (int(mark[1]), text[mark.end():marks[index + 1].start() if index + 1 < len(marks) else len(text)])
        for index, mark in enumerate(marks)
    ]


def _series_area_handwriting(value, keys):
    """Extract explicit final assignments; S means total only for this rubric.
    Never infer a missing value from the expected answer.
    """
    from core.checkers.math_input_normalization import latex_to_plain
    from core.domain.promoted.elective_a1_u01_sequence_limits.candidates.checkers import equivalent
    aliases = {"a2":"a2","a3":"a3","an":"an","s":"sum","sum":"sum","總和":"sum",
               "面積總和":"sum","黑色三角形面積的總和":"sum"}
    trans = str.maketrans("₂₃ₙ","23n")
    def key_of(label):
        return aliases.get(re.sub(r"[\s_{}\\()]","",str(label).translate(trans)).lower())
    def last(expr):
        text = "" if expr is None else str(expr).strip()
        # Preserve the final term of an explicitly labelled equality chain.
        text = text.rsplit("=",1)[-1].strip(" ,，、。;；")
        return text
    found = {k:[] for k in keys}
    def put(k,v):
        if k in found and v is not None:
            expr=last(v)
            if expr: found[k].append(expr)
    if isinstance(value,dict):
        for label,v in value.items():
            if isinstance(v,(str,int,float)) and not isinstance(v,bool):
                put(key_of(label),v)
        if not any(found.values()):
            return None
    else:
        if isinstance(value,(list,tuple)):
            if len(value)==len(keys):
                for key,v in zip(keys,value):
                    put(key,v)
            else:
                return None
        else:
            text=_elective_a1_u01_plain(_elective_a1_u01_handwriting_text(value,keys)).translate(trans)
            label=re.compile(r"(?<![A-Za-z0-9_])(?P<label>[aA]\s*_?\s*(?:2|3|n)|[Ss](?![A-Za-z0-9_])|黑色三角形面積的總和|面積總和|總和)\s*[=:：]")
            marks=list(label.finditer(text))
            for i,m in enumerate(marks):
                segment=text[m.end():marks[i+1].start() if i+1<len(marks) else len(text)]
                segment=re.split(r"[\n;；]|[①②③④⑤⑥⑦⑧⑨⑩]",segment)[0]
                segment=re.sub(r"\s*\([1-4]\)\s*$","",segment)
                put(key_of(m["label"]),segment)
            if not marks:
                return None
    result=dict.fromkeys(keys,"")
    for key,values in found.items():
        if values:
            first=latex_to_plain(values[0])
            # Repeated equivalent assignments are not conflicting OCR.
            if all(latex_to_plain(v)==first or equivalent(latex_to_plain(v),first) for v in values):
                result[key]=values[-1]
    return result


def _elective_a1_u01_handwriting(value: Any, keys: list[str], ctx: HandwritingCheckContext) -> dict[str, str] | None:
    contract = ctx.answer_contract if isinstance(ctx.answer_contract, dict) else {}
    elective = (
        str(ctx.problem_type_id or "").startswith("elective_a1_u01_")
        or contract.get("checker_key") in {"elective_a1_u01_source_contract", "elective_a1_u01_verified_answer_checker"}
        or ctx.checker in {"elective_a1_u01_source_contract", "elective_a1_u01_verified_answer_checker"}
    )
    if not elective or not keys:
        return None
    if keys == ["a2", "a3", "an", "sum"]:
        mapped = _series_area_handwriting(_coerce_multipart_ocr_value(value), keys)
        if mapped is not None:
            return mapped
    if isinstance(value, dict) and set(map(str, value)) & set(keys) and keys != ["solution_1", "solution_2"]:
        return None
    text = _elective_a1_u01_plain(_elective_a1_u01_handwriting_text(value, keys))
    if not text.strip():
        return None
    parts = [part for part in (ctx.answer_contract or {}).get("parts") or [] if isinstance(part, dict)]
    checkers = {str(part.get("key")): str(part.get("checker") or "") for part in parts}

    if any(key.endswith("_status") for key in keys):
        groups = _elective_a1_u01_grouped(text)
        if not groups:
            return None
        mapped = dict.fromkeys(keys, "")
        for number, segment in groups:
            status_key, limit_key = f"p{number}_status", f"p{number}_limit"
            if status_key not in keys:
                continue
            statuses = re.findall(r"收斂|收敛|發散|发散", segment)
            if len(set(statuses)) == 1:
                mapped[status_key] = {"收敛": "收斂", "发散": "發散"}.get(statuses[0], statuses[0])
            if limit_key in keys:
                if "不存在" in segment:
                    mapped[limit_key] = "不存在"
                else:
                    remainder = re.sub(r"收斂|收敛|發散|发散", " ", segment)
                    remainder = re.sub(r"lim\s*_?\s*\{?[^{}=]*\}?", " ", remainder)
                    remainder = re.sub(r"(?:極限|极限|和|數列|数列|級數|级数)\s*(?:為|为|是)?", " ", remainder)
                    pieces = [piece.strip(" ,，、。.:：=") for piece in re.split(r"[,，、;；\n]", remainder)]
                    pieces = [piece for piece in pieces if piece]
                    equals = [piece for piece in pieces if "=" in piece]
                    if equals:
                        pieces = [equals[-1].rsplit("=", 1)[1].strip()]
                    if len(pieces) == 1 and pieces[0]:
                        mapped[limit_key] = pieces[0]
        return mapped

    if any(key.endswith("_expansion") for key in keys):
        groups = _elective_a1_u01_grouped(text)
        if not groups:
            return None
        mapped = dict.fromkeys(keys, "")
        for number, segment in groups:
            expansion_key, value_key = f"p{number}_expansion", f"p{number}_value"
            segment = segment.strip(" \n,，;；")
            if "=" not in segment:
                if expansion_key in keys and "+" in segment:
                    mapped[expansion_key] = segment
                continue
            left, right = segment.split("=", 1)
            if expansion_key in keys:
                mapped[expansion_key] = left.strip(" ,，;；")
            if value_key in keys:
                mapped[value_key] = re.split(r"[\n;；]", right)[0].strip(" ,，;；")
        return mapped

    if keys == ["solution_1", "solution_2"]:
        body = re.sub(r"(?:其中一解|另一解|兩解|两个解|兩個解|解)\s*[:：=]?", " ", text)
        pieces = [piece.strip(" .。") for piece in re.split(r"[,，;；\n]|或", body) if piece.strip(" .。")]
        if len(pieces) == 2:
            return {"solution_1": pieces[0], "solution_2": pieces[1]}
        return None

    symbol_keys = [key for key in keys if re.fullmatch(r"[sad](?:[0-9]+|n)|sum|limit", key)]
    if symbol_keys:
        return _elective_a1_u01_assignments(text, keys)

    if len(keys) == 1 and checkers.get(keys[0]) in {"number", "fraction", "quantity", "expression"}:
        equals = list(re.finditer(r"=", text))
        if equals and re.match(r"\s*(?:lim|極限|和|總數量|答案)", text):
            value_text = re.split(r"[\n;；]", text[equals[-1].end():])[0].strip(" ,，。")
            if value_text:
                return {keys[0]: value_text}
    return None


_U02_LABELS = {
    "domain": r"定義域|定义域",
    "range": r"值域",
    "right": r"右極限|右极限",
    "left": r"左極限|左极限",
    "exists": r"是否存在|存在性|反函數(?:是否)?存在|反函数(?:是否)?存在",
    "inverse": r"反函數|反函数",
    "a": r"(?<![A-Za-z])a",
    "b": r"(?<![A-Za-z])b",
    "f": r"(?<![A-Za-z])f\s*\(\s*x\s*\)",
    "limit": r"極限|极限|lim",
}


_U03_LABELS = {
    "left": r"左導數|左导数|左極限|左极限",
    "right": r"右導數|右导数|右極限|右极限",
    "exists": r"導數是否存在|导数是否存在|是否存在",
    "differentiable": r"是否可微分|是否可微",
    "value": r"導數的值|f\s*'\s*\(",
    "d1": r"f\s*'\s*\(\s*x\s*\)|一階",
    "d2": r"f\s*''\s*\(\s*x\s*\)|二階",
    "d3": r"f\s*'''\s*\(\s*x\s*\)|三階",
    "d4": r"f\s*\^?\s*\(?\s*\{\s*\(?\s*4|四階",
    "a0": r"a_?\s*\{?\s*0\s*\}?|a₀",
    "a1": r"a_?\s*\{?\s*1\s*\}?|a₁",
    "a2": r"a_?\s*\{?\s*2\s*\}?|a₂",
    "a3": r"a_?\s*\{?\s*3\s*\}?|a₃",
    "form": r"展開式|展开式",
    "a": r"(?<![A-Za-z_])a(?![A-Za-z_0-9])",
    "b": r"(?<![A-Za-z_])b(?![A-Za-z_0-9])",
    "p2_speed": r"瞬時速度|瞬时速度",
    "p2_acceleration": r"瞬時加速度|瞬时加速度",
    "speed": r"瞬時速度|瞬时速度",
    "acceleration": r"瞬時加速度|瞬时加速度",
    "p3_exact": r"精確值(?!與|与)|精确值(?!与)",
    "p3_difference": r"相差|差(?=[為为是:：=\s])",
}


def _elective_a1_u03_handwriting(value: Any, keys: list[str], ctx: HandwritingCheckContext) -> dict[str, str] | None:
    """Map numbered or labelled handwriting onto elective A upper unit 3 fields.

    Line equations keep their equality sign, because the equation itself is the answer.
    """
    contract = ctx.answer_contract if isinstance(ctx.answer_contract, dict) else {}
    elective = (
        str(ctx.problem_type_id or "").startswith("elective_a1_u03_")
        or contract.get("checker_key") in {"elective_a1_u03_source_contract", "elective_a1_u03_verified_answer_checker"}
        or ctx.checker in {"elective_a1_u03_source_contract", "elective_a1_u03_verified_answer_checker"}
    )
    if not elective or not keys:
        return None
    if isinstance(value, str) and value.strip().startswith("{") and value.strip().endswith("}"):
        import json

        try:
            decoded = json.loads(value)
        except ValueError:
            decoded = None
        if isinstance(decoded, dict):
            value = decoded
    parts = [part for part in contract.get("parts") or [] if isinstance(part, dict)]
    checkers = {str(part.get("key")): str(part.get("checker") or "") for part in parts}
    scored = [str(part.get("key")) for part in parts if part.get("scored", True)]
    if scored:
        keys = [key for key in keys if key in scored] or keys
    if isinstance(value, dict) and set(map(str, value)) & set(keys):
        # Field names identify the answers; keep each value, including a leading "y=".
        return {
            key: "" if value.get(key) is None else str(value.get(key)).strip()
            for key in keys
        }
    text = _elective_a1_u01_plain(_elective_a1_u01_handwriting_text(value, keys))
    if not text.strip():
        return None
    mapped = dict.fromkeys(keys, "")

    def clean(segment: str, key: str) -> str:
        segment = re.split(r"[\n;；]", segment.strip())[0]
        segment = segment.strip(" ,，、。.:：")
        if checkers.get(key) in {"line", "lines"}:
            segment = re.sub(r"^(?:切線(?:方程式)?|直線\s*L|L|方程式)\s*[:：為是]\s*", "", segment)
            return segment.strip(" ,，、。")
        if "=" in segment and checkers.get(key) not in {"points"}:
            segment = segment.rsplit("=", 1)[1].strip()
        return segment.strip(" ,，、。")

    labelled = False
    for key in keys:
        label = _U03_LABELS.get(key)
        if not label:
            continue
        match = re.search(r"(?:%s)\s*(?:為|为|是|[:：=])?\s*([^\n;；]+)" % label, text)
        if match:
            mapped[key] = clean(match.group(1), key)
            labelled = True
    if "p3_exact" in keys and "p3_difference" in keys:
        exact = re.search(r"(?:精確值|精确值)(?!\s*(?:與|与))\s*(?:為|为|是|[:：=])?\s*([-+]?\d+(?:\.\d+)?)", text)
        difference = re.search(r"(?:相差|差)\s*(?:為|为|是|[:：=])?\s*([-+]?\d+(?:\.\d+)?)", text)
        if exact:
            mapped["p3_exact"] = exact.group(1)
            labelled = True
        if difference:
            mapped["p3_difference"] = difference.group(1)
            labelled = True
    if "exists" in keys and not mapped["exists"]:
        if re.search(r"不存在", text):
            mapped["exists"] = "不存在"
            labelled = True
    if "differentiable" in keys and not mapped["differentiable"]:
        if re.search(r"不可微", text):
            mapped["differentiable"] = "不可微分"
            labelled = True
        elif re.search(r"(?<!不)可微", text):
            mapped["differentiable"] = "可微分"
            labelled = True

    groups = _elective_a1_u01_grouped(text)
    if groups:
        by_number: dict[int, list[str]] = {}
        for key in keys:
            match = re.match(r"p(\d+)(?:_[a-z]+)?$", key)
            if match:
                by_number.setdefault(int(match.group(1)), []).append(key)
        if by_number:
            for number, segment in groups:
                targets = by_number.get(number, [])
                if len(targets) == 1 and not mapped[targets[0]]:
                    mapped[targets[0]] = clean(segment, targets[0])
                elif len(targets) > 1 and set(targets) == {"p3_exact", "p3_difference"}:
                    numbers = re.findall(r"[-+]?\d+(?:\.\d+)?", segment)
                    if not mapped["p3_exact"] and not mapped["p3_difference"] and len(numbers) == 2:
                        mapped["p3_exact"], mapped["p3_difference"] = numbers
                elif len(targets) == 2 and set(targets) == {"p2_speed", "p2_acceleration"}:
                    pieces = [piece for piece in re.split(r"[，,、]", segment) if piece.strip()]
                    if len(pieces) == 2 and not mapped["p2_speed"] and not mapped["p2_acceleration"]:
                        mapped["p2_speed"] = clean(pieces[0], "p2_speed")
                        mapped["p2_acceleration"] = clean(pieces[1], "p2_acceleration")
            if any(mapped.values()):
                return mapped
    if labelled and any(mapped.values()):
        return mapped
    if len(keys) == 1:
        value_text = clean(text, keys[0])
        if value_text:
            return {keys[0]: value_text}
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) == len(keys):
        return {key: clean(line, key) for key, line in zip(keys, lines)}
    return mapped if any(mapped.values()) else None



def _elective_a2_u01_handwriting(value: Any, keys: list[str], ctx: HandwritingCheckContext) -> dict[str, str] | None:
    """Map only explicitly observed probability-table headings and moment labels.
    Never infer a missing cell or borrow an answer from the expected solution.
    """
    import json
    if not str(ctx.problem_type_id or "").startswith(("elective_a2_u01_", "elective_a2_u02_", "elective_a2_u03_", "elective_a2_u04_", "elective_a2_u05_", "elective_a2_u06_", "elective_a2_u07_")) or not keys:
        return None
    if isinstance(value, str) and value.strip().startswith("{"):
        try:
            decoded = json.loads(value)
            if isinstance(decoded, dict):
                value = decoded
        except (TypeError, ValueError):
            pass
    if isinstance(value, dict) and set(map(str, value)) & set(keys):
        return {key: "" if value.get(key) is None else str(value[key]).strip() for key in keys}
    text = _elective_a1_u01_plain(_elective_a1_u01_handwriting_text(value, keys))
    text = text.replace(r"\sigma", "sigma").replace("σ", "sigma")
    text = text.replace(r"\leq", "<=").replace(r"\geq", ">=").replace("≤", "<=").replace("≥", ">=")
    text = re.sub(r"\\(?:operatorname|mathrm|text)\{(Var|E|P|sigma)\}", r"\1", text)
    text = text.replace("：", ":").replace("，", ",").replace("；", ";")
    mapped = dict.fromkeys(keys, "")
    def trim(v: str) -> str:
        return v.strip(" \t\r\n,;。")
    def assign(key, answer):
        if key in mapped and not mapped[key]:
            mapped[key] = trim(answer)
    # U4 rectangular-to-polar OCR may combine two explicitly numbered
    # answers on one line. Preserve the observed r and theta independently.
    if str(ctx.problem_type_id or "").startswith("elective_a2_u04_") and all(re.fullmatch(r"p\d+(?:r|theta)", k) for k in keys):
        numbered = re.sub(r"\\theta\b|\u03b8", "theta", text)
        hits = list(re.finditer(r"\(\s*(\d+)\s*\)", numbered))
        nums = [h.group(1) for h in hits]
        if hits and len(nums) == len(set(nums)):
            for i, hit in enumerate(hits):
                part = numbered[hit.end():hits[i+1].start() if i+1<len(hits) else len(numbered)]
                for label in ("r", "theta"):
                    matches = list(re.finditer(r"(?i)(?<![a-z])"+label+r"\s*[:=]\s*([^,;\n]+)",part))
                    if len(matches)==1:
                        assign("p"+hit.group(1)+label,matches[0][1])
            if any(mapped.values()):
                return mapped
    # U5: each explicit V/F/L label belongs to its numbered parabola.
    # Preserve tuple commas and the directrix equality; never fill an omitted label.
    if str(ctx.problem_type_id or "").startswith("elective_a2_u05_") and all(re.fullmatch(r"p\d+[vfl]",k) for k in keys):
        chunks=list(re.finditer(r"(?:^|[;\n,]\s*)\(\s*(\d+)\s*\)",text))
        nrs=[m.group(1) for m in chunks]
        observed=[]
        if chunks and len(nrs)==len(set(nrs)):
            observed=[(m.group(1),text[m.end():chunks[i+1].start() if i+1<len(chunks) else len(text)]) for i,m in enumerate(chunks)]
        elif not chunks and all(k.startswith("p1") for k in keys):
            observed=[("1",text)]
        for nr,segment in observed:
            labels=list(re.finditer(r"(?i)(?<![A-Za-z])(?P<tag>V|F|L|頂點|焦點|準線(?:方程式)?)\s*[:=]\s*",segment))
            names={"v":"v","f":"f","l":"l","頂點":"v","焦點":"f","準線":"l","準線方程式":"l"}
            kinds=[names[h["tag"].lower()] for h in labels]
            for i,h in enumerate(labels):
                kind=kinds[i]
                if kinds.count(kind)!=1:continue
                end=labels[i+1].start() if i+1<len(labels) else len(segment)
                raw=trim(segment[h.end():end])
                if kind=="l" and raw.count("=")!=1:continue
                assign("p"+nr+kind,raw)
        if any(mapped.values()):
            return mapped
    # U6: multi-part ellipse coordinates and orbital quantities must retain
    # their explicit labels; no positional guessing from a later subpart.
    if str(ctx.problem_type_id or "").startswith("elective_a2_u06_"):
        chunks=list(re.finditer(r"(?:^|[;\n,]\s*)\(\s*(\d+)\s*\)",text))
        nrs=[m.group(1) for m in chunks]
        numbered={}
        if chunks and len(nrs)==len(set(nrs)):
            numbered={m.group(1):trim(text[m.end():chunks[i+1].start() if i+1<len(chunks) else len(text)]) for i,m in enumerate(chunks)}
        if all(re.fullmatch(r"p\d+[xy]",k) for k in keys):
            if not chunks and all(k.startswith("p1") for k in keys):numbered={"1":text}
            for nr,seg in numbered.items():
                labs=list(re.finditer(r"(?i)(?<![A-Za-z])([xy])\s*=\s*",seg))
                axes=[h[1].lower() for h in labs]
                for i,h in enumerate(labs):
                    if axes.count(axes[i])!=1:continue
                    end=labs[i+1].start() if i+1<len(labs) else len(seg)
                    assign("p"+nr+axes[i],seg[h.end():end])
            if any(mapped.values()):return mapped
        if set(keys)=={"tan","eq"} and numbered:
            raw=numbered.get("1","")
            match=re.search(r"(?:\\tan|tan)\s*(?:\\theta|theta|θ|t)?\s*=\s*(.+)$",raw,re.I|re.S)
            if match:assign("tan",match[1])
            elif raw and "=" not in raw:assign("tan",raw)
            eq=numbered.get("2","")
            if eq.count("=")==1:assign("eq",eq)
            if any(mapped.values()):return mapped
        if {"major","focus","distance"}<=set(keys) and numbered:
            seg=numbered.get("1","")
            labs=list(re.finditer(r"(長軸長|長軸|焦點距離|焦距|兩焦點(?:之|間)?距離)\s*[:=]\s*",seg))
            for i,h in enumerate(labs):
                end=labs[i+1].start() if i+1<len(labs) else len(seg)
                assign("major" if h[1].startswith("長軸") else "focus",seg[h.end():end])
            if "other" in mapped:assign("other",numbered.get("2",""))
            assign("distance",numbered.get("3" if "other" in mapped else "2",""))
            if any(mapped.values()):return mapped

    # U7: explicitly labelled hyperbola elements and the two different axis
    # directions. Never infer a missing sign, orientation, or coordinate.
    if str(ctx.problem_type_id or "").startswith("elective_a2_u07_"):
        if set(keys) & {"vertices","foci","positive","negative","horizontal","vertical"}:
            labels = {
                "頂點":"vertices","焦點":"foci",
                "正斜率":"positive","負斜率":"negative",
                "水平貫軸":"horizontal","鉛直貫軸":"vertical",
                "垂直貫軸":"vertical",
            }
            hits=list(re.finditer(r"(?:^|[;\n,]\s*)(頂點|焦點|正斜率(?:漸近線)?|負斜率(?:漸近線)?|水平貫軸(?:方程式)?|鉛直貫軸(?:方程式)?|垂直貫軸(?:方程式)?)\s*:?\s*",text))
            kinds=[labels[re.sub(r"(?:漸近線|方程式)$","",h[1])] for h in hits]
            for j,h in enumerate(hits):
                key=kinds[j]
                if kinds.count(key)!=1:continue
                raw=trim(text[h.end():hits[j+1].start() if j+1<len(hits) else len(text)])
                if key in {"positive","negative","horizontal","vertical"} and raw.count("=")!=1:continue
                assign(key,raw)
            if any(mapped.values()):return mapped
    # Lower unit 2: exact discrete rejection region then independently
    # stated decision; the word "不" must never be dropped or guessed.
    lower_u02 = str(ctx.problem_type_id or "").startswith("elective_a2_u02_")
    if lower_u02 and {"region", "decision"} <= set(keys):
        reg = re.search(r"(?:拒絕域|拒绝域|rejection\s*region)\s*(?:為|为|是|[:=])?\s*(.*?)(?=(?:[;\n]|\(\s*2\s*\)|檢定結果|检定结果|不拒絕|不拒绝|拒絕假設|拒绝假设|do not reject|reject the hypothesis)|$)",text,re.I|re.S)
        if reg: assign("region", re.sub(r"^\s*[Xx]\s*=\s*", "", reg[1]))
        # Match only explicit "reject / not reject" decision; reject region
        # itself is not a decision.
        dec = re.search(r"(?:檢定結果|检定结果|\(\s*2\s*\))\s*[:=]?\s*(不拒絕|不拒绝|拒絕|拒绝|do not reject|reject)",text,re.I)
        if not dec:
            dec=re.search(r"(?:^|[;\n,，])\s*(不拒絕|不拒绝|拒絕假設|拒绝假设|do not reject|reject the hypothesis)",text,re.I)
        if dec: assign("decision","不拒絕" if dec[1].lower().startswith(("不","do not")) else "拒絕")
        return mapped
    if lower_u02 and {"prob","mode","p0","p1","p2","p3","p4"} <= set(keys):
        # Galton board table is explicitly ordered from 0 to 4. Accept the
        # probabilities only when a labeled row has exactly five entries.
        ph=re.search(r"(?i)(?<![A-Za-z])P(?:\s*\(\s*X\s*=\s*x\s*\))?\s*[:=]\s*",text)
        if ph:
            after=text[ph.end():];after=re.split(r";|\n|\(\s*3\s*\)",after,maxsplit=1)[0]
            vals=[trim(v) for v in after.split(",") if trim(v)]
            if len(vals)==5:
                for i,v in enumerate(vals):assign(f"p{i}",v)
        pr=re.search(r"(?i)P\s*\(\s*X\s*=\s*\d+\s*\)\s*[:=]\s*([^,;\n]+)",text)
        if pr:assign("prob",pr[1])
        mo=re.search(r"(?:機率最大(?:的格號)?|眾數|mode|\(\s*3\s*\))\s*[:=]?\s*(\d+(?:\s*,\s*\d+)*)",text,re.I)
        if mo:assign("mode",mo[1])
        return mapped
    # Table OCR commonly transcribes two explicitly labelled rows, x and P,
    # followed by numbered probability/expectation. Respect their paired order.
    nx = len([key for key in keys if re.fullmatch(r"x\d+", key)])
    if nx and all(f"p{i}" in keys for i in range(1, nx+1)):
        xhead = re.search(r"(?i)(?<![A-Za-z])x\s*[:=]\s*", text)
        phead = re.search(r"(?i)(?<![A-Za-z])P(?:\s*\(\s*X\s*=\s*x\s*\))?\s*[:=]\s*", text)
        if xhead and phead and xhead.end() <= phead.start():
            xs = [trim(v) for v in text[xhead.end():phead.start()].split(",") if trim(v)]
            stop = re.search(r"(?:[;,\n]\s*)?\(\s*[23]\s*\)|[;,\n]\s*(?=P\s*\(|E\s*\()", text[phead.end():])
            end = phead.end() + stop.start() if stop else len(text)
            ps = [trim(v) for v in text[phead.end():end].split(",") if trim(v)]
            if len(xs) == nx:
                for i, v in enumerate(xs, 1): assign(f"x{i}", v)
            if len(ps) == nx:
                for i, v in enumerate(ps, 1): assign(f"p{i}", v)
        # Alternative explicit indexed notation, no positional guessing.
        for match in re.finditer(r"(?i)(?<![A-Za-z0-9])([xp])\s*_?\s*(\d+)\s*[:=]\s*([^,;\n]+)", text):
            assign(match[1].lower()+match[2], match[3])
        prob = re.search(r"(?i)P\s*\(\s*X\s*(?:<=|>=|<|>)\s*[^)]*\)\s*[:=]\s*([^,;\n]+?)(?=\s*\(\s*3\s*\)|[,;\n]|$)", text)
        if prob: assign("prob", prob[1])
        ex = re.search(r"(?i)E\s*\(\s*X\s*\)\s*[:=]\s*([^,;\n]+)", text)
        if ex: assign("e", ex[1])
        return mapped

    # Match full mathematical labels before splitting so Var(X) never consumes
    # sigma(X)'s value.  At most one explicit observed value per key.
    labels = r"(?i)(?<![A-Za-z])(?P<name>Var|sigma|E)\s*\(\s*(?P<var>[XY])\s*\)\s*[:=]\s*"
    hits=list(re.finditer(labels,text))
    for i,hit in enumerate(hits):
        name=hit["name"].lower();var=hit["var"].lower()
        root={"var":"v","sigma":"s","e":"e"}[name]
        key=root+var if root+var in mapped else root if var=="x" else ""
        end=hits[i+1].start() if i+1<len(hits) else len(text)
        raw=text[hit.end():end]
        # Stop before other explicitly labelled outputs or subpart boundaries.
        raw=re.split(r"[,;\n]\s*(?:[abnk]\s*[:=]|[yY]\s*=)|\(\s*[123]\s*\)",raw,maxsplit=1)[0]
        assign(key,raw)
    if hits:
        if lower_u02 and "choice" in mapped:
            opt=re.search(r"\(\s*1\s*\)\s*(?:選|選項\s*[:=]?)?\s*([①②③④⑤1-5])(?=\s*[,;\n(]|\s*$)",text)
            if opt:assign("choice",str("①②③④⑤".index(opt[1])+1) if opt[1] in "①②③④⑤" else opt[1])
        for match in re.finditer(r"(?i)(?<![A-Za-z])([abnk])\s*[:=]\s*([^,;\n]+)",text):
            assign(match[1].lower(),re.split(r"\(\s*[123]\s*\)",match[2],maxsplit=1)[0])
        relation=re.search(r"(?i)(?<![A-Za-z])Y\s*=\s*([^,;\n]+)",text)
        if relation:assign("rel","y="+re.split(r"\(\s*[123]\s*\)",relation[1],maxsplit=1)[0])
        return mapped
    return None


def _elective_a1_u04_handwriting(value: Any, keys: list[str], ctx: HandwritingCheckContext) -> dict[str, str] | None:
    """Map labelled or line-by-line handwriting onto elective A upper unit 4 fields.

    Interval unions, point lists and relation equations keep their separators and
    equality signs.  The unscored drawing field is ignored.
    """
    contract = ctx.answer_contract if isinstance(ctx.answer_contract, dict) else {}
    elective = (
        str(ctx.problem_type_id or "").startswith(("elective_a1_u04_", "elective_a1_u05_", "elective_a1_u06_", "elective_a2_u01_", "elective_a2_u02_", "elective_a2_u03_", "elective_a2_u04_", "elective_a2_u05_", "elective_a2_u06_", "elective_a2_u07_"))
        or contract.get("checker_key") in {"elective_a1_u04_source_contract", "elective_a1_u04_verified_answer_checker", "elective_a1_u05_source_contract", "elective_a1_u05_verified_answer_checker", "elective_a1_u06_source_contract", "elective_a1_u06_verified_answer_checker", "elective_a2_u01_source_contract", "elective_a2_u01_verified_answer_checker", "elective_a2_u02_source_contract", "elective_a2_u02_verified_answer_checker", "elective_a2_u03_source_contract", "elective_a2_u03_verified_answer_checker", "elective_a2_u04_source_contract", "elective_a2_u04_verified_answer_checker", "elective_a2_u05_source_contract", "elective_a2_u05_verified_answer_checker", "elective_a2_u06_source_contract", "elective_a2_u06_verified_answer_checker", "elective_a2_u07_source_contract", "elective_a2_u07_verified_answer_checker"}
        or ctx.checker in {"elective_a1_u04_source_contract", "elective_a1_u04_verified_answer_checker", "elective_a1_u05_source_contract", "elective_a1_u05_verified_answer_checker", "elective_a1_u06_source_contract", "elective_a1_u06_verified_answer_checker", "elective_a2_u01_source_contract", "elective_a2_u01_verified_answer_checker", "elective_a2_u02_source_contract", "elective_a2_u02_verified_answer_checker", "elective_a2_u03_source_contract", "elective_a2_u03_verified_answer_checker", "elective_a2_u04_source_contract", "elective_a2_u04_verified_answer_checker", "elective_a2_u05_source_contract", "elective_a2_u05_verified_answer_checker", "elective_a2_u06_source_contract", "elective_a2_u06_verified_answer_checker", "elective_a2_u07_source_contract", "elective_a2_u07_verified_answer_checker"}
    )
    if not elective or not keys:
        return None
    if isinstance(value, str) and value.strip().startswith("{") and value.strip().endswith("}"):
        import json

        try:
            decoded = json.loads(value)
        except ValueError:
            decoded = None
        if isinstance(decoded, dict):
            value = decoded
    parts = [part for part in contract.get("parts") or [] if isinstance(part, dict)]
    scored = [str(part.get("key")) for part in parts if part.get("scored", True)]
    if scored:
        keys = [key for key in keys if key in scored] or keys
    if isinstance(value, dict) and set(map(str, value)) & set(keys):
        return {key: "" if value.get(key) is None else str(value.get(key)).strip() for key in keys}
    text = _elective_a1_u01_plain(_elective_a1_u01_handwriting_text(value, keys))
    if not text.strip():
        return None
    labels = {str(part.get("key")): str(part.get("label") or "") for part in parts}
    if str(ctx.problem_type_id or "").startswith(("elective_a1_u06_", "elective_a2_u01_", "elective_a2_u02_", "elective_a2_u03_", "elective_a2_u04_", "elective_a2_u05_", "elective_a2_u06_", "elective_a2_u07_")):
        labels = {key: _elective_a1_u01_plain(label) for key, label in labels.items()}
    checkers = {str(part.get("key")): str(part.get("checker") or "") for part in parts}
    mapped = dict.fromkeys(keys, "")

    def clean(segment: str, key: str) -> str:
        segment = segment.strip().strip(" ,，、。")
        if checkers.get(key) in {"relation", "function"}:
            return segment
        if "=" in segment and checkers.get(key) not in {"range", "set", "interval", "monotone_interval"} and not re.search(r"[<>≤≥]", segment):
            segment = segment.rsplit("=", 1)[1].strip()
        return segment.strip(" ,，、。")

    # U6 Gini exercise: real OCR often returns numbered LaTeX rather
    # than the complete localized labels, e.g. (1)\ 10.4\%, (2)\ k=2.
    # Match unique subquestion numbers, never infer absent values.
    if str(ctx.problem_type_id or "").startswith("elective_a1_u06_") and set(keys) == {"percent", "k", "gini"}:
        numbered = re.sub(r"\\\s", " ", text.replace(r"\\", "\n"))
        matches = list(re.finditer(r"(?:^|[\s,，;；])\s*[\(（]([123])[\)）]", numbered))
        order = [int(m.group(1)) for m in matches]
        if matches and order == sorted(set(order)):
            names = {1: "percent", 2: "k", 3: "gini"}
            for i, match in enumerate(matches):
                end = matches[i+1].start() if i+1 < len(matches) else len(numbered)
                segment = numbered[match.end():end].strip(" \r\n\t,，;；:：")
                key = names[order[i]]
                # OCR may include either the full localized label or only
                # the unique subpart number. Remove an actual known label,
                # not arbitrary text or a guessed answer.
                label_tail = re.sub(r"^\s*[\(（]\d+[\)）]\s*", "", labels.get(key, ""))
                if label_tail and segment.startswith(label_tail):
                    segment = segment[len(label_tail):].lstrip(" \t:：=")
                mapped[key] = clean(segment, key)
            if any(mapped.values()):
                return mapped

    found = False
    ordered_labels = sorted(
        ((key, labels.get(key, "")) for key in keys if labels.get(key)),
        key=lambda item: len(item[1]),
        reverse=True,
    )
    positions = []
    for key, label in ordered_labels:
        for match in re.finditer(re.escape(label), text):
            if any(start <= match.start() < stop for start, stop, _ in positions):
                continue
            positions.append((match.start(), match.end(), key))
    positions.sort()
    for index, (start, stop, key) in enumerate(positions):
        end = positions[index + 1][0] if index + 1 < len(positions) else len(text)
        segment = text[stop:end]
        segment = re.sub(r"^\s*(?:為|为|是|[:：])\s*", "", segment)
        segment = segment.strip().rstrip("\n")
        if segment:
            mapped[key] = clean(segment, key)
            found = True
    if found:
        return mapped
    if len(keys) == 1:
        value_text = clean(text, keys[0])
        return {keys[0]: value_text} if value_text else None
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) == len(keys):
        return {key: clean(line, key) for key, line in zip(keys, lines)}
    return None


def _elective_a1_u02_handwriting(value: Any, keys: list[str], ctx: HandwritingCheckContext) -> dict[str, str] | None:
    """Map numbered or labelled handwriting onto elective A upper unit 2 fields."""
    contract = ctx.answer_contract if isinstance(ctx.answer_contract, dict) else {}
    elective = (
        str(ctx.problem_type_id or "").startswith("elective_a1_u02_")
        or contract.get("checker_key") in {"elective_a1_u02_source_contract", "elective_a1_u02_verified_answer_checker"}
        or ctx.checker in {"elective_a1_u02_source_contract", "elective_a1_u02_verified_answer_checker"}
    )
    if not elective or not keys:
        return None
    if isinstance(value, dict) and set(map(str, value)) & set(keys):
        return None
    text = _elective_a1_u01_plain(_elective_a1_u01_handwriting_text(value, keys))
    text = re.sub(r"\\(?:mathbb|mathrm)\s*\{\s*([RZ])\s*\}", r"\1", text)
    if not text.strip():
        return None
    parts = [part for part in contract.get("parts") or [] if isinstance(part, dict)]
    scored = [str(part.get("key")) for part in parts if part.get("scored", True)]
    if scored:
        keys = [key for key in keys if key in scored] or keys
    mapped = dict.fromkeys(keys, "")

    def clean(segment: str) -> str:
        segment = re.split(r"[\n;；]", segment.strip())[0]
        segment = segment.strip(" ,，、。.:：")
        if "=" in segment and not re.search(r"[<>≤≥]|<=|>=", segment):
            segment = segment.rsplit("=", 1)[1].strip()
        return segment.strip(" ,，、。")

    groups = _elective_a1_u01_grouped(text)
    if groups:
        by_number: dict[int, list[str]] = {}
        for key in keys:
            match = re.match(r"p(\d+)(?:_(expr|domain|range))?$", key)
            if match:
                by_number.setdefault(int(match.group(1)), []).append(key)
        if by_number:
            for number, segment in groups:
                targets = by_number.get(number, [])
                if not targets:
                    continue
                if len(targets) == 1:
                    mapped[targets[0]] = clean(segment)
                    continue
                expr_key = next((key for key in targets if key.endswith("_expr")), None)
                domain_key = next((key for key in targets if key.endswith("_domain")), None)
                range_key = next((key for key in targets if key.endswith("_range")), None)
                if domain_key and range_key:
                    domain_match = re.search(r"(?:定義域|定义域)\s*(?:為|为|是|[:：=])?\s*(.+?)(?=(?:[，,;；\n]\s*)?(?:值域)|$)", segment, re.S)
                    range_match = re.search(r"值域\s*(?:為|为|是|[:：=])?\s*(.+)$", segment, re.S)
                    if domain_match:
                        mapped[domain_key] = clean(domain_match.group(1))
                    if range_match:
                        mapped[range_key] = clean(range_match.group(1))
                elif expr_key and domain_key:
                    domain_match = re.search(r"(?:定義域|定义域)\s*(?:為|为|是|[:：=])?\s*(.+)$", segment, re.S)
                    if domain_match:
                        mapped[domain_key] = clean(domain_match.group(1))
                        expression = segment[:domain_match.start()]
                    else:
                        pieces = [piece for piece in re.split(r"[，,;；]", segment) if piece.strip()]
                        expression = pieces[0] if pieces else ""
                        if len(pieces) > 1:
                            mapped[domain_key] = clean(pieces[-1])
                    expression = re.sub(r"^.*?(?:=)", "", expression, count=1) if "=" in expression else expression
                    mapped[expr_key] = expression.strip(" ,，、。;；\n")
            if any(mapped.values()):
                return mapped

    found_label = False
    for key in keys:
        label = _U02_LABELS.get(key)
        if not label:
            continue
        match = re.search(rf"(?:{label})\s*(?:為|为|是|[:：=])?\s*([^\n;；]+)", text)
        if match:
            mapped[key] = clean(match.group(1))
            found_label = True
    if found_label:
        if "exists" in keys and not mapped["exists"]:
            if re.search(r"不存在|沒有|没有", text):
                mapped["exists"] = "不存在"
            elif re.search(r"(?<!不)存在|(?<!沒)有", text):
                mapped["exists"] = "有"
        return mapped

    if len(keys) == 1:
        value_text = clean(text)
        if len(keys) == 1 and "=" in text:
            value_text = clean(text.rsplit("=", 1)[1])
        if value_text:
            return {keys[0]: value_text}
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) == len(keys):
        return {key: clean(line) for key, line in zip(keys, lines)}
    return None


def normalize_multi_part_handwriting_answer(
    value: Any,
    ctx: HandwritingCheckContext,
    *,
    allow_unmarked_lines: bool = True,
) -> Any:
    """Map a fresh numbered transcription onto the current contract's part keys."""
    if _is_scaling_square_handwriting(ctx):
        mapped, _status = _map_scaling_square_handwriting(value)
        return mapped
    matrix_mapped = _map_single_matrix_handwriting(value, ctx)
    if matrix_mapped is not None:
        return matrix_mapped
    keys = _multi_part_keys(ctx)
    elective_mapped = _elective_a1_u01_handwriting(value, keys, ctx)
    if elective_mapped is not None:
        return _clean_multipart_values(elective_mapped, ctx)
    elective_u02_mapped = _elective_a1_u02_handwriting(value, keys, ctx)
    if elective_u02_mapped is not None:
        return _clean_multipart_values(elective_u02_mapped, ctx)
    elective_u03_mapped = _elective_a1_u03_handwriting(value, keys, ctx)
    if elective_u03_mapped is not None:
        # Line equations are the answer, so the leading "y=" must stay.
        return dict(elective_u03_mapped)
    elective_a2_mapped = _elective_a2_u01_handwriting(value, keys, ctx)
    if elective_a2_mapped is not None:
        return dict(elective_a2_mapped)
    elective_u04_mapped = _elective_a1_u04_handwriting(value, keys, ctx)
    if elective_u04_mapped is not None:
        return dict(elective_u04_mapped)
    contract = ctx.answer_contract if isinstance(ctx.answer_contract, dict) else {}
    is_multi_part = (
        _clean_text(ctx.answer_type).lower() == "multi_part"
        or _clean_text(contract.get("answer_type")).lower() == "multi_part"
        or bool(keys)
    )
    if not is_multi_part or not keys:
        # Solution-set checkers handle variable assignments themselves. Keep the
        # original notation, in particular x = ±n, for feedback and grading.
        answer_types = {_clean_text(ctx.answer_type).lower(),
                        _clean_text(contract.get("answer_type")).lower()}
        if isinstance(value, str) and "solution_set" in answer_types:
            return value.strip()
        return _strip_leading_formula_prefix(value, ctx.correct_answer)

    value = _coerce_multipart_ocr_value(value)
    math2_grouped = _math2_sequence_grouped_answers(value, keys, ctx)
    if math2_grouped is not None:
        return math2_grouped
    b4_grouped = _b4_transform_grouped_answers(value, keys, ctx)
    if b4_grouped is not None:
        return _clean_multipart_values(b4_grouped, ctx)
    grouped_circles = _circle_grouped_transcript(value, keys)
    if grouped_circles is not None:
        return _clean_multipart_values(grouped_circles, ctx)
    if isinstance(value, str) and len(keys) > 1 and ctx.skill_id in {
        "vh_數學B1_SlopeOfALine", "vh_數學B1_PropertiesOfPerpendicularLines",
        "vh_數學B1_PointSlopeForm", "vh_數學B1_InterceptForm",
        "vh_數學B1_SlopeInterceptForm", "vh_數學B1_DistanceBetweenTwoParallelLines",
    }:
        # Normalize an unambiguous, complete numbered transcript before the
        # regular parser. Parentheses in equations/coordinates stay untouched.
        circled = "①②③④⑤⑥⑦⑧⑨⑩"
        clean = value.strip().translate(str.maketrans("０１２３４５６７８９", "0123456789"))
        markers = list(re.finditer(rf"[（(]\s*([0-9]+)\s*[）)]|([{circled}])", clean))
        labels = [int(m[1]) if m[1] else circled.index(m[2])+1 for m in markers]
        if markers and markers[0].start() == 0 and labels == list(range(1,len(keys)+1)):
            chunks = [
                clean[m.end():(markers[i+1].start() if i+1 < len(markers) else len(clean))].strip()
                for i,m in enumerate(markers)
            ]
            value = " ".join(f"({i}) {s}" for i,s in enumerate(chunks,1))
    mapped: dict[str, Any] = {key: "" for key in keys}
    if isinstance(value, dict):
        # Normalize only keys; preserve the mathematical contents of OCR values.
        value = {
            str(k).translate(_OCR_NUMBER_WIDTH).replace("（", "(").replace("）", ")")
            .replace("圆心", "圓心").replace("半径", "半徑"): v
            for k, v in value.items()
        }
        matched_any = False
        for index, key in enumerate(keys, start=1):
            for candidate in _multipart_dict_candidates(index, key):
                if candidate in value:
                    mapped[key] = value[candidate]
                    matched_any = True
                    break
        if matched_any:
            return _clean_multipart_values(_unbundle_numbered_fields(mapped, keys), ctx)
        # Support variable-name keyed dicts from OCR like {"a": "-6", "b": "5"}.
        dict_pairs = [
            (_clean_text(k).lower(), _clean_text(v))
            for k, v in value.items()
            if re.match(r"^[a-zA-Z]$", _clean_text(k))
        ]
        named_mapped = _map_named_pairs_to_keys(dict_pairs, keys, ctx)
        if named_mapped is not None:
            return _clean_multipart_values(named_mapped, ctx)
        return _clean_multipart_values(mapped, ctx)
    if isinstance(value, (list, tuple)):
        for index, key in enumerate(keys):
            if index < len(value):
                mapped[key] = value[index]
        return _clean_multipart_values(mapped, ctx)

    text = _clean_text(value)
    if not text:
        return mapped
    text = _OCR_ESCAPED_PART_BREAK.sub("\\n", text.translate(_OCR_NUMBER_WIDTH))
    marker = re.compile(
        r"(?:(?<![A-Za-z_^*/\\])（\s*(\d+)\s*）|(?:^|[\s;；])(?:\(\s*(\d+)\s*\)|part[_\s-]*(\d+)|(\d+)[.、:：)]))\s*",
        flags=re.IGNORECASE,
    )
    matches = list(marker.finditer(text))
    if ctx.skill_id in {
        "vh_數學B1_NumberLine",
        "vh_數學B1_MidpointCoordinates",
        "vh_數學B1_LinearFunction",
        "vh_數學B1_QuadraticFunctionGraph",
        "vh_數學B1_VertexFormOfQuadraticFunction",
        "vh_數學B1_QuadraticFunctionExtremum",
        "vh_數學B1_QuadraticInequalitySolution",
        "vh_數學B1_PolynomialFactoring",
        "vh_數學B1_RationalExpressionArithmeticOperations",
        "vh_數學B1_RationalEquation",
    } and len(keys) > 1:
        # Only infer glued markers when the complete 1..N sequence is present.
        # Partial OCR must not credit an unanswered field.
        circled = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫"
        alternate = re.compile(
            rf"(?<![A-Za-z])(?:[（(]\s*([0-9]+)\s*[）)]|([{circled}]))"
        )
        candidate_text = text.translate(str.maketrans("０１２３４５６７８９", "0123456789"))
        candidates = list(alternate.finditer(candidate_text))
        labels = [int(item[1]) if item[1] else circled.index(item[2]) + 1 for item in candidates]
        if candidates and candidates[0].start() == 0:
            if labels == list(range(1, len(keys) + 1)):
                for pos, item in enumerate(candidates):
                    end = candidates[pos + 1].start() if pos + 1 < len(candidates) else len(text)
                    mapped[keys[pos]] = candidate_text[item.end():end].strip(" \t\r\n;；,，")
                return _clean_multipart_values(mapped, ctx)
            explicit = any(item[2] or item[0].startswith("（") for item in candidates)
            raw_numbers = [next(group for group in item.groups() if group) for item in matches]
            if (explicit and not matches) or len(raw_numbers) != len(set(raw_numbers)):
                return _clean_multipart_values(mapped, ctx)
    if not matches:
        # Single-field multi_part (e.g. area) often arrives as a bare scalar from OCR.
        if len(keys) == 1:
            mapped[keys[0]] = text
            return _clean_multipart_values(mapped, ctx)
        # Named Chinese quotient/remainder labels (e.g. '商式=-4x+1; 餘式=6x+1').
        qr_mapped = _map_quotient_remainder_text(text, keys, ctx)
        if qr_mapped is not None:
            return _clean_multipart_values(qr_mapped, ctx)
        # Natural variable assignments without (1)(2) markers (e.g. 'a=-6, b=5').
        named_pairs = _parse_named_assignments(text)
        named_mapped = _map_named_pairs_to_keys(named_pairs, keys, ctx)
        if named_mapped is not None:
            return _clean_multipart_values(named_mapped, ctx)
        # Ordered multi-line / semicolon answers without (1)(2) markers.
        if allow_unmarked_lines:
            segments = [
                part.strip(" \t\r\n;；,")
                for part in re.split(r"[\n\r;；]+", text)
                if part.strip(" \t\r\n;；,")
            ]
            if len(segments) == len(keys):
                for key, segment in zip(keys, segments):
                    mapped[key] = segment
                return _clean_multipart_values(mapped, ctx)
        return value
    # Support 2-subquestion synthetic division pairs: "(1) q1, r1 (2) q2, r2" -> 4 parts.
    if len(keys) == 4 and len(matches) == 2 and _has_quotient_remainder_parts(ctx):
        pair_mapped: dict[str, Any] = {}
        ok_pairs = True
        for pos, match in enumerate(matches):
            number_text = next((group for group in match.groups() if group), "")
            try:
                sub_idx = int(number_text) - 1
            except (TypeError, ValueError):
                ok_pairs = False
                break
            if sub_idx not in (0, 1):
                ok_pairs = False
                break
            end = matches[pos + 1].start() if pos + 1 < len(matches) else len(text)
            segment = text[match.end():end].strip(" \t\r\n;；,，")
            # Try labeled 商式/餘式 inside segment first, else comma/semicolon split into (q, r)
            q_m = re.search(r"(?:商式|商)\s*[:：=＝為是]\s*([^\n\r;；,，]+)", segment)
            r_m = re.search(r"(?:餘式|餘)\s*[:：=＝為是]\s*([^\n\r;；,，]+)", segment)
            if q_m and r_m:
                q_val, r_val = q_m.group(1).strip(), r_m.group(1).strip()
            else:
                pieces = [p.strip(" \t\r\n;；,，") for p in re.split(r"[,，;；]+", segment) if p.strip(" \t\r\n;；,，")]
                if len(pieces) != 2:
                    ok_pairs = False
                    break
                q_val, r_val = pieces[0], pieces[1]
            pair_mapped[keys[2 * sub_idx]] = q_val
            pair_mapped[keys[2 * sub_idx + 1]] = r_val
        if ok_pairs and len(pair_mapped) == 4:
            return _clean_multipart_values({k: pair_mapped[k] for k in keys}, ctx)

    for pos, match in enumerate(matches):
        number_text = next((group for group in match.groups() if group), "")
        try:
            part_index = int(number_text) - 1
        except (TypeError, ValueError):
            continue
        if not 0 <= part_index < len(keys):
            continue
        end = matches[pos + 1].start() if pos + 1 < len(matches) else len(text)
        segment = text[match.end():end].strip(" \t\r\n;；,")
        mapped[keys[part_index]] = segment
    return _clean_multipart_values(mapped, ctx)


def _checker_payload(ctx: HandwritingCheckContext) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "skill_id": ctx.skill_id,
        "component_id": ctx.component_id,
        "problem_type_id": ctx.problem_type_id,
        "presentation_mode": ctx.presentation_mode,
        "answer_type": ctx.answer_type,
        "checker": ctx.checker,
        "equivalence": ctx.equivalence,
        "choices": list(ctx.choices or []),
        "question_text": ctx.question_text,
    }
    if isinstance(ctx.answer_contract, dict):
        payload["answer_contract"] = dict(ctx.answer_contract)
    return payload


def deterministic_final_answer_check(
    recognized_answer: Any,
    ctx: HandwritingCheckContext,
    checker: Callable[..., bool] | None = None,
) -> bool | None:
    expected = ctx.correct_answer if ctx.correct_answer not in (None, "") else ctx.semantic_answer
    if expected in (None, "") or not _clean_text(recognized_answer):
        return None
    math3a_grader = (ctx.verified_math3a_u10_grader or ctx.verified_math3a_u09_grader or ctx.verified_math3a_u08_grader or ctx.verified_math3a_u07_grader or ctx.verified_math3a_u06_grader
                    or ctx.verified_math3a_u05_grader or ctx.verified_math3a_u04_grader
                    or ctx.verified_math3a_u03_grader)
    if math3a_grader is not None:
        return math3a_grader(recognized_answer)
    if checker is None:
        from core.gencode.runtime_skill_wrapper import check_answer as checker

    try:
        verdict = checker(
            recognized_answer,
            expected,
            payload=_checker_payload(ctx),
            answer_contract=ctx.answer_contract if isinstance(ctx.answer_contract, dict) else None,
            skill_id=ctx.skill_id,
        )
    except Exception:
        _LOGGER.exception("handwriting deterministic check failed for skill %s", ctx.skill_id)
        return None
    return bool(verdict)


def _b4_first_false_exact_equation(steps: list[str]) -> int | None:
    """Check only complete exact arithmetic; leave decimal and rounded work alone."""
    import ast
    from fractions import Fraction
    import operator

    operations = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}

    def value(node):
        if isinstance(node, ast.Constant) and type(node.value) is int and abs(node.value) <= 10000:
            return Fraction(node.value)
        if isinstance(node, ast.UnaryOp) and type(node.op) in (ast.UAdd, ast.USub):
            signed = value(node.operand)
            return -signed if type(node.op) is ast.USub else signed
        if isinstance(node, ast.BinOp) and type(node.op) in operations:
            return operations[type(node.op)](value(node.left), value(node.right))
        raise ValueError("unsupported arithmetic")

    import unicodedata

    lines = [line for step in steps for line in re.split(r"\n|\\\\", step) if line.strip()]
    for i, line in enumerate(lines[:32], 1):
        line = unicodedata.normalize("NFKC", line)
        line = re.sub(r"^\s*(?:第\s*\d+\s*(?:行|步)|\d{1,2}(?:[)、]|\.\s+))\s*[:：]?\s*", "", line)
        line = re.sub(r"\s+", "", line.translate(str.maketrans({"×": "*", "÷": "/", "−": "-", "·": "*"})))
        line = re.sub(r"\\(?:begin|end)\{(?:aligned|align\*?|gathered)\}", "", line).replace("&", "")
        if len(line) > 250:
            continue
        line = line.replace(r"\times", "*").replace(r"\cdot", "*").replace(r"\div", "/")
        line = line.replace(r"\(", "").replace(r"\)", "").replace(r"\[", "").replace(r"\]", "")
        line = line.replace(r"\left", "").replace(r"\right", "").strip("$。；;")
        line = re.sub(r"\\(?:d|t)?frac\{([+-]?\d+)\}\{([+-]?\d+)\}", r"(\1/\2)", line)
        if not (len(line) <= 60 and re.fullmatch(r"[0-9()+*/-]+=(?:[+-]?[0-9]+(?:/[0-9]+)?|\([+-]?[0-9]+/[+-]?[0-9]+\))", line)):
            continue
        expression, result = line.split("=")
        if not re.search(r"[+*/-]", expression[1:]):
            continue
        try:
            if value(ast.parse(expression, mode="eval").body) != value(ast.parse(result, mode="eval").body):
                return i
        except (SyntaxError, ValueError, ZeroDivisionError):
            continue
    return None


def build_handwriting_check_response(
    *,
    image_base64: str,
    ctx: HandwritingCheckContext,
    ai_result: dict[str, Any] | None,
    checker: Callable[..., bool] | None = None,
) -> dict[str, Any]:
    if _looks_blank_image(image_base64):
        return {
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
        }

    normalized = normalize_ai_handwriting_result(ai_result)
    multi_part_keys = _multi_part_keys(ctx)
    normalized["normalized_answer"] = normalize_multi_part_handwriting_answer(
        normalized.get("recognized_answer"), ctx
    )
    scaling_square = _is_scaling_square_handwriting(ctx)
    scaling_status = ""
    if scaling_square:
        sources = [normalized.get("recognized_answer")]
        latex_source = _clean_text(normalized.get("recognized_latex"))
        steps_source = "\n".join(
            _clean_text(step) for step in (normalized.get("recognized_steps") or []) if _clean_text(step)
        )
        sources.extend(source for source in (latex_source, steps_source) if source)
        readings = [_map_scaling_square_handwriting(source) for source in sources if _scaling_square_text(source).strip()]
        if any(status == "ambiguous" for _reading, status in readings):
            scaling_status = "ambiguous"
            normalized["normalized_answer"] = {key: "" for key in _SCALING_SQUARE_KEYS}
        else:
            combined = {key: "" for key in _SCALING_SQUARE_KEYS}
            conflict = False
            for reading, _status in readings:
                for key, value in reading.items():
                    if not value:
                        continue
                    if combined[key] and _scaling_square_value_key(combined[key]) != _scaling_square_value_key(value):
                        conflict = True
                    elif not combined[key]:
                        combined[key] = value
            if conflict:
                scaling_status = "ambiguous"
                normalized["normalized_answer"] = {key: "" for key in _SCALING_SQUARE_KEYS}
            else:
                normalized["normalized_answer"] = combined
                scaling_status = "complete" if all(combined.values()) else "incomplete"
        if scaling_status == "complete" and normalized.get("mode") == "process_only":
            normalized["mode"] = "solution_with_steps"
    # Series area: join independently labelled OCR channels without replacing conflicting values.
    series_area = (multi_part_keys == ["a2", "a3", "an", "sum"]
                   and str(ctx.problem_type_id or "").startswith("elective_a1_u01_"))
    if series_area:
        from core.checkers.math_input_normalization import latex_to_plain
        from core.domain.promoted.elective_a1_u01_sequence_limits.candidates.checkers import equivalent
        current = normalized.get("normalized_answer")
        combined = dict(current) if isinstance(current, dict) else dict.fromkeys(multi_part_keys, "")
        conflict = set()
        for source in (normalized.get("recognized_latex"), "\n".join(normalized.get("recognized_steps") or [])):
            recovered = _series_area_handwriting(source, multi_part_keys)
            for key, value in (recovered or {}).items():
                if not _clean_text(value) or key in conflict:
                    continue
                previous = combined.get(key)
                if not _clean_text(previous):
                    combined[key] = value
                elif latex_to_plain(previous) != latex_to_plain(value) and not equivalent(latex_to_plain(previous), latex_to_plain(value)):
                    combined[key] = ""
                    conflict.add(key)
        normalized["normalized_answer"] = combined
        if conflict:
            ai_result = dict(ai_result or {}, recognition_uncertain=True)
            normalized["feedback"] = "這次手寫辨識的部分欄位不一致，並非判定你算錯。請確認答題欄或重寫末答。"
        elif _is_complete_multipart_dict(combined, multi_part_keys) and normalized.get("mode") == "process_only":
            normalized["mode"] = "solution_with_steps"
    # Multi-part fallback: when VLM puts only the last item in recognized_answer (e.g. "b=3")
    # while recognized_latex ("a=-1, b=3") or recognized_steps has all parts, recover full mapping.
    if not series_area and len(multi_part_keys) > 1 and not scaling_square and not _is_complete_multipart_dict(
        normalized.get("normalized_answer"), multi_part_keys
    ):
        candidates: list[str] = []
        latex_text = _clean_text(normalized.get("recognized_latex"))
        steps_text = "\n".join(
            _clean_text(s) for s in (normalized.get("recognized_steps") or []) if _clean_text(s)
        )
        ans_text = (
            _clean_text(normalized.get("recognized_answer"))
            if not isinstance(normalized.get("recognized_answer"), (dict, list))
            else ""
        )
        for cand in (latex_text, steps_text):
            if cand and cand not in candidates:
                candidates.append(cand)
        for cand in candidates:
            recovered = normalize_multi_part_handwriting_answer(
                cand, ctx, allow_unmarked_lines=False
            )
            current = normalized.get("normalized_answer")
            # A partial transcript may still be useful: trust explicitly labelled
            # lines only when they preserve the answers already recognized.
            if not _is_complete_multipart_dict(recovered, multi_part_keys):
                grouped = _math2_sequence_grouped_answers(cand, multi_part_keys, ctx)
                labelled = grouped if grouped is not None else _explicit_numbered_lines(cand, multi_part_keys)
                if labelled and isinstance(current, dict):
                    candidate = _clean_multipart_values(dict.fromkeys(multi_part_keys, "") | labelled, ctx)
                    populated = {
                        key: _clean_text(current.get(key))
                        for key in multi_part_keys
                        if _clean_text(current.get(key))
                    }
                    if (
                        sum(bool(_clean_text(v)) for v in candidate.values()) > len(populated)
                        and all(_clean_text(candidate.get(key)) == answer for key, answer in populated.items())
                    ):
                        normalized["normalized_answer"] = candidate
                continue
            normalized["normalized_answer"] = recovered
            if not ans_text or len(cand) > len(ans_text):
                normalized["recognized_answer"] = cand
            if normalized.get("mode") == "process_only":
                normalized["mode"] = "solution_with_steps"
            break
    sequence_guard = ctx.skill_id == "gh_Sequence" and bool(
        re.fullmatch(r"src_126(?:6[7-9]|7[0-9]|8[0-5])", ctx.component_id)
    )
    sequence_error = None
    if sequence_guard and normalized["confidence"] >= LOW_CONFIDENCE_THRESHOLD and not (ai_result or {}).get("recognition_uncertain"):
        raw = ai_result or {}
        for lines in (normalized["recognized_steps"], [normalized["recognized_latex"]],
                      [raw.get("recognized_text")], [raw.get("recognized_expression")],
                      [normalized["recognized_answer"]]):
            sequence_error = _b4_first_false_exact_equation([x for x in lines if isinstance(x, str)])
            if sequence_error is not None:
                break
    remainder_error = None
    if ctx.skill_id == "gh_RemainderTheorem":
        from core.gh_remainder_handwriting import first_wrong_line, scalar
        answer = normalized["normalized_answer"]
        if isinstance(answer, dict):
            normalized["normalized_answer"] = {
                key: scalar(value) or value for key, value in answer.items()
            }
        elif isinstance(answer, str):
            normalized["normalized_answer"] = scalar(answer) or answer
        if normalized["confidence"] >= LOW_CONFIDENCE_THRESHOLD:
            remainder_error = first_wrong_line(normalized["recognized_steps"])
            if remainder_error is None and not normalized["recognized_steps"]:
                remainder_error = first_wrong_line([normalized["recognized_latex"]])
        if remainder_error is not None:
            completed = handwriting_completion_state(normalized) == "completed"
            certain = not (ai_result or {}).get("recognition_uncertain")
            if completed and certain and (len(multi_part_keys) < 2 or _is_complete_multipart_dict(
                normalized["normalized_answer"], multi_part_keys
            )):
                verified_final = deterministic_final_answer_check(
                    normalized["normalized_answer"], ctx, checker=checker
                )
            else:
                verified_final = None
            return {
                **normalized,
                "completion_state": "needs_process_revision",
                "is_correct": False,
                "final_answer_correct": verified_final,
                "process_correct": False,
                "first_error_step": remainder_error,
                "error_type": "arithmetic",
                "feedback": f"辨識到第 {remainder_error} 行的等式不成立，請改正後再按一次「AI檢查」。",
                "should_record_attempt": False,
                "is_blank": False,
                "vision_invoked": True,
            }

    if isinstance(ai_result, dict) and ai_result.get("recognition_uncertain") is True:
        math2 = is_math2_handwriting_component(ctx.skill_id, ctx.component_id)
        if math2:
            normalized["confirmation_answer"] = normalized.get("normalized_answer")
            normalized["recognition_alternative"] = ai_result.get("verification_transcription") or ""
        return {
            **normalized,
            "mode": "unrecognized",
            "completion_state": "recognition_uncertain",
            "is_correct": False,
            "final_answer_correct": None,
            "process_correct": None,
            "error_type": "recognition_uncertain",
            "feedback": (
                "兩次辨識的末答不一致。原筆跡已保留，請把最後答案另寫一行，再按「AI檢查」；也可直接在答題欄輸入。"
                if ctx.skill_id == "gh_RemainderTheorem"
                else normalized["feedback"] or "辨識結果不一致，請確認或重寫。"
            ),
            "should_record_attempt": False,
            "is_blank": False,
            "vision_invoked": True,
        }
    mode = normalized["mode"]
    confidence = float(normalized["confidence"])
    completion_state = handwriting_completion_state(normalized)
    if completion_state == "blank":
        # Image itself has strokes; empty recognition must not be treated as blank canvas.
        return {
            **normalized,
            "mode": "unrecognized",
            "completion_state": "in_progress",
            "is_correct": False,
            "final_answer_correct": None,
            "process_correct": None,
            "feedback": normalized["feedback"] or "目前無法清楚辨識，請重新書寫。",
            "should_record_attempt": False,
            "is_blank": False,
            "vision_invoked": True,
        }

    if sequence_error is not None:
        is_complete = len(multi_part_keys) < 2 or _is_complete_multipart_dict(
            normalized["normalized_answer"], multi_part_keys
        )
        final = deterministic_final_answer_check(normalized["normalized_answer"], ctx, checker=checker) if is_complete and completion_state == "completed" else None
        return {
            **normalized, "completion_state": "needs_process_revision",
            "is_correct": False, "final_answer_correct": final, "process_correct": False,
            "first_error_step": sequence_error, "error_type": "arithmetic",
            "feedback": f"辨識到第 {sequence_error} 行的算式不成立，請修正後再按 AI 檢查。",
            "should_record_attempt": False, "is_blank": False, "vision_invoked": True,
        }

    process_correct = normalized["process_correct"]
    verified_arithmetic_error = None
    math3a_u01_guard = bool(
        ctx.question_uid
        and ctx.skill_id in {
            "gh_DefinitionOfRadianMeasure",
            "gh_ArcLengthAndAreaOfASector",
            "gh_TrigonometricRatiosInRadians",
        }
        and (
            re.fullmatch(r"m3a_u01_[a-z0-9_]+", ctx.problem_type_id)
            or re.fullmatch(r"src_21013(?:4[3-9]|[5-7][0-9])", ctx.component_id)
        )
    )
    math3a_process_guard = (
        math3a_u01_guard or ctx.verified_math3a_u02 or ctx.verified_math3a_u03_grader is not None
        or ctx.verified_math3a_u04_grader is not None or ctx.verified_math3a_u05_grader is not None
        or ctx.verified_math3a_u06_grader is not None or ctx.verified_math3a_u07_grader is not None
        or ctx.verified_math3a_u08_grader is not None or ctx.verified_math3a_u09_grader is not None or ctx.verified_math3a_u10_grader is not None
        or str(ctx.problem_type_id or "").startswith(("m4a_u09_", "m4a_u10_"))
    )
    if (
        str(ctx.skill_id).startswith("vh_數學B4_") or math3a_process_guard
    ) and confidence >= LOW_CONFIDENCE_THRESHOLD:
        # Vision can put the actual equation in recognized_latex/raw text
        # while recognized_steps contains only the final line or a summary.
        raw = ai_result if isinstance(ai_result, dict) else {}
        arithmetic_sources = [normalized["recognized_steps"]]
        for transcription in (
            normalized["recognized_latex"], raw.get("recognized_text"),
            raw.get("recognized_expression"), raw.get("recognized_answer"),
            raw.get("primary_transcription"), raw.get("expression"),
        ):
            if isinstance(transcription, str) and transcription.strip():
                arithmetic_sources.append([transcription])
        verified_arithmetic_error = next(
            (err for lines in arithmetic_sources if (err := _b4_first_false_exact_equation(lines)) is not None),
            None,
        )
        if verified_arithmetic_error is not None:
            process_correct = False
            if not normalized["first_error_step"] or verified_arithmetic_error <= normalized["first_error_step"]:
                normalized["first_error_step"] = verified_arithmetic_error
                normalized["error_type"] = "arithmetic"
    is_qr_question = _has_quotient_remainder_parts(ctx)
    if (
        scaling_square
        and scaling_status in {"ambiguous", "incomplete"}
        and confidence >= LOW_CONFIDENCE_THRESHOLD
        and completion_state != "blank"
    ):
        if scaling_status == "ambiguous":
            feedback = (
                "已辨識到手寫內容，但 P′、Q′、R′、S′ 或面積的標示有重複、矛盾或無法確認的內容。"
                "請把四個點的坐標與面積各自標清楚，再按一次「AI檢查」。這次尚未判分。"
            )
            state = "recognition_uncertain"
            error_type = "recognition_uncertain"
        else:
            missing = [
                label for key, label in (
                    ("Pp_x", "P′ 的 x 坐標"), ("Pp_y", "P′ 的 y 坐標"),
                    ("Qp_x", "Q′ 的 x 坐標"), ("Qp_y", "Q′ 的 y 坐標"),
                    ("Rp_x", "R′ 的 x 坐標"), ("Rp_y", "R′ 的 y 坐標"),
                    ("Sp_x", "S′ 的 x 坐標"), ("Sp_y", "S′ 的 y 坐標"),
                    ("area", "面積"),
                )
                if not _clean_text((normalized.get("normalized_answer") or {}).get(key))
            ]
            feedback = (
                "還沒辨識到" + "、".join(missing) + "。請以 P′、Q′、R′、S′ 標示坐標，並寫出面積，再按一次「AI檢查」。這次尚未判分。"
            )
            state = "in_progress"
            error_type = "multipart_mapping_unclear"
        return {
            **normalized,
            "completion_state": state,
            "is_correct": False,
            "final_answer_correct": None,
            "process_correct": None,
            "error_type": error_type,
            "feedback": feedback,
            "completion_feedback_only": True,
            "should_record_attempt": False,
            "is_blank": False,
            "vision_invoked": True,
        }

    if completion_state == "in_progress" or confidence < LOW_CONFIDENCE_THRESHOLD:
        if confidence < LOW_CONFIDENCE_THRESHOLD and is_math2_handwriting_component(ctx.skill_id, ctx.component_id) and normalized.get("recognized_answer"):
            return {
                **normalized, "completion_state": "recognition_uncertain", "is_correct": False,
                "final_answer_correct": None, "process_correct": None, "error_type": "recognition_uncertain",
                "confirmation_answer": normalized.get("normalized_answer"),
                "feedback": "辨識結果需要你確認；這次還沒判分。",
                "should_record_attempt": False, "is_blank": False, "vision_invoked": True,
            }
        feedback = normalized["feedback"]
        if (
            is_qr_question
            and len(multi_part_keys) > 1
            and confidence >= LOW_CONFIDENCE_THRESHOLD
            and not _is_complete_multipart_dict(normalized.get("normalized_answer"), multi_part_keys)
        ):
            return {
                **normalized,
                "completion_state": "in_progress",
                "is_correct": False,
                "final_answer_correct": None,
                "process_correct": None,
                "error_type": "multipart_mapping_unclear",
                "feedback": "已辨識到你的計算過程，但無法自動對應商式與餘式欄位；請在畫布上明確寫出「商式=...、餘式=...」後再按一次「AI檢查」。",
                "should_record_attempt": False,
                "is_blank": False,
                "vision_invoked": True,
            }
        if process_correct is True:
            feedback = feedback or "目前過程到這裡是正確的，但尚未寫出最後答案。"
        return {
            **normalized,
            "completion_state": "in_progress",
            "is_correct": False,
            "final_answer_correct": None,
            "process_correct": process_correct,
            "feedback": feedback or "目前還在作答中；下一步可以先確認等號右邊應寫什麼嗎？",
            "should_record_attempt": False,
            "is_blank": False,
            "vision_invoked": True,
        }

    if len(multi_part_keys) > 1 and not _is_complete_multipart_dict(
        normalized.get("normalized_answer"), multi_part_keys
    ):
        unmapped_feedback = (
            "已辨識到你的計算過程，但無法自動對應商式與餘式欄位；請在畫布上明確寫出「商式=...、餘式=...」後再按一次「AI檢查」。"
            if is_qr_question
            else "已辨識到你的作答，但無法自動對應到各小題；請在畫布上標註 (1)、(2) 題號後再按一次「AI檢查」。"
        )
        if (
            len(_matrix_cell_groups(ctx)) == 1
            and str(ctx.problem_type_id or "").startswith(("m4a_u09_", "m4a_u10_"))
            and len(_matrix_cell_groups(ctx)[0]) == len(multi_part_keys)
        ):
            unmapped_feedback = "已辨識到手寫內容，但矩陣的列數、行數或元素還無法完整對應到答案格。請把完整矩陣寫清楚，再按一次「AI檢查」。這次尚未判分。"
            return {
                **normalized,
                "completion_state": "recognition_uncertain",
                "is_correct": False,
                "final_answer_correct": None,
                "process_correct": None,
                "error_type": "recognition_uncertain",
                "feedback": unmapped_feedback,
                "should_record_attempt": False,
                "is_blank": False,
                "vision_invoked": True,
            }
        return {
            **normalized,
            "completion_state": "in_progress",
            "is_correct": False,
            "final_answer_correct": None,
            "process_correct": process_correct,
            "error_type": "multipart_mapping_unclear",
            "feedback": unmapped_feedback,
            "should_record_attempt": False,
            "is_blank": False,
            "vision_invoked": True,
        }

    # If this is a multi-part question (>1 parts) and OCR text could not be mapped
    # into a structured dict, do NOT misreport "計算有誤" — ask the student to label (1), (2).
    multipart_keys = _multi_part_keys(ctx)
    if len(multipart_keys) > 1 and not isinstance(normalized.get("normalized_answer"), dict):
        return {
            **normalized,
            "completion_state": "in_progress",
            "is_correct": False,
            "final_answer_correct": None,
            "process_correct": process_correct,
            "error_type": "multipart_mapping_unclear",
            "feedback": "已辨識到你的手寫答案，但無法自動對應到各小題；請在畫布上標註 (1)、(2) 題號後再按一次「AI檢查」。",
            "should_record_attempt": False,
            "is_blank": False,
            "vision_invoked": True,
        }

    final_correct = deterministic_final_answer_check(
        normalized["normalized_answer"], ctx, checker=checker
    )
    if math3a_process_guard and verified_arithmetic_error is not None:
        return {
            **normalized,
            "completion_state": "needs_process_revision",
            "is_correct": False,
            "final_answer_correct": final_correct,
            "process_correct": False,
            "first_error_step": verified_arithmetic_error,
            "error_type": "arithmetic",
            "feedback": (
                f"辨識到第 {verified_arithmetic_error} 行的等式不成立。"
                "如果辨識無誤，請修正該行，再按一次 AI 檢查。"
            ),
            "should_record_attempt": False,
            "is_blank": False,
            "vision_invoked": True,
        }
    if final_correct is None:
        return {
            **normalized,
            "completion_state": "completed",
            "is_correct": False,
            "final_answer_correct": None,
            "feedback": normalized["feedback"] or "AI 助教已提供辨識結果，請使用正式提交完成批改。",
            "should_record_attempt": False,
            "is_blank": False,
            "vision_invoked": True,
        }
    if verified_arithmetic_error is not None:
        final_feedback = "最後答案正確" if final_correct else "最後答案不正確"
        return {
            **normalized,
            "completion_state": "needs_process_revision" if final_correct else "completed",
            "is_correct": False,
            "final_answer_correct": final_correct,
            "process_correct": False,
            "feedback": f"{final_feedback}，但辨識到第 {verified_arithmetic_error} 行的等式不成立，請檢查。",
            "should_record_attempt": not final_correct,
            "is_blank": False,
            "vision_invoked": True,
        }

    if mode == "final_answer_only":
        feedback = "答對了。" if final_correct is True else normalized["feedback"] or "答錯了，請重新檢查。"
        return {
            **normalized,
            "completion_state": "completed",
            "is_correct": bool(final_correct),
            "final_answer_correct": final_correct,
            "process_correct": None,
            "feedback": feedback,
            "should_record_attempt": final_correct is not None,
            "is_blank": False,
            "vision_invoked": True,
        }

    if mode == "solution_with_steps":
        if process_correct is None:
            process_correct = bool(normalized["first_error_step"] is None)
        is_correct = final_correct is True
        feedback = normalized["feedback"]
        if process_correct is True and final_correct is False:
            feedback = feedback or "方法正確，但最後一步計算有誤。"
        elif is_correct:
            feedback = "答對了。"
        return {
            **normalized,
            "completion_state": "completed",
            "is_correct": is_correct,
            "final_answer_correct": final_correct,
            "process_correct": process_correct,
            "feedback": feedback or "請檢查你的推導過程。",
            "should_record_attempt": final_correct is not None,
            "is_blank": False,
            "vision_invoked": True,
        }

    return {
        **normalized,
        "mode": "unrecognized",
        "completion_state": "in_progress",
        "is_correct": False,
        "final_answer_correct": None,
        "process_correct": None,
        "feedback": "目前無法清楚辨識，請重新書寫。",
        "should_record_attempt": False,
        "is_blank": False,
        "vision_invoked": True,
    }
