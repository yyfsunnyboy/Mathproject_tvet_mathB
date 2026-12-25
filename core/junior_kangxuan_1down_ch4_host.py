"""Kangxuan 1-down chapter 4 host adapter. Student UI receives only given data."""
from __future__ import annotations
import base64, json
from fractions import Fraction
from random import SystemRandom
from xml.etree import ElementTree as ET

def _combine_svg(figures):
    ns="{http://www.w3.org/2000/svg}"
    ET.register_namespace("",ns[1:-1])
    root=ET.Element(ns+"svg",{"viewBox":f"0 0 600 {110*len(figures)}","width":"600","height":str(110*len(figures))})
    for i,fig in enumerate(figures):
        raw=ET.fromstring(fig["svg"])
        if raw.tag!=ns+"svg": raise ValueError("unexpected svg")
        group=ET.SubElement(root,ns+"g",{"transform":f"translate(0 {i*110})"})
        for el in list(raw):
            if el.tag not in {ns+"line",ns+"text",ns+"polygon",ns+"circle",ns+"rect",ns+"path"} or len(el): raise ValueError("unexpected generated svg primitive")
            if any(k.lower().startswith("on") or "href" in k.lower() or "url(" in v.lower() for k,v in el.attrib.items()):raise ValueError("unexpected svg attribute")
            if el.tag==ns+"text" and el.get("font-size"):
                el.set("font-size",str(max(18,int(float(el.get("font-size"))))))
            group.append(el)
    return "data:image/svg+xml;base64,"+base64.b64encode(ET.tostring(root,encoding="utf-8")).decode("ascii")

def adapt_question(q):
    q.pop("host_support_notes",None)
    refs={r["part_key"]:r for r in q.pop("reference_drawings",[])}
    c=q["answer_contract"]
    kept=[]; ref_text=[]
    answers=q["correct_answer"]
    for p in c["parts"]:
        k=p["key"]
        checker=p["checker"]
        if p["input_type"]=="number_line_canvas":
            ref=refs[k]; segments=ref["segments"]
            denominators=[Fraction(s[v]).denominator for s in segments for v in ("lower","upper") if s[v] is not None]
            precise=any(n>2 for n in denominators)
            view={"min":-8,"max":8,"tick_step":1}
            spec={"drawing_type":"junior_number_line","segments":segments,"axis_range":view,"inequality":ref["inequality"]}
            p.update(checker="free_response_drawing_checker",equivalence_type="drawing_equivalence",input_type="canvas",answer_type="drawing",graded=True,
                     canvas={"junior_number_line":True,"axis_range":view,"precise_only":precise},expected_drawing_spec=spec,
                     drawing_required=True,ai_check_required=False,text_answer_enabled=False)
            p.pop("variable",None)
            answers[k]=spec
        elif p.get("graded") is False:
            ref_text.append(f"{p['label']}：{answers.pop(k,'')}")
            continue
        elif checker=="inequality_expression_checker":
            p.update(checker="inequality_solution_checker",equivalence_type="inequality_solution",required_form="junior_inequality_"+p["form"])
        elif checker=="linear_expression_checker":
            p.update(checker="expression_equivalence_checker",equivalence_type="expression_equivalence",required_form="junior_inequality_linear_expr")
        elif checker=="inequality_symbol_checker":
            p.update(checker="text_short_checker",equivalence_type="exact",required_form="junior_inequality_symbol")
            p["input_type"]="select"
            p["choices"]=[{"label":v,"value":v,"text":""} for v in ("<","≤",">","≥")]
        elif checker=="numeric_equivalence_checker":
            p.update(checker="rational_checker",equivalence_type="same_value_decimal_fraction")
        elif checker=="choice_label_checker":
            p["choices"]=[{"label":v["label"],"value":v["label"],"text":v.get("text","")} for v in p["choices"]]
            if p["input_type"]=="single_select":p["input_type"]="select"
            elif p["input_type"]=="multi_select" and isinstance(answers[k],list):answers[k]=",".join(answers[k])
        kept.append(p)
    c["parts"]=kept
    q["answer"]=q["correct_answer"]=answers
    q["graded"]=True
    q["grading_mode"]="objective"
    q["presentation_mode"]="multiple_inputs";q["answer_type"]="multi_part"
    c["checker"]="multi_part_answer_checker";c["presentation_mode"]="multiple_inputs";c["answer_type"]="multi_part"
    if ref_text:
        q["reference_solution"]="\n".join(ref_text)
        q["ungraded_components"]=[{"kind":"written_reason","graded":False,"reason":"reference_only"}]
    figures=q.pop("figures",[]);q.pop("figure",None)
    if figures:
        q["image_base64"]=_combine_svg(figures)
        q["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":False}
    return q

def resolve_catalog(rows,formal,scope):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    by_anchor={v["source_anchor_id"]:v for v in formal.values()};out={}
    for row in rows:
        if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=scope:return {}
        try:
            a=json.loads(row.notes or "{}")["question_anchor"];key=a["anchor_id"];m=by_anchor[key]
            if (key in out or a["publisher"]!="kangxuan" or a["source_order"]!=m["order"] or row.skill_id!=m["skill_id"]
                or not entry_for_junior_reviewed_row(row)):return {}
            out[key]=dict(textbook_example_id=row.id,source_anchor_id=key,skill_id=row.skill_id,operation=m["domain_operation"],mastery_type=m["domain_operation"],stage=m["stage"],worksheet_order=m["assessment_position"],graded=True,needs_drawing_review=False)
        except (ValueError,TypeError,KeyError):return {}
    return out if set(out)==set(by_anchor) else {}
