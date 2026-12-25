# -*- coding: utf-8 -*-
"""Coordinate-plane numeric ticks / origin O for LinearFunction & Slope graphs."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from core.domain.coordinate_geometry.line_equation_domain import (
    build_draw_constant_function_graph_matrix,
    build_draw_linear_function_graph_matrix,
    build_graph_intercepts_and_linear_equation_matrix,
)
from core.gencode.domain_matrix_adapter import convert_domain_matrix_to_question_payload

ROOT = Path(__file__).resolve().parents[1]
VISUAL_SPEC = ROOT / "static" / "js" / "visual_spec.js"


def _node(script: str, *args: str) -> dict:
    cmd = ["node", "-e", script, str(VISUAL_SPEC), *args]
    out = subprocess.check_output(cmd, text=True, cwd=str(ROOT))
    return json.loads(out)


def _capture_fill_texts(visual_spec: dict) -> dict:
    return _node(
        "const runtime=require(process.argv[1]);"
        "const spec=JSON.parse(process.argv[2]);"
        "const texts=[];"
        "const ctx={"
        "canvas:{width:480,height:360},"
        "save(){},restore(){},beginPath(){},moveTo(){},lineTo(){},stroke(){},"
        "arc(){},fill(){},rect(){},clip(){},setLineDash(){},"
        "clearRect(){},fillRect(){},setTransform(){},"
        "measureText(t){return {width:String(t).length*6};},"
        "fillText(t){texts.push(String(t));}"
        "};"
        "const ok=runtime.renderToContext(ctx,spec,480,360,"
        "{padding:20,visualOpacity:0.85,backgroundFill:'#ffffff'});"
        "const meta=runtime.getLastRenderMeta()||{};"
        "process.stdout.write(JSON.stringify({"
        "ok:!!ok,texts:texts,meta:meta,"
        "step:runtime.chooseNiceTickStep(12,30,28)"
        "}));",
        json.dumps(visual_spec),
    )


def test_choose_nice_tick_step_scales_with_density() -> None:
    payload = _node(
        "const runtime=require(process.argv[1]);"
        "process.stdout.write(JSON.stringify({"
        "dense:runtime.chooseNiceTickStep(12,40,28),"
        "sparse:runtime.chooseNiceTickStep(40,8,28),"
        "tiny:runtime.chooseNiceTickStep(4,80,28)"
        "}));"
    )
    assert payload["dense"] in (1, 2)
    assert payload["sparse"] >= 2
    assert payload["tiny"] <= 1


def test_draw_linear_canvas_has_numeric_ticks_and_origin() -> None:
    matrix = build_draw_linear_function_graph_matrix(seed=7)
    captured = _capture_fill_texts(matrix["visual_spec"])
    assert captured["ok"] is True
    texts = captured["texts"]
    assert "O" in texts
    assert "x" in texts
    assert "y" in texts
    numeric = [t for t in texts if t.lstrip("-").isdigit()]
    assert len(numeric) >= 4
    assert captured["meta"].get("axisTickLabelCount", 0) >= 4


def test_draw_constant_canvas_has_ticks() -> None:
    matrix = build_draw_constant_function_graph_matrix(seed=3)
    captured = _capture_fill_texts(matrix["visual_spec"])
    assert captured["ok"] is True
    assert "O" in captured["texts"]


def test_slope_or_intercept_graph_keeps_ticks_with_line() -> None:
    matrix = build_graph_intercepts_and_linear_equation_matrix(seed=11)
    # Runtime adapter may wrap visual_spec; use matrix visual directly.
    captured = _capture_fill_texts(matrix["visual_spec"])
    assert captured["ok"] is True
    assert "O" in captured["texts"]
    assert any(t.lstrip("-").isdigit() for t in captured["texts"])


def test_linearfunction_runtime_payload_blank_plane_ticks() -> None:
    matrix = build_draw_linear_function_graph_matrix(seed=5)
    payload = convert_domain_matrix_to_question_payload(
        matrix,
        domain_operation="draw_linear_function_graph",
        component_id="src_4449",
        textbook_example_id=4449,
    )
    captured = _capture_fill_texts(payload["visual_spec"])
    assert captured["ok"] is True
    assert "O" in captured["texts"]
    # Answer line must not be painted on the blank drawing plane.
    assert payload["visual_spec"].get("blank_drawing_plane") is True or payload["visual_spec"]["kind"] == "cartesian_canvas"


def test_b1_phone_fee_graph_shows_units_and_the_values_students_must_read() -> None:
    from importlib import import_module

    wrapper = import_module("skills.vh_數學B1_LinearFunction")
    for component_id in ("src_4425", "src_4445"):
        for seed in (0, 7, 15):
            payload = wrapper.generate(seed=seed, component_id=component_id)
            captured = _capture_fill_texts(payload["visual_spec"])
            assert captured["ok"] is True
            texts = set(captured["texts"])
            assert {"時間（分鐘）", "費用（元）"} <= texts
            assert {str(value) for value in payload["correct_answer"].values()} <= texts
            assert {str(point["x"]) for point in payload["visual_spec"]["breakpoints"]} <= texts


def test_b4_cumulative_graph_passes_tick_numbers_and_units_to_canvas():
    spec = {
        "type": "cumulative_frequency_graph",
        "cumulative_direction": "less_than",
        "x_label": "成績（分）",
        "y_label": "以下累積次數（人）",
        "data_points": [{"x": x, "y": y} for x,y in [(40,0),(50,6),(60,14),(70,24),(80,36),(90,40)]],
    }
    out = _capture_fill_texts(spec)
    assert out["ok"] is True
    assert {"成績（分）", "以下累積次數（人）", "40", "60", "90", "0"} <= set(out["texts"])


def test_b4_statistical_chart_component_carries_its_own_chart_and_axes():
    from importlib import import_module

    mod = import_module("agent_skills_v3.vh_數學B4_StatisticalChartReading")
    for component in ("src_3884", "src_3885", "src_3886"):
        q = mod.generate(component_id=component, seed=7)
        assert "接續上題" not in q["question_text"]
        chart = q["visual_spec"]
        out = _capture_fill_texts(chart)
        assert out["ok"] is True
        assert set(chart["labels"].values()) <= set(out["texts"])
        assert "（人）" in chart["labels"]["y_axis"]
        expected = {"30", "40"} if component == "src_3886" else {"60", "70", "80"}
        assert expected <= set(out["texts"])


def _capture_geometry(spec, width=350, height=170):
    return _node(
        "const runtime=require(process.argv[1]);const spec=JSON.parse(process.argv[2]);"
        "const texts=[], paths=[];let path=[];"
        "const ctx={save(){},restore(){},beginPath(){path=[]},"
        "moveTo(x,y){path.push(['M',x,y])},lineTo(x,y){path.push(['L',x,y])},"
        "stroke(){if(path.length)paths.push(path.slice())},"
        "clearRect(){},fillRect(){},setTransform(){},arc(){},fill(){},rect(){},clip(){},setLineDash(){},"
        "fillText(t,x,y){texts.push({t:String(t),x,y,align:this.textAlign,baseline:this.textBaseline})},"
        "measureText(t){return {width:String(t).length*6}}};"
        "const ok=runtime.renderToContext(ctx,spec,Number(process.argv[3]),Number(process.argv[4]),{padding:10});"
        "process.stdout.write(JSON.stringify({ok,paths,texts}));",
        json.dumps(spec), str(width), str(height),
    )


def test_b4_cumulative_chart_shows_zero_without_crammed_integer_ticks():
    points = [{"x": x, "y": y} for x, y in ((0, 0), (20, 11), (40, 75), (60, 180), (80, 350))]
    spec = {"kind": "cumulative_frequency_graph", "data_points": points, "x_label": "x", "y_label": "y"}
    for height in (160, 260):
        result = _capture_geometry(spec, height=height)
        assert result["ok"]
        labels = [
            item for item in result["texts"]
            if item["align"] == "right" and item["baseline"] == "middle"
        ]
        assert len(labels) >= 3
        assert labels[0]["t"] == "0"
        assert all(label["t"].isdigit() for label in labels)
        positions = sorted(label["y"] for label in labels)
        assert all(b - a >= 18 for a, b in zip(positions, positions[1:]))


def test_b4_irregular_x_spacing_does_not_break_closed_polygon():
    import math

    for n in (6, 7, 8, 9, 10):
        points = [[math.cos(math.tau * i / n), math.sin(math.tau * i / n)] for i in range(n)]
        spec = {"kind": "polygon", "x_range": [-1.2, 1.2], "y_range": [-1.2, 1.2],
                "curves": [{"points": points + points[:1]}]}
        result = _capture_geometry(spec)
        assert result["ok"]
        assert any(
            [step[0] for step in path] == ["M"] + ["L"] * n and path[0][1:] == path[-1][1:]
            for path in result["paths"]
        )

def test_junior_point_only_canvas_actual_js_render():
    from core.junior_kangxuan_1down_21_candidate import generate
    for order in (9,10):
        for seed in range(4):
            spec=generate(order,seed)["visual_spec"]
            captured=_capture_fill_texts(spec)
            assert captured["ok"],(order,seed)
            assert all(p["label"] in captured["texts"] for p in spec["points"]),(order,seed,captured["texts"])
