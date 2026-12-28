
"""Candidate-only chapter 3 Gencode adapter. Abstract contracts, no publisher text."""
import json
from pathlib import Path
from random import SystemRandom
from fractions import Fraction
import sys
from . import chapter3_31_generators as _source
BINDINGS={'junior_kx_wb_1up_31_b01a': {'operation_id': 'junior_kx_wb_1up_31_b01a', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-001', 'component_id': 'kx115-wb-1up-3-1-section_basic-001-31_b01a', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b01b': {'operation_id': 'junior_kx_wb_1up_31_b01b', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-001', 'component_id': 'kx115-wb-1up-3-1-section_basic-001-31_b01b', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b01c': {'operation_id': 'junior_kx_wb_1up_31_b01c', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-001', 'component_id': 'kx115-wb-1up-3-1-section_basic-001-31_b01c', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b01d': {'operation_id': 'junior_kx_wb_1up_31_b01d', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-001', 'component_id': 'kx115-wb-1up-3-1-section_basic-001-31_b01d', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b01e': {'operation_id': 'junior_kx_wb_1up_31_b01e', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-001', 'component_id': 'kx115-wb-1up-3-1-section_basic-001-31_b01e', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b01f': {'operation_id': 'junior_kx_wb_1up_31_b01f', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-001', 'component_id': 'kx115-wb-1up-3-1-section_basic-001-31_b01f', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b02a': {'operation_id': 'junior_kx_wb_1up_31_b02a', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-002', 'component_id': 'kx115-wb-1up-3-1-section_basic-002-31_b02a', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b02b': {'operation_id': 'junior_kx_wb_1up_31_b02b', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-002', 'component_id': 'kx115-wb-1up-3-1-section_basic-002-31_b02b', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b02c': {'operation_id': 'junior_kx_wb_1up_31_b02c', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-002', 'component_id': 'kx115-wb-1up-3-1-section_basic-002-31_b02c', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b03': {'operation_id': 'junior_kx_wb_1up_31_b03', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-003', 'component_id': 'kx115-wb-1up-3-1-section_basic-003-31_b03', 'skill_id': 'jh_數學1上_EvaluatingAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b04': {'operation_id': 'junior_kx_wb_1up_31_b04', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-004', 'component_id': 'kx115-wb-1up-3-1-section_basic-004-31_b04', 'skill_id': 'jh_數學1上_EvaluatingAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b05a': {'operation_id': 'junior_kx_wb_1up_31_b05a', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-005', 'component_id': 'kx115-wb-1up-3-1-section_basic-005-31_b05a', 'skill_id': 'jh_數學1上_OperationsOfLinearExpressionsInOneVariable', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b05b': {'operation_id': 'junior_kx_wb_1up_31_b05b', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-005', 'component_id': 'kx115-wb-1up-3-1-section_basic-005-31_b05b', 'skill_id': 'jh_數學1上_OperationsOfLinearExpressionsInOneVariable', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b05c': {'operation_id': 'junior_kx_wb_1up_31_b05c', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-005', 'component_id': 'kx115-wb-1up-3-1-section_basic-005-31_b05c', 'skill_id': 'jh_數學1上_OperationsOfLinearExpressionsInOneVariable', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b05d': {'operation_id': 'junior_kx_wb_1up_31_b05d', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-005', 'component_id': 'kx115-wb-1up-3-1-section_basic-005-31_b05d', 'skill_id': 'jh_數學1上_OperationsOfLinearExpressionsInOneVariable', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b05e': {'operation_id': 'junior_kx_wb_1up_31_b05e', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-005', 'component_id': 'kx115-wb-1up-3-1-section_basic-005-31_b05e', 'skill_id': 'jh_數學1上_OperationsOfLinearExpressionsInOneVariable', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b05f': {'operation_id': 'junior_kx_wb_1up_31_b05f', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-005', 'component_id': 'kx115-wb-1up-3-1-section_basic-005-31_b05f', 'skill_id': 'jh_數學1上_OperationsOfLinearExpressionsInOneVariable', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b05g': {'operation_id': 'junior_kx_wb_1up_31_b05g', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-005', 'component_id': 'kx115-wb-1up-3-1-section_basic-005-31_b05g', 'skill_id': 'jh_數學1上_OperationsOfLinearExpressionsInOneVariable', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b05h': {'operation_id': 'junior_kx_wb_1up_31_b05h', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-005', 'component_id': 'kx115-wb-1up-3-1-section_basic-005-31_b05h', 'skill_id': 'jh_數學1上_OperationsOfLinearExpressionsInOneVariable', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b06a': {'operation_id': 'junior_kx_wb_1up_31_b06a', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-006', 'component_id': 'kx115-wb-1up-3-1-section_basic-006-31_b06a', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b06b': {'operation_id': 'junior_kx_wb_1up_31_b06b', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-006', 'component_id': 'kx115-wb-1up-3-1-section_basic-006-31_b06b', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b06c': {'operation_id': 'junior_kx_wb_1up_31_b06c', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-006', 'component_id': 'kx115-wb-1up-3-1-section_basic-006-31_b06c', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_b07': {'operation_id': 'junior_kx_wb_1up_31_b07', 'source_anchor_id': 'kx115-wb-1up-3-1-section_basic-007', 'component_id': 'kx115-wb-1up-3-1-section_basic-007-31_b07', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_m01': {'operation_id': 'junior_kx_wb_1up_31_m01', 'source_anchor_id': 'kx115-wb-1up-3-1-section_mastery-001', 'component_id': 'kx115-wb-1up-3-1-section_mastery-001-31_m01', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_31_m02': {'operation_id': 'junior_kx_wb_1up_31_m02', 'source_anchor_id': 'kx115-wb-1up-3-1-section_mastery-002', 'component_id': 'kx115-wb-1up-3-1-section_mastery-002-31_m02', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_ch3_c01': {'operation_id': 'junior_kx_wb_1up_ch3_c01', 'source_anchor_id': 'kx115-wb-1up-3-C-concept_check-001', 'component_id': 'kx115-wb-1up-3-C-concept_check-001-ch3_c01', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_ch3_c02': {'operation_id': 'junior_kx_wb_1up_ch3_c02', 'source_anchor_id': 'kx115-wb-1up-3-C-concept_check-002', 'component_id': 'kx115-wb-1up-3-C-concept_check-002-ch3_c02', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_ch3_c05': {'operation_id': 'junior_kx_wb_1up_ch3_c05', 'source_anchor_id': 'kx115-wb-1up-3-C-concept_check-005', 'component_id': 'kx115-wb-1up-3-C-concept_check-005-ch3_c05', 'skill_id': 'jh_數學1上_OperationsOfLinearExpressionsInOneVariable', 'owner_section': '31'}, 'junior_kx_wb_1up_ch3_c06': {'operation_id': 'junior_kx_wb_1up_ch3_c06', 'source_anchor_id': 'kx115-wb-1up-3-C-concept_check-006', 'component_id': 'kx115-wb-1up-3-C-concept_check-006-ch3_c06', 'skill_id': 'jh_數學1上_OperationsOfLinearExpressionsInOneVariable', 'owner_section': '31'}, 'junior_kx_wb_1up_ch3_u01': {'operation_id': 'junior_kx_wb_1up_ch3_u01', 'source_anchor_id': 'kx115-wb-1up-3-C-concept_understanding-001', 'component_id': 'kx115-wb-1up-3-C-concept_understanding-001-ch3_u01', 'skill_id': 'jh_數學1上_OperationsOfLinearExpressionsInOneVariable', 'owner_section': '31'}, 'junior_kx_wb_1up_ch3_u02': {'operation_id': 'junior_kx_wb_1up_ch3_u02', 'source_anchor_id': 'kx115-wb-1up-3-C-concept_understanding-002', 'component_id': 'kx115-wb-1up-3-C-concept_understanding-002-ch3_u02', 'skill_id': 'jh_數學1上_RepresentingQuantitiesWithAlgebraicExpressions', 'owner_section': '31'}, 'junior_kx_wb_1up_ch3_u03': {'operation_id': 'junior_kx_wb_1up_ch3_u03', 'source_anchor_id': 'kx115-wb-1up-3-C-concept_understanding-003', 'component_id': 'kx115-wb-1up-3-C-concept_understanding-003-ch3_u03', 'skill_id': 'jh_數學1上_OperationsOfLinearExpressionsInOneVariable', 'owner_section': '31'}, 'junior_kx_wb_1up_ch3_k01': {'operation_id': 'junior_kx_wb_1up_ch3_k01', 'source_anchor_id': 'kx115-wb-1up-3-C-computation-001', 'component_id': 'kx115-wb-1up-3-C-computation-001-ch3_k01', 'skill_id': 'jh_數學1上_OperationsOfLinearExpressionsInOneVariable', 'owner_section': '31'}}
def source(owner):
    if owner!='31': raise KeyError(owner)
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
        elif mode in ("expression","algebraic_expression"):
            checker,eq="expression_equivalence_checker","algebraic_equivalent"
            part.update(input_type="math_expression")
        elif mode in ("equation","linear_equation"):
            checker,eq="linear_equation_equivalent_checker","linear_equation_equivalent"
            part.update(required_form="junior_word_equation",input_type="math_expression")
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
    if mode in ("numeric","number","rational"):add(dict(key="part_1",label="答案",mode="numeric"),a)
    elif mode=="set":add(dict(key="part_1",label="列出所有可能值（以逗號分隔）",mode="set"),a)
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
        result["table_data"]={"interaction_mode":"readonly","headers":t.get("headers",t.get("header",[])),"rows":rows}
    result.update(answer_type="multi_part",presentation_mode="multiple_inputs",answer=answers,correct_answer=answers,
                  answer_contract={"answer_type":"multi_part","checker":"multi_part_answer_checker","parts":parts})
    return result
def build(*,seed,domain_operation,constraints=None):
    if constraints:raise ValueError("unsupported constraints")
    if seed is None:seed=SystemRandom().getrandbits(32)
    q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,seed=seed,source_anchor_id=q["component_id"],answer=q["correct_answer"],givens=q["metadata"]["givens"],validation_facts={"scope":"workbook/1up/chapter3"})
def validate(matrix):
    try:return matrix==build(seed=matrix["seed"],domain_operation=matrix["domain_operation"])
    except (KeyError,ValueError,TypeError):return False
def adapt(matrix,*,domain_operation,**kwargs):
    if matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("invalid workbook matrix")
    return generate(domain_operation,matrix["seed"])
