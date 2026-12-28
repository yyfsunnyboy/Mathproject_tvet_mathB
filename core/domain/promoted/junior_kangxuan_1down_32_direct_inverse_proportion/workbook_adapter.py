
"""Candidate-only chapter 3 Gencode adapter. Abstract contracts, no publisher text."""
import json
from pathlib import Path
from random import SystemRandom
from fractions import Fraction
import sys
from . import chapter3_32_generators as _source
BINDINGS={'junior_kx_wb_1down_32_b01a': {'operation_id': 'junior_kx_wb_1down_32_b01a', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-001', 'component_id': 'kx115-wb-1down-3-2-section_basic-001-32_b01a', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b01b': {'operation_id': 'junior_kx_wb_1down_32_b01b', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-001', 'component_id': 'kx115-wb-1down-3-2-section_basic-001-32_b01b', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b01c': {'operation_id': 'junior_kx_wb_1down_32_b01c', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-001', 'component_id': 'kx115-wb-1down-3-2-section_basic-001-32_b01c', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b02a': {'operation_id': 'junior_kx_wb_1down_32_b02a', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-002', 'component_id': 'kx115-wb-1down-3-2-section_basic-002-32_b02a', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b02b': {'operation_id': 'junior_kx_wb_1down_32_b02b', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-002', 'component_id': 'kx115-wb-1down-3-2-section_basic-002-32_b02b', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b03a': {'operation_id': 'junior_kx_wb_1down_32_b03a', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-003', 'component_id': 'kx115-wb-1down-3-2-section_basic-003-32_b03a', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b03b': {'operation_id': 'junior_kx_wb_1down_32_b03b', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-003', 'component_id': 'kx115-wb-1down-3-2-section_basic-003-32_b03b', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b04a': {'operation_id': 'junior_kx_wb_1down_32_b04a', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-004', 'component_id': 'kx115-wb-1down-3-2-section_basic-004-32_b04a', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b04b': {'operation_id': 'junior_kx_wb_1down_32_b04b', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-004', 'component_id': 'kx115-wb-1down-3-2-section_basic-004-32_b04b', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b04c': {'operation_id': 'junior_kx_wb_1down_32_b04c', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-004', 'component_id': 'kx115-wb-1down-3-2-section_basic-004-32_b04c', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b05a': {'operation_id': 'junior_kx_wb_1down_32_b05a', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-005', 'component_id': 'kx115-wb-1down-3-2-section_basic-005-32_b05a', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b05b': {'operation_id': 'junior_kx_wb_1down_32_b05b', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-005', 'component_id': 'kx115-wb-1down-3-2-section_basic-005-32_b05b', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b06a': {'operation_id': 'junior_kx_wb_1down_32_b06a', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-006', 'component_id': 'kx115-wb-1down-3-2-section_basic-006-32_b06a', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b06b': {'operation_id': 'junior_kx_wb_1down_32_b06b', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-006', 'component_id': 'kx115-wb-1down-3-2-section_basic-006-32_b06b', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b07a': {'operation_id': 'junior_kx_wb_1down_32_b07a', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-007', 'component_id': 'kx115-wb-1down-3-2-section_basic-007-32_b07a', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b07b': {'operation_id': 'junior_kx_wb_1down_32_b07b', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-007', 'component_id': 'kx115-wb-1down-3-2-section_basic-007-32_b07b', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b07c': {'operation_id': 'junior_kx_wb_1down_32_b07c', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-007', 'component_id': 'kx115-wb-1down-3-2-section_basic-007-32_b07c', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b07d': {'operation_id': 'junior_kx_wb_1down_32_b07d', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-007', 'component_id': 'kx115-wb-1down-3-2-section_basic-007-32_b07d', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b08a': {'operation_id': 'junior_kx_wb_1down_32_b08a', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-008', 'component_id': 'kx115-wb-1down-3-2-section_basic-008-32_b08a', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b08b': {'operation_id': 'junior_kx_wb_1down_32_b08b', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-008', 'component_id': 'kx115-wb-1down-3-2-section_basic-008-32_b08b', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b08c': {'operation_id': 'junior_kx_wb_1down_32_b08c', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-008', 'component_id': 'kx115-wb-1down-3-2-section_basic-008-32_b08c', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_b08d': {'operation_id': 'junior_kx_wb_1down_32_b08d', 'source_anchor_id': 'kx115-wb-1down-3-2-section_basic-008', 'component_id': 'kx115-wb-1down-3-2-section_basic-008-32_b08d', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_m01': {'operation_id': 'junior_kx_wb_1down_32_m01', 'source_anchor_id': 'kx115-wb-1down-3-2-section_mastery-001', 'component_id': 'kx115-wb-1down-3-2-section_mastery-001-32_m01', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_32_m02': {'operation_id': 'junior_kx_wb_1down_32_m02', 'source_anchor_id': 'kx115-wb-1down-3-2-section_mastery-002', 'component_id': 'kx115-wb-1down-3-2-section_mastery-002-32_m02', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_ch3_c04': {'operation_id': 'junior_kx_wb_1down_ch3_c04', 'source_anchor_id': 'kx115-wb-1down-3-C-concept_check-004', 'component_id': 'kx115-wb-1down-3-C-concept_check-004-ch3_c04', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_ch3_c05': {'operation_id': 'junior_kx_wb_1down_ch3_c05', 'source_anchor_id': 'kx115-wb-1down-3-C-concept_check-005', 'component_id': 'kx115-wb-1down-3-C-concept_check-005-ch3_c05', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_ch3_u04': {'operation_id': 'junior_kx_wb_1down_ch3_u04', 'source_anchor_id': 'kx115-wb-1down-3-C-concept_understanding-004', 'component_id': 'kx115-wb-1down-3-C-concept_understanding-004-ch3_u04', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_ch3_u05': {'operation_id': 'junior_kx_wb_1down_ch3_u05', 'source_anchor_id': 'kx115-wb-1down-3-C-concept_understanding-005', 'component_id': 'kx115-wb-1down-3-C-concept_understanding-005-ch3_u05', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_ch3_k03a': {'operation_id': 'junior_kx_wb_1down_ch3_k03a', 'source_anchor_id': 'kx115-wb-1down-3-C-computation-003', 'component_id': 'kx115-wb-1down-3-C-computation-003-ch3_k03a', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_ch3_k03b': {'operation_id': 'junior_kx_wb_1down_ch3_k03b', 'source_anchor_id': 'kx115-wb-1down-3-C-computation-003', 'component_id': 'kx115-wb-1down-3-C-computation-003-ch3_k03b', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_ch3_k07': {'operation_id': 'junior_kx_wb_1down_ch3_k07', 'source_anchor_id': 'kx115-wb-1down-3-C-computation-007', 'component_id': 'kx115-wb-1down-3-C-computation-007-ch3_k07', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_ch3_l01': {'operation_id': 'junior_kx_wb_1down_ch3_l01', 'source_anchor_id': 'kx115-wb-1down-3-C-literacy-001', 'component_id': 'kx115-wb-1down-3-C-literacy-001-ch3_l01', 'skill_id': 'jh_數學1下_DirectProportion', 'owner_section': '32'}, 'junior_kx_wb_1down_ch3_l02': {'operation_id': 'junior_kx_wb_1down_ch3_l02', 'source_anchor_id': 'kx115-wb-1down-3-C-literacy-002', 'component_id': 'kx115-wb-1down-3-C-literacy-002-ch3_l02', 'skill_id': 'jh_數學1下_InverseProportion', 'owner_section': '32'}}
def source(owner):
    if owner!='32': raise KeyError(owner)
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
