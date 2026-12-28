
"""Candidate-only chapter 2 Gencode adapter. Abstract contracts, no publisher text."""
import json
from pathlib import Path
from random import SystemRandom
from fractions import Fraction
import sys
from . import aligned_fractions as _source
BINDINGS={'junior_kx_wb_1up_23_b01a': {'operation_id': 'junior_kx_wb_1up_23_b01a', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-001', 'component_id': 'kx115-wb-1up-2-3-section_basic-001-23_b01a', 'skill_id': 'jh_數學1上_SimplestFraction', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b01b': {'operation_id': 'junior_kx_wb_1up_23_b01b', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-001', 'component_id': 'kx115-wb-1up-2-3-section_basic-001-23_b01b', 'skill_id': 'jh_數學1上_SimplestFraction', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b02a': {'operation_id': 'junior_kx_wb_1up_23_b02a', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-002', 'component_id': 'kx115-wb-1up-2-3-section_basic-002-23_b02a', 'skill_id': 'jh_數學1上_SimplestFraction', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b02b': {'operation_id': 'junior_kx_wb_1up_23_b02b', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-002', 'component_id': 'kx115-wb-1up-2-3-section_basic-002-23_b02b', 'skill_id': 'jh_數學1上_SimplestFraction', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b03a': {'operation_id': 'junior_kx_wb_1up_23_b03a', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-003', 'component_id': 'kx115-wb-1up-2-3-section_basic-003-23_b03a', 'skill_id': 'jh_數學1上_FractionAdditionAndSubtraction', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b03b': {'operation_id': 'junior_kx_wb_1up_23_b03b', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-003', 'component_id': 'kx115-wb-1up-2-3-section_basic-003-23_b03b', 'skill_id': 'jh_數學1上_FractionAdditionAndSubtraction', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b04a': {'operation_id': 'junior_kx_wb_1up_23_b04a', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-004', 'component_id': 'kx115-wb-1up-2-3-section_basic-004-23_b04a', 'skill_id': 'jh_數學1上_FractionAdditionAndSubtraction', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b04b': {'operation_id': 'junior_kx_wb_1up_23_b04b', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-004', 'component_id': 'kx115-wb-1up-2-3-section_basic-004-23_b04b', 'skill_id': 'jh_數學1上_FractionAdditionAndSubtraction', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b04c': {'operation_id': 'junior_kx_wb_1up_23_b04c', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-004', 'component_id': 'kx115-wb-1up-2-3-section_basic-004-23_b04c', 'skill_id': 'jh_數學1上_FractionAdditionAndSubtraction', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b05a': {'operation_id': 'junior_kx_wb_1up_23_b05a', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-005', 'component_id': 'kx115-wb-1up-2-3-section_basic-005-23_b05a', 'skill_id': 'jh_數學1上_FractionAdditionAndSubtraction', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b05b': {'operation_id': 'junior_kx_wb_1up_23_b05b', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-005', 'component_id': 'kx115-wb-1up-2-3-section_basic-005-23_b05b', 'skill_id': 'jh_數學1上_FractionAdditionAndSubtraction', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b06': {'operation_id': 'junior_kx_wb_1up_23_b06', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-006', 'component_id': 'kx115-wb-1up-2-3-section_basic-006-23_b06', 'skill_id': 'jh_數學1上_FractionDivision', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b07a': {'operation_id': 'junior_kx_wb_1up_23_b07a', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-007', 'component_id': 'kx115-wb-1up-2-3-section_basic-007-23_b07a', 'skill_id': 'jh_數學1上_FractionMultiplication', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b07b': {'operation_id': 'junior_kx_wb_1up_23_b07b', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-007', 'component_id': 'kx115-wb-1up-2-3-section_basic-007-23_b07b', 'skill_id': 'jh_數學1上_FractionDivision', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b08a': {'operation_id': 'junior_kx_wb_1up_23_b08a', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-008', 'component_id': 'kx115-wb-1up-2-3-section_basic-008-23_b08a', 'skill_id': 'jh_數學1上_FractionDivision', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b08b': {'operation_id': 'junior_kx_wb_1up_23_b08b', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-008', 'component_id': 'kx115-wb-1up-2-3-section_basic-008-23_b08b', 'skill_id': 'jh_數學1上_FractionDivision', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b09a': {'operation_id': 'junior_kx_wb_1up_23_b09a', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-009', 'component_id': 'kx115-wb-1up-2-3-section_basic-009-23_b09a', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfNumbers', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b09b': {'operation_id': 'junior_kx_wb_1up_23_b09b', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-009', 'component_id': 'kx115-wb-1up-2-3-section_basic-009-23_b09b', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfNumbers', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b09c': {'operation_id': 'junior_kx_wb_1up_23_b09c', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-009', 'component_id': 'kx115-wb-1up-2-3-section_basic-009-23_b09c', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfNumbers', 'owner_section': '23'}, 'junior_kx_wb_1up_23_b09d': {'operation_id': 'junior_kx_wb_1up_23_b09d', 'source_anchor_id': 'kx115-wb-1up-2-3-section_basic-009', 'component_id': 'kx115-wb-1up-2-3-section_basic-009-23_b09d', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfNumbers', 'owner_section': '23'}, 'junior_kx_wb_1up_23_m01': {'operation_id': 'junior_kx_wb_1up_23_m01', 'source_anchor_id': 'kx115-wb-1up-2-3-section_mastery-001', 'component_id': 'kx115-wb-1up-2-3-section_mastery-001-23_m01', 'skill_id': 'jh_數學1上_SimplestFraction', 'owner_section': '23'}, 'junior_kx_wb_1up_23_m02': {'operation_id': 'junior_kx_wb_1up_23_m02', 'source_anchor_id': 'kx115-wb-1up-2-3-section_mastery-002', 'component_id': 'kx115-wb-1up-2-3-section_mastery-002-23_m02', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfNumbers', 'owner_section': '23'}, 'junior_kx_wb_1up_ch2_c01b': {'operation_id': 'junior_kx_wb_1up_ch2_c01b', 'source_anchor_id': 'kx115-wb-1up-2-C-concept_check-001', 'component_id': 'kx115-wb-1up-2-C-concept_check-001-ch2_c01b', 'skill_id': 'jh_數學1上_FractionDivision', 'owner_section': '23'}, 'junior_kx_wb_1up_ch2_c03a': {'operation_id': 'junior_kx_wb_1up_ch2_c03a', 'source_anchor_id': 'kx115-wb-1up-2-C-concept_check-003', 'component_id': 'kx115-wb-1up-2-C-concept_check-003-ch2_c03a', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfNumbers', 'owner_section': '23'}, 'junior_kx_wb_1up_ch2_c03b': {'operation_id': 'junior_kx_wb_1up_ch2_c03b', 'source_anchor_id': 'kx115-wb-1up-2-C-concept_check-003', 'component_id': 'kx115-wb-1up-2-C-concept_check-003-ch2_c03b', 'skill_id': 'jh_數學1上_FractionDivision', 'owner_section': '23'}, 'junior_kx_wb_1up_ch2_c03c': {'operation_id': 'junior_kx_wb_1up_ch2_c03c', 'source_anchor_id': 'kx115-wb-1up-2-C-concept_check-003', 'component_id': 'kx115-wb-1up-2-C-concept_check-003-ch2_c03c', 'skill_id': 'jh_數學1上_FractionDivision', 'owner_section': '23'}, 'junior_kx_wb_1up_ch2_c03d': {'operation_id': 'junior_kx_wb_1up_ch2_c03d', 'source_anchor_id': 'kx115-wb-1up-2-C-concept_check-003', 'component_id': 'kx115-wb-1up-2-C-concept_check-003-ch2_c03d', 'skill_id': 'jh_數學1上_FractionDivision', 'owner_section': '23'}, 'junior_kx_wb_1up_ch2_u04': {'operation_id': 'junior_kx_wb_1up_ch2_u04', 'source_anchor_id': 'kx115-wb-1up-2-C-concept_understanding-004', 'component_id': 'kx115-wb-1up-2-C-concept_understanding-004-ch2_u04', 'skill_id': 'jh_數學1上_SimplestFraction', 'owner_section': '23'}, 'junior_kx_wb_1up_ch2_u05': {'operation_id': 'junior_kx_wb_1up_ch2_u05', 'source_anchor_id': 'kx115-wb-1up-2-C-concept_understanding-005', 'component_id': 'kx115-wb-1up-2-C-concept_understanding-005-ch2_u05', 'skill_id': 'jh_數學1上_FractionDivision', 'owner_section': '23'}, 'junior_kx_wb_1up_ch2_k02a': {'operation_id': 'junior_kx_wb_1up_ch2_k02a', 'source_anchor_id': 'kx115-wb-1up-2-C-computation-002', 'component_id': 'kx115-wb-1up-2-C-computation-002-ch2_k02a', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfNumbers', 'owner_section': '23'}, 'junior_kx_wb_1up_ch2_k02d': {'operation_id': 'junior_kx_wb_1up_ch2_k02d', 'source_anchor_id': 'kx115-wb-1up-2-C-computation-002', 'component_id': 'kx115-wb-1up-2-C-computation-002-ch2_k02d', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfNumbers', 'owner_section': '23'}, 'junior_kx_wb_1up_ch2_k03': {'operation_id': 'junior_kx_wb_1up_ch2_k03', 'source_anchor_id': 'kx115-wb-1up-2-C-computation-003', 'component_id': 'kx115-wb-1up-2-C-computation-003-ch2_k03', 'skill_id': 'jh_數學1上_FractionDivision', 'owner_section': '23'}, 'junior_kx_wb_1up_ch2_e01': {'operation_id': 'junior_kx_wb_1up_ch2_e01', 'source_anchor_id': 'kx115-wb-1up-2-C-exam_variant-001', 'component_id': 'kx115-wb-1up-2-C-exam_variant-001-ch2_e01', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfNumbers', 'owner_section': '23'}, 'junior_kx_wb_1up_ch2_l01': {'operation_id': 'junior_kx_wb_1up_ch2_l01', 'source_anchor_id': 'kx115-wb-1up-2-C-literacy-001', 'component_id': 'kx115-wb-1up-2-C-literacy-001-ch2_l01', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfNumbers', 'owner_section': '23'}, 'junior_kx_wb_1up_ch2_l02': {'operation_id': 'junior_kx_wb_1up_ch2_l02', 'source_anchor_id': 'kx115-wb-1up-2-C-literacy-002', 'component_id': 'kx115-wb-1up-2-C-literacy-002-ch2_l02', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfNumbers', 'owner_section': '23'}, 'junior_kx_wb_1up_ch2_l03': {'operation_id': 'junior_kx_wb_1up_ch2_l03', 'source_anchor_id': 'kx115-wb-1up-2-C-literacy-003', 'component_id': 'kx115-wb-1up-2-C-literacy-003-ch2_l03', 'skill_id': 'jh_數學1上_FourArithmeticOperationsOfNumbers', 'owner_section': '23'}}
def source(owner):
    if owner!='23': raise KeyError(owner)
    return _source
def generate(op,seed):
    row=BINDINGS[op];kind=op.replace("junior_kx_wb_1up_","");src=source(row["owner_section"])
    q=src.generate(kind,seed)
    stem=q["stem"];a=q["answer"];mode=q["answer_mode"]
    result=dict(question=stem,question_text=stem,component_id=row["component_id"],source_anchor_id=row["component_id"],
      problem_type_id=op,skill_id=row["skill_id"],source_kind="assessment",variation_available=True,graded=True,
      handwriting_allowed=True,reference_solution=q.get("reference_steps",[]),metadata={"givens":q["givens"]})
    if q.get("visual_spec"):result["visual_spec"]=q["visual_spec"]
    if mode in ("true_false","single_choice"):
        choices=q.get("choices") if mode=="single_choice" else [{"label":"A","text":"是"},{"label":"B","text":"否"}]
        answer=a if mode=="single_choice" else {"是":"A","否":"B"}[a]
        result.update(answer_type="single_choice",presentation_mode="single_choice",choices=choices,answer=answer,correct_answer=answer,
          checker="choice_label_checker",equivalence="choice_label",answer_contract={"answer_type":"single_choice","checker":"choice_label_checker"})
        return result
    parts=[];answers={}
    def add(field,value):
        key=field["key"];label=field.get("label",key);mode=field["mode"]
        part={"key":key,"label":label}
        if mode in ("numeric","number","rational"):
            checker,eq="rational_checker","numeric_exact"
        elif mode in ("simplest_fraction","simplest","reduced"):
            checker,eq="simplest_fraction_checker","simplest_fraction_exact"
        elif mode=="factorization":
            checker,eq="text_short_checker","normalized_string"
            part.update(required_form="canonical_prime_factorization",input_type="math_expression")
        elif mode=="set":
            checker,eq="solution_set_checker","unordered_solution_set";part.update(solution_members="exact_rational",reject_duplicate_members=True)
            value=",".join(map(str,value)) if isinstance(value,(list,tuple)) else str(value)
        elif mode in ("label_set","multi_choice","multi_select"):
            checker,eq="text_short_checker","normalized_string"
            choices=field["choices"]
            labels=[o.get("label") if isinstance(o,dict) else str(o) for o in choices]
            part.update(required_form="junior_option_label_set",input_type="select",choices=[dict(label=l,value=l) for l in labels])
            value=",".join(value) if isinstance(value,(list,tuple)) or (isinstance(value,str) and value.isalpha() and len(value)>1) else str(value)
        elif mode in ("select","choice"):
            checker,eq="text_short_checker","normalized_string"
            part.update(input_type="select",choices=field["choices"])
        else:raise ValueError((kind,mode))
        part.update(checker=checker,checker_key=checker,equivalence_type=eq)
        parts.append(part);answers[key]=str(value)
    if mode=="set":add(dict(key="part_1",label="列出所有可能值（以逗號分隔）",mode="set"),a)
    elif mode in ("label_set","multi_choice","multi_select"):
        choices=q["choices"]
        result["question"]=result["question_text"]=stem+"\n"+"\n".join(f"{c['label']}：{c['text']}" for c in choices)
        add(dict(key="part_1",label="請選出所有正確選項",mode="label_set",choices=choices),a)
    elif mode=="multi_field":
        for field in q["fields"]:add(field,a[field["key"]])
    else:raise ValueError((kind,mode))
    if q.get("table_data"):
        t=q["table_data"]
        rows=[["□" if v is None else str(v) for v in rr] for rr in t["rows"]]
        if kind=="21_b07a":
            for i,rr in enumerate(rows,1):
                for j,prefix in enumerate(("div","num")):
                    if rr[j]=="□":rr[j]=f"□（{i}列{'除數' if j==0 else '被除數'}）"
        elif kind=="21_b07b":
            result["question"]=result["question_text"]="依下表短除法，寫出該數的標準質因數分解式（相同質數用指數表示）。"
        result["table_data"]={"interaction_mode":"readonly","headers":t.get("headers",t.get("header",[])),"rows":rows}
    result.update(answer_type="multi_part",presentation_mode="multiple_inputs",answer=answers,correct_answer=answers,
                  answer_contract={"answer_type":"multi_part","checker":"multi_part_answer_checker","parts":parts})
    return result
def build(*,seed,domain_operation,constraints=None):
    if constraints:raise ValueError("unsupported constraints")
    if seed is None:seed=SystemRandom().getrandbits(32)
    q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,seed=seed,source_anchor_id=q["component_id"],answer=q["correct_answer"],givens=q["metadata"]["givens"],validation_facts={"scope":"workbook/1up/chapter2"})
def validate(matrix):
    try:return matrix==build(seed=matrix["seed"],domain_operation=matrix["domain_operation"])
    except (KeyError,ValueError,TypeError):return False
def adapt(matrix,*,domain_operation,**kwargs):
    if matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("invalid workbook matrix")
    return generate(domain_operation,matrix["seed"])
