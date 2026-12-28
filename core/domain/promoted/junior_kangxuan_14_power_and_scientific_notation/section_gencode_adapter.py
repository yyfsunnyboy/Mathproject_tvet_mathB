"""Private Gencode V3 adapter for reviewed section candidates."""
import json,math
from pathlib import Path
from fractions import Fraction
from random import SystemRandom
from . import aligned_sections as src
BINDINGS = {'junior_kx_wb_1up_14_b01': {'operation_id': 'junior_kx_wb_1up_14_b01', 'source_anchor_id': 'kx115-wb-1up-1-4-section_basic-001', 'component_id': 'kx115-wb-1up-1-4-section_basic-001-b01', 'skill_id': 'jh_數學1上_IntegerExponentiation', 'mastery_type': 'junior_kx_wb_1up_14_b01', 'section': 14}, 'junior_kx_wb_1up_14_b02': {'operation_id': 'junior_kx_wb_1up_14_b02', 'source_anchor_id': 'kx115-wb-1up-1-4-section_basic-002', 'component_id': 'kx115-wb-1up-1-4-section_basic-002-b02', 'skill_id': 'jh_數學1上_IntegerExponentiation', 'mastery_type': 'junior_kx_wb_1up_14_b02', 'section': 14}, 'junior_kx_wb_1up_14_b03': {'operation_id': 'junior_kx_wb_1up_14_b03', 'source_anchor_id': 'kx115-wb-1up-1-4-section_basic-003', 'component_id': 'kx115-wb-1up-1-4-section_basic-003-b03', 'skill_id': 'jh_數學1上_IntegerExponentiation', 'mastery_type': 'junior_kx_wb_1up_14_b03', 'section': 14}, 'junior_kx_wb_1up_14_b04': {'operation_id': 'junior_kx_wb_1up_14_b04', 'source_anchor_id': 'kx115-wb-1up-1-4-section_basic-004', 'component_id': 'kx115-wb-1up-1-4-section_basic-004-b04', 'skill_id': 'jh_數學1上_IntegerExponentiation', 'mastery_type': 'junior_kx_wb_1up_14_b04', 'section': 14}, 'junior_kx_wb_1up_14_b05a': {'operation_id': 'junior_kx_wb_1up_14_b05a', 'source_anchor_id': 'kx115-wb-1up-1-4-section_basic-005', 'component_id': 'kx115-wb-1up-1-4-section_basic-005-b05a', 'skill_id': 'jh_數學1上_PowersOfTen', 'mastery_type': 'junior_kx_wb_1up_14_b05a', 'section': 14}, 'junior_kx_wb_1up_14_b05b': {'operation_id': 'junior_kx_wb_1up_14_b05b', 'source_anchor_id': 'kx115-wb-1up-1-4-section_basic-005', 'component_id': 'kx115-wb-1up-1-4-section_basic-005-b05b', 'skill_id': 'jh_數學1上_PowersOfTen', 'mastery_type': 'junior_kx_wb_1up_14_b05b', 'section': 14}, 'junior_kx_wb_1up_14_b06': {'operation_id': 'junior_kx_wb_1up_14_b06', 'source_anchor_id': 'kx115-wb-1up-1-4-section_basic-006', 'component_id': 'kx115-wb-1up-1-4-section_basic-006-b06', 'skill_id': 'jh_數學1上_ScientificNotation', 'mastery_type': 'junior_kx_wb_1up_14_b06', 'section': 14}, 'junior_kx_wb_1up_14_b07a': {'operation_id': 'junior_kx_wb_1up_14_b07a', 'source_anchor_id': 'kx115-wb-1up-1-4-section_basic-007', 'component_id': 'kx115-wb-1up-1-4-section_basic-007-b07a', 'skill_id': 'jh_數學1上_ScientificNotation', 'mastery_type': 'junior_kx_wb_1up_14_b07a', 'section': 14}, 'junior_kx_wb_1up_14_b07b': {'operation_id': 'junior_kx_wb_1up_14_b07b', 'source_anchor_id': 'kx115-wb-1up-1-4-section_basic-007', 'component_id': 'kx115-wb-1up-1-4-section_basic-007-b07b', 'skill_id': 'jh_數學1上_ScientificNotation', 'mastery_type': 'junior_kx_wb_1up_14_b07b', 'section': 14}, 'junior_kx_wb_1up_14_b08': {'operation_id': 'junior_kx_wb_1up_14_b08', 'source_anchor_id': 'kx115-wb-1up-1-4-section_basic-008', 'component_id': 'kx115-wb-1up-1-4-section_basic-008-b08', 'skill_id': 'jh_數學1上_ScientificNotation', 'mastery_type': 'junior_kx_wb_1up_14_b08', 'section': 14}, 'junior_kx_wb_1up_14_b09': {'operation_id': 'junior_kx_wb_1up_14_b09', 'source_anchor_id': 'kx115-wb-1up-1-4-section_basic-009', 'component_id': 'kx115-wb-1up-1-4-section_basic-009-b09', 'skill_id': 'jh_數學1上_ScientificNotation', 'mastery_type': 'junior_kx_wb_1up_14_b09', 'section': 14}, 'junior_kx_wb_1up_14_b10': {'operation_id': 'junior_kx_wb_1up_14_b10', 'source_anchor_id': 'kx115-wb-1up-1-4-section_basic-010', 'component_id': 'kx115-wb-1up-1-4-section_basic-010-b10', 'skill_id': 'jh_數學1上_ScientificNotation', 'mastery_type': 'junior_kx_wb_1up_14_b10', 'section': 14}, 'junior_kx_wb_1up_14_m01': {'operation_id': 'junior_kx_wb_1up_14_m01', 'source_anchor_id': 'kx115-wb-1up-1-4-section_mastery-001', 'component_id': 'kx115-wb-1up-1-4-section_mastery-001-m01', 'skill_id': 'jh_數學1上_IntegerExponentiation', 'mastery_type': 'junior_kx_wb_1up_14_m01', 'section': 14}, 'junior_kx_wb_1up_14_m02a': {'operation_id': 'junior_kx_wb_1up_14_m02a', 'source_anchor_id': 'kx115-wb-1up-1-4-section_mastery-002', 'component_id': 'kx115-wb-1up-1-4-section_mastery-002-m02a', 'skill_id': 'jh_數學1上_ScientificNotation', 'mastery_type': 'junior_kx_wb_1up_14_m02a', 'section': 14}, 'junior_kx_wb_1up_14_m02b': {'operation_id': 'junior_kx_wb_1up_14_m02b', 'source_anchor_id': 'kx115-wb-1up-1-4-section_mastery-002', 'component_id': 'kx115-wb-1up-1-4-section_mastery-002-m02b', 'skill_id': 'jh_數學1上_ScientificNotation', 'mastery_type': 'junior_kx_wb_1up_14_m02b', 'section': 14}}
OPERATIONS={o:o.removeprefix("junior_kx_wb_1up_") for o in BINDINGS}

def axis(v):
    points=[(str(p["label"]),Fraction(p["x"])) for p in v["points"]]
    lo=min(v["min"],math.floor(min(x for _,x in points))-1)
    hi=max(v["max"],math.ceil(max(x for _,x in points))+1)
    step=max(1,math.ceil((hi-lo)/10))
    ticks=sorted({0,*range(math.ceil(lo/step)*step,hi+1,step)})
    # all annotated points have a tick; label every station with its coordinate.
    locs=sorted({Fraction(t) for t in ticks}|{x for _,x in points})
    lines=[dict(through_points=[[lo,0],[hi,0]],extend=False,color="#334155")]
    for x in locs:
        lines.append(dict(through_points=[[float(x),-.12],[float(x),.12]],extend=False,color="#334155"))
    labels=[dict(x=t,y=-.35,label=str(t),label_only=True) for t in ticks if t not in {x for _,x in points}]
    for i,(name,x) in enumerate(sorted(points,key=lambda p:p[1])):
        labels.append(dict(x=float(x),y=0,label=name))
        labels.append(dict(x=float(x),y=-.35 if i%2==0 else -.65,label=str(x),label_only=True))
    return dict(kind="number_line_canvas",axis_range=dict(min=lo,max=hi),x_range=[lo,hi],y_range=[-1,1],lines=lines,points=labels,
                render_explicit_line_styles=True,editable=True,show_grid=False,show_cartesian_axes=False)

def generate(op,seed):
    r=BINDINGS[op]; kind=OPERATIONS[op]; c=src.generate(kind,seed)
    q=dict(question=c["stem"],question_text=c["stem"],component_id=r["component_id"],source_anchor_id=r["component_id"],skill_id=r["skill_id"],problem_type_id=op,
           source_kind="assessment",variation_available=True,graded=True,reference_solution=c["reference_steps"],handwriting_allowed=True,metadata={"givens":c["givens"]})
    if c.get("visual_spec"): q["visual_spec"]=axis(c["visual_spec"])
    if c.get("table_data"):
        t=c["table_data"]; tab=[list(row) for row in t["rows"]]
        if kind=="12_m02":
            # blanks use labels to identify separate answer fields, no embedded answers.
            for f in c["fields"]:
                key=f["key"]; i,j=int(key[1])-1,int(key[3])-1; tab[i][j]=f"({f['label']})"
        if t.get("header"): tab.insert(0,t["header"])
        q["table_data"]={"type":"table","interaction_mode":"readonly","rows":tab}
    if c["answer_mode"]=="single_choice":
        q.update(answer_type="single_choice",presentation_mode="single_choice",choices=c["choices"],answer=c["answer"],correct_answer=c["answer"],
                 checker="choice_label_checker",equivalence="choice_label",answer_contract={"answer_type":"single_choice","checker":"choice_label_checker"})
        return q
    fields=c.get("fields") or [{"key":"set","label":"所有答案（以逗號分隔）","mode":"set"}]
    ans=c["answer"] if isinstance(c["answer"],dict) else {"set":c["answer"]}
    parts=[]; answers={}
    for f in fields:
        key=f["key"]; mode=f["mode"]; value=ans[key]
        checker,equiv={"numeric":("rational_checker","numeric_exact"),"select":("text_short_checker","normalized_string"),"set":("solution_set_checker","unordered_solution_set")}[mode]
        if f.get("form")=="decimal": checker,equiv="repeating_decimal_checker","decimal_expansion_exact"
        part=dict(key=key,label=f["label"],checker=checker,checker_key=checker,equivalence_type=equiv)
        if mode=="select": part.update(input_type="select",choices=f["choices"])
        if mode=="set":
            part.update(solution_members="exact_rational",reject_duplicate_members=True)
            if isinstance(value,list):value=",".join(value)
        parts.append(part); answers[key]=str(value)
    q.update(answer_type="multi_part",presentation_mode="multiple_inputs",answer=answers,correct_answer=answers,
             answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts))
    return q

def build(*,seed,domain_operation,constraints=None):
    if constraints: raise ValueError("unsupported workbook constraints")
    if seed is None:seed=SystemRandom().getrandbits(32)
    q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,seed=seed,source_anchor_id=q["component_id"],answer=q["correct_answer"],givens=q["metadata"]["givens"])
def validate(matrix):
    try:return matrix==build(seed=matrix["seed"],domain_operation=matrix["domain_operation"])
    except (KeyError,TypeError,ValueError):return False
def adapt(matrix,*,domain_operation,**kwargs):
    if domain_operation!=matrix.get("domain_operation") or not validate(matrix):raise ValueError("invalid workbook matrix")
    return generate(domain_operation,matrix["seed"])
