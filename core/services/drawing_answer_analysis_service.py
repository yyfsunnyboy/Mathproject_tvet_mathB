from __future__ import annotations

import base64
import itertools
import json
import logging
import re
import tempfile
from pathlib import Path
from typing import Any, Callable

logger = logging.getLogger(__name__)

SUPPORTED_DRAWING_TYPES = frozenset(
    {
        "histogram",
        "frequency_polygon",
        "histogram_and_frequency_polygon",
        "bar_chart",
        "line_chart",
        "coordinate_point_plot",
        "line_graph",
        "parabola_graph",
        "cubic_graph",
        "linear_inequality_region",
    }
)

DRAWING_ANALYZER_REGISTRY: dict[str, str] = {
    key: "vision_json_analyzer" for key in SUPPORTED_DRAWING_TYPES
}

DRAWING_EVALUATOR_REGISTRY: dict[str, Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]]] = {}

HISTOGRAM_POLYGON_EVALUATION_THRESHOLDS = {
    "value_tolerance_default": 0.8,
    "confidence_min": 0.60,
    "correct_score_min": 0.80,
    "wrong_score_max": 0.60,
    "missing_penalty": 0.18,
    "incorrect_penalty": 0.14,
}


def analyze_drawing(
    *,
    image_data_url: str,
    question_text: str,
    expected_drawing_spec: dict[str, Any],
    context: dict[str, Any] | None = None,
    answer_contract: dict[str, Any] | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    ctx = context if isinstance(context, dict) else {}
    spec = expected_drawing_spec if isinstance(expected_drawing_spec, dict) else {}
    drawing_type = str(spec.get("drawing_type") or "").strip()

    if not image_data_url:
        return _result("missing_image", None, feedback="missing_drawing_image", system_error=True)
    if not spec:
        return _result("missing_spec", None, feedback="本題圖形批改設定尚未完成，這次不計入答錯。", system_error=True)
    if drawing_type not in SUPPORTED_DRAWING_TYPES:
        return _result(
            "unsupported_drawing_type",
            None,
            feedback=f"unsupported_drawing_type:{drawing_type}",
            system_error=True,
            incorrect_features=[drawing_type] if drawing_type else [],
        )

    image_bytes = _decode_image_data_url(image_data_url)
    if not image_bytes:
        return _result("invalid_image", None, feedback="invalid_image", system_error=True)
    strokes_data_url = str(ctx.get("student_strokes_image_data_url") or "").strip()
    strokes_bytes = _decode_image_data_url(strokes_data_url) if strokes_data_url else None
    bg_data_url = str(ctx.get("background_image_data_url") or "").strip()
    bg_bytes = _decode_image_data_url(bg_data_url) if bg_data_url else None

    # Calculate hashes and dimensions for image trace diagnostic
    import hashlib
    def get_hash(b: bytes | None) -> str:
        return hashlib.sha256(b).hexdigest() if b else "none"

    def get_dimensions_and_nontransparent(b: bytes | None) -> tuple[int, int, int]:
        if not b:
            return 0, 0, 0
        try:
            from PIL import Image
            import io
            img = Image.open(io.BytesIO(b)).convert("RGBA")
            pixels = img.getdata()
            nontransparent = sum(1 for p in pixels if p[3] > 0)
            return img.size[0], img.size[1], nontransparent
        except Exception:
            return 0, 0, 0

    bg_w, bg_h, bg_pixels = get_dimensions_and_nontransparent(bg_bytes)
    st_w, st_h, st_pixels = get_dimensions_and_nontransparent(strokes_bytes)
    cp_w, cp_h, _ = get_dimensions_and_nontransparent(image_bytes)

    bg_hash = get_hash(bg_bytes)
    st_hash = get_hash(strokes_bytes)
    cp_hash = get_hash(image_bytes)

    composite_equals_strokes = (cp_hash == st_hash) and (st_hash != "none")
    composite_equals_background = (cp_hash == bg_hash) and (bg_hash != "none")

    logger.info(
        "[DRAWING IMAGE TRACE] "
        "background_found=%s background_width=%d background_height=%d background_nontransparent_pixels=%d "
        "strokes_found=%s strokes_width=%d strokes_height=%d strokes_nontransparent_pixels=%d "
        "composite_width=%d composite_height=%d "
        "background_hash=%s strokes_hash=%s composite_hash=%s "
        "composite_equals_strokes=%s composite_equals_background=%s",
        bool(bg_bytes), bg_w, bg_h, bg_pixels,
        bool(strokes_bytes), st_w, st_h, st_pixels,
        cp_w, cp_h,
        bg_hash, st_hash, cp_hash,
        str(composite_equals_strokes), str(composite_equals_background)
    )

    if composite_equals_strokes:
        logger.warning("[DRAWING IMAGE] drawing_image_composition_error (strokes equals composite)")

    blank_source = "student_strokes_image_data_url" if strokes_bytes else "image_data_url"
    blank_bytes = strokes_bytes or image_bytes
    if _is_blank_png(blank_bytes):
        return _result("blank_drawing", False, feedback="請先在畫布作答。", missing_features=["drawing"])

    analyzer_status = _resolve_analyzer_role()
    if not analyzer_status.get("available"):
        return _result(
            "analysis_unavailable",
            None,
            feedback="圖形分析目前無法完成，這不是作答錯誤。",
            system_error=True,
            analyzer=str(analyzer_status.get("analyzer", "")),
        )

    prompt = build_drawing_analysis_prompt(
        question_text=question_text,
        expected_drawing_spec=spec,
        context={**ctx, "metadata": metadata or {}, "answer_contract": answer_contract or {}},
    )
    try:
        raw_text = _call_vision_analyzer(prompt, image_bytes, analyzer_status)
    except TimeoutError:
        return _result("analysis_timeout", None, feedback="vision_analysis_timeout", system_error=True)
    except Exception as exc:
        logger.warning("[DRAWING ANALYZER] analysis_failed=%s", type(exc).__name__)
        return _result("analysis_failed", None, feedback=f"vision_analysis_failed:{type(exc).__name__}", system_error=True)

    parsed = parse_analyzer_json(raw_text)
    if parsed is None:
        return _result("invalid_analyzer_response", None, feedback="invalid_analyzer_response", system_error=True)
    ok, normalized_or_errors = validate_analyzer_response(parsed, drawing_type=drawing_type)
    if not ok:
        return _result(
            "invalid_analyzer_response",
            None,
            feedback="invalid_analyzer_response",
            system_error=True,
            incorrect_features=normalized_or_errors if isinstance(normalized_or_errors, list) else [],
        )

    recognized = normalized_or_errors
    evaluator = DRAWING_EVALUATOR_REGISTRY.get(drawing_type)
    if evaluator is None:
        return _result("unsupported_drawing_type", None, feedback=f"unsupported_drawing_type:{drawing_type}", system_error=True)
    evaluation = evaluator(recognized, spec)
    status = str(evaluation.get("status") or "success")
    return _result(
        status,
        evaluation.get("is_correct"),
        score=evaluation.get("score", 0.0),
        confidence=evaluation.get("confidence", recognized.get("confidence", 0.0)),
        recognized_features=recognized,
        missing_features=evaluation.get("missing_features", recognized.get("missing_features", [])),
        incorrect_features=evaluation.get("incorrect_features", recognized.get("incorrect_features", [])),
        feedback=str(evaluation.get("feedback") or recognized.get("feedback") or ""),
        analyzer=str(analyzer_status.get("analyzer", "")),
        raw_analysis_available=True,
    )


def analyze_drawing_answer(**kwargs: Any) -> dict[str, Any]:
    return analyze_drawing(**kwargs)


def build_drawing_analysis_prompt(
    *,
    question_text: str,
    expected_drawing_spec: dict[str, Any],
    context: dict[str, Any] | None = None,
) -> str:
    drawing_type = str(expected_drawing_spec.get("drawing_type") or "").strip()
    if drawing_type == "line_graph":
        return build_line_graph_analysis_prompt(expected_drawing_spec)
    if drawing_type == "parabola_graph":
        return build_parabola_graph_analysis_prompt(expected_drawing_spec)
    if drawing_type == "cubic_graph":
        return build_cubic_graph_analysis_prompt(expected_drawing_spec)
    if drawing_type == "linear_inequality_region":
        return build_inequality_region_analysis_prompt(expected_drawing_spec)
    schema = {
        "drawing_detected": True,
        "recognized_type": drawing_type,
        "required_elements": {
            "x_axis": True,
            "y_axis": True,
            "histogram_bars": True,
            "frequency_polygon": True,
        },
        "histogram": {
            "detected": True,
            "bar_count": 0,
            "estimated_values": [],
            "category_order_correct": True,
            "baseline_correct": True,
        },
        "frequency_polygon": {
            "detected": True,
            "point_count": 0,
            "estimated_values": [],
            "connected_in_order": True,
            "points_near_category_centers": True,
        },
        "missing_features": [],
        "incorrect_features": [],
        "score": 0.0,
        "confidence": 0.0,
        "is_correct": None,
        "feedback": "",
    }
    return (
        "You are a strict math drawing analyzer. Analyze the submitted image as a student drawing, "
        "not as handwriting OCR. Do not transcribe expressions. Extract visible chart/graph features "
        "against the expected drawing spec, then return JSON only. Do not decide final correctness; "
        "the local deterministic evaluator will decide from your extracted features.\n\n"
        "Analysis rules:\n"
        "- Analyze only dark student strokes. Ignore pale grid lines, axes, labels, text, and any background template.\n"
        "- Rectangle left/right boundaries are not a frequency polygon.\n"
        "- A frequency polygon connects the frequency points above category centers, in category order.\n"
        "- Estimate histogram bar heights from the y-axis scale.\n"
        + ("- Grade only the right-hand answer grid. Ignore the filled reference histogram on the left completely. "
           "If the right-hand grid is empty, report no student histogram, even if the reference has bars.\n"
           if expected_drawing_spec.get("answer_region") == "right_only" else "")
        +
        "- Do not require perfectly closed shapes.\n"
        "- Ignore small stroke wobble, thick strokes, and minor horizontal offset when the mathematical values are clear.\n"
        "- Do not lower mathematical correctness because the drawing is unattractive.\n"
        "- If a value or feature cannot be estimated reliably, lower confidence instead of guessing.\n\n"
        f"Question:\n{question_text}\n\n"
        f"Drawing type: {drawing_type}\n\n"
        "Expected drawing spec:\n"
        f"{json.dumps(expected_drawing_spec, ensure_ascii=False, indent=2)}\n\n"
        "Context:\n"
        f"{json.dumps(context or {}, ensure_ascii=False, indent=2)}\n\n"
        "Return exactly this JSON shape, with numeric estimated_values where applicable:\n"
        f"{json.dumps(schema, ensure_ascii=False, indent=2)}"
    )


def build_line_graph_analysis_prompt(expected_drawing_spec: dict[str, Any]) -> str:
    """Feature-extraction prompt for straight-line graphs.

    The expected equation / points are deliberately withheld so the analyzer
    reports what the student drew; correctness is decided by evaluate_line_graph.
    """
    axis = expected_drawing_spec.get("axis_range")
    axis = axis if isinstance(axis, dict) else {}
    schema = {
        "drawing_detected": True,
        "recognized_type": "line_graph",
        "required_elements": {"x_axis": True, "y_axis": True, "function_line": True},
        "line": {
            "detected": True,
            "is_straight": True,
            "orientation": "horizontal | vertical | oblique",
            "points_on_line": [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0]],
            "slope": None,
            "y_intercept": None,
            "x_value_if_vertical": None,
            "spans_graph_width": True,
            "label_text": "",
        },
        "missing_features": [],
        "incorrect_features": [],
        "confidence": 0.0,
        "feedback": "",
    }
    return (
        "You are a strict math graph-reading analyzer. The image is a student's answer drawn on a "
        "cartesian coordinate canvas. The pale grid, the printed x/y axes and the tick numbers are the "
        "system-provided background; the student's pen strokes are darker or colored.\n\n"
        "Task: report, as numbers, where the student's main straight line lies. Do not judge correctness "
        "and do not guess what the question wants; report only what is actually drawn.\n\n"
        "Coordinate system: "
        f"x from {axis.get('x_min', '?')} to {axis.get('x_max', '?')}, "
        f"y from {axis.get('y_min', '?')} to {axis.get('y_max', '?')}. "
        "Grid lines are at integer units and the printed axes cross at (0,0). Read coordinates from the "
        "printed tick numbers.\n\n"
        "Rules:\n"
        "- Printed axes count as present: set required_elements.x_axis / y_axis true when the axes are "
        "visible, whether printed or drawn by the student.\n"
        "- line.detected / required_elements.function_line is true only when the student drew a long "
        "straight (or nearly straight) stroke that is not just retracing a printed axis. Arrowheads, short "
        "ticks, text, equation labels, isolated dots, and strokes that retrace the axes are not the function line.\n"
        "- If the student only wrote text or dots without a line, set line.detected=false.\n"
        "- If the main stroke is clearly curved or zig-zag, set line.is_straight=false.\n"
        "- points_on_line: three points ON the student's line, spread along its length (near both ends and "
        "the middle), as [x, y] in graph units with 0.1 precision, read from the grid.\n"
        "- For a vertical line also give x_value_if_vertical; slope / y_intercept are your reading of the "
        "drawn line (null when vertical).\n"
        "- label_text: transcribe any equation text the student wrote; it is not the line itself.\n"
        "- Ignore small wobble, stroke thickness and slight hand tilt.\n"
        "- If positions cannot be read reliably, lower confidence instead of guessing.\n\n"
        "Return JSON only, exactly in this shape:\n"
        f"{json.dumps(schema, ensure_ascii=False, indent=2)}"
    )


def build_cubic_graph_analysis_prompt(expected_drawing_spec: dict[str, Any]) -> str:
    """Feature-extraction prompt for cubic-function graphs (one curve per canvas).

    The expected equation / centre / turning points are deliberately withheld: the analyzer reports what the
    student drew, correctness is decided by evaluate_cubic_graph.
    """
    axis = expected_drawing_spec.get("axis_range")
    axis = axis if isinstance(axis, dict) else {}
    schema = {
        "drawing_detected": True,
        "recognized_type": "cubic_graph",
        "required_elements": {"x_axis": True, "y_axis": True, "curve": True},
        "curve_count": 1,
        "curves": [
            {
                "detected": True,
                "shape": "cubic | parabola | line | other",
                "right_end": "up | down | unknown",
                "center": [0.0, 0.0],
                "turning_points": [[0.0, 0.0]],
                "x_intercepts": [0.0],
                "points_on_curve": [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0]],
                "label_text": "",
            }
        ],
        "missing_features": [],
        "incorrect_features": [],
        "confidence": 0.0,
        "feedback": "",
    }
    return (
        "You are a strict math graph-reading analyzer. The image is a student's answer drawn on a "
        "cartesian coordinate canvas. The pale grid, the printed x/y axes and the tick numbers are the "
        "system-provided background; the student's pen strokes are darker or colored.\n\n"
        "Task: report, as numbers, the curve the student drew. Do not judge correctness and do "
        "not guess what the question wants; report only what is actually drawn.\n\n"
        "Coordinate system: "
        f"x from {axis.get('x_min', '?')} to {axis.get('x_max', '?')}, "
        f"y from {axis.get('y_min', '?')} to {axis.get('y_max', '?')}. "
        "Grid lines are at integer units and the printed axes cross at (0,0). Read coordinates from the "
        "printed tick numbers.\n\n"
        "Rules:\n"
        "- Printed axes count as present: set required_elements.x_axis / y_axis true when the axes are "
        "visible. Never report a printed axis, a grid line, an arrowhead, a tick, text or an isolated dot as a curve.\n"
        "- Report one entry in curves for each separate stroke-curve the student drew, and set curve_count to "
        "their number. If the student drew nothing curved, curve_count is 0 and curves is empty. Never list "
        "the same stroke twice and never invent a curve to match a count.\n"
        "- shape: 'cubic' for a smooth S-shaped curve of a cubic function (it rises on one side and falls on the other, "
        "with or without a wave in the middle), 'parabola' for a U-shaped curve, 'line' for a straight stroke, otherwise 'other'. "
        "Judge the shape you see, not the intended one.\n"
        "- right_end: whether the right-hand end of the curve goes up or down.\n"
        "- center: the point where the curve changes from bending one way to bending the other way (the middle of the S), "
        "as [x, y] in graph units with 0.1 precision.\n"
        "- turning_points: the local highest and lowest points of the waves of the curve (empty list when the curve never turns back), "
        "each as [x, y] with 0.1 precision.\n"
        "- x_intercepts: the x values where the curve crosses the x axis, 0.1 precision.\n"
        "- points_on_curve: seven points ON the curve, spread along it (both ends, the middle and in between), as [x, y] in graph "
        "units with 0.1 precision, read from the grid.\n"
        "- label_text: transcribe any equation text written next to the curve; it is not the curve itself.\n"
        "- Ignore small wobble, stroke thickness and slight hand tilt. If a curve is partly outside the canvas, "
        "report only the points you can see.\n"
        "- If positions cannot be read reliably, lower confidence instead of guessing.\n\n"
        "Return JSON only, exactly in this shape:\n"
        f"{json.dumps(schema, ensure_ascii=False, indent=2)}"
    )


def build_parabola_graph_analysis_prompt(expected_drawing_spec: dict[str, Any]) -> str:
    """Feature-extraction prompt for parabola graphs (one or several curves on one canvas).

    The expected equations / vertices are deliberately withheld: the analyzer reports what the student drew,
    correctness is decided by evaluate_parabola_graph.
    """
    axis = expected_drawing_spec.get("axis_range")
    axis = axis if isinstance(axis, dict) else {}
    schema = {
        "drawing_detected": True,
        "recognized_type": "parabola_graph",
        "required_elements": {"x_axis": True, "y_axis": True, "curve": True},
        "curve_count": 1,
        "curves": [
            {
                "detected": True,
                "shape": "parabola | line | v_shape | other",
                "opens": "up | down | left | right | unknown",
                "vertex": [0.0, 0.0],
                "points_on_curve": [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0]],
                "label_text": "",
            }
        ],
        "missing_features": [],
        "incorrect_features": [],
        "confidence": 0.0,
        "feedback": "",
    }
    return (
        "You are a strict math graph-reading analyzer. The image is a student's answer drawn on a "
        "cartesian coordinate canvas. The pale grid, the printed x/y axes and the tick numbers are the "
        "system-provided background; the student's pen strokes are darker or colored.\n\n"
        "Task: report, as numbers, every separate curve the student drew. Do not judge correctness and do "
        "not guess what the question wants; report only what is actually drawn.\n\n"
        "Coordinate system: "
        f"x from {axis.get('x_min', '?')} to {axis.get('x_max', '?')}, "
        f"y from {axis.get('y_min', '?')} to {axis.get('y_max', '?')}. "
        "Grid lines are at integer units and the printed axes cross at (0,0). Read coordinates from the "
        "printed tick numbers.\n\n"
        "Rules:\n"
        "- Printed axes count as present: set required_elements.x_axis / y_axis true when the axes are "
        "visible. Never report a printed axis, a grid line, an arrowhead, a tick, text or an isolated dot as a curve.\n"
        "- Report one entry in curves for each separate stroke-curve the student drew, and set curve_count to "
        "their number. If the student drew nothing curved, curve_count is 0 and curves is empty. Never list "
        "the same stroke twice and never invent a curve to match a count.\n"
        "- shape: 'parabola' for a smooth U-shaped curve, 'line' for a straight stroke, 'v_shape' for two "
        "straight segments meeting at a corner, otherwise 'other'. Judge the shape you see, not the intended one.\n"
        "- opens: the direction the curve opens toward (up for a U, down for an upside-down U).\n"
        "- vertex: the turning point of the curve as [x, y] in graph units with 0.1 precision.\n"
        "- points_on_curve: five points ON that curve, spread along it (both ends, both sides of the vertex "
        "and the vertex area), as [x, y] in graph units with 0.1 precision, read from the grid.\n"
        "- label_text: transcribe any equation text written next to the curve; it is not the curve itself.\n"
        "- Ignore small wobble, stroke thickness and slight hand tilt. If a curve is partly outside the canvas, "
        "report only the points you can see.\n"
        "- If positions cannot be read reliably, lower confidence instead of guessing.\n\n"
        "Return JSON only, exactly in this shape:\n"
        f"{json.dumps(schema, ensure_ascii=False, indent=2)}"
    )


def parse_analyzer_json(raw_text: Any) -> dict[str, Any] | None:
    text = str(getattr(raw_text, "text", raw_text) or "").strip()
    if not text:
        return None
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.S | re.I)
    if fence:
        text = fence.group(1).strip()
    else:
        start = text.find("{")
        end = text.rfind("}")
        if start >= 0 and end > start:
            text = text[start : end + 1]
    try:
        parsed = json.loads(text)
    except Exception:
        return None
    return parsed if isinstance(parsed, dict) else None


def validate_analyzer_response(value: dict[str, Any], *, drawing_type: str) -> tuple[bool, dict[str, Any] | list[str]]:
    errors: list[str] = []
    out = dict(value)
    recognized_type = str(out.get("recognized_type") or "").strip()
    if drawing_type == "line_graph" and recognized_type.lower() in LINE_GRAPH_TYPE_ALIASES:
        recognized_type = "line_graph"
        out["recognized_type"] = recognized_type
    if drawing_type in ("parabola_graph", "cubic_graph"):
        # What the student drew is reported per curve (curves[].shape); the model often names a straight line or a
        # V "line_graph" here, which must be graded as a wrong shape, not rejected as an unreadable response.
        recognized_type = drawing_type
        out["recognized_type"] = recognized_type
    if recognized_type and recognized_type not in SUPPORTED_DRAWING_TYPES:
        errors.append("recognized_type_unsupported")
    if recognized_type and recognized_type != drawing_type:
        errors.append("recognized_type_mismatch")
    for key in ("score", "confidence"):
        try:
            out[key] = _clamp01(float(out.get(key, 0.0)))
        except Exception:
            errors.append(f"{key}_invalid")
    if out.get("is_correct") is not None and not isinstance(out.get("is_correct"), bool):
        errors.append("is_correct_invalid")
    for key in ("missing_features", "incorrect_features"):
        if not isinstance(out.get(key), list):
            errors.append(f"{key}_invalid")
            out[key] = []
    for section_key in ("histogram", "frequency_polygon"):
        section = out.get(section_key)
        if isinstance(section, dict) and "estimated_values" in section:
            vals = section.get("estimated_values")
            if not isinstance(vals, list):
                errors.append(f"{section_key}_estimated_values_invalid")
            else:
                normalized_vals = []
                for item in vals:
                    try:
                        normalized_vals.append(float(item))
                    except Exception:
                        errors.append(f"{section_key}_estimated_value_invalid")
                section["estimated_values"] = normalized_vals
    return (False, errors) if errors else (True, out)


def evaluate_histogram_and_frequency_polygon(
    recognized_features: dict[str, Any],
    expected_drawing_spec: dict[str, Any],
) -> dict[str, Any]:
    expected = [float(x) for x in expected_drawing_spec.get("expected_values", [])]
    tolerance = expected_drawing_spec.get("tolerance") if isinstance(expected_drawing_spec.get("tolerance"), dict) else {}
    thresholds = HISTOGRAM_POLYGON_EVALUATION_THRESHOLDS
    value_tol = float(tolerance.get("value", thresholds["value_tolerance_default"]))
    missing: list[str] = []
    incorrect: list[str] = []

    required = recognized_features.get("required_elements") if isinstance(recognized_features.get("required_elements"), dict) else {}
    for element in expected_drawing_spec.get("required_elements", []):
        if not bool(required.get(element)):
            missing.append(str(element))

    hist = recognized_features.get("histogram") if isinstance(recognized_features.get("histogram"), dict) else {}
    poly = recognized_features.get("frequency_polygon") if isinstance(recognized_features.get("frequency_polygon"), dict) else {}

    if not hist.get("detected"):
        missing.append("histogram")
    if not poly.get("detected"):
        missing.append("frequency_polygon")

    expected_count = len(expected)
    if hist.get("bar_count") is not None and int(hist.get("bar_count") or 0) != expected_count:
        incorrect.append("bar_count")
    if poly.get("point_count") is not None and int(poly.get("point_count") or 0) != expected_count:
        incorrect.append("point_count")
    if hist and not hist.get("category_order_correct", True):
        incorrect.append("category_order")
    if hist and not hist.get("baseline_correct", True):
        incorrect.append("baseline")
    if poly and not poly.get("connected_in_order", True):
        incorrect.append("polygon_connection_order")
    if poly and not poly.get("points_near_category_centers", True):
        incorrect.append("polygon_point_positions")

    hist_values = hist.get("estimated_values") if isinstance(hist.get("estimated_values"), list) else []
    poly_values = poly.get("estimated_values") if isinstance(poly.get("estimated_values"), list) else []
    if expected:
        if hist_values and not _values_within_tolerance(hist_values, expected, value_tol):
            incorrect.append("histogram_values")
        if poly_values and not _values_within_tolerance(poly_values, expected, value_tol):
            incorrect.append("polygon_values")
        if not hist_values and hist.get("detected"):
            incorrect.append("histogram_values_missing")
        if not poly_values and poly.get("detected"):
            incorrect.append("polygon_values_missing")

    confidence = _clamp01(float(recognized_features.get("confidence", 0.0) or 0.0))
    element_score = 1.0 - min(
        1.0,
        len(set(missing)) * thresholds["missing_penalty"]
        + len(set(incorrect)) * thresholds["incorrect_penalty"],
    )
    model_score = _clamp01(float(recognized_features.get("score", element_score) or element_score))
    score = round(min(model_score, element_score), 3)

    if confidence < thresholds["confidence_min"]:
        is_correct: bool | None = None
        status = "low_confidence"
    elif score >= thresholds["correct_score_min"] and not missing and not incorrect:
        is_correct = True
        status = "success"
    elif score < thresholds["wrong_score_max"] or missing or incorrect:
        is_correct = False
        status = "success"
    else:
        is_correct = None
        status = "low_confidence"

    feedback = _build_feedback(is_correct, missing, incorrect)
    return {
        "status": status,
        "is_correct": is_correct,
        "score": score,
        "confidence": confidence,
        "missing_features": sorted(set(missing)),
        "incorrect_features": sorted(set(incorrect)),
        "feedback": feedback,
    }


def evaluate_histogram(recognized_features: dict[str, Any], expected_drawing_spec: dict[str, Any]) -> dict[str, Any]:
    adapted = dict(recognized_features)
    req = dict(adapted.get("required_elements") or {})
    req["frequency_polygon"] = True
    adapted["required_elements"] = req
    # A histogram-only question never requires a frequency polygon.
    expected = expected_drawing_spec.get("expected_values", [])
    adapted["frequency_polygon"] = {
        "detected": True, "point_count": len(expected), "estimated_values": expected,
        "connected_in_order": True, "points_near_category_centers": True,
    }
    result = evaluate_histogram_and_frequency_polygon(adapted, expected_drawing_spec)
    if result.get("is_correct") is True:
        result["feedback"] = "圖形作答正確，各組柱高與直方圖的位置都符合題目。"
    return result


def evaluate_frequency_polygon(recognized_features: dict[str, Any], expected_drawing_spec: dict[str, Any]) -> dict[str, Any]:
    adapted = dict(recognized_features)
    req = dict(adapted.get("required_elements") or {})
    req.setdefault("histogram_bars", True)
    adapted["required_elements"] = req
    adapted.setdefault("histogram", {"detected": True, "bar_count": len(expected_drawing_spec.get("expected_values", [])), "estimated_values": expected_drawing_spec.get("expected_values", []), "category_order_correct": True, "baseline_correct": True})
    return evaluate_histogram_and_frequency_polygon(adapted, expected_drawing_spec)


def evaluate_not_implemented(recognized_features: dict[str, Any], expected_drawing_spec: dict[str, Any]) -> dict[str, Any]:
    _ = recognized_features
    _ = expected_drawing_spec
    return _result("analysis_unavailable", None, feedback="drawing_evaluator_not_implemented", system_error=True)


LINE_GRAPH_TYPE_ALIASES = frozenset(
    {
        "line_graph",
        "function_graph",
        "linear_function",
        "linear_function_graph",
        "constant_function",
        "line",
        "straight_line",
        "linear_graph",
        "horizontal_line",
        "vertical_line",
    }
)

PARABOLA_GRAPH_TYPE_ALIASES = frozenset(
    {"parabola_graph", "parabola", "quadratic_graph", "quadratic_function", "quadratic_function_graph", "function_graph", "u_curve"}
)

# Distances are in graph units (one grid cell = 1).  Between accept and reject
# the verdict is None (low confidence), never a guessed pass.
LINE_GRAPH_EVALUATION_THRESHOLDS = {
    "confidence_min": 0.60,
    "point_accept": 0.40,
    "point_reject": 0.80,
    "slope_accept_abs": 0.12,
    "slope_accept_rel": 0.12,
    "slope_reject_abs": 0.30,
    "slope_reject_rel": 0.30,
    "intercept_accept": 0.45,
    "intercept_reject": 0.90,
    "min_point_span": 2.0,
}

_LINE_GRAPH_CORRECT_FEEDBACK = "圖形作答正確，所畫直線的位置與斜率都符合題目。"


def _float_or_none(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if number == number and abs(number) != float("inf") else None


def _as_points(raw: Any) -> list[tuple[float, float]]:
    points: list[tuple[float, float]] = []
    if not isinstance(raw, (list, tuple)):
        return points
    for item in raw:
        if isinstance(item, dict):
            x, y = _float_or_none(item.get("x")), _float_or_none(item.get("y"))
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            x, y = _float_or_none(item[0]), _float_or_none(item[1])
        else:
            continue
        if x is not None and y is not None:
            points.append((x, y))
    return points


def _line_through(p: tuple[float, float], q: tuple[float, float]) -> dict[str, Any] | None:
    (x1, y1), (x2, y2) = p, q
    if abs(x2 - x1) < 1e-9 and abs(y2 - y1) < 1e-9:
        return None
    if abs(x2 - x1) < 1e-9:
        return {"vertical": True, "x": x1}
    slope = (y2 - y1) / (x2 - x1)
    return {"vertical": False, "m": slope, "b": y1 - slope * x1}


def _expected_line_geometry(spec: dict[str, Any]) -> dict[str, Any] | None:
    expected_line = spec.get("expected_line") if isinstance(spec.get("expected_line"), dict) else {}
    points = _as_points(expected_line.get("points"))
    if len(points) >= 2:
        geometry = _line_through(points[0], points[-1])
        if geometry is not None:
            return geometry
    slope, intercept = _float_or_none(spec.get("slope")), _float_or_none(spec.get("y_intercept"))
    if slope is not None and intercept is not None:
        return {"vertical": False, "m": slope, "b": intercept}
    return None


def _distance_to_line(point: tuple[float, float], geometry: dict[str, Any]) -> float:
    x, y = point
    if geometry["vertical"]:
        return abs(x - geometry["x"])
    m, b = geometry["m"], geometry["b"]
    return abs(m * x - y + b) / (m * m + 1) ** 0.5


def _drawn_line_geometry(line: dict[str, Any]) -> tuple[dict[str, Any] | None, list[tuple[float, float]]]:
    """Geometry of the drawn line: from the farthest pair of read points, else reported parameters."""
    points = _as_points(line.get("points_on_line"))
    best: tuple[float, tuple[float, float], tuple[float, float]] | None = None
    for i, p in enumerate(points):
        for q in points[i + 1 :]:
            span = ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** 0.5
            if best is None or span > best[0]:
                best = (span, p, q)
    if best is not None and best[0] >= LINE_GRAPH_EVALUATION_THRESHOLDS["min_point_span"]:
        return _line_through(best[1], best[2]), points
    x_vertical = _float_or_none(line.get("x_value_if_vertical"))
    if str(line.get("orientation") or "").strip().lower() == "vertical" and x_vertical is not None:
        return {"vertical": True, "x": x_vertical}, []
    slope, intercept = _float_or_none(line.get("slope")), _float_or_none(line.get("y_intercept"))
    if slope is not None and intercept is not None:
        return {"vertical": False, "m": slope, "b": intercept}, []
    if x_vertical is not None:
        return {"vertical": True, "x": x_vertical}, []
    return None, []


def _compare_line_geometry(
    drawn: dict[str, Any],
    expected: dict[str, Any],
    points: list[tuple[float, float]],
) -> tuple[bool | None, list[str]]:
    th = LINE_GRAPH_EVALUATION_THRESHOLDS
    if points:
        worst = max(_distance_to_line(p, expected) for p in points)
        if worst > th["point_reject"]:
            return False, ["line_position"]
        position_ok = worst <= th["point_accept"]
    else:
        position_ok = True
    if expected["vertical"] or drawn["vertical"]:
        if expected["vertical"] and drawn["vertical"]:
            gap = abs(drawn["x"] - expected["x"])
            if gap > th["point_reject"]:
                return False, ["line_position"]
            return (True, []) if gap <= th["point_accept"] and position_ok else (None, [])

        def _inverse_slope(geometry: dict[str, Any]) -> float:
            if geometry["vertical"]:
                return 0.0
            return float("inf") if geometry["m"] == 0 else 1.0 / geometry["m"]

        inverse_gap = abs(_inverse_slope(drawn) - _inverse_slope(expected))
        if inverse_gap > th["slope_reject_abs"]:
            return False, ["line_slope"]
        if inverse_gap <= th["slope_accept_abs"] and points and position_ok:
            return True, []
        return None, []
    slope_gap = abs(drawn["m"] - expected["m"])
    intercept_gap = abs(drawn["b"] - expected["b"])
    scale = abs(expected["m"])
    if slope_gap > max(th["slope_reject_abs"], th["slope_reject_rel"] * scale):
        return False, ["line_slope"]
    if intercept_gap > th["intercept_reject"]:
        return False, ["line_intercept"]
    slope_ok = slope_gap <= max(th["slope_accept_abs"], th["slope_accept_rel"] * scale)
    intercept_ok = intercept_gap <= th["intercept_accept"] or (points and position_ok)
    if slope_ok and intercept_ok and position_ok:
        return True, []
    return None, []


def evaluate_line_graph(
    recognized_features: dict[str, Any],
    expected_drawing_spec: dict[str, Any],
) -> dict[str, Any]:
    th = LINE_GRAPH_EVALUATION_THRESHOLDS
    required = recognized_features.get("required_elements")
    required = required if isinstance(required, dict) else {}
    line = recognized_features.get("line")
    line = line if isinstance(line, dict) else {}
    confidence = _clamp01(_float_or_none(recognized_features.get("confidence")) or 0.0)
    axes_on_canvas = isinstance(expected_drawing_spec.get("axis_range"), dict)

    missing: list[str] = []
    for element in expected_drawing_spec.get("required_elements", []):
        if element == "function_line":
            continue
        if element in {"x_axis", "y_axis"} and axes_on_canvas:
            continue
        if not required.get(element):
            missing.append(str(element))
    if not line.get("detected"):
        missing.append("function_line")

    incorrect: list[str] = []
    verdict: bool | None
    expected = _expected_line_geometry(expected_drawing_spec)
    if missing:
        verdict = False
    elif line.get("is_straight") is False:
        verdict = False
        incorrect.append("line_shape")
    elif expected is None:
        return _result("missing_spec", None, feedback="本題圖形批改設定尚未完成，這次不計入答錯。", system_error=True)
    else:
        drawn, points = _drawn_line_geometry(line)
        if drawn is None:
            verdict = None
        else:
            verdict, reasons = _compare_line_geometry(drawn, expected, points)
            incorrect.extend(reasons)

    if confidence < th["confidence_min"]:
        verdict = None
    status = "success" if verdict is not None else "low_confidence"
    score = 1.0 if verdict is True else (0.0 if verdict is False else 0.5)
    return {
        "status": status,
        "is_correct": verdict,
        "score": score,
        "confidence": confidence,
        "missing_features": sorted(set(missing)),
        "incorrect_features": sorted(set(incorrect)),
        "feedback": _build_feedback(verdict, missing, incorrect, correct_text=_LINE_GRAPH_CORRECT_FEEDBACK),
    }


# --- linear_inequality_region: boundary lines (solid / dashed) + shaded half-plane intersection ------

INEQUALITY_REGION_THRESHOLDS = {
    "confidence_min": 0.60,
    "point_accept": 0.60,
    "point_reject": 1.20,
    "min_point_span": 2.0,
    "probe_margin": 0.75,
    "probe_margin_fine": 0.4,
    "max_probe_points": 12,
}


def _spec_relations(spec: dict[str, Any]) -> list[dict[str, Any]]:
    relations = []
    for rel in spec.get("relations") or []:
        line = rel.get("line") if isinstance(rel, dict) else None
        if not isinstance(line, (list, tuple)) or len(line) != 3:
            continue
        coefficients = [_float_or_none(v) for v in line]
        if None in coefficients or (coefficients[0] == 0 and coefficients[1] == 0):
            continue
        relations.append({"a": coefficients[0], "b": coefficients[1], "c": coefficients[2],
                          "boundary": "dashed" if str(rel.get("boundary")).lower() == "dashed" else "solid"})
    return relations


def _relation_value(rel: dict[str, Any], x: float, y: float) -> float:
    return (rel["a"] * x + rel["b"] * y + rel["c"]) / (rel["a"] ** 2 + rel["b"] ** 2) ** 0.5


def inequality_region_probe_points(spec: dict[str, Any]) -> list[dict[str, Any]]:
    """Deterministic grid points away from every boundary, half inside / half outside the region.

    Integer grid points first; thin regions (a strip between parallel lines) fall back to a half-unit grid.
    """
    relations = _spec_relations(spec)
    axis = spec.get("axis_range") if isinstance(spec.get("axis_range"), dict) else {}
    x_min, x_max = int(axis.get("x_min", -6)), int(axis.get("x_max", 6))
    y_min, y_max = int(axis.get("y_min", -6)), int(axis.get("y_max", 6))
    half = INEQUALITY_REGION_THRESHOLDS["max_probe_points"] // 2

    def collect(step_count: int, margin: float) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
        inside: list[tuple[float, float]] = []
        outside: list[tuple[float, float]] = []
        for ix in range((x_min + 1) * step_count, x_max * step_count):
            for iy in range((y_min + 1) * step_count, y_max * step_count):
                x, y = ix / step_count, iy / step_count
                if ix == 0 or iy == 0:
                    continue
                values = [_relation_value(rel, x, y) for rel in relations]
                if any(abs(v) < margin for v in values):
                    continue
                (inside if all(v > 0 for v in values) else outside).append((x, y))
        return inside, outside

    inside, outside = collect(1, INEQUALITY_REGION_THRESHOLDS["probe_margin"])
    if len(inside) < 2 or len(outside) < 2:
        inside, outside = collect(2, INEQUALITY_REGION_THRESHOLDS["probe_margin_fine"])

    def spread(points: list[tuple[float, float]], count: int) -> list[tuple[float, float]]:
        if len(points) <= count:
            return points
        step = len(points) / count
        return [points[int(i * step)] for i in range(count)]

    chosen = [(p, True) for p in spread(inside, half)] + [(p, False) for p in spread(outside, half)]
    return [{"x": p[0], "y": p[1], "expected": flag} for p, flag in chosen]


def build_inequality_region_analysis_prompt(expected_drawing_spec: dict[str, Any]) -> str:
    """Feature-extraction prompt for a shaded region bounded by straight lines.

    Expected lines, line styles and the shaded side are deliberately withheld: the analyzer reports
    what the student drew and answers neutral "is this grid point shaded?" questions;
    ``evaluate_linear_inequality_region`` decides.
    """
    axis = expected_drawing_spec.get("axis_range")
    axis = axis if isinstance(axis, dict) else {}
    probes = [{"x": p["x"], "y": p["y"]} for p in inequality_region_probe_points(expected_drawing_spec)]
    schema = {
        "drawing_detected": True,
        "recognized_type": "linear_inequality_region",
        "required_elements": {"x_axis": True, "y_axis": True},
        "lines": [
            {"points_on_line": [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0]], "style": "solid | dashed | unknown"}
        ],
        "shaded_region_detected": True,
        "probe_points": [{"x": 0, "y": 0, "shaded": True}],
        "missing_features": [],
        "incorrect_features": [],
        "confidence": 0.0,
        "feedback": "",
    }
    return (
        "You are a strict math graph-reading analyzer. The image is a student's answer drawn on a "
        "cartesian coordinate canvas. The pale grid, the printed x/y axes and the tick numbers are the "
        "system-provided background; the student's pen strokes and shading are darker or colored.\n\n"
        "Task: report what the student drew. Do not judge correctness and do not guess what the question wants.\n\n"
        "Coordinate system: "
        f"x from {axis.get('x_min', '?')} to {axis.get('x_max', '?')}, "
        f"y from {axis.get('y_min', '?')} to {axis.get('y_max', '?')}. "
        "Grid lines are at integer units and the printed axes cross at (0,0). Read coordinates from the printed tick numbers.\n\n"
        "Rules:\n"
        "- lines: one entry per straight boundary line the student drew (ignore the printed axes and grid). "
        "points_on_line: three points ON that line, spread along its length, as [x, y] in graph units with 0.1 precision. "
        "style: 'dashed' when the stroke is broken into dashes, 'solid' when continuous, 'unknown' if unclear.\n"
        "- shaded_region_detected: true only when the student colored, hatched or scribbled over an area (not just lines).\n"
        "- probe_points: for EACH point listed below, say whether that grid point lies inside the area the student "
        "shaded (hatched / colored / filled). Points on drawn lines do not count as shaded by the line itself. "
        "Answer false when the student shaded nothing or the point is clearly outside the shaded area.\n"
        "- Ignore small stroke wobble and thickness. If positions cannot be read reliably, lower confidence instead of guessing.\n\n"
        f"Probe points: {json.dumps(probes)}\n\n"
        "Return JSON only, exactly in this shape:\n"
        f"{json.dumps(schema, ensure_ascii=False, indent=2)}"
    )


def _line_gap(points: list[tuple[float, float]], rel: dict[str, Any]) -> float:
    return max(abs(_relation_value(rel, x, y)) for x, y in points)


def evaluate_linear_inequality_region(
    recognized_features: dict[str, Any],
    expected_drawing_spec: dict[str, Any],
) -> dict[str, Any]:
    th = INEQUALITY_REGION_THRESHOLDS
    relations = _spec_relations(expected_drawing_spec)
    if not relations:
        return _result("missing_spec", None, feedback="本題圖形批改設定尚未完成，這次不計入答錯。", system_error=True)
    confidence = _clamp01(_float_or_none(recognized_features.get("confidence")) or 0.0)
    required = recognized_features.get("required_elements")
    required = required if isinstance(required, dict) else {}
    axes_on_canvas = isinstance(expected_drawing_spec.get("axis_range"), dict)

    missing: list[str] = []
    incorrect: list[str] = []
    for element in expected_drawing_spec.get("required_elements", []):
        if element in {"x_axis", "y_axis"} and axes_on_canvas:
            continue
        if element in {"boundary_lines", "shaded_region"}:
            continue
        if not required.get(element):
            missing.append(str(element))

    drawn_lines = []
    for line in recognized_features.get("lines") or []:
        if not isinstance(line, dict):
            continue
        points = _as_points(line.get("points_on_line"))
        span = max((((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** 0.5 for p in points for q in points), default=0.0)
        if len(points) >= 2 and span >= th["min_point_span"]:
            drawn_lines.append({"points": points, "style": str(line.get("style") or "unknown").strip().lower()})

    undecided = False
    used: set[int] = set()
    for rel in relations:
        gaps = [(_line_gap(line["points"], rel), index) for index, line in enumerate(drawn_lines) if index not in used]
        if not gaps:
            missing.append("boundary_lines")
            continue
        gap, index = min(gaps)
        if gap > th["point_reject"]:
            incorrect.append("boundary_line_position")
            continue
        if gap > th["point_accept"]:
            undecided = True
            continue
        used.add(index)
        drawn_style = drawn_lines[index]["style"]
        if drawn_style in {"solid", "dashed"} and drawn_style != rel["boundary"]:
            incorrect.append("boundary_style")
    if len(drawn_lines) > len(relations) and not missing and not incorrect:
        incorrect.append("extra_boundary_line")

    answered: dict[tuple[int, int], bool] = {}
    for item in recognized_features.get("probe_points") or []:
        if isinstance(item, dict) and isinstance(item.get("shaded"), bool):
            x, y = _float_or_none(item.get("x")), _float_or_none(item.get("y"))
            if x is not None and y is not None:
                answered[(round(x * 2), round(y * 2))] = item["shaded"]
    shaded_wrong = False
    shaded_unanswered = False
    for probe in inequality_region_probe_points(expected_drawing_spec):
        key = (round(probe["x"] * 2), round(probe["y"] * 2))
        if key not in answered:
            shaded_unanswered = True
        elif answered[key] != probe["expected"]:
            shaded_wrong = True
    if not recognized_features.get("shaded_region_detected") and not any(answered.values()):
        missing.append("shaded_region")
    elif shaded_wrong:
        incorrect.append("shaded_region")
    elif shaded_unanswered:
        undecided = True

    verdict: bool | None
    if missing or incorrect:
        verdict = False
    elif undecided:
        verdict = None
    else:
        verdict = True
    if confidence < th["confidence_min"]:
        verdict = None
    status = "success" if verdict is not None else "low_confidence"
    score = 1.0 if verdict is True else (0.0 if verdict is False else 0.5)
    return {
        "status": status,
        "is_correct": verdict,
        "score": score,
        "confidence": confidence,
        "missing_features": sorted(set(missing)),
        "incorrect_features": sorted(set(incorrect)),
        "feedback": _build_feedback(verdict, missing, incorrect, correct_text="圖形作答正確，邊界直線、線型與鋪色區域都符合題目。"),
    }


# --- parabola_graph: curve shape, opening direction, vertex and required points, one-to-one curve matching ------

PARABOLA_GRAPH_THRESHOLDS = {
    "confidence_min": 0.60,
    "point_accept": 0.50,
    "point_reject": 1.00,
    "vertex_accept": 0.60,
    "vertex_reject": 1.20,
    "min_points": 3,
    "axis_retrace": 0.20,
}

_PARABOLA_CORRECT_FEEDBACK = "圖形作答正確，所畫拋物線的開口、頂點與位置都符合題目。"


def _parabola_distance(point: tuple[float, float], parabola: dict[str, Any]) -> float:
    """Hand-drawing error against y = a(x-h)^2 + k: the smaller of the vertical and the horizontal offset.

    Vertical offset is the natural error on the flat part of a parabola, horizontal offset on the steep part
    (a point on a steep branch is never judged by its huge vertical gap, nor excused by a diagonal shortcut)."""
    a, h, k = parabola["a"], parabola["h"], parabola["k"]
    x, y = point
    vertical = abs(y - (a * (x - h) ** 2 + k))
    ratio = (y - k) / a
    if ratio < 0:
        return vertical
    root = ratio ** 0.5
    return min(vertical, abs(x - (h + root)), abs(x - (h - root)))


def _expected_parabolas(spec: dict[str, Any]) -> list[dict[str, Any]] | None:
    raw = spec.get("expected_parabolas")
    if not isinstance(raw, list) or not raw:
        return None
    out = []
    for item in raw:
        if not isinstance(item, dict):
            return None
        a = _float_or_none(item.get("a"))
        vertex = _as_points([item.get("vertex")])
        if a is None or a == 0 or not vertex:
            return None
        out.append({"a": a, "h": vertex[0][0], "k": vertex[0][1], "opens": "up" if a > 0 else "down"})
    return out


def _is_axis_retrace(points: list[tuple[float, float]]) -> bool:
    tol = PARABOLA_GRAPH_THRESHOLDS["axis_retrace"]
    return bool(points) and (all(abs(y) <= tol for _x, y in points) or all(abs(x) <= tol for x, _y in points))


def _drawn_curves(features: dict[str, Any]) -> list[dict[str, Any]]:
    curves = []
    for raw in features.get("curves") or []:
        if not isinstance(raw, dict) or not raw.get("detected", True):
            continue
        points = _as_points(raw.get("points_on_curve"))
        vertex = _as_points([raw.get("vertex")])
        if _is_axis_retrace(points) or str(raw.get("shape") or "").strip().lower() == "axis":
            continue  # a printed axis retraced is not a student curve
        curves.append({"shape": str(raw.get("shape") or "").strip().lower(), "opens": str(raw.get("opens") or "").strip().lower(),
                       "vertex": vertex[0] if vertex else None, "points": points})
    return curves


def _compare_parabola(drawn: dict[str, Any], expected: dict[str, Any]) -> tuple[bool | None, list[str], float]:
    """(verdict, incorrect features, mismatch cost) of one drawn curve against one expected parabola."""
    th = PARABOLA_GRAPH_THRESHOLDS
    if drawn["shape"] in {"line", "v_shape", "other"}:
        return False, ["curve_shape"], 99.0
    if drawn["opens"] in {"up", "down"} and drawn["opens"] != expected["opens"]:
        return False, ["opening_direction"], 99.0
    if len(drawn["points"]) < th["min_points"]:
        return None, [], 50.0
    worst = max(_parabola_distance(p, expected) for p in drawn["points"])
    cost = sum(_parabola_distance(p, expected) for p in drawn["points"]) / len(drawn["points"])
    gap = None
    if drawn["vertex"] is not None:
        gap = ((drawn["vertex"][0] - expected["h"]) ** 2 + (drawn["vertex"][1] - expected["k"]) ** 2) ** 0.5
        cost += 0.5 * gap
    incorrect = []
    if gap is not None and gap > th["vertex_reject"]:
        incorrect.append("vertex_position")
    if worst > th["point_reject"]:
        incorrect.append("curve_position")
    if incorrect:
        return False, incorrect, cost
    if worst <= th["point_accept"] and (gap is None or gap <= th["vertex_accept"]):
        return True, [], cost
    return None, [], cost


def evaluate_parabola_graph(
    recognized_features: dict[str, Any],
    expected_drawing_spec: dict[str, Any],
) -> dict[str, Any]:
    th = PARABOLA_GRAPH_THRESHOLDS
    required = recognized_features.get("required_elements")
    required = required if isinstance(required, dict) else {}
    confidence = _clamp01(_float_or_none(recognized_features.get("confidence")) or 0.0)
    expected = _expected_parabolas(expected_drawing_spec)
    if expected is None:
        return _result("missing_spec", None, feedback="本題圖形批改設定尚未完成，這次不計入答錯。", system_error=True)
    axes_on_canvas = isinstance(expected_drawing_spec.get("axis_range"), dict)
    missing: list[str] = []
    for element in expected_drawing_spec.get("required_elements", []):
        if element in {"parabola_curve", "curve"}:
            continue
        if element in {"x_axis", "y_axis"} and axes_on_canvas:
            continue
        if not required.get(element):
            missing.append(str(element))
    drawn = _drawn_curves(recognized_features)
    incorrect: list[str] = []
    verdict: bool | None
    if missing or not drawn:
        verdict = False
        if not drawn:
            missing.append("parabola_curve")
    elif len(drawn) < len(expected):
        verdict = False
        missing.append("parabola_curve")
    elif len(drawn) > len(expected):
        verdict = False
        incorrect.append("extra_curve")
    else:
        # one-to-one assignment (at most a handful of curves): the cheapest total mismatch wins, so a single
        # drawn curve can never be counted for two expected curves.
        best: tuple[float, tuple[int, ...]] | None = None
        for perm in itertools.permutations(range(len(drawn))):
            total = sum(_compare_parabola(drawn[d], expected[e])[2] for e, d in enumerate(perm))
            if best is None or total < best[0]:
                best = (total, perm)
        verdicts: list[bool | None] = []
        for e, d in enumerate(best[1]):
            v, bad, _cost = _compare_parabola(drawn[d], expected[e])
            verdicts.append(v)
            incorrect.extend(bad)
        if any(v is False for v in verdicts):
            verdict = False
        elif all(v is True for v in verdicts):
            verdict = True
        else:
            verdict = None
    if confidence < th["confidence_min"]:
        verdict = None
    status = "success" if verdict is not None else "low_confidence"
    score = 1.0 if verdict is True else (0.0 if verdict is False else 0.5)
    return {
        "status": status,
        "is_correct": verdict,
        "score": score,
        "confidence": confidence,
        "missing_features": sorted(set(missing)),
        "incorrect_features": sorted(set(incorrect)),
        "feedback": _build_feedback(verdict, missing, incorrect, correct_text=_PARABOLA_CORRECT_FEEDBACK),
    }


# --- cubic_graph: curve shape, end behaviour, centre, turning points and zeros of one cubic curve ----------------------------

CUBIC_GRAPH_THRESHOLDS = {
    "confidence_min": 0.60,
    "point_accept": 0.50,
    "point_reject": 1.00,
    "center_accept": 0.70,
    "center_reject": 1.30,
    "feature_accept": 0.90,
    "feature_reject": 1.80,
    "min_points": 4,
}


def _cubic_distance(point: tuple[float, float], cubic: dict[str, Any]) -> float:
    """Hand-drawing error against y = a(x-h)^3 + p(x-h) + k: the smaller of the vertical and the horizontal offset
    (the flat part of the curve is judged vertically, the steep part horizontally)."""
    import numpy as np

    a, p, h, k = cubic["a"], cubic["p"], cubic["h"], cubic["k"]
    x, y = point
    vertical = abs(y - (a * (x - h) ** 3 + p * (x - h) + k))
    roots = np.roots([a, 0.0, p, k - y])
    real = [float(r.real) + h for r in roots if abs(r.imag) < 1e-7]
    horizontal = min((abs(x - r) for r in real), default=vertical)
    return min(vertical, horizontal)


def _expected_cubics(spec: dict[str, Any]) -> list[dict[str, Any]] | None:
    raw = spec.get("expected_cubics")
    if not isinstance(raw, list) or not raw:
        return None
    out = []
    for item in raw:
        if not isinstance(item, dict):
            return None
        a, p = _float_or_none(item.get("a")), _float_or_none(item.get("p"))
        center = _as_points([item.get("center")])
        if a is None or a == 0 or p is None or not center:
            return None
        out.append({"a": a, "p": p, "h": center[0][0], "k": center[0][1], "right_end": "up" if a > 0 else "down",
                    "turning": _as_points(item.get("turning_points") or []),
                    "zeros": sorted(v for v in (_float_or_none(z) for z in (item.get("x_intercepts") or [])) if v is not None)})
    return out


def _drawn_cubic_curves(features: dict[str, Any]) -> list[dict[str, Any]]:
    curves = []
    for raw in features.get("curves") or []:
        if not isinstance(raw, dict) or not raw.get("detected", True):
            continue
        points = _as_points(raw.get("points_on_curve"))
        if _is_axis_retrace(points) or str(raw.get("shape") or "").strip().lower() == "axis":
            continue  # a printed axis retraced is not a student curve
        center = _as_points([raw.get("center")])
        zeros = [v for v in (_float_or_none(z) for z in (raw.get("x_intercepts") or []) if not isinstance(z, (list, dict))) if v is not None]
        curves.append({"shape": str(raw.get("shape") or "").strip().lower(), "right_end": str(raw.get("right_end") or "").strip().lower(),
                       "center": center[0] if center else None, "turning": _as_points(raw.get("turning_points") or []),
                       "zeros": sorted(zeros), "points": points})
    return curves


def _match_features(drawn: list[tuple[float, float]], expected: list[tuple[float, float]]) -> bool | None:
    """Turning points: equal counts and every one close -> True, a clearly misplaced one -> False, a count that differs
    (the reader may have missed or invented a wave) -> None."""
    th = CUBIC_GRAPH_THRESHOLDS
    if len(drawn) != len(expected):
        return None
    left, right = sorted(drawn), sorted(expected)
    gaps = [((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 for a, b in zip(left, right)]
    if any(g > th["feature_reject"] for g in gaps):
        return False
    return True if all(g <= th["feature_accept"] for g in gaps) else None


def _compare_cubic(drawn: dict[str, Any], expected: dict[str, Any]) -> tuple[bool | None, list[str], float]:
    th = CUBIC_GRAPH_THRESHOLDS
    if drawn["shape"] in {"line", "parabola", "other", "v_shape"}:
        return False, ["curve_shape"], 99.0
    if drawn["right_end"] in {"up", "down"} and drawn["right_end"] != expected["right_end"]:
        return False, ["end_behavior"], 99.0
    if len(drawn["points"]) < th["min_points"]:
        return None, [], 50.0
    distances = [_cubic_distance(p, expected) for p in drawn["points"]]
    worst, cost = max(distances), sum(distances) / len(distances)
    gap = None
    if drawn["center"] is not None:
        gap = ((drawn["center"][0] - expected["h"]) ** 2 + (drawn["center"][1] - expected["k"]) ** 2) ** 0.5
        cost += 0.5 * gap
    incorrect = []
    if gap is not None and gap > th["center_reject"]:
        incorrect.append("center_position")
    if worst > th["point_reject"]:
        incorrect.append("curve_position")
    turning = _match_features(drawn["turning"], expected["turning"])
    if turning is False:
        incorrect.append("turning_points")
    zeros = None
    if len(drawn["zeros"]) == len(expected["zeros"]) and expected["zeros"]:
        gaps = [abs(a - b) for a, b in zip(drawn["zeros"], expected["zeros"])]
        zeros = False if any(g > th["feature_reject"] for g in gaps) else (True if all(g <= th["feature_accept"] for g in gaps) else None)
        if zeros is False:
            incorrect.append("x_intercepts")
    if incorrect:
        return False, incorrect, cost
    centre_ok = gap is None or gap <= th["center_accept"]
    if worst <= th["point_accept"] and centre_ok and turning is not None and zeros is not False:
        return True, [], cost
    if worst <= th["point_accept"] and centre_ok and not expected["turning"] and not drawn["turning"]:
        return True, [], cost
    return None, [], cost


def evaluate_cubic_graph(
    recognized_features: dict[str, Any],
    expected_drawing_spec: dict[str, Any],
) -> dict[str, Any]:
    th = CUBIC_GRAPH_THRESHOLDS
    required = recognized_features.get("required_elements")
    required = required if isinstance(required, dict) else {}
    confidence = _clamp01(_float_or_none(recognized_features.get("confidence")) or 0.0)
    expected = _expected_cubics(expected_drawing_spec)
    if expected is None:
        return _result("missing_spec", None, feedback="本題圖形批改設定尚未完成，這次不計入答錯。", system_error=True)
    axes_on_canvas = isinstance(expected_drawing_spec.get("axis_range"), dict)
    missing: list[str] = []
    for element in expected_drawing_spec.get("required_elements", []):
        if element in {"cubic_curve", "curve"}:
            continue
        if element in {"x_axis", "y_axis"} and axes_on_canvas:
            continue
        if not required.get(element):
            missing.append(str(element))
    drawn = _drawn_cubic_curves(recognized_features)
    incorrect: list[str] = []
    verdict: bool | None
    if missing or not drawn:
        verdict = False
        if not drawn:
            missing.append("cubic_curve")
    elif len(drawn) < len(expected):
        verdict = False
        missing.append("cubic_curve")
    elif len(drawn) > len(expected):
        verdict = False
        incorrect.append("extra_curve")
    else:
        best: tuple[float, tuple[int, ...]] | None = None
        for perm in itertools.permutations(range(len(drawn))):
            total = sum(_compare_cubic(drawn[d], expected[e])[2] for e, d in enumerate(perm))
            if best is None or total < best[0]:
                best = (total, perm)
        verdicts: list[bool | None] = []
        for e, d in enumerate(best[1]):
            v, bad, _cost = _compare_cubic(drawn[d], expected[e])
            verdicts.append(v)
            incorrect.extend(bad)
        if any(v is False for v in verdicts):
            verdict = False
        elif all(v is True for v in verdicts):
            verdict = True
        else:
            verdict = None
    if confidence < th["confidence_min"]:
        verdict = None
    status = "success" if verdict is not None else "low_confidence"
    score = 1.0 if verdict is True else (0.0 if verdict is False else 0.5)
    return {
        "status": status,
        "is_correct": verdict,
        "score": score,
        "confidence": confidence,
        "missing_features": sorted(set(missing)),
        "incorrect_features": sorted(set(incorrect)),
        "feedback": _build_feedback(verdict, missing, incorrect, correct_text="圖形作答正確，所畫三次函數的形狀、對稱中心與位置都符合題目。"),
    }


DRAWING_EVALUATOR_REGISTRY.update(
    {
        "histogram": evaluate_histogram,
        "frequency_polygon": evaluate_frequency_polygon,
        "histogram_and_frequency_polygon": evaluate_histogram_and_frequency_polygon,
        "bar_chart": evaluate_not_implemented,
        "line_chart": evaluate_not_implemented,
        "coordinate_point_plot": evaluate_not_implemented,
        "line_graph": evaluate_line_graph,
        "parabola_graph": evaluate_parabola_graph,
        "cubic_graph": evaluate_cubic_graph,
        "linear_inequality_region": evaluate_linear_inequality_region,
    }
)


def _resolve_analyzer_role() -> dict[str, Any]:
    requested_role = "drawing_analyzer"
    resolved_role = "vision_analyzer"
    try:
        from core.ai_settings import get_effective_model_config
        from core.ai_wrapper import resolve_gemini_api_key

        cfg = get_effective_model_config(resolved_role)
        provider = str(cfg.get("provider", "")).strip().lower()
        model = str(cfg.get("model", "")).strip()
        api_key, key_source = resolve_gemini_api_key()
        logger.info(
            "[AI CONFIG RESOLVE] requested_role=%s resolved_role=%s provider=%s model=%s api_key_source=%s",
            requested_role,
            resolved_role,
            provider,
            model,
            key_source or "",
        )
        if provider in {"google", "gemini"} and not api_key:
            return {"available": False, "analyzer": f"{resolved_role}:{provider}:{model}", "reason": "missing_api_key"}
        return {"available": True, "analyzer": f"{resolved_role}:{provider}:{model}", "role": resolved_role}
    except Exception as exc:
        logger.warning("[DRAWING ANALYZER] role_resolution_failed=%s", type(exc).__name__)
        return {"available": False, "analyzer": resolved_role, "reason": type(exc).__name__}


def _call_vision_analyzer(prompt: str, image_bytes: bytes, analyzer_status: dict[str, Any]) -> str:
    from core.ai_wrapper import call_ai_with_retry, get_ai_client

    suffix = ".png"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(image_bytes)
        tmp_path = Path(tmp.name)
    try:
        client = get_ai_client(str(analyzer_status.get("role") or "vision_analyzer"))
        response = call_ai_with_retry(client, prompt, image_path=str(tmp_path), max_retries=1, retry_delay=0, timeout=90)
        return str(getattr(response, "text", response) or "")
    finally:
        try:
            tmp_path.unlink(missing_ok=True)
        except Exception:
            pass


def _decode_image_data_url(image_data_url: str) -> bytes | None:
    text = str(image_data_url or "").strip()
    if not text:
        return None
    if "," in text and text.lower().startswith("data:image/"):
        text = text.split(",", 1)[1]
    try:
        return base64.b64decode(text, validate=True)
    except Exception:
        return None


def _is_blank_png(image_bytes: bytes) -> bool:
    try:
        from PIL import Image
        import io

        img = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
        alpha_bbox = img.getchannel("A").getbbox()
        if alpha_bbox is None:
            return True
        rgb = img.convert("RGB")
        colors = rgb.getcolors(maxcolors=256)
        if colors and len(colors) == 1 and colors[0][1] == (255, 255, 255):
            return True
        dark_pixels = 0
        for r, g, b in rgb.getdata():
            if r <= 95 and g <= 95 and b <= 95:
                dark_pixels += 1
                if dark_pixels >= 30:
                    return False
        return True
    except Exception:
        return False


def _values_within_tolerance(values: list[Any], expected: list[float], tolerance: float) -> bool:
    if len(values) != len(expected):
        return False
    for got, exp in zip(values, expected):
        try:
            if abs(float(got) - float(exp)) > tolerance:
                return False
        except Exception:
            return False
    return True


DRAWING_FEATURE_LABELS = {
    "frequency_polygon": "折線圖",
    "histogram": "直方圖",
    "histogram_bars": "直方圖",
    "x_axis": "橫軸",
    "y_axis": "縱軸",
    "category_labels": "組別標籤",
    "data_points": "資料點",
    "function_line": "函數圖形（直線）",
    "line_position": "直線位置",
    "line_slope": "直線斜率",
    "parabola_curve": "拋物線",
    "cubic_curve": "三次函數圖形",
    "end_behavior": "圖形右端的走向",
    "center_position": "對稱中心位置",
    "turning_points": "極值（轉折）點位置",
    "x_intercepts": "與 x 軸的交點",
    "curve_shape": "曲線形狀（應為拋物線）",
    "opening_direction": "開口方向",
    "vertex_position": "頂點位置",
    "curve_position": "曲線位置",
    "extra_curve": "多畫了不屬於本題的曲線",
    "line_intercept": "y 截距",
    "line_shape": "圖形應為直線",
    "boundary_lines": "邊界直線",
    "boundary_line_position": "邊界直線的位置",
    "boundary_style": "邊界線型（含等號用實線、不含等號用虛線）",
    "extra_boundary_line": "多餘的直線",
    "shaded_region": "鋪色區域",
}


def translate_drawing_features(features: list[str]) -> list[str]:
    translated = []
    for f in features:
        label = DRAWING_FEATURE_LABELS.get(f)
        if label:
            translated.append(label)
        else:
            translated.append(f)
    seen = set()
    deduped = []
    for t in translated:
        if t not in seen:
            seen.add(t)
            deduped.append(t)
    return deduped


def _build_feedback(
    is_correct: bool | None,
    missing: list[str],
    incorrect: list[str],
    *,
    correct_text: str = "圖形作答正確，直方圖與折線圖的主要元素和數值都符合題目。",
) -> str:
    if is_correct is True:
        return correct_text
    if is_correct is None:
        return "圖形分析信心不足，這不是作答錯誤。"
    
    translated_missing = translate_drawing_features(missing)
    translated_incorrect = translate_drawing_features(incorrect)
    
    if translated_missing:
        return "圖形缺少必要元素：" + "、".join(translated_missing)
    if translated_incorrect:
        return "圖形有不符合題目資料的部分：" + "、".join(translated_incorrect)
    return "圖形與題目資料不一致。"


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))


def _result(
    status: str,
    is_correct: bool | None,
    *,
    score: Any = 0.0,
    confidence: Any = 0.0,
    recognized_features: dict[str, Any] | None = None,
    missing_features: list[Any] | None = None,
    incorrect_features: list[Any] | None = None,
    feedback: str = "",
    system_error: bool = False,
    analyzer: str = "",
    raw_analysis_available: bool = False,
) -> dict[str, Any]:
    return {
        "status": status,
        "is_correct": is_correct,
        "score": _clamp01(float(score or 0.0)),
        "confidence": _clamp01(float(confidence or 0.0)),
        "recognized_features": recognized_features or {},
        "missing_features": missing_features or [],
        "incorrect_features": incorrect_features or [],
        "feedback": feedback,
        "system_error": bool(system_error),
        "analyzer": analyzer,
        "raw_analysis_available": bool(raw_analysis_available),
    }
