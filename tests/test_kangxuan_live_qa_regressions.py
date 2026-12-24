from core.checkers.solution_set_checker import check_solution_set_answer
from core.ai_conversation_context import normalize_suggested_questions


def test_mixed_numbers_are_exact_set_members():
    contract={"solution_members":"exact_rational"}
    expected="-5/2,-10/3,-66"
    assert check_solution_set_answer("-2.5,-3 1/3,-66", expected, answer_contract=contract)
    assert check_solution_set_answer(r"-2.5,-3\frac{1}{3},-66", expected, answer_contract=contract)
    assert not check_solution_set_answer("-2.5,-31/3,-66", expected, answer_contract=contract)
    assert not check_solution_set_answer("-2.5,-3 2/3,-66", expected, answer_contract=contract)


def test_no_internal_field_names_in_suggested_questions():
    prompts=normalize_suggested_questions(
        ["我寫的 'part_1': '' 對嗎？"], question_text="計算",
        student_work="{'part_1': '', 'part_2': ''}", ai_reply="先計算括號。")
    assert len(prompts)==3
    assert all("part_" not in item for item in prompts)


def test_replaced_legacy_card_is_hidden_only_when_reviewed_replacement_is_complete(monkeypatch):
    from core import junior_kangxuan_11_runtime as runtime
    from core.junior_kangxuan_33_candidate import SCOPE, SKILLS
    legacy="jh_數學1上_ApplicationProblems_v2"
    rows=[{"skill_id":s,"section":SCOPE[3]} for s in (*SKILLS,legacy)]
    monkeypatch.setattr(runtime,"catalog",lambda _: {})
    assert runtime.filter_replaced_dashboard_cards(rows,*SCOPE[:3]) == rows
    monkeypatch.setattr(runtime,"catalog",lambda _: {s:{"skill_id":s,"graded":True} for s in SKILLS})
    assert runtime.filter_replaced_dashboard_cards(rows,*SCOPE[:3]) == rows[:-1]
    assert runtime.filter_replaced_dashboard_cards(rows,"vocational",*SCOPE[1:3]) == rows


def test_geometry_corner_label_is_adjusted_only_in_student_payload():
    from core.junior_kangxuan_33_candidate import generate, skill_for
    from core.practice_student_payload import student_question_payload
    q=generate(9,7)
    q["skill_id"]=skill_for(9)
    original=next(p for p in q["visual_spec"]["points"] if p.get("label")=="F")
    out=student_question_payload(q)
    point=next(p for p in out["visual_spec"]["points"] if p.get("label")=="F")
    assert point["label_offset_px"]==[-7,4]
    assert (point["x"],point["y"])==(original["x"],original["y"])
    assert "label_offset_px" not in original


def test_number_line_reference_is_readable():
    from core.junior_kangxuan_originals import _format_drawing_reference
    assert _format_drawing_reference('{"drawing_points":["-1/2","8/3","-3","-5/4","3.5"]}') == "在數線上標出：-1/2、8/3、-3、-5/4、3.5"
    assert _format_drawing_reference('{"drawing_points":{"A":"3","B":"-2"}}') == "在數線上標出：A = 3、B = -2"
    assert _format_drawing_reference("正常解法") == "正常解法"


def test_recognition_feedback_renders_prompts_before_early_exit():
    from pathlib import Path
    source=(Path(__file__).resolve().parents[1]/"templates"/"index.html").read_text(encoding="utf-8")
    flow=source.split("async function submitHandwritingAsAnswer()",1)[1].split("function setupAIButton()",1)[0]
    assert flow.index("showDynamicSuggestions(recognition.suggested_questions || recognition.follow_up_prompts || [])") < flow.index("if (recognition.completion_state === 'blank'")


def test_writable_geometry_renderer_places_f_left_of_point_even_without_styling():
    import json, shutil, subprocess
    from pathlib import Path
    from core.junior_kangxuan_33_candidate import generate
    spec=generate(9,7)["visual_spec"]
    spec["kangxuan_33_geometry"]=True
    runtime=Path(__file__).resolve().parents[1]/"static"/"js"/"visual_spec.js"
    node=shutil.which("node")
    assert node
    js=r"""
const runtime=require(process.argv[1]), spec=JSON.parse(process.argv[2]);
const found=[];
const ctx={save(){},restore(){},beginPath(){},moveTo(){},lineTo(){},stroke(){},arc(x,y){this.lastArc=[x,y];},fill(){},rect(){},clip(){},setLineDash(){},clearRect(){},fillRect(){},setTransform(){},measureText(t){return {width:String(t).length*6};},fillText(t,x,y){if(t==='F')found.push({x,y,align:this.textAlign,arc:this.lastArc});}};
for(const w of [390,480,1024]) runtime.renderToContext(ctx,spec,w,280,{padding:10,visualOpacity:0.88});
process.stdout.write(JSON.stringify(found));
"""
    found=json.loads(subprocess.check_output([node,"-e",js,str(runtime),json.dumps(spec)],encoding="utf-8"))
    assert len(found)==3
    assert all(p["align"]=="right" and p["x"] < p["arc"][0] for p in found), found
