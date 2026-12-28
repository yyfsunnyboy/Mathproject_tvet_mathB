"""Private, isolated Gencode V3 payload adapter for 29 reviewed chapter candidates."""
from __future__ import annotations
from pathlib import Path
from fractions import Fraction
from random import SystemRandom
import json
from . import contract_aligned_candidate as candidate

_BINDINGS = {'junior_kx_wb_1up_ch1_c05b': {'operation_id': 'junior_kx_wb_1up_ch1_c05b', 'source_anchor_id': 'kx115-wb-1up-1-C-concept_check-005', 'component_id': 'kx115-wb-1up-1-C-concept_check-005-c05b', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfIntegers', 'mastery_type': 'junior_kx_wb_1up_ch1_c05b', 'section': 13}, 'junior_kx_wb_1up_ch1_c05c': {'operation_id': 'junior_kx_wb_1up_ch1_c05c', 'source_anchor_id': 'kx115-wb-1up-1-C-concept_check-005', 'component_id': 'kx115-wb-1up-1-C-concept_check-005-c05c', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfIntegers', 'mastery_type': 'junior_kx_wb_1up_ch1_c05c', 'section': 13}, 'junior_kx_wb_1up_ch1_u04': {'operation_id': 'junior_kx_wb_1up_ch1_u04', 'source_anchor_id': 'kx115-wb-1up-1-C-concept_understanding-004', 'component_id': 'kx115-wb-1up-1-C-concept_understanding-004-u04', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfIntegers', 'mastery_type': 'junior_kx_wb_1up_ch1_u04', 'section': 13}, 'junior_kx_wb_1up_ch1_u05': {'operation_id': 'junior_kx_wb_1up_ch1_u05', 'source_anchor_id': 'kx115-wb-1up-1-C-concept_understanding-005', 'component_id': 'kx115-wb-1up-1-C-concept_understanding-005-u05', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfIntegers', 'mastery_type': 'junior_kx_wb_1up_ch1_u05', 'section': 13}, 'junior_kx_wb_1up_ch1_k04a': {'operation_id': 'junior_kx_wb_1up_ch1_k04a', 'source_anchor_id': 'kx115-wb-1up-1-C-computation-004', 'component_id': 'kx115-wb-1up-1-C-computation-004-k04a', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfIntegers', 'mastery_type': 'junior_kx_wb_1up_ch1_k04a', 'section': 13}, 'junior_kx_wb_1up_ch1_k04d': {'operation_id': 'junior_kx_wb_1up_ch1_k04d', 'source_anchor_id': 'kx115-wb-1up-1-C-computation-004', 'component_id': 'kx115-wb-1up-1-C-computation-004-k04d', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfIntegers', 'mastery_type': 'junior_kx_wb_1up_ch1_k04d', 'section': 13}, 'junior_kx_wb_1up_ch1_k05': {'operation_id': 'junior_kx_wb_1up_ch1_k05', 'source_anchor_id': 'kx115-wb-1up-1-C-computation-005', 'component_id': 'kx115-wb-1up-1-C-computation-005-k05', 'skill_id': 'jh_數學1上_IntegerMultiplication', 'mastery_type': 'junior_kx_wb_1up_ch1_k05', 'section': 13}, 'junior_kx_wb_1up_ch1_e01': {'operation_id': 'junior_kx_wb_1up_ch1_e01', 'source_anchor_id': 'kx115-wb-1up-1-C-exam_variant-001', 'component_id': 'kx115-wb-1up-1-C-exam_variant-001-e01', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfIntegers', 'mastery_type': 'junior_kx_wb_1up_ch1_e01', 'section': 13}, 'junior_kx_wb_1up_ch1_l01': {'operation_id': 'junior_kx_wb_1up_ch1_l01', 'source_anchor_id': 'kx115-wb-1up-1-C-literacy-001', 'component_id': 'kx115-wb-1up-1-C-literacy-001-l01', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfIntegers', 'mastery_type': 'junior_kx_wb_1up_ch1_l01', 'section': 13}, 'junior_kx_wb_1up_ch1_l02': {'operation_id': 'junior_kx_wb_1up_ch1_l02', 'source_anchor_id': 'kx115-wb-1up-1-C-literacy-002', 'component_id': 'kx115-wb-1up-1-C-literacy-002-l02', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfIntegers', 'mastery_type': 'junior_kx_wb_1up_ch1_l02', 'section': 13}}
OPERATIONS={op:op.rsplit("_",1)[1].upper() for op in _BINDINGS}

def _axis(d,t):
    lines=[{"through_points":[[-2,0],[0,0]],"extend":False,"color":"#334155"}]
    for j in range(-2*d,1):
        x=j/d; h=.17 if j%d==0 else .09
        lines.append({"through_points":[[x,-h],[x,h]],"extend":False,"color":"#334155"})
    return dict(kind="number_line_canvas",axis_range={"min":-2.2,"max":.2},x_range=[-2.2,.2],y_range=[-1,1],lines=lines,
                points=[{"x":j,"y":-.36,"label":str(j),"label_only":True} for j in (-2,-1,0)]+[{"x":-t/d,"y":0,"label":"P"}],
                render_explicit_line_styles=True,editable=True,show_grid=False,show_cartesian_axes=False)

def generate(op,seed):
    r=_BINDINGS[op]; kind=OPERATIONS[op]; c=candidate.generate(kind,seed)
    stem=c["stem"]; ans=c["answer"]; mode=c["answer_mode"]
    out=dict(question=stem,question_text=stem,component_id=r["component_id"],source_anchor_id=r["component_id"],
             skill_id=r["skill_id"],problem_type_id=op,source_kind="assessment",variation_available=True,graded=True,
             reference_solution=c["reference_steps"],handwriting_allowed=True,metadata={"givens":c["givens"]})
    if kind=="U01":
        g=c["givens"]
        out["question"]=out["question_text"]="觀察數線，點 P 的坐標是多少？"
        out["visual_spec"]=_axis(g["divisions"],g["ticks_left_of_zero"])
    if mode in ("true_false","single_choice"):
        choices=c["choices"] if mode=="single_choice" else [{"label":"A","text":"是"},{"label":"B","text":"否"}]
        answer=ans if mode=="single_choice" else {"是":"A","否":"B"}[ans]
        out.update(answer_type="single_choice",presentation_mode="single_choice",choices=choices,
                   answer=answer,correct_answer=answer,checker="choice_label_checker",equivalence="choice_label",
                   answer_contract={"answer_type":"single_choice","checker":"choice_label_checker"})
        return out
    parts=[]; answers={}
    def add(label,value,checker="rational_checker",equiv="numeric_exact",**kw):
        key=f"part_{len(parts)+1}"
        parts.append(dict(key=key,label=label,checker=checker,checker_key=checker,equivalence_type=equiv,**kw))
        answers[key]=str(value)
    if mode=="multi_field":
        for f in c["fields"]: add(f["label"],ans[f["key"]])
    elif mode=="order":
        for i,a in enumerate(ans,1):
            if kind=="K03": add(f"第 {i} 個",a,"text_short_checker","normalized_string",input_type="select",choices=list("ABCD"))
            else: add(f"第 {i} 個",a)
    elif kind=="K02":
        add("所有可能坐標（以逗號分隔）",",".join(ans),"solution_set_checker","unordered_solution_set",
            solution_members="exact_rational",reject_duplicate_members=True)
    elif kind=="L01":
        out["question"]=out["question_text"]=stem+" 請逐一判斷三家店是否在預算內。"
        for name in ("甲店","乙店","丙店"):
            add(name,"是" if name in ans else "否","text_short_checker","normalized_string",input_type="select",choices=["是","否"])
    else: raise ValueError("unsupported response mode")
    out.update(answer_type="multi_part",presentation_mode="multiple_inputs",answer=answers,correct_answer=answers,
               answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts))
    return out

def build(*,seed,domain_operation,constraints=None):
    if constraints: raise ValueError("unsupported workbook constraints")
    if seed is None: seed=SystemRandom().getrandbits(32)
    q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,seed=seed,source_anchor_id=q["component_id"],
                answer=q["correct_answer"],givens=q["metadata"]["givens"],validation_facts={"scope":"junior_high/kangxuan/workbook/1up/chapter1"})

def validate(matrix):
    try: return matrix==build(seed=matrix["seed"],domain_operation=matrix["domain_operation"])
    except (ValueError,KeyError,TypeError): return False

def adapt(matrix,*,domain_operation,**kwargs):
    if domain_operation!=matrix.get("domain_operation") or not validate(matrix): raise ValueError("invalid workbook matrix")
    return generate(domain_operation,matrix["seed"])
