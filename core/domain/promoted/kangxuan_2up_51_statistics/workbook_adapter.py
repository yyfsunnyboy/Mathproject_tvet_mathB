
"""Candidate-only chapter 5 Gencode adapter. Abstract contracts, no publisher text."""
import json
from pathlib import Path
from random import SystemRandom
from fractions import Fraction
import sys
def chart_image(data):
    """Generate safe, readable original chart graphics from actual data."""
    from html import escape
    from core.junior_generated_visual import data_url
    kind=data["kind"];assert kind in ("bar","line")
    labels=list(map(str,data["labels"]));series=data["series"];n=len(labels)
    ymax,step=map(Fraction,(str(data["ymax"]),str(data["step"])))
    assert 2<=n<=8 and 1<=len(series)<=4 and ymax>0 and step>0 and ymax/step<=15
    assert all(len(row["values"])==n for row in series)
    W,H,L,R,T,D=620,390,61,601,73,330;slot=(R-L)/n
    colors=["#2563eb","#c2410c","#15803d","#7e22ce"]
    raw=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 390">','<rect x="0" y="0" width="620" height="390" fill="white"/>']
    def text(x,y,v,size=20,anchor="middle",color="#1e293b"):
        raw.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" fill="{color}">{escape(str(v))}</text>')
    def line(a,b,c,d,color="#cbd5e1",width=1):
        raw.append(f'<line x1="{a:.2f}" y1="{b:.2f}" x2="{c:.2f}" y2="{d:.2f}" stroke="{color}" stroke-width="{width}"/>')
    def Y(v):return D-float(Fraction(str(v))/ymax)*(D-T)
    def X(i):return L+(i+.5)*slot
    def label(v):
        f=Fraction(v)
        return str(f.numerator) if f.denominator==1 else (str(float(f)).rstrip("0").rstrip(".") if f.denominator in (2,4,5,8,10,20,25,50,100) else str(f))
    text(W/2,25,data.get("title",""),24)
    text(L,62,data.get("ylabel",""),17,"start")
    tick=Fraction(0)
    while tick<=ymax:
        y=Y(tick);line(L,y,R,y,"#334155" if tick==0 else "#dbe4ee",2 if tick==0 else 1);text(L-7,y+6,label(tick),18,"end");tick+=step
    line(L,T,L,D,"#334155",2)
    for i,lab in enumerate(labels):text(X(i),D+25,lab,19)
    text((L+R)/2,H-6,data.get("xlabel",""),20)
    for j,row in enumerate(series):
        vals=row["values"];name=row["name"];col=colors[j]
        if len(series)>1:
            place=145+j*(440/len(series));line(place-15,45,place+5,45,col,5);text(place+11,51,name,18,"start",col)
        if kind=="bar":
            width=slot*.75/len(series)
            for i,v in enumerate(vals):
                x=X(i)-slot*.375+j*width
                if v is None:
                    text(x+width/2,D-17,"?",30,color="#475569");continue
                assert 0<=Fraction(str(v))<=ymax
                y=Y(v);raw.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{max(1,width-2):.2f}" height="{D-y:.2f}" fill="{col}" fill-opacity="0.38" stroke="{col}" stroke-width="2"/>')
                text(x+width/2,y-5,label(Fraction(str(v))),17,color=col)
        else:
            assert all(v is not None and 0<=Fraction(str(v))<=ymax for v in vals)
            coords=[(X(i),Y(v)) for i,v in enumerate(vals)]
            raw.append('<polyline points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in coords)+'" fill="none" stroke="'+col+'" stroke-width="3"/>')
            for x,y in coords:raw.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" fill="{col}" stroke="white" stroke-width="1"/>')
            # Avoid superimposed data labels; exact ticks or table are read from the graph.
            for i,(x,y) in enumerate(coords):
                if len(series)==2:
                    other=series[1-j]["values"][i]
                    if vals[i]==other:
                        if j: continue
                        dy=-9
                    else:
                        dy=-9 if vals[i]>other else 19
                        # Never put a label under the x-axis.
                        if y+dy>D+3:
                            dy=-9
                            x+=14 if j else -14
                else:
                    dy=-8
                text(x,y+dy,label(Fraction(str(vals[i]))),17,color=col)
    raw.append("</svg>")
    return data_url([{"svg":"".join(raw)}])

from . import chapter5_51_generators as _source
BINDINGS={'junior_kx_wb_2up_51_b01a': {'operation_id': 'junior_kx_wb_2up_51_b01a', 'source_anchor_id': 'kx115-wb-2up-5-1-section_basic-001', 'component_id': 'kx115-wb-2up-5-1-section_basic-001-p01', 'skill_id': 'jh_數學2上_CumulativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_51_b01b': {'operation_id': 'junior_kx_wb_2up_51_b01b', 'source_anchor_id': 'kx115-wb-2up-5-1-section_basic-001', 'component_id': 'kx115-wb-2up-5-1-section_basic-001-p02', 'skill_id': 'jh_數學2上_CumulativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_51_b01c': {'operation_id': 'junior_kx_wb_2up_51_b01c', 'source_anchor_id': 'kx115-wb-2up-5-1-section_basic-001', 'component_id': 'kx115-wb-2up-5-1-section_basic-001-p03', 'skill_id': 'jh_數學2上_CumulativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_51_b02a': {'operation_id': 'junior_kx_wb_2up_51_b02a', 'source_anchor_id': 'kx115-wb-2up-5-1-section_basic-002', 'component_id': 'kx115-wb-2up-5-1-section_basic-002-p01', 'skill_id': 'jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_51_b02b': {'operation_id': 'junior_kx_wb_2up_51_b02b', 'source_anchor_id': 'kx115-wb-2up-5-1-section_basic-002', 'component_id': 'kx115-wb-2up-5-1-section_basic-002-p02', 'skill_id': 'jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_51_b02c': {'operation_id': 'junior_kx_wb_2up_51_b02c', 'source_anchor_id': 'kx115-wb-2up-5-1-section_basic-002', 'component_id': 'kx115-wb-2up-5-1-section_basic-002-p03', 'skill_id': 'jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_51_b03a': {'operation_id': 'junior_kx_wb_2up_51_b03a', 'source_anchor_id': 'kx115-wb-2up-5-1-section_basic-003', 'component_id': 'kx115-wb-2up-5-1-section_basic-003-p01', 'skill_id': 'jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_51_b03b': {'operation_id': 'junior_kx_wb_2up_51_b03b', 'source_anchor_id': 'kx115-wb-2up-5-1-section_basic-003', 'component_id': 'kx115-wb-2up-5-1-section_basic-003-p02', 'skill_id': 'jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_51_b04a': {'operation_id': 'junior_kx_wb_2up_51_b04a', 'source_anchor_id': 'kx115-wb-2up-5-1-section_basic-004', 'component_id': 'kx115-wb-2up-5-1-section_basic-004-p01', 'skill_id': 'jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_51_b04b': {'operation_id': 'junior_kx_wb_2up_51_b04b', 'source_anchor_id': 'kx115-wb-2up-5-1-section_basic-004', 'component_id': 'kx115-wb-2up-5-1-section_basic-004-p02', 'skill_id': 'jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_51_b05a': {'operation_id': 'junior_kx_wb_2up_51_b05a', 'source_anchor_id': 'kx115-wb-2up-5-1-section_basic-005', 'component_id': 'kx115-wb-2up-5-1-section_basic-005-p01', 'skill_id': 'jh_數學2上_CumulativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_51_b05b': {'operation_id': 'junior_kx_wb_2up_51_b05b', 'source_anchor_id': 'kx115-wb-2up-5-1-section_basic-005', 'component_id': 'kx115-wb-2up-5-1-section_basic-005-p02', 'skill_id': 'jh_數學2上_CumulativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_51_m01': {'operation_id': 'junior_kx_wb_2up_51_m01', 'source_anchor_id': 'kx115-wb-2up-5-1-section_mastery-001', 'component_id': 'kx115-wb-2up-5-1-section_mastery-001', 'skill_id': 'jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_51_m02a': {'operation_id': 'junior_kx_wb_2up_51_m02a', 'source_anchor_id': 'kx115-wb-2up-5-1-section_mastery-002', 'component_id': 'kx115-wb-2up-5-1-section_mastery-002-p01', 'skill_id': 'jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_51_m02b': {'operation_id': 'junior_kx_wb_2up_51_m02b', 'source_anchor_id': 'kx115-wb-2up-5-1-section_mastery-002', 'component_id': 'kx115-wb-2up-5-1-section_mastery-002-p02', 'skill_id': 'jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_51_m02c': {'operation_id': 'junior_kx_wb_2up_51_m02c', 'source_anchor_id': 'kx115-wb-2up-5-1-section_mastery-002', 'component_id': 'kx115-wb-2up-5-1-section_mastery-002-p03', 'skill_id': 'jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_ch5_e01': {'operation_id': 'junior_kx_wb_2up_ch5_e01', 'source_anchor_id': 'kx115-wb-2up-5-C-exam_variant-001', 'component_id': 'kx115-wb-2up-5-C-exam_variant-001', 'skill_id': 'jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_ch5_l01': {'operation_id': 'junior_kx_wb_2up_ch5_l01', 'source_anchor_id': 'kx115-wb-2up-5-C-literacy-001', 'component_id': 'kx115-wb-2up-5-C-literacy-001', 'skill_id': 'jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_ch5_l02': {'operation_id': 'junior_kx_wb_2up_ch5_l02', 'source_anchor_id': 'kx115-wb-2up-5-C-literacy-002', 'component_id': 'kx115-wb-2up-5-C-literacy-002', 'skill_id': 'jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart', 'owner_section': '51'}, 'junior_kx_wb_2up_ch5_l03': {'operation_id': 'junior_kx_wb_2up_ch5_l03', 'source_anchor_id': 'kx115-wb-2up-5-C-literacy-003', 'component_id': 'kx115-wb-2up-5-C-literacy-003', 'skill_id': 'jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart', 'owner_section': '51'}}
def source(owner):
    if owner!='51': raise KeyError(owner)
    return _source
def generate(op,seed):
    row=BINDINGS[op];kind=op.replace("junior_kx_wb_2up_","");src=source(row["owner_section"])
    q=src.generate(kind,seed)
    stem=q["stem"];a=q["answer"];mode=q["answer_mode"]
    if q.get("table_data"):
        # Native readonly table display, not a duplicate raw pipe table in stem.
        stem="\n".join(line for line in stem.splitlines() if " | " not in line)
    result=dict(question=stem,question_text=stem,component_id=row["component_id"],source_anchor_id=row["component_id"],
      problem_type_id=op,skill_id=row["skill_id"],source_kind="assessment",variation_available=True,graded=True,
      handwriting_allowed=True,reference_solution=q.get("reference_steps",[]),metadata={"givens":q["givens"]})
    if q.get("visual_spec"):result["visual_spec"]=dict(q["visual_spec"],junior_workbook_readable_diagram=True)
    diagrams=q.get("diagram") or []
    if isinstance(diagrams,str):diagrams=[diagrams]
    if diagrams:
        from core.junior_generated_visual import data_url
        result["image_base64"]=data_url([{"svg":v} if isinstance(v,str) else v for v in diagrams]);result["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True}
    if q.get("chart_data"):
        result["image_base64"]=chart_image(q["chart_data"]);result["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True}
    if q.get("graph_data"):
        assert kind=="ch4_c05"
        graph=q["graph_data"]; lo,hi=int(graph["lower"]),int(graph["upper"]);assert -10<=lo<hi<=10
        view=[min(-3,lo-1),max(3,hi+1)]
        lines=[{"through_points":[[view[0],0],[view[1],0]],"extend":False,"color":"#334155"}]
        for x in range(view[0],view[1]+1):lines.append({"through_points":[[x,-.07],[x,.07]],"extend":False,"color":"#334155"})
        result["visual_spec"]={"type":"number_line","render_required":True,"kangxuan_11_writable_number_line":True,"x_range":view,
            "lines":lines,"points":[{"x":x,"y":0,"label":str(x),"label_only":True} for x in range(view[0],view[1]+1)],
            "junior_workbook_read_numberline":{"lower":lo,"upper":hi,"lower_closed":graph["lower_closed"],"upper_closed":graph["upper_closed"]}}
    if mode in ("true_false","single_choice","yes_no"):
        choices=q.get("choices") if mode in ("single_choice","yes_no") else [{"label":"A","text":"是"},{"label":"B","text":"否"}]
        if mode=="yes_no" and not choices:choices=[{"label":"A","text":"正確"},{"label":"B","text":"錯誤"}]
        answer=a if mode in ("single_choice","yes_no") else {"是":"A","否":"B"}[a]
        result.update(answer_type="single_choice",presentation_mode="single_choice",choices=choices,answer=answer,correct_answer=answer,
          checker="choice_label_checker",equivalence="choice_label",answer_contract={"answer_type":"single_choice","checker":"choice_label_checker"})
        return result
    parts=[];answers={}
    def add(field,value):
        key=field["key"];label=field.get("label",key);mode=field["mode"]
        part={"key":key,"label":label}
        if mode=="chart_draw":
            checker,eq="text_short_checker","normalized_string"
            spec=dict(field["chart"],percent_mode=True);assert spec["kind"]=="polygon" and len(spec["labels"])==len(value) and 2<=len(value)<=10;assert int(spec["ymax"])<=100 and int(spec["tick_step"])>=5
            assert all(Fraction(str(v)).denominator==1 and 0<=Fraction(str(v))<=int(spec["ymax"]) for v in value)
            part.update(input_type="canvas",required_form="junior_workbook_ordered_frequencies",canvas={"junior_workbook_chart":spec})
            value=",".join(str(int(Fraction(str(v)))) for v in value)
        elif mode in ("inequality_setup","inequality_solution","inequality_chain"):
            checker,eq="inequality_solution_checker","inequality_solution"
            part.update(required_form="junior_"+mode,form=mode.removeprefix("inequality_"),variable=field.get("variable","x"),input_type="text",
                        hint="Use <, >, <=, >=.")
        elif mode=="numberline_draw":
            checker,eq="free_response_drawing_checker","drawing_equivalence"
            assert set(value)=={"lower","upper","lower_closed","upper_closed"}
            assert all(type(value[k]) is bool for k in ("lower_closed","upper_closed"))
            bounds=[Fraction(value[k]) for k in ("lower","upper") if value[k] is not None]
            assert bounds and all(-10<=v<=10 for v in bounds)
            assert value["lower"] is not None or not value["lower_closed"]
            assert value["upper"] is not None or not value["upper_closed"]
            assert len(bounds)==1 or bounds[0]<bounds[1]
            axis={"min":min(-3,min(v.numerator//v.denominator for v in bounds)-1),"max":max(3,max(-(-v.numerator//v.denominator) for v in bounds)+1),"tick_step":1}
            segment={k:(str(Fraction(v)) if k in ("lower","upper") and v is not None else v) for k,v in value.items()}
            L,U=segment["lower"],segment["upper"]
            ineq=(str(L)+("<=" if segment["lower_closed"] else "<")+"x" if L is not None else "x")+(("<=" if segment["upper_closed"] else "<")+str(U) if U is not None else "")
            if U is None:ineq="x"+(">=" if segment["lower_closed"] else ">")+str(L)
            value={"drawing_type":"junior_number_line","segments":[segment],"axis_range":axis,"inequality":ineq}
            part.update(input_type="canvas",answer_type="drawing",graded=True,drawing_required=True,ai_check_required=False,text_answer_enabled=False,
                        canvas={"junior_number_line":True,"axis_range":axis,"precise_only":True},expected_drawing_spec=value)
        elif mode in ("ratio_simplest","simplest_integer_ratio"):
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
            if "%" in label or "％" in label:part.update(required_form="junior_statistics_percentage",input_type="text")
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
        parts.append(part);answers[key]=value if mode=="numberline_draw" else str(value)
    if mode in ("numeric","number","rational"):add((q.get("fields") or [dict(key="part_1",label="答案",mode="numeric")])[0],a)
    elif mode in ("ratio_simplest","proportion_equation","expression","equation","inequality_setup","inequality_solution","inequality_chain"):add((q.get("fields") or [dict(key="part_1",label="答案",mode=mode)])[0],a)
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
        if t.get("blank_cells"):
            blanks=[dict(cell,field_key=cell.get("field_key",cell.get("key")),input_type="number",label=cell.get("label",cell.get("field_key",cell.get("key")))) for cell in t["blank_cells"]]
            # Keep the blank positions explicit, never reveal expected answers.
            for cell in blanks:rows[cell["row"]][cell["col"]]=""
            result["table_data"]={"type":"table_fill","headers":headers,"rows":rows,"blank_cells":blanks,"answer_order":[p["key"] for p in parts],"blank_label_mode":"complete_table"}
        else:result["table_data"]={"interaction_mode":"readonly","headers":headers,"rows":rows}
    result.update(answer_type="multi_part",presentation_mode="multiple_inputs",answer=answers,correct_answer=answers,
                  answer_contract={"answer_type":"multi_part","checker":"multi_part_answer_checker","parts":parts})
    return result
def build(*,seed,domain_operation,constraints=None):
    if constraints:raise ValueError("unsupported constraints")
    if seed is None:seed=SystemRandom().getrandbits(32)
    q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,seed=seed,source_anchor_id=q["component_id"],answer=q["correct_answer"],givens=q["metadata"]["givens"],validation_facts={"scope":"workbook/2up/chapter5"})
def validate(matrix):
    try:return matrix==build(seed=matrix["seed"],domain_operation=matrix["domain_operation"])
    except (KeyError,ValueError,TypeError):return False
def adapt(matrix,*,domain_operation,**kwargs):
    if matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("invalid workbook matrix")
    return generate(domain_operation,matrix["seed"])
