from __future__ import annotations

import importlib
import json
import shutil
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
VISUAL_SPEC_PATH = PROJECT_ROOT / "static" / "js" / "visual_spec.js"
SCRATCHPAD_LAYERS_PATH = PROJECT_ROOT / "static" / "js" / "scratchpad_layers.js"
INDEX_TEMPLATE_PATH = PROJECT_ROOT / "templates" / "index.html"
ADAPTIVE_TEMPLATE_PATH = PROJECT_ROOT / "templates" / "adaptive_practice_v2.html"


def _node_executable() -> str:
    node_executable = shutil.which("node")
    if node_executable:
        return node_executable
    candidates = sorted(
        (Path.home() / ".cache" / "codex-runtimes").glob("*/dependencies/node/bin/node.exe")
    )
    assert candidates, "Node.js runtime is required for scratchpad layer tests"
    return str(candidates[0])


def _run_node(script: str, *args: str) -> str:
    import os
    import tempfile

    argv = [_node_executable(), "-e", script]
    temp_files: list[str] = []
    for arg in args:
        if len(arg) > 7000:
            handle, path = tempfile.mkstemp(suffix=".json", text=True)
            os.close(handle)
            Path(path).write_text(arg, encoding="utf-8")
            temp_files.append(path)
            argv.append(path)
        else:
            argv.append(arg)
    try:
        completed = subprocess.run(
            argv,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    finally:
        for path in temp_files:
            Path(path).unlink(missing_ok=True)
    return (completed.stdout or "").strip()


def test_compute_question_background_region_uses_top_left_quarter() -> None:
    script = (
        "const layers=require(process.argv[1]);"
        "const region=layers.computeQuestionBackgroundRegion(800,600);"
        "process.stdout.write(JSON.stringify(region));"
    )
    region = json.loads(_run_node(script, str(SCRATCHPAD_LAYERS_PATH)))
    assert region["x"] == region["edgePadding"]
    assert region["y"] == region["edgePadding"]
    assert abs(region["quadrantWidth"] - 560) < 0.01
    assert abs(region["quadrantHeight"] - 408) < 0.01
    assert region["width"] <= region["quadrantWidth"]
    assert region["height"] <= region["quadrantHeight"]


def test_question_figure_region_is_two_thirds_on_wide_canvas_only() -> None:
    script = (
        "const L=require(process.argv[1]);"
        "const wide=L.computeQuestionFigureRegion(646,484);"
        "const base=L.computeQuestionBackgroundRegion(646,484);"
        "const phone=L.computeQuestionFigureRegion(341,279);"
        "const phoneBase=L.computeQuestionBackgroundRegion(341,279);"
        "L.setCompactQuestionFigure(false);"
        "const drawing=L.computeQuestionFigureRegion(646,484);"
        "L.setCompactQuestionFigure(true);"
        "process.stdout.write(JSON.stringify({wide,base,phone,phoneBase,drawing,scale:L.WIDE_FIGURE_SCALE}));"
    )
    out = json.loads(_run_node(script, str(SCRATCHPAD_LAYERS_PATH)))
    wide, base = out["wide"], out["base"]
    assert 0.6 <= out["scale"] <= 0.7
    assert abs(wide["quadrantWidth"] - base["quadrantWidth"] * out["scale"]) < 0.01
    assert abs(wide["quadrantHeight"] - base["quadrantHeight"] * out["scale"]) < 0.01
    assert (wide["x"], wide["y"]) == (base["x"], base["y"])
    assert out["phone"] == out["phoneBase"]
    assert out["drawing"] == base


def test_tall_single_image_skips_wide_compact_scale() -> None:
    """Tall textbook crops keep the full reference quadrant (edge labels stay readable)."""
    script = (
        "const L=require(process.argv[1]);"
        "const tall={naturalWidth:465,naturalHeight:574};"
        "const wide={naturalWidth:640,naturalHeight:360};"
        "L.setImagesBackground([tall],['tall.png'],null,900,500);"
        "const tallRegion=L.computeQuestionFigureRegion(900,500);"
        "const base=L.computeQuestionBackgroundRegion(900,500);"
        "L.setImagesBackground([wide],['wide.png'],null,900,500);"
        "const wideRegion=L.computeQuestionFigureRegion(900,500);"
        "process.stdout.write(JSON.stringify({tallRegion,base,wideRegion,scale:L.WIDE_FIGURE_SCALE}));"
    )
    out = json.loads(_run_node(script, str(SCRATCHPAD_LAYERS_PATH)))
    assert out["tallRegion"]["width"] == out["base"]["width"]
    assert out["tallRegion"]["height"] == out["base"]["height"]
    assert abs(out["wideRegion"]["quadrantWidth"] - out["base"]["quadrantWidth"] * out["scale"]) < 0.01


def test_visual_spec_equal_unit_scale_keeps_square_grid_cells() -> None:
    script = (
        "const runtime=require(process.argv[1]);"
        "const mapper=runtime.buildEqualScalePlotMapper({x:0,y:0,width:200,height:200,showLabel:false},-5,5,-5,5,{padding:10});"
        "const dx=Math.abs(mapper.mapX(1)-mapper.mapX(0));"
        "const dy=Math.abs(mapper.mapY(1)-mapper.mapY(0));"
        "process.stdout.write(JSON.stringify({dx,dy,unitScale:mapper.unitScale,unitScaleX:mapper.unitScaleX,unitScaleY:mapper.unitScaleY,scaleMode:mapper.scaleMode}));"
    )
    payload = json.loads(_run_node(script, str(VISUAL_SPEC_PATH)))
    assert abs(payload["dx"] - payload["dy"]) < 0.01
    assert payload["unitScale"] > 0
    assert payload["unitScaleX"] == payload["unitScaleY"]
    assert payload["scaleMode"] == "cartesian_equal_units"


def test_visual_spec_independent_axes_allows_different_unit_scales() -> None:
    script = (
        "const runtime=require(process.argv[1]);"
        "const mapper=runtime.buildIndependentAxesPlotMapper({x:0,y:0,width:240,height:160,showLabel:false},0,100,0,50,{padding:10});"
        "const dx=Math.abs(mapper.mapX(10)-mapper.mapX(0));"
        "const dy=Math.abs(mapper.mapY(10)-mapper.mapY(0));"
        "process.stdout.write(JSON.stringify({dx,dy,unitScaleX:mapper.unitScaleX,unitScaleY:mapper.unitScaleY,scaleMode:mapper.scaleMode}));"
    )
    payload = json.loads(_run_node(script, str(VISUAL_SPEC_PATH)))
    assert payload["scaleMode"] == "chart_independent_axes"
    assert abs(payload["unitScaleX"] - payload["unitScaleY"]) > 0.01


def _resolve_scale_mode_for_component(skill_id: str, component_id: str) -> dict:
    if component_id == "src_4520":
        from tests.domain.test_slope_of_a_line_domain import _build
        from core.gencode.domain_matrix_adapter import convert_line_equation_matrix_to_question_payload

        matrix = _build("classify_and_compare_figure_slopes", seed=4)
        payload = convert_line_equation_matrix_to_question_payload(
            matrix,
            presentation_mode="short_answer",
            domain_operation="classify_and_compare_figure_slopes",
            answer_type="multi_part",
        )
    else:
        mod = importlib.import_module(
            f"agent_skills_v3.{skill_id}.components.{component_id}.generate"
        )
        from core.gencode.domain_matrix_adapter import _apply_line_equation_practice_surface

        payload = mod.generate(seed=1, component_id=component_id)
        if skill_id.startswith("vh_數學B1_PropertiesOf") or skill_id.startswith("vh_數學B1_SlopeOf"):
            payload = _apply_line_equation_practice_surface(payload)
    visual_spec = payload["visual_spec"]
    script = (
        "const runtime=require(process.argv[1]);"
        "const spec=JSON.parse(process.argv[2]);"
        "const normalized=runtime.normalizeVisualSpecForRendering(spec);"
        "process.stdout.write(JSON.stringify({"
        "scaleMode:runtime.resolveScaleMode(spec),"
        "normalizedScaleMode:normalized && normalized.scale_mode,"
        "kind:runtime.getVisualKind(spec)"
        "}));"
    )
    return json.loads(_run_node(script, str(VISUAL_SPEC_PATH), json.dumps(visual_spec)))


def test_4536_4424_4520_use_cartesian_equal_units_scale_mode() -> None:
    cases = [
        ("vh_數學B1_PropertiesOfPerpendicularLines", "src_4536"),
        ("vh_數學B1_LinearFunction", "src_4424"),
        ("vh_數學B1_SlopeOfALine", "src_4520"),
    ]
    for skill_id, component_id in cases:
        result = _resolve_scale_mode_for_component(skill_id, component_id)
        assert result["scaleMode"] == "cartesian_equal_units", component_id


def test_3884_uses_chart_independent_axes_scale_mode() -> None:
    result = _resolve_scale_mode_for_component(
        "vh_數學B4_StatisticalChartReading", "src_3884"
    )
    assert result["scaleMode"] == "chart_independent_axes"
    assert result["normalizedScaleMode"] == "chart_independent_axes"


def test_4445_tiered_linear_with_mixed_axis_labels_uses_independent_axes() -> None:
    result = _resolve_scale_mode_for_component("vh_數學B1_LinearFunction", "src_4445")
    assert result["scaleMode"] == "chart_independent_axes"
    assert result["normalizedScaleMode"] == "chart_independent_axes"


def test_render_meta_reports_equal_units_for_cartesian_and_not_for_chart() -> None:
    script = (
        "const runtime=require(process.argv[1]);"
        "const cartesian={kind:'coordinate_plane',render_required:true,"
        "points:[{x:1,y:2}],lines:[{through_points:[[0,0],[2,2]]}],x_range:[-5,5],y_range:[-5,5]};"
        "const chart={kind:'cumulative_frequency_chart',render_required:true,scale_mode:'chart_independent_axes',"
        "data_points:[{x:10,y:2},{x:20,y:5},{x:30,y:8}]};"
        "const ctx={fillRect(){},clearRect(){},setTransform(){},beginPath(){},moveTo(){},"
        "lineTo(){},stroke(){},arc(){},fill(){},canvas:{width:320,height:220}};"
        "runtime.renderToContext(ctx,cartesian,320,220,{padding:20,visualOpacity:0.62,backgroundFill:'#ffffff'});"
        "const cartMeta=runtime.getLastRenderMeta();"
        "runtime.renderToContext(ctx,chart,320,220,{padding:20,visualOpacity:0.62,backgroundFill:'#ffffff'});"
        "const chartMeta=runtime.getLastRenderMeta();"
        "process.stdout.write(JSON.stringify({cartMeta,chartMeta}));"
    )
    payload = json.loads(_run_node(script, str(VISUAL_SPEC_PATH)))
    assert payload["cartMeta"]["scaleMode"] == "cartesian_equal_units"
    assert payload["cartMeta"]["equalUnits"] is True
    assert payload["cartMeta"]["unitScaleX"] == payload["cartMeta"]["unitScaleY"]
    assert payload["chartMeta"]["scaleMode"] == "chart_independent_axes"
    assert payload["chartMeta"]["equalUnits"] is False
    assert payload["chartMeta"]["unitScaleX"] != payload["chartMeta"]["unitScaleY"]


def test_visual_spec_compute_contain_rect_centers_within_region() -> None:
    script = (
        "const layers=require(process.argv[1]);"
        "const rect=layers.computeContainRect(800,400,300,200,14,14,14);"
        "process.stdout.write(JSON.stringify(rect));"
    )
    rect = json.loads(_run_node(script, str(SCRATCHPAD_LAYERS_PATH)))
    assert rect["x"] >= 14
    assert rect["y"] >= 14
    assert rect["width"] <= 300
    assert rect["height"] <= 200


def test_visual_spec_renders_faded_coordinate_plane_to_fixed_canvas() -> None:
    script_dom = (
        "const runtime=require(process.argv[1]);"
        "const ok=runtime.renderToContext("
        "{fillRect(){},clearRect(){},setTransform(){},beginPath(){},moveTo(){},"
        "lineTo(){},stroke(){},arc(){},fill(){},canvas:{width:320,height:220}},"
        "{kind:'coordinate_plane',render_required:true,points:[{x:1,y:2}],"
        "lines:[{through_points:[[0,0],[2,2]]}],x_range:[-5,5],y_range:[-5,5]},"
        "320,220,{padding:20,visualOpacity:0.62,backgroundFill:'#ffffff'});"
        "process.stdout.write(JSON.stringify({ok}));"
    )
    payload = json.loads(_run_node(script_dom, str(VISUAL_SPEC_PATH)))
    assert payload["ok"] is True


def test_4526_text_slope_spec_is_not_renderable() -> None:
    mod = importlib.import_module(
        "agent_skills_v3.vh_數學B1_PropertiesOfPerpendicularLines.components.src_4526.generate"
    )
    from core.gencode.domain_matrix_adapter import _apply_line_equation_practice_surface

    payload = _apply_line_equation_practice_surface(
        mod.generate(seed=1, component_id="src_4526")
    )
    visual_spec = payload["visual_spec"]
    script = (
        "const runtime=require(process.argv[1]);"
        "const spec=JSON.parse(process.argv[2]);"
        "process.stdout.write(JSON.stringify({"
        "renderable:runtime.isVisualSpecRenderable(spec),"
        "legacy:runtime.requiresVisualRendering(spec)"
        "}));"
    )
    result = json.loads(_run_node(script, str(VISUAL_SPEC_PATH), json.dumps(visual_spec)))
    assert result["renderable"] is False
    assert result["legacy"] is False


def test_4536_coordinate_spec_is_renderable() -> None:
    mod = importlib.import_module(
        "agent_skills_v3.vh_數學B1_PropertiesOfPerpendicularLines.components.src_4536.generate"
    )
    from core.gencode.domain_matrix_adapter import _apply_line_equation_practice_surface

    payload = _apply_line_equation_practice_surface(
        mod.generate(seed=1, component_id="src_4536")
    )
    visual_spec = payload["visual_spec"]
    script = (
        "const runtime=require(process.argv[1]);"
        "const spec=JSON.parse(process.argv[2]);"
        "process.stdout.write(JSON.stringify(runtime.isVisualSpecRenderable(spec)));"
    )
    assert json.loads(_run_node(script, str(VISUAL_SPEC_PATH), json.dumps(visual_spec))) is True


def test_4520_multi_figure_builds_six_panels_and_desktop_grid() -> None:
    from tests.domain.test_slope_of_a_line_domain import _build
    from core.gencode.domain_matrix_adapter import convert_line_equation_matrix_to_question_payload

    matrix = _build("classify_and_compare_figure_slopes", seed=4)
    payload = convert_line_equation_matrix_to_question_payload(
        matrix,
        presentation_mode="short_answer",
        domain_operation="classify_and_compare_figure_slopes",
        answer_type="multi_part",
    )
    visual_spec = payload["visual_spec"]
    assert visual_spec["kind"] == "coordinate_plane_multi_figure"
    script = (
        "const runtime=require(process.argv[1]);"
        "const spec=JSON.parse(process.argv[2]);"
        "const panels=runtime.buildMultiFigurePanels(spec);"
        "const grid=runtime.computeMultiFigureGrid(panels.length,960,540,16);"
        "process.stdout.write(JSON.stringify({"
        "renderable:runtime.isVisualSpecRenderable(spec),"
        "panelCount:panels.length,"
        "cols:grid.cols,rows:grid.rows,cellCount:grid.cells.length"
        "}));"
    )
    result = json.loads(_run_node(script, str(VISUAL_SPEC_PATH), json.dumps(visual_spec)))
    assert result["renderable"] is True
    assert result["panelCount"] == 6
    assert result["cols"] == 3
    assert result["rows"] == 2
    assert result["cellCount"] == 6


def test_4520_panel_axis_range_fits_segment_not_global_window() -> None:
    from tests.domain.test_slope_of_a_line_domain import _build
    from core.gencode.domain_matrix_adapter import convert_line_equation_matrix_to_question_payload

    matrix = _build("classify_and_compare_figure_slopes", seed=4)
    payload = convert_line_equation_matrix_to_question_payload(
        matrix,
        presentation_mode="short_answer",
        domain_operation="classify_and_compare_figure_slopes",
        answer_type="multi_part",
    )
    visual_spec = payload["visual_spec"]
    script = (
        "const runtime=require(process.argv[1]);"
        "const spec=JSON.parse(process.argv[2]);"
        "const panels=runtime.buildMultiFigurePanels(spec);"
        "const first=panels[0].spec;"
        "process.stdout.write(JSON.stringify({"
        "span:first.x_range[1]-first.x_range[0],"
        "lineCount:(first.lines||[]).length,"
        "pointCount:(first.points||[]).length"
        "}));"
    )
    result = json.loads(_run_node(script, str(VISUAL_SPEC_PATH), json.dumps(visual_spec)))
    assert result["lineCount"] >= 1
    assert result["pointCount"] >= 1
    assert result["span"] > 2


def test_4520_mobile_grid_uses_two_columns() -> None:
    from tests.domain.test_slope_of_a_line_domain import _build
    from core.gencode.domain_matrix_adapter import convert_line_equation_matrix_to_question_payload

    matrix = _build("classify_and_compare_figure_slopes", seed=4)
    payload = convert_line_equation_matrix_to_question_payload(
        matrix,
        presentation_mode="short_answer",
        domain_operation="classify_and_compare_figure_slopes",
        answer_type="multi_part",
    )
    script = (
        "const runtime=require(process.argv[1]);"
        "const layers=require(process.argv[2]);"
        "const region=layers.computeQuestionBackgroundRegion(390,844);"
        "const grid=runtime.computeMultiFigureGrid(6,region.width,region.height,region.edgePadding);"
        "process.stdout.write(JSON.stringify({cols:grid.cols,rows:grid.rows,region}));"
    )
    result = json.loads(_run_node(script, str(VISUAL_SPEC_PATH), str(SCRATCHPAD_LAYERS_PATH)))
    assert result["cols"] == 2
    assert result["rows"] == 3


def test_scratchpad_layer_clear_background_keeps_state_for_redraw() -> None:
    script = (
        "const runtime=require(process.argv[1]);"
        "const layers=require(process.argv[2]);"
        "const visual={kind:'coordinate_plane',render_required:true,"
        "points:[{x:0,y:0},{x:2,y:2}],lines:[{through_points:[[0,0],[2,2]]}],"
        "x_range:[-3,3],y_range:[-3,3]};"
        "const calls=[];"
        "const ctx={"
        "canvas:{width:300,height:200,clientWidth:300,clientHeight:200},"
        "setTransform(){},clearRect(){calls.push('clear');},"
        "fillRect(){calls.push('fill');},save(){},restore(){},"
        "drawImage(){calls.push('image');},"
        "get fillStyle(){return '#fff';},set fillStyle(_){},"
        "get globalAlpha(){return 1;},set globalAlpha(_){},"
        "beginPath(){},moveTo(){},lineTo(){},stroke(){},arc(){},fill(){},"
        "get font(){return ''},set font(_){},"
        "fillText(){},get textAlign(){return 'left'},set textAlign(_){},"
        "get textBaseline(){return 'top'},set textBaseline(_){}"
        "};"
        "layers.setVisualSpecBackground(visual,ctx,300,200,runtime);"
        "layers.clearInkLayer({clearRect(){calls.push('ink-clear');}},300,200);"
        "layers.redrawQuestionBackground(ctx,300,200,runtime);"
        "process.stdout.write(JSON.stringify({"
        "hasBg:layers.hasQuestionBackground(),calls"
        "}));"
    )
    payload = json.loads(_run_node(script, str(VISUAL_SPEC_PATH), str(SCRATCHPAD_LAYERS_PATH)))
    assert payload["hasBg"] is True
    assert "ink-clear" in payload["calls"]
    assert payload["calls"].count("clear") >= 2


def test_reference_diagram_question_transitions_clear_and_redraw() -> None:
    script = (
        "const layers=require(process.argv[1]);"
        "const calls=[];"
        "const ctx={canvas:{width:600,height:400},clearRect(){calls.push('clear')},"
        "fillRect(){},drawImage(image){calls.push(image.id)},save(){},restore(){},"
        "set fillStyle(_) {},set globalAlpha(_) {}};"
        "const image=(id)=>({id,naturalWidth:380,naturalHeight:235});"
        "const results=[];"
        "function next(id){layers.resetQuestionBackground();layers.clearBackgroundCanvas(ctx,600,400);"
        "if(id)layers.setReferenceDiagramBackground(image(id),ctx,600,400);"
        "results.push({id,has:layers.hasQuestionBackground(),stored:layers.getStoredBackground().questionImage?.id||null,draw:calls.filter(x=>x==='A'||x==='B').at(-1)||null});"
        "calls.length=0;}"
        "for(let i=0;i<3;i++){next('A');next('B');next(null);next('A');next(null);next(null)}"
        "process.stdout.write(JSON.stringify(results));"
    )
    rows = json.loads(_run_node(script, str(SCRATCHPAD_LAYERS_PATH)))
    assert len(rows) == 18
    for row in rows:
        assert row["has"] is bool(row["id"])
        assert row["stored"] == row["id"]
        assert row["draw"] == row["id"]


def test_non_renderable_visual_spec_does_not_store_background() -> None:
    mod = importlib.import_module(
        "agent_skills_v3.vh_數學B1_PropertiesOfPerpendicularLines.components.src_4526.generate"
    )
    from core.gencode.domain_matrix_adapter import _apply_line_equation_practice_surface

    payload = _apply_line_equation_practice_surface(
        mod.generate(seed=1, component_id="src_4526")
    )
    script = (
        "const runtime=require(process.argv[1]);"
        "const layers=require(process.argv[2]);"
        "const spec=JSON.parse(process.argv[3]);"
        "const ctx={canvas:{width:300,height:200},setTransform(){},clearRect(){},fillRect(){}};"
        "const ok=layers.setVisualSpecBackground(spec,ctx,300,200,runtime);"
        "process.stdout.write(JSON.stringify({ok,hasBg:layers.hasQuestionBackground()}));"
    )
    result = json.loads(
        _run_node(
            script,
            str(VISUAL_SPEC_PATH),
            str(SCRATCHPAD_LAYERS_PATH),
            json.dumps(payload["visual_spec"]),
        )
    )
    assert result["ok"] is False
    assert result["hasBg"] is False


def test_practice_templates_use_shared_scratchpad_background_layer() -> None:
    index_html = INDEX_TEMPLATE_PATH.read_text(encoding="utf-8")
    adaptive_html = ADAPTIVE_TEMPLATE_PATH.read_text(encoding="utf-8")
    for template in (index_html, adaptive_html):
        assert "js/scratchpad_layers.js" in template
        assert "applyQuestionScratchpadBackground" in template
        assert "redrawScratchpadQuestionBackground" in template
        assert "getScratchpadBackgroundLayer" in template


def test_practice_template_no_duplicate_question_media_canvas_for_visual_spec() -> None:
    index_html = INDEX_TEMPLATE_PATH.read_text(encoding="utf-8")
    assert "readonlyCanvas = document.createElement('canvas')" not in index_html
    assert "layer.hideQuestionMediaContainer(qmc)" in index_html
    adaptive_html = ADAPTIVE_TEMPLATE_PATH.read_text(encoding="utf-8")
    assert "runtime.renderToCanvas(questionVisualCanvas, visualSpec)" not in adaptive_html


def test_extracts_modern_question_assets_and_deduplicates_visual_aids() -> None:
    script = (
        "const layers=require(process.argv[1]);"
        "const payload={"
        "visual_spec:{kind:'image',asset_path:'uploads/triangle-1.png'},"
        "visual_aids:[{kind:'image',asset_path:'uploads/triangle-1.png'}],"
        "image_assets:["
        "{url:'/uploads/triangle-1.png'},"
        "{display_path:'uploads/triangle-2.png'}"
        "]};"
        "process.stdout.write(JSON.stringify({"
        "images:layers.extractImagesFromPayload(payload),"
        "strategy:layers.shouldRenderBackgroundForPayload(payload,null)"
        "}));"
    )
    result = json.loads(_run_node(script, str(SCRATCHPAD_LAYERS_PATH)))
    assert result["images"] == ["uploads/triangle-1.png", "uploads/triangle-2.png"]
    assert result["strategy"]["kind"] == "multi_image"
    assert result["strategy"]["rawImages"] == result["images"]


def test_multi_image_grid_contains_two_images_without_cropping() -> None:
    script = (
        "const layers=require(process.argv[1]);"
        "const desktop=layers.computeImageGrid(2,800,500);"
        "const mobile=layers.computeImageGrid(2,390,500);"
        "const calls=[];"
        "const ctx={canvas:{width:800,height:500,clientWidth:800,clientHeight:500},"
        "clearRect(){},fillRect(){},save(){},restore(){},"
        "drawImage(img,x,y,w,h){calls.push({id:img.id,x,y,w,h,ratio:w/h});},"
        "get fillStyle(){return '#fff'},set fillStyle(_){},"
        "get globalAlpha(){return 1},set globalAlpha(_){}};"
        "const images=["
        "{id:'one',naturalWidth:400,naturalHeight:200},"
        "{id:'two',naturalWidth:200,naturalHeight:400}"
        "];"
        "const ok=layers.setImagesBackground(images,['one','two'],ctx,800,500);"
        "process.stdout.write(JSON.stringify({desktop,mobile,calls,ok,meta:layers.getLastRenderMeta()}));"
    )
    result = json.loads(_run_node(script, str(SCRATCHPAD_LAYERS_PATH)))
    assert result["ok"] is True
    assert result["desktop"]["cols"] == 2
    assert result["desktop"]["rows"] == 1
    assert result["mobile"]["cols"] == 1
    assert result["mobile"]["rows"] == 2
    assert len(result["calls"]) == 2
    assert abs(result["calls"][0]["ratio"] - 2.0) < 0.001
    assert abs(result["calls"][1]["ratio"] - 0.5) < 0.001
    assert result["meta"]["scaleMode"] == "multi_image_contain"
    assert result["meta"]["imageCount"] == 2


def test_standard_practice_routes_image_assets_to_scratchpad_not_question_media() -> None:
    index_html = INDEX_TEMPLATE_PATH.read_text(encoding="utf-8")
    load_branch = index_html[index_html.index("const tableVisible = isTableFillQuestion(data)") :]
    load_branch = load_branch[: load_branch.index("// 3. MathJax")]
    assert "renderQuestionImageAssets(data)" not in load_branch
    assert "applyQuestionScratchpadBackground(data)" in load_branch
    assert "layer.loadImageBackgrounds(imgSources)" in index_html
    assert "layer.setImagesBackground(" in index_html


def test_practice_templates_keep_background_below_ink_and_clear_only_ink() -> None:
    index_html = INDEX_TEMPLATE_PATH.read_text(encoding="utf-8")
    adaptive_html = ADAPTIVE_TEMPLATE_PATH.read_text(encoding="utf-8")
    for template in (index_html, adaptive_html):
        assert 'id="drawing-background-canvas"' in template
        assert 'id="handwriting-canvas"' in template
        assert "clearInkLayer" in template
        assert "loadImageBackgrounds" in template
        assert "setImagesBackground" in template
    assert "z-index: 1 !important" in index_html
    assert "z-index: 2 !important" in index_html
    assert "#drawing-background-canvas { z-index:1; pointer-events:none; }" in adaptive_html
    assert "#handwriting-canvas { z-index:2;" in adaptive_html


def test_b4_drawing_deduplicates_inline_figure_and_uses_full_canvas():
    script = r"""
    const layers=require(process.argv[1]);
    const png='iVBORw0KGgoAAA1==';
    const sources = layers.extractImagesFromPayload({
        image_base64:'data:image/png;base64,'+png,
        visual_aids:[{type:'image/png',value:png}]
    });
    const results=[];
    for(const w of [745,545,342]) {
        const calls=[];
        const ctx={canvas:{clientWidth:w,clientHeight:500},
            clearRect(){},fillRect(){},save(){},restore(){},
            drawImage(img,x,y,w,h){calls.push({x,y,w,h});}};
        layers.setCompactQuestionFigure(false);
        layers.setImagesBackground(sources.map(()=>({naturalWidth:1200,naturalHeight:540})),sources,ctx,w,500);
        results.push(calls);
    }
    process.stdout.write(JSON.stringify({sources,results}));
    """
    result = json.loads(_run_node(script, str(SCRATCHPAD_LAYERS_PATH)))
    assert len(result["sources"]) == 1
    for width, calls in zip((745, 545, 342), result["results"], strict=True):
        assert len(calls) == 1
        box = calls[0]
        assert width - 60 < box["w"] <= width
        assert 0 <= box["x"] and box["x"] + box["w"] <= width
        assert 0 <= box["y"] and box["y"] + box["h"] <= 500
        assert abs(box["w"] / box["h"] - 1200 / 540) < 0.001

def test_polar_reading_background_highlights_only_requested_points_and_keeps_ticks():
    script = r"""
const assert=require('node:assert/strict');
const layer=require(process.argv[1]);
const original={kind:'coordinate_plane',
    points:[{label:'A'},{label:'B'},{label:'C'},{label:'D'},
            {label:'270°',label_only:true},{label:'3',label_only:true}]};
const payload={skill_id:'gh_ConversionBetweenRectangularAndPolarCoordinates',visual_spec:original};
assert.deepEqual(layer.polarReadingVisual({...payload,problem_type_id:'polar_plot_read_ab'}).points.map(p=>p.label),['A','B','270°','3']);
assert.deepEqual(layer.polarReadingVisual({...payload,problem_type_id:'polar_plot_read_cd'}).points.map(p=>p.label),['C','D','270°','3']);
assert.equal(original.points.length,6);
assert.equal(layer.polarReadingVisual({...payload,problem_type_id:'tessellation_scaled_coordinate'}),null);
assert.equal(layer.polarReadingVisual({...payload,problem_type_id:'polar_plot_read_ab',skill_id:'some_other_skill'}),null);
for (const [w,h,minSize] of [[352,360,250],[554,360,320],[804,360,320]]) {
    const r=layer.computePolarFigureRegion(w,h);
    assert(r.height>=minSize && r.width===r.height);
    assert(r.x>=0 && r.x+r.width<=w && r.y+r.height<=h);
}
"""
    _run_node(script, str(SCRATCHPAD_LAYERS_PATH))



def test_math3a_calculation_chapter_figures_use_one_scratchpad_layer_and_fallback():
    template = INDEX_TEMPLATE_PATH.read_text(encoding="utf-8")
    helper = template.split("        function isMath3ARadianScratchpadFigure", 1)[1]
    helper = "function isMath3ARadianScratchpadFigure" + helper.split(
        "        function isMath3AU02ReadableComparisonFigure", 1
    )[0]
    # The original radian route now shares the existing scratchpad branch.
    branch = template.split("|| isMath3ARadianScratchpadFigure(data) ||", 1)[1].split(") {", 1)[1]
    branch = branch.split("                    } else if (ghLayout", 1)[0]
    js = r"""
const assert = require('node:assert/strict');
let CHAPTER_ASSESSMENT = {};
let currentQuestion = {};
const window = {VisualSpecRuntime: {isMultiFigureSpec: spec => spec?.multi}};
const isChoiceQuestionPayload = q => q.choice;
const isDrawingQuestion = q => q.drawing;
const isVectorDrawingCheckQuestion = q => q.vector;
const getScratchpadBackgroundLayer = () => ({extractImagesFromPayload: q => q.images});
""" + helper + r"""
const sample = {
    textbook_example_id: 2101377, component_id: 'src_2101377',
    skill_id: 'gh_ArcLengthAndAreaOfASector', problem_type_id: 'm3a_u01_worksheet_13_task',
    images: ['img'],
};
assert.equal(isMath3ARadianScratchpadFigure(sample), true);
for (const change of [{choice:true}, {drawing:true}, {vector:true}, {images:['a','b']},
                      {images:[]}, {visual_spec:{multi:true}}, {problem_type_id:'other'},
                      {skill_id:'gh_Other'}, {component_id:'src_2101374'}, {textbook_example_id:2}]) {
    assert.equal(isMath3ARadianScratchpadFigure({...sample, ...change}), false);
}
CHAPTER_ASSESSMENT = null;
assert.equal(isMath3ARadianScratchpadFigure(sample), false);
async function run(drawSuccess, tableVisible, stale) {
    const observed = [];
    const data = sample;
    const _qmcEl = {querySelector: () => ({remove: () => observed.push('remove-error')})};
    const saveState = () => observed.push('save');
    const renderTableQuestion = () => observed.push('table');
    const renderB4ReadingFigure = () => (observed.push('fallback'), true);
    const applyQuestionScratchpadBackground = (_, {keepQuestionMedia}) => {
        assert.equal(keepQuestionMedia, tableVisible);
        observed.push('scratchpad');
        return Promise.resolve(drawSuccess);
    };
""" + branch + r"""
    if (stale) currentQuestion = {};
    await Promise.resolve();
    return observed;
}
(async () => {
    assert.deepEqual(await run(true, false, false), ['scratchpad','save']);
    assert.deepEqual(await run(true, true, false), ['scratchpad','save']);
    assert.deepEqual(await run(false, false, false), ['scratchpad','fallback','remove-error','save']);
    assert.deepEqual(await run(false, true, false), ['scratchpad','table','fallback','remove-error','save']);
    assert.deepEqual(await run(false, false, true), ['scratchpad']);
})().catch(error => {console.error(error); process.exitCode = 1;});
"""
    _run_node(js)


def test_kangxuan_number_line_spans_full_width_without_connecting_or_relabeling_points():
    from core.junior_kangxuan_11_candidate import generate
    wanted = generate(32, 17)["visual_spec"]
    script = """
const L=require(process.argv[1]); const given=JSON.parse(process.argv[2]);
const result=[];
for (const width of [342,755,966]) {
 const ops={lines:[],dots:[],labels:[]};
 const ctx={save(){},restore(){},beginPath(){},stroke(){},fill(){},
     moveTo(...p){this.start=p;},lineTo(...p){ops.lines.push([this.start,p]);},
     arc(x,y){ops.dots.push([x,y]);},
     fillText(label,x,y){ops.labels.push([label,x,y]);}};
 if (!L.drawKangxuan11NumberLine(ctx,given,width,96)) throw Error('no drawn line');
 result.push({width,...ops});
}
process.stdout.write(JSON.stringify(result));
"""
    items = json.loads(_run_node(script, str(SCRATCHPAD_LAYERS_PATH), json.dumps(wanted)))
    for item in items:
        assert len(item["lines"]) == len(wanted["lines"])
        (left, y), (right, again_y) = item["lines"][0]
        assert right - left == item["width"] - 30 and y == again_y
        assert all(start[0] == end[0] for start, end in item["lines"][1:])
        assert len(item["dots"]) == 5
        labels = [(text, x, sy) for text, x, sy in item["labels"]]
        assert [text for text, _, _ in labels] == [str(point["label"]) for point in wanted["points"]]
        assert all(sy < y for text, _, sy in labels if text in "ABCDE")
        assert all(sy > y for text, _, sy in labels if text not in "ABCDE")


def test_kangxuan_integer_movement_axis_marks_zero_and_direction_without_answers():
    from core.junior_kangxuan_12_candidate import generate
    script = '''
const L=require(process.argv[1]), spec=JSON.parse(process.argv[2]);
const lines=[],labels=[],dots=[];
const ctx={save(){},restore(){},beginPath(){},stroke(){},fill(){},
  moveTo(...p){this.p=p;},lineTo(...p){lines.push([this.p,p]);this.p=p;},
  arc(x,y){dots.push([x,y]);},fillText(label){labels.push(label);}};
L.drawKangxuan11NumberLine(ctx,{...spec,kangxuan_12_movement_axis:true},342,96);
process.stdout.write(JSON.stringify({lines,labels,dots}));
'''
    axis=generate(1,17)["visual_spec"]
    out=json.loads(_run_node(script,str(SCRATCHPAD_LAYERS_PATH),json.dumps(axis)))
    assert "0" in out["labels"] and not out["dots"]
    assert len(out["lines"])==len(axis["lines"])+2
    assert out["lines"][-2][1][0] > out["lines"][-2][0][0]
    assert out["lines"][-1][0][0] > out["lines"][-1][1][0]
    for order in (1,2,5,6):
        for seed in range(150):
            payload=generate(order,seed)
            frame=payload["visual_spec"]
            import re
            signed=[int(value.replace("−","-")) for value in re.findall(r"[-−]?\d+",payload["question_text"])]
            _,first,second,*_=signed
            low,high=frame["x_range"]
            assert all(low<value<high for value in (0,first,first+second))
            assert all(point["label_only"] for point in frame["points"])


def test_kangxuan_33_writable_figures_keep_frog_lanes_and_native_geometry() -> None:
    from core import junior_kangxuan_33_candidate as domain

    frog = domain._frog_line(-9, 5)
    geometry = domain._geometry(8, 20, 8)
    template = INDEX_TEMPLATE_PATH.read_text(encoding="utf-8")
    assert 'kangxuan_11_writable_number_line:bgInfo.visualSpec.kind === "number_line_canvas"' in template
    script = r"""
    const L=require(process.argv[1]);
    const [frog,geometry]=JSON.parse(process.argv[2]);
    const labels={}, lines=[];
    let region=null;
    const ctx={canvas:{},save(){},restore(){},clearRect(){},fillRect(){},beginPath(){},
      stroke(){},arc(){},fill(){},moveTo(x,y){lines.push(['m',x,y]);},
      lineTo(x,y){lines.push(['l',x,y]);},fillText(t,x,y){labels[t]=[x,y];}};
    const runtime={isVisualSpecRenderable(){return true;},renderToCanvas(c,s,o){region=o.layoutRegion;return s.kind==='diagram';},
       getLastRenderBounds(){return {x:0};}};
    const okFrog=L.setVisualSpecBackground({...frog,kangxuan_11_writable_number_line:true,
       kangxuan_33_frog_axis:true},ctx,342,280,runtime);
    const okGeometry=L.setVisualSpecBackground({...geometry,kangxuan_33_geometry:true},ctx,342,280,runtime);
    console.log(JSON.stringify({okFrog,okGeometry,labels,lines,region}));
    """
    result = json.loads(_run_node(script, str(SCRATCHPAD_LAYERS_PATH), json.dumps([frog, geometry])))
    assert result["okFrog"] and result["okGeometry"]
    labels = result["labels"]
    assert labels["A"][0] == labels["-9"][0] and labels["B"][0] == labels["5"][0]
    assert labels["A"][1] + 30 < labels["-9"][1]
    assert labels["B"][1] + 30 < labels["5"][1]
    assert labels["B"][0] - labels["A"][0] > 185
    lines = result["lines"]
    assert sum(b[0] == "l" and abs(b[2] - a[2]) == 4 for a, b in zip(lines, lines[1:])) >= 4
    assert result["region"]["width"] == 322 and result["region"]["height"] > 200
