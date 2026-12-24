"""Kangxuan source-profile tests use synthetic fixtures, never textbook originals."""
from pathlib import Path
from io import BytesIO
from types import SimpleNamespace
from zipfile import ZipFile

import pytest
from flask import Flask
from werkzeug.datastructures import FileStorage, MultiDict

from core.junior_kangxuan_profile import (
    VOLUMES, validate_profile, parse_student_pdf_lines, parse_catalog_lines,
    extract_word_markers, inspect_pair, source_pair_stem,
)
from core.textbook_importer_v3_source import validate_textbook_source_batch
from core.textbook_importer_v3_storage import resolve_source_directory, upload_textbook_source_batch
from core.textbook_importer_v3_pipeline import run_v3_pair_pipeline, build_v3_ui_result_payload


def upload(name, data=b"synthetic"):
    return FileStorage(stream=BytesIO(data), filename=name)


@pytest.mark.parametrize("volume,grade", VOLUMES.items())
def test_grade_profile_and_storage_isolation(tmp_path, volume, grade):
    assert validate_profile("junior_high", "kangxuan", volume)==grade
    path,relative=resolve_source_directory(tmp_path,"junior_high",volume)
    assert path.is_relative_to(tmp_path) and relative.startswith("textbook_import/source/junior_high/kangxuan/")
    with pytest.raises(ValueError):validate_profile("junior_high","longteng",volume)
    with pytest.raises(ValueError):resolve_source_directory(tmp_path,"vocational",volume)


def test_suffix_pairing_and_no_old_profile_behavior_change(tmp_path):
    stem="115國中數學1上課本_1-1_測試"
    args=dict(docx_files=[upload(stem+".docx")],pdf_files=[upload(stem+"(學).pdf")],curriculum="junior_high",publisher="kangxuan",grade=12,volume="數學1上")
    payload,status=validate_textbook_source_batch(**args)
    assert status==200 and payload["batch"]["grade"]==7
    saved,status=upload_textbook_source_batch(project_root=tmp_path,**args)
    assert status==200 and len(saved["pairs"])==1
    for kind in ("docx_path","pdf_path"):
        assert (tmp_path/saved["pairs"][0][kind]).read_bytes()==b"synthetic"
    args.update(curriculum="vocational",publisher="longteng",volume="數學B1")
    payload,status=validate_textbook_source_batch(**args)
    assert status!=200
    args.update(curriculum="junior_high",publisher="longteng",volume="數學1上")
    payload,status=validate_textbook_source_batch(**args)
    assert status==400 and payload["error"]=="invalid_junior_kangxuan_profile"
    assert source_pair_stem(stem+"（學）")==stem
    assert source_pair_stem(stem+"(師)")!=stem


def test_pdf_parents_and_non_question_rules():
    rows=parse_student_pdf_lines([["Are You Ready ?1", "1. 甲題", "(1) 一個空格", "(2) 另一個空格", "Key point", "不應計入", "例題 1 計算甲", "(1) 求值", "解：42", "隨堂練習", "(1) 求乙", "動動腦", "討論丙", "自我檢核", "1. 是非問題", "2. 第二個觀念", "節末練習", "1. 題目甲", "(1) 一", "(2) 二", "2. 題目乙", "挑錯題", "判斷兩句話"]])
    assert [r["kind"] for r in rows]==["pretest","textbook_example","in_class_practice","thinking","concept_check","concept_check","section_assessment","section_assessment","challenge"]
    assert "42" not in rows[1]["student_stem"]
    assert "不應計入" not in " ".join(r["student_stem"] for r in rows)
    assert rows[0]["stage_hint"]=="prerequisite" and rows[6]["student_stem"].count("(1)")==1
    assert [r["ordinal"] for r in rows]==list(range(1,10))


def test_catalog_strict_titles_and_section_order():
    chapters=parse_catalog_lines(["Chapter 1 整數測試 4", "1-1 測試甲   6", "1-2 測試乙 12", "Chapter 2 分數測試 30", "2-1 測試丙 32"])
    assert [ch["chapter_index"] for ch in chapters]==[1,2]
    assert chapters[0]["sections"][0]["section_title"]=="測試甲"
    with pytest.raises(ValueError):parse_catalog_lines(["1-1 沒有章標題"])
    with pytest.raises(ValueError):parse_catalog_lines(["Chapter 1 測試", "1-2 跳節"])


def create_pair(tmp_path):
    import fitz
    from docx import Document
    from docx.enum.style import WD_STYLE_TYPE
    stem="115國中數學1上課本_1-1_合成測試"
    word=tmp_path/(stem+".docx"); pdf=tmp_path/(stem+"(學).pdf")
    d=Document();style=d.styles.add_style("例題標",WD_STYLE_TYPE.PARAGRAPH);d.add_paragraph("合成測試問題",style=style);d.add_paragraph("請將答案寫在空格中，解為987654321。");d.save(word)
    doc=fitz.open();page=doc.new_page(width=595,height=737)
    page.insert_text((130,100),"例題 1 合成測試問題",fontname="china-t",fontsize=14)
    page.insert_text((130,130),"請將答案寫在空格中。",fontname="china-t",fontsize=13)
    doc.save(pdf);doc.close()
    return word,pdf


def test_real_synthetic_pair_preview_fail_closed(tmp_path):
    word,pdf=create_pair(tmp_path)
    assert [x["kind"] for x in extract_word_markers(word)]==["textbook_example"]
    preview=inspect_pair(word,pdf,volume="數學1上")
    assert preview["stage1_gate"]["status"]=="BLOCKED" and preview["db_write_count"]==0
    assert preview["stage1_gate"]["stage1_ready"] is False
    assert "skill_binding_unverified" in preview["stage1_gate"]["reasons"]
    assert "987654321" not in str(preview["parents"])
    assert preview["parents"] and preview["parents"][0]["notes"]["question_anchor"]["publisher"]=="kangxuan"
    app=Flask(__name__)
    report=run_v3_pair_pipeline(project_root=tmp_path,docx_path=word,pdf_path=pdf,curriculum="junior_high",publisher="kangxuan",volume="數學1上",grade=7,allow_phase4=False,app=app)
    assert report["ok"] and report["stage1_gate"]["status"]=="BLOCKED"
    ui=build_v3_ui_result_payload({"pairs":[report]})
    assert ui["status"]=="needs_repair" and ui["database"]["questionsWritten"]==0 and not ui["stage1Ready"]
    assert ui["juniorPreview"][0]["profile"]=="junior_high.kangxuan"
    blocked=run_v3_pair_pipeline(project_root=tmp_path,docx_path=word,pdf_path=pdf,curriculum="junior_high",publisher="kangxuan",volume="數學1上",grade=7,allow_phase4=True,app=app)
    assert not blocked["ok"] and "junior_stage1_preview_only" in blocked["error"]["message"]


def test_web_profile_routes_preview_without_ai_or_write(tmp_path, monkeypatch):
    from core.routes import admin
    monkeypatch.setattr(admin,"current_user",SimpleNamespace(is_admin=True,role="teacher"))
    monkeypatch.setattr(admin,"resolve_gemini_api_key",lambda:(None,None))
    monkeypatch.setattr(admin,"url_for",lambda endpoint,**kwargs:"/test")
    captured=[]
    monkeypatch.setattr(admin,"enqueue_v3_batch_pipeline",lambda **kwargs:captured.append(kwargs) or "junior-test-task")
    app=Flask(__name__,root_path=str(tmp_path))
    word,pdf=create_pair(tmp_path)
    def data(flag):
        return MultiDict([("curriculum","junior_high"),("publisher","kangxuan"),("grade","12"),("volume","數學1上"),
            ("import_mode","update_existing"),("dry_run",flag),("target_source_types","textbook_example"),
            ("textbook_docx[]",(BytesIO(word.read_bytes()),word.name)),("textbook_pdf[]",(BytesIO(pdf.read_bytes()),pdf.name))])
    with app.test_request_context("/textbook_importer_v3",method="POST",data=data("false")):
        response,status=admin.admin_textbook_importer_v3.__wrapped__()
        assert status==409 and response.json["error"]=="junior_stage1_preview_only"
    with app.test_request_context("/textbook_importer_v3",method="POST",data=data("true")):
        response,status=admin.admin_textbook_importer_v3.__wrapped__()
        assert status==200 and response.json["ok"]
    assert captured[0]["curriculum"]=="junior_high" and captured[0]["grade"]==7
    assert captured[0]["allow_phase4"] is False



def test_junior_anchor_ids_never_collide_between_semesters():
    from core.textbook_question_anchor import build_question_anchor
    anchors=[build_question_anchor(question_label="合成測試",problem_text="求值。",source_order=1,curriculum="junior_high",publisher="kangxuan",volume=v,chapter="1",section="1-1",source_type="textbook_example",question_number="1") for v in VOLUMES]
    assert len({a["anchor_id"] for a in anchors})==6



def test_geometric_pretest_and_spaced_parent_order():
    rows=parse_student_pdf_lines([["Are You Ready ?1", "@kangxuan-pretest:1. 測試甲", "@kangxuan-pretest:2. 測試乙", "3. 干擾數字", "@kangxuan-pretest:3. 測試丙"], ["自我檢核", "1   第一觀念", "2   第二觀念"], ["節末練習", "1   畫出合成圖形", "(1) 點甲", "(2) 點乙", "2   一個計算"], ["3   第二頁練習", "挑錯題", "判斷及說明"]])
    assert [r["kind"] for r in rows]==["pretest"]*3+["concept_check"]*2+["section_assessment"]*3+["challenge"]
    assessment=[r for r in rows if r.get("chapter_assessment_order")]
    assert [r["chapter_assessment_order"] for r in assessment]==[1,2,3,4]
    assert assessment[0]["grading_hint"]=="reference_or_mixed_review"
    assert all(r["mastery_scope"]=="prerequisite_diagnostic" for r in rows[:3])



def test_physical_font_tag_required_for_assessment_and_fraction_not_parent():
    rows=parse_student_pdf_lines([["@kangxuan-layout", "節末練習", "@kangxuan-numbered:1. 分數題", "7   分母內容", "@kangxuan-numbered:2. 比較題", "2   另一分母"], ["@kangxuan-layout", "@kangxuan-numbered:3. 第二頁題", "挑錯題", "判斷兩句"]])
    assert len(rows)==4
    assert [r["chapter_assessment_order"] for r in rows]==[1,2,3,4]
    assert "7   分母內容" in rows[0]["student_stem"] and "2   另一分母" in rows[1]["student_stem"]



def test_structural_word_parent_order_matches_all_or_none():
    from core.junior_kangxuan_profile import align_word_structure
    parents=[{"kind":"pretest"},{"kind":"textbook_example"},{"kind":"in_class_practice"}]
    markers=[{"kind":"textbook_example","body_index":8},{"kind":"in_class_practice","body_index":11}]
    assert align_word_structure(parents,markers)==2
    assert "word_structural_evidence" not in parents[0]
    assert parents[1]["word_structural_evidence"]["next_marker_body_index"]==11
    assert parents[1]["word_structural_evidence"]["verified_stem"] is False
    assert align_word_structure([{"kind":"in_class_practice"}],markers)==0



def test_scratch_db_exact_scope_and_catalog_preview_no_writes(tmp_path):
    import fitz
    from models import db, SkillCurriculum, SkillInfo, TextbookExample
    from core.textbook_catalog_v3 import import_catalog_from_pdf_v2_text
    app=Flask(__name__);app.secret_key="synthetic-test"
    dbpath=tmp_path/"junior-scope-scratch.sqlite"
    app.config.update(SQLALCHEMY_DATABASE_URI=f"sqlite:///{dbpath.as_posix()}",SQLALCHEMY_TRACK_MODIFICATIONS=False)
    db.init_app(app);word,pdf=create_pair(tmp_path)
    toc=tmp_path/"catalog.pdf";doc=fitz.open();page=doc.new_page();
    # Separate Latin chapter marker and Chinese title in a single plain line.
    page.insert_text((120,100),"Chapter 1 測試章",fontname="china-t",fontsize=13)
    page.insert_text((120,125),"1-1 合成測試 6",fontname="china-t",fontsize=13)
    doc.save(toc);doc.close()
    with app.app_context():
        assert Path(db.engine.url.database).resolve()==dbpath.resolve()
        db.create_all()
        for skill,volume,grade,curriculum in [("jh_synthetic","數學1上",7,"junior_high"),("jh_other_term","數學1下",7,"junior_high"),("vh_legacy","數學B1",10,"vocational")]:
            db.session.add(SkillInfo(skill_id=skill,skill_en_name=skill,skill_ch_name="合成測試",description="synthetic",gemini_prompt="synthetic"))
            db.session.add(SkillCurriculum(skill_id=skill,curriculum=curriculum,grade=grade,volume=volume,chapter="第1章 測試章",section="1-1 合成測試",paragraph="測試技能"))
        db.session.commit(); before=(SkillCurriculum.query.count(),SkillInfo.query.count(),TextbookExample.query.count())
        report=run_v3_pair_pipeline(project_root=tmp_path,docx_path=word,pdf_path=pdf,curriculum="junior_high",publisher="kangxuan",volume="數學1上",grade=7,allow_phase4=False,app=app)
        assert report["ok"] and report["stage1_gate"]["status"]=="BLOCKED"
        assert [r["skill_id"] for r in report["junior_preview"]["skill_candidates"]]==["jh_synthetic"]
        result=import_catalog_from_pdf_v2_text(toc,curriculum="junior_high",volume="數學1上",grade=12,dry_run=True,commit=False)
        assert result["grade"]==7 and result["parse_mode"]=="kangxuan_text"
        assert result["preview_chapters"][0]["sections"][0]["section_code"]=="1-1"
        assert (SkillCurriculum.query.count(),SkillInfo.query.count(),TextbookExample.query.count())==before
        db.session.remove();db.engine.dispose()



def test_word_table_following_prose_ends_practice_without_consuming_next_question():
    prefix="這是表格練習之後的教材說明"
    rows=parse_student_pdf_lines([["隨堂練習", "請作答。", prefix+"不應混入題幹。", "後續說明", "例題1 下一題"]], nonquestion_prefixes=[prefix])
    assert len(rows)==2 and rows[0]["student_stem"]=="請作答。"
    assert rows[0]["boundary_evidence"]["kind"]=="word_table_following_prose"



def test_independent_activity_requires_dual_rail_cues_and_is_reference_only():
    import fitz
    from core.junior_kangxuan_profile import pdf_layout_lines
    def row(text,bbox,direction=(1,0)):
        return {"bbox":bbox,"dir":direction,"spans":[{"text":text,"bbox":bbox,"size":12,"font":"synthetic"}]}
    class FakePage:
        rect=fitz.Rect(0,0,600,740);number=0
        def get_text(self,*args,**kwargs):
            return {"blocks":[{"lines":[row("隨堂練習",(140,70,230,85)),row("合成題目。",(145,100,245,113)),row("99",(410,270,425,283)),row("活動：連接圖案",(410,430,550,460),(.7,.7))]}]}
        def get_drawings(self):
            return [{"rect":fitz.Rect(370,250,550,420),"items":[None]*150},{"rect":fitz.Rect(375,252,548,418),"items":[None]*200}]
    side=[]; markers=[{"kind":"in_class_practice","table_activity_cues":[]}]
    lines=pdf_layout_lines(FakePage(),word_markers=markers,side_regions=side)
    assert "99" not in lines and len(side)==1 and side[0]["grading"]=="reference_only"
    assert "合成題目。" in lines
    side.clear();markers=[{"kind":"in_class_practice","table_activity_cues":["圖案"]}]
    lines=pdf_layout_lines(FakePage(),word_markers=markers,side_regions=side)
    assert "99" in lines and side==[]

def test_geometry_solution_cut_before_first_answer_and_vector_is_not_stem():
    import fitz
    from core.junior_kangxuan_profile import pdf_layout_lines
    def row(t, bbox, font="test", size=13, color=0):
        return {"bbox":bbox,"spans":[{"text":t,"bbox":bbox,"font":font,"size":size,"color":color}]}
    class FakePage:
        number=2; rect=fitz.Rect(0,0,595,737)
        def get_text(self,*a,**kw):
            return {"blocks":[{"lines":[row("例題 1",(100,100,200,113)),
                row("題幹",(100,130,200,143)),row("答案洩露",(150,160,200,173)),
                row("解",(100,170,111,181),"DFHeiStd-W7",10.6,0x6d6e71),
                row("隨堂練習",(100,210,200,224)),
                row("畫一條數線",(100,240,200,253))]}]}
        def get_drawings(self):
            return [{"rect":fitz.Rect(100,280,400,280),"color":(.1,.1,.1),"items":[None]}]+[
                {"rect":fitz.Rect(x,276,x,284),"color":(.1,.1,.1),"items":[None]} for x in (120,140,160)]
    rows=parse_student_pdf_lines([pdf_layout_lines(FakePage())])
    assert len(rows)==2 and "洩露" not in rows[0]["student_stem"]
    assert "@kangxuan" not in rows[1]["student_stem"]
    assert rows[1]["vector_figure_candidates"][0]["tick_count"]==3
    assert rows[1]["vector_figure_candidates"][0]["verified"] is False


def test_numeric_fraction_from_pdf_bar_and_aligned_digit_glyphs():
    import fitz
    from core.junior_kangxuan_profile import recover_fraction_lines
    doc=fitz.open();page=doc.new_page()
    page.insert_text((100,104.7),"3 ",fontsize=12.8)
    page.insert_text((115,96.2),"2",fontsize=12.8)
    page.insert_text((115,111.8),"5",fontsize=12.8)
    page.draw_line((112,100),(124,100),color=(.1,.1,.1),width=.5)
    page.insert_text((126,104.7)," + 4",fontsize=12.8)
    lines,observations=recover_fraction_lines(page)
    assert len(observations)==1
    text=" ".join("".join(s["text"] for s in row["spans"]) for row in lines)
    assert r"\(\frac{2}{5}\)" in text
    assert observations[0]["verified"] is False
    # Without an explicit connecting fraction rule, do not guess.
    doc2=fitz.open();p2=doc2.new_page()
    p2.insert_text((115,96.2),"2",fontsize=12.8)
    p2.insert_text((115,111.8),"5",fontsize=12.8)
    assert recover_fraction_lines(p2)==([],[])
    doc.close();doc2.close()


def test_two_column_answer_and_comparison_square_geometry():
    import fitz
    from core.junior_kangxuan_profile import merge_numbered_answer_columns,merge_comparison_boxes
    def row(text,x0,y,x1):
        box=(x0,y,x1,y+14)
        return {"text":text,"x":x0,"y":y,"bbox":box,"spans":[{"text":text,"bbox":box}]}
    paired=merge_numbered_answer_columns([row("(1) A",70,100,110),row("(2) B",300,98,340),row("\u3002",170,100,180),row("\u3002",400,100,410)],595)
    assert [r["text"] for r in sorted(paired,key=lambda r:(r["y"],r["x"]))]==["(1) A ____\u3002","(2) B ____\u3002"]
    square=fitz.Rect(120,100,134,114)
    merged=merge_comparison_boxes([row("(1) 3",90,100,119),row("4",135,100,144)],[{"rect":square,"color":(.1,.1,.1),"fill":None,"items":[("re",square,1)]}])
    assert len(merged)==1 and merged[0]["text"]=="(1) 3 \u25a1 4"


def test_word_native_omml_numeric_fraction_scoped(tmp_path):
    from docx import Document
    from docx.oxml import OxmlElement
    from core.junior_kangxuan_profile import inspect_word_native_math_and_shapes
    d=Document();d.add_paragraph("heading");table=d.add_table(rows=1,cols=1)
    par=table.cell(0,0).paragraphs[0];par.add_run("question ")
    math=OxmlElement("m:oMath");f=OxmlElement("m:f");math.append(f)
    for tag,value in (("m:num","2"),("m:den","7")):
        element=OxmlElement(tag);run=OxmlElement("m:r");t=OxmlElement("m:t");t.text=value;run.append(t);element.append(run);f.append(element)
    par._p.append(math);path=tmp_path/"native.docx";d.save(path)
    parent={"kind":"textbook_example","student_stem":r"\(\frac{2}{7}\)","word_structural_evidence":{"body_index":0,"next_marker_body_index":2}}
    result=inspect_word_native_math_and_shapes(path,[parent])
    assert result["omml_numeric_fractions"]==1 and result["exact_scope_parents"]==1 and result["fraction_atom_mismatches"]==0
    assert parent["private_word_scope_review"]["pdf_fraction_atoms_covered"]
    assert not parent["private_word_scope_review"]["verified"]


def test_geometry_preserves_superscript_not_same_size_numerals():
    from core.junior_kangxuan_profile import recover_fraction_lines, normalize
    def span(value, x, y, size, flags=0):
        chars=[{"c":c,"bbox":(x+i*5,y-size,x+(i+1)*5,y+2),"origin":(x+i*5,y)} for i,c in enumerate(value)]
        return {"chars":chars,"font":"TimesNewRomanPSMT","size":size,"flags":flags,"color":0}
    spans=[span("10",100,200,13),span("-7",110,195,9,1),span("+12",120,200,13,1)]
    page=SimpleNamespace(get_text=lambda *a,**kw:{"blocks":[{"lines":[{"bbox":(100,180,135,202),"spans":spans}]}]},get_drawings=lambda:[])
    lines,_=recover_fraction_lines(page)
    assert normalize("".join(s["text"] for s in lines[0]["spans"]))=="10⁻⁷+12"
    assert normalize("（１）３²") == "(1)3²"


def test_official_pair_name_uses_section_not_minor_title_typo():
    from core.junior_kangxuan_profile import source_pair_key
    a="03_115國中數學1上課本_1-3_整數甲"
    b="03_115國中數學1上課本_1-3_整數乙"
    assert source_pair_key(a)==source_pair_key(b+"(學)")
    assert source_pair_key(a)!=source_pair_key(b+"(師)")
    assert source_pair_key(a)!=source_pair_key(b.replace("1-3","1-4"))


def test_contiguous_subparts_reordered_and_pedagogical_tail_excluded():
    rows=parse_student_pdf_lines([["隨堂練習", "計算各式。", "(2) 4+5", "(1) 1+2", "由前面的討論可以知道:", "廣義課文"]])
    assert rows[0]["student_stem"].splitlines()==["計算各式。", "(1) 1+2", "(2) 4+5"]


def test_signed_fraction_bars_not_flattened():
    import fitz
    from core.junior_kangxuan_profile import recover_fraction_lines,normalize
    doc=fitz.open();page=doc.new_page()
    page.insert_text((100,96.2),"-2",fontsize=12.8)
    page.insert_text((102,111.8),"3",fontsize=12.8)
    page.draw_line((97,100),(116,100),color=(.1,.1,.1),width=.5)
    lines,obs=recover_fraction_lines(page)
    assert obs and any(r"\frac{-2}{3}" in "".join(s["text"] for s in row["spans"]) for row in lines)
    assert normalize("7³⁺²")=="7³⁺²"


def test_solution_verb_is_question_not_solution_label():
    rows=parse_student_pdf_lines([["@kangxuan-layout","@kangxuan-example:1","解一元一次方程式 x+8=12。","解","x=4"]])
    assert len(rows)==1 and rows[0]["student_stem"]=="解一元一次方程式 x+8=12。"

def test_complete_lettered_choices_keep_order_not_values():
    rows=parse_student_pdf_lines([["@kangxuan-layout","節末練習","@kangxuan-numbered:1. 選出正確答案。","A 8","B 4","D 7","C 1"]])
    assert rows[0]["student_stem"].splitlines()[-4:]==["A 8","B 4","C 1","D 7"]
