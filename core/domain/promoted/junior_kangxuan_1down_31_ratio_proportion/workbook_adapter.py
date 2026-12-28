
"""Candidate-only chapter 3 Gencode adapter. Abstract contracts, no publisher text."""
import json
from pathlib import Path
from random import SystemRandom
from fractions import Fraction
import sys
from . import chapter3_31_generators as _source
BINDINGS={'junior_kx_wb_1down_31_b01': {'operation_id': 'junior_kx_wb_1down_31_b01', 'source_anchor_id': 'kx115-wb-1down-3-1-section_basic-001', 'component_id': 'kx115-wb-1down-3-1-section_basic-001-31_b01', 'skill_id': 'jh_數學1下_RatioAndRatioValue', 'owner_section': '31'}, 'junior_kx_wb_1down_31_b02': {'operation_id': 'junior_kx_wb_1down_31_b02', 'source_anchor_id': 'kx115-wb-1down-3-1-section_basic-002', 'component_id': 'kx115-wb-1down-3-1-section_basic-002-31_b02', 'skill_id': 'jh_數學1下_RatioAndRatioValue', 'owner_section': '31'}, 'junior_kx_wb_1down_31_b03a': {'operation_id': 'junior_kx_wb_1down_31_b03a', 'source_anchor_id': 'kx115-wb-1down-3-1-section_basic-003', 'component_id': 'kx115-wb-1down-3-1-section_basic-003-31_b03a', 'skill_id': 'jh_數學1下_RatioAndRatioValue', 'owner_section': '31'}, 'junior_kx_wb_1down_31_b03b': {'operation_id': 'junior_kx_wb_1down_31_b03b', 'source_anchor_id': 'kx115-wb-1down-3-1-section_basic-003', 'component_id': 'kx115-wb-1down-3-1-section_basic-003-31_b03b', 'skill_id': 'jh_數學1下_RatioAndRatioValue', 'owner_section': '31'}, 'junior_kx_wb_1down_31_b04a': {'operation_id': 'junior_kx_wb_1down_31_b04a', 'source_anchor_id': 'kx115-wb-1down-3-1-section_basic-004', 'component_id': 'kx115-wb-1down-3-1-section_basic-004-31_b04a', 'skill_id': 'jh_數學1下_Proportion', 'owner_section': '31'}, 'junior_kx_wb_1down_31_b04b': {'operation_id': 'junior_kx_wb_1down_31_b04b', 'source_anchor_id': 'kx115-wb-1down-3-1-section_basic-004', 'component_id': 'kx115-wb-1down-3-1-section_basic-004-31_b04b', 'skill_id': 'jh_數學1下_Proportion', 'owner_section': '31'}, 'junior_kx_wb_1down_31_b05': {'operation_id': 'junior_kx_wb_1down_31_b05', 'source_anchor_id': 'kx115-wb-1down-3-1-section_basic-005', 'component_id': 'kx115-wb-1down-3-1-section_basic-005-31_b05', 'skill_id': 'jh_數學1下_ApplicationProblems_v2', 'owner_section': '31'}, 'junior_kx_wb_1down_31_b06a': {'operation_id': 'junior_kx_wb_1down_31_b06a', 'source_anchor_id': 'kx115-wb-1down-3-1-section_basic-006', 'component_id': 'kx115-wb-1down-3-1-section_basic-006-31_b06a', 'skill_id': 'jh_數學1下_Proportion', 'owner_section': '31'}, 'junior_kx_wb_1down_31_b06b': {'operation_id': 'junior_kx_wb_1down_31_b06b', 'source_anchor_id': 'kx115-wb-1down-3-1-section_basic-006', 'component_id': 'kx115-wb-1down-3-1-section_basic-006-31_b06b', 'skill_id': 'jh_數學1下_Proportion', 'owner_section': '31'}, 'junior_kx_wb_1down_31_b07a': {'operation_id': 'junior_kx_wb_1down_31_b07a', 'source_anchor_id': 'kx115-wb-1down-3-1-section_basic-007', 'component_id': 'kx115-wb-1down-3-1-section_basic-007-31_b07a', 'skill_id': 'jh_數學1下_Proportion', 'owner_section': '31'}, 'junior_kx_wb_1down_31_b07b': {'operation_id': 'junior_kx_wb_1down_31_b07b', 'source_anchor_id': 'kx115-wb-1down-3-1-section_basic-007', 'component_id': 'kx115-wb-1down-3-1-section_basic-007-31_b07b', 'skill_id': 'jh_數學1下_Proportion', 'owner_section': '31'}, 'junior_kx_wb_1down_31_b08a': {'operation_id': 'junior_kx_wb_1down_31_b08a', 'source_anchor_id': 'kx115-wb-1down-3-1-section_basic-008', 'component_id': 'kx115-wb-1down-3-1-section_basic-008-31_b08a', 'skill_id': 'jh_數學1下_ApplicationProblems_v2', 'owner_section': '31'}, 'junior_kx_wb_1down_31_b08b': {'operation_id': 'junior_kx_wb_1down_31_b08b', 'source_anchor_id': 'kx115-wb-1down-3-1-section_basic-008', 'component_id': 'kx115-wb-1down-3-1-section_basic-008-31_b08b', 'skill_id': 'jh_數學1下_ApplicationProblems_v2', 'owner_section': '31'}, 'junior_kx_wb_1down_31_b09': {'operation_id': 'junior_kx_wb_1down_31_b09', 'source_anchor_id': 'kx115-wb-1down-3-1-section_basic-009', 'component_id': 'kx115-wb-1down-3-1-section_basic-009-31_b09', 'skill_id': 'jh_數學1下_ApplicationProblems_v2', 'owner_section': '31'}, 'junior_kx_wb_1down_31_m01a': {'operation_id': 'junior_kx_wb_1down_31_m01a', 'source_anchor_id': 'kx115-wb-1down-3-1-section_mastery-001', 'component_id': 'kx115-wb-1down-3-1-section_mastery-001-31_m01a', 'skill_id': 'jh_數學1下_RatioAndRatioValue', 'owner_section': '31'}, 'junior_kx_wb_1down_31_m01b': {'operation_id': 'junior_kx_wb_1down_31_m01b', 'source_anchor_id': 'kx115-wb-1down-3-1-section_mastery-001', 'component_id': 'kx115-wb-1down-3-1-section_mastery-001-31_m01b', 'skill_id': 'jh_數學1下_Proportion', 'owner_section': '31'}, 'junior_kx_wb_1down_31_m02a': {'operation_id': 'junior_kx_wb_1down_31_m02a', 'source_anchor_id': 'kx115-wb-1down-3-1-section_mastery-002', 'component_id': 'kx115-wb-1down-3-1-section_mastery-002-31_m02a', 'skill_id': 'jh_數學1下_ApplicationProblems_v2', 'owner_section': '31'}, 'junior_kx_wb_1down_31_m02b': {'operation_id': 'junior_kx_wb_1down_31_m02b', 'source_anchor_id': 'kx115-wb-1down-3-1-section_mastery-002', 'component_id': 'kx115-wb-1down-3-1-section_mastery-002-31_m02b', 'skill_id': 'jh_數學1下_ApplicationProblems_v2', 'owner_section': '31'}, 'junior_kx_wb_1down_ch3_c01': {'operation_id': 'junior_kx_wb_1down_ch3_c01', 'source_anchor_id': 'kx115-wb-1down-3-C-concept_check-001', 'component_id': 'kx115-wb-1down-3-C-concept_check-001-ch3_c01', 'skill_id': 'jh_數學1下_RatioAndRatioValue', 'owner_section': '31'}, 'junior_kx_wb_1down_ch3_c02': {'operation_id': 'junior_kx_wb_1down_ch3_c02', 'source_anchor_id': 'kx115-wb-1down-3-C-concept_check-002', 'component_id': 'kx115-wb-1down-3-C-concept_check-002-ch3_c02', 'skill_id': 'jh_數學1下_Proportion', 'owner_section': '31'}, 'junior_kx_wb_1down_ch3_c03': {'operation_id': 'junior_kx_wb_1down_ch3_c03', 'source_anchor_id': 'kx115-wb-1down-3-C-concept_check-003', 'component_id': 'kx115-wb-1down-3-C-concept_check-003-ch3_c03', 'skill_id': 'jh_數學1下_Proportion', 'owner_section': '31'}, 'junior_kx_wb_1down_ch3_u01': {'operation_id': 'junior_kx_wb_1down_ch3_u01', 'source_anchor_id': 'kx115-wb-1down-3-C-concept_understanding-001', 'component_id': 'kx115-wb-1down-3-C-concept_understanding-001-ch3_u01', 'skill_id': 'jh_數學1下_RatioAndRatioValue', 'owner_section': '31'}, 'junior_kx_wb_1down_ch3_u02': {'operation_id': 'junior_kx_wb_1down_ch3_u02', 'source_anchor_id': 'kx115-wb-1down-3-C-concept_understanding-002', 'component_id': 'kx115-wb-1down-3-C-concept_understanding-002-ch3_u02', 'skill_id': 'jh_數學1下_RatioAndRatioValue', 'owner_section': '31'}, 'junior_kx_wb_1down_ch3_u03': {'operation_id': 'junior_kx_wb_1down_ch3_u03', 'source_anchor_id': 'kx115-wb-1down-3-C-concept_understanding-003', 'component_id': 'kx115-wb-1down-3-C-concept_understanding-003-ch3_u03', 'skill_id': 'jh_數學1下_Proportion', 'owner_section': '31'}, 'junior_kx_wb_1down_ch3_k01': {'operation_id': 'junior_kx_wb_1down_ch3_k01', 'source_anchor_id': 'kx115-wb-1down-3-C-computation-001', 'component_id': 'kx115-wb-1down-3-C-computation-001-ch3_k01', 'skill_id': 'jh_數學1下_Proportion', 'owner_section': '31'}, 'junior_kx_wb_1down_ch3_k02a': {'operation_id': 'junior_kx_wb_1down_ch3_k02a', 'source_anchor_id': 'kx115-wb-1down-3-C-computation-002', 'component_id': 'kx115-wb-1down-3-C-computation-002-ch3_k02a', 'skill_id': 'jh_數學1下_Proportion', 'owner_section': '31'}, 'junior_kx_wb_1down_ch3_k02b': {'operation_id': 'junior_kx_wb_1down_ch3_k02b', 'source_anchor_id': 'kx115-wb-1down-3-C-computation-002', 'component_id': 'kx115-wb-1down-3-C-computation-002-ch3_k02b', 'skill_id': 'jh_數學1下_Proportion', 'owner_section': '31'}, 'junior_kx_wb_1down_ch3_k04': {'operation_id': 'junior_kx_wb_1down_ch3_k04', 'source_anchor_id': 'kx115-wb-1down-3-C-computation-004', 'component_id': 'kx115-wb-1down-3-C-computation-004-ch3_k04', 'skill_id': 'jh_數學1下_ApplicationProblems_v2', 'owner_section': '31'}, 'junior_kx_wb_1down_ch3_k05': {'operation_id': 'junior_kx_wb_1down_ch3_k05', 'source_anchor_id': 'kx115-wb-1down-3-C-computation-005', 'component_id': 'kx115-wb-1down-3-C-computation-005-ch3_k05', 'skill_id': 'jh_數學1下_ApplicationProblems_v2', 'owner_section': '31'}, 'junior_kx_wb_1down_ch3_k06': {'operation_id': 'junior_kx_wb_1down_ch3_k06', 'source_anchor_id': 'kx115-wb-1down-3-C-computation-006', 'component_id': 'kx115-wb-1down-3-C-computation-006-ch3_k06', 'skill_id': 'jh_數學1下_ApplicationProblems_v2', 'owner_section': '31'}, 'junior_kx_wb_1down_ch3_e01': {'operation_id': 'junior_kx_wb_1down_ch3_e01', 'source_anchor_id': 'kx115-wb-1down-3-C-exam_variant-001', 'component_id': 'kx115-wb-1down-3-C-exam_variant-001-ch3_e01', 'skill_id': 'jh_數學1下_ApplicationProblems_v2', 'owner_section': '31'}}
def source(owner):
    if owner!='31': raise KeyError(owner)
    return _source
def generate(op,seed):
    row=BINDINGS[op];kind=op.replace("junior_kx_wb_1down_","");src=source(row["owner_section"])
    q=src.generate(kind,seed)
    stem=q["stem"];a=q["answer"];mode=q["answer_mode"]
    if q.get("table_data"):
        # Native readonly table display, not a duplicate raw pipe table in stem.
        stem="\n".join(line for line in stem.splitlines() if " | " not in line)
    result=dict(question=stem,question_text=stem,component_id=row["component_id"],source_anchor_id=row["component_id"],
      problem_type_id=op,skill_id=row["skill_id"],source_kind="assessment",variation_available=True,graded=True,
      handwriting_allowed=True,reference_solution=q.get("reference_steps",[]),metadata={"givens":q["givens"]})
    if q.get("visual_spec"):result["visual_spec"]=dict(q["visual_spec"],junior_workbook_readable_diagram=True)
    if mode in ("true_false","single_choice","yes_no"):
        choices=q.get("choices") if mode in ("single_choice","yes_no") else [{"label":"A","text":"是"},{"label":"B","text":"否"}]
        answer=a if mode in ("single_choice","yes_no") else {"是":"A","否":"B"}[a]
        result.update(answer_type="single_choice",presentation_mode="single_choice",choices=choices,answer=answer,correct_answer=answer,
          checker="choice_label_checker",equivalence="choice_label",answer_contract={"answer_type":"single_choice","checker":"choice_label_checker"})
        return result
    parts=[];answers={}
    def add(field,value):
        key=field["key"];label=field.get("label",key);mode=field["mode"]
        part={"key":key,"label":label}
        if mode in ("ratio_simplest","simplest_integer_ratio"):
            checker,eq="coordinate_pair_checker","simplest_integer_ratio"
            part.update(required_form="junior_simplest_integer_ratio",input_type="text")
        elif mode in ("proportion_equation","proportional_equation"):
            checker,eq="expression_equivalence_checker","expression_equivalent"
            part.update(required_form="junior_proportional_equation",input_type="math_expression")
            # Existing exact checker enables inverse-domain division only when
            # the canonical expected equality is explicitly x*y=k.
            inverse_product={"32_b04b":"product","32_b05a":"k","32_b06a":"product","ch3_k03b":"k","ch3_l02":"product"}
            if kind in inverse_product:
                value="x*y="+str(Fraction(q["givens"][inverse_product[kind]]))
        elif mode=="line_draw":
            checker,eq="linear_solution_pairs_checker","distinct_linear_solution_pairs"
            aa,bb,cc=(Fraction(value[k]) for k in ("a","b","c"))
            assert aa or bb
            view=value["axis_range"]
            lo,hi,bot,top=(view[k] for k in ("x_min","x_max","y_min","y_max"))
            assert all(isinstance(v,int) for v in (lo,hi,bot,top))
            assert lo<hi and bot<top and hi-lo<=24 and top-bot<=24
            points=[(x,y) for x in range(lo,hi+1) for y in range(bot,top+1) if aa*x+bb*y==cc]
            assert len(points)>=2,(kind,value)
            left,right=points[0],points[-1]
            assert max(abs(left[0]-right[0]),abs(left[1]-right[1]))>=2,(kind,value)
            part.update(input_type="canvas",canvas={"axis_range":view,"junior_exact_line":True},
                equation={"a":str(aa),"b":str(bb),"c":str(cc)},count=2)
            value=",".join(f"({x},{y})" for x,y in (left,right))
        elif mode in ("numeric","number","rational"):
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
    if mode in ("numeric","number","rational"):add((q.get("fields") or [dict(key="part_1",label="答案",mode="numeric")])[0],a)
    elif mode in ("ratio_simplest","proportion_equation","expression","equation"):add((q.get("fields") or [dict(key="part_1",label="答案",mode=mode)])[0],a)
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
        if t.get("columns") and t["rows"] and isinstance(t["rows"][0],dict):
            headers=["項目"]+t["columns"]
            rows=[[str(rr["label"])]+["□" if v is None or v=="?" else str(v) for v in rr["cells"]] for rr in t["rows"]]
        else:
            headers=t.get("headers",t.get("header",[]))
            rows=[["□" if v is None or v=="?" else str(v) for v in rr] for rr in t["rows"]]
        result["table_data"]={"interaction_mode":"readonly","headers":headers,"rows":rows}
    result.update(answer_type="multi_part",presentation_mode="multiple_inputs",answer=answers,correct_answer=answers,
                  answer_contract={"answer_type":"multi_part","checker":"multi_part_answer_checker","parts":parts})
    return result
def build(*,seed,domain_operation,constraints=None):
    if constraints:raise ValueError("unsupported constraints")
    if seed is None:seed=SystemRandom().getrandbits(32)
    q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,seed=seed,source_anchor_id=q["component_id"],answer=q["correct_answer"],givens=q["metadata"]["givens"],validation_facts={"scope":"workbook/1down/chapter3"})
def validate(matrix):
    try:return matrix==build(seed=matrix["seed"],domain_operation=matrix["domain_operation"])
    except (KeyError,ValueError,TypeError):return False
def adapt(matrix,*,domain_operation,**kwargs):
    if matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("invalid workbook matrix")
    return generate(domain_operation,matrix["seed"])
