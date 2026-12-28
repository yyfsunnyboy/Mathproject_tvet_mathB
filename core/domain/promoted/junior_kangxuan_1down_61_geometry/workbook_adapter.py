
"""Candidate-only chapter 6 Gencode adapter. Abstract contracts, no publisher text."""
import json
from pathlib import Path
from random import SystemRandom
from fractions import Fraction
import sys
def cube_figures(data):
    from html import escape
    H=data["heights"];assert len(H)==3 and all(len(r)==3 and all(type(v) is int and 0<=v<=3 for v in r) for r in H)
    # Camera sees the front (y=0), right (x=3) and top.
    P=lambda x,y,z:(200+(x+y)*40,222+(x-y)*23-z*46)
    def poly(v,col,stroke="#334155",width=1.8):
        return '<polygon points="'+' '.join(f'{x:g},{y:g}' for x,y in v)+f'" fill="{col}" stroke="{stroke}" stroke-width="{width}"/>'
    def txt(x,y,msg,sz=20,c="#1e293b"):
        return f'<text x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{sz}" font-weight="bold" fill="{c}">{escape(str(msg))}</text>'
    def line(a,b,c="#64748b",w=1.5):
        return f'<line x1="{a[0]:g}" y1="{a[1]:g}" x2="{b[0]:g}" y2="{b[1]:g}" stroke="{c}" stroke-width="{w}"/>'
    body=poly([P(x,y,0) for x,y in [(0,0),(3,0),(3,3),(0,3)]],"#f1f5f9")
    for j in (1,2):
        body+=line(P(j,0,0),P(j,3,0))+line(P(0,j,0),P(3,j,0))
    cubes=[(x,y,z) for y in range(3) for x in range(3) for z in range(H[y][x])]
    assert cubes
    cubes.sort(key=lambda c:c[0]-c[1]+c[2])
    markers={(v["x"],v["y"],v["z"]-1):v["label"] for v in data.get("marked",[])}
    for x,y,z in cubes:
        faces=[([(x,y,z+1),(x+1,y,z+1),(x+1,y+1,z+1),(x,y+1,z+1)],"#fef3c7"),
               ([(x,y,z),(x+1,y,z),(x+1,y,z+1),(x,y,z+1)],"#bfdbfe"),
               ([(x+1,y,z),(x+1,y+1,z),(x+1,y+1,z+1),(x+1,y,z+1)],"#93c5fd")]
        for vs,col in faces:body+=poly([P(*v) for v in vs],col)
        if (x,y,z) in markers:
            px,py=P(x+.5,y+.5,z+1);body+=txt(px,py+6,markers[(x,y,z)],17,"#991b1b")
    tail=P(1.5,-.25,0);head=P(1.5,-1.65,0);body+=line(tail,head,"#b91c1c",4)
    dx,dy=head[0]-tail[0],head[1]-tail[1];body+=poly([head,(head[0]+10,head[1]-3),(head[0]+4,head[1]-11)],"#b91c1c","#b91c1c",1)
    body+=txt(head[0]-25,head[1]+6,"前方",22,"#b91c1c")
    frames=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 340">'+body+'</svg>']
    for v in data.get("view_masks",[]):
        cols,rows=v["width"],v["height"];assert 2<=cols<=6 and 2<=rows<=6
        cells={tuple(p) for p in v["cells"]};assert all(0<=x<cols and 0<=y<rows for x,y in cells)
        side=60;left=(540-cols*side)/2;top=40
        body=txt(270,24,v.get("label","視圖"),22)
        for x in range(cols):
            for y in range(rows):
                xx=left+x*side;yy=top+(rows-1-y)*side
                body+=poly([(xx,yy),(xx+side,yy),(xx+side,yy+side),(xx,yy+side)],"#60a5fa" if (x,y) in cells else "#fff")
        frames.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 '+str(top+rows*side+15)+'">'+body+'</svg>')
    return frames

from . import chapter6_61_generators as _source
BINDINGS={'junior_kx_wb_1down_61_b01a': {'operation_id': 'junior_kx_wb_1down_61_b01a', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-001', 'component_id': 'kx115-wb-1down-6-1-section_basic-001-p01', 'skill_id': 'jh_數學1下_PointsLinesAnglesAndNotation', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b01b': {'operation_id': 'junior_kx_wb_1down_61_b01b', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-001', 'component_id': 'kx115-wb-1down-6-1-section_basic-001-p02', 'skill_id': 'jh_數學1下_PointsLinesAnglesAndNotation', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b01c': {'operation_id': 'junior_kx_wb_1down_61_b01c', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-001', 'component_id': 'kx115-wb-1down-6-1-section_basic-001-p03', 'skill_id': 'jh_數學1下_Polygons', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b02a': {'operation_id': 'junior_kx_wb_1down_61_b02a', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-002', 'component_id': 'kx115-wb-1down-6-1-section_basic-002-p01', 'skill_id': 'jh_數學1下_Polygons', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b02b': {'operation_id': 'junior_kx_wb_1down_61_b02b', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-002', 'component_id': 'kx115-wb-1down-6-1-section_basic-002-p02', 'skill_id': 'jh_數學1下_PointsLinesAnglesAndNotation', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b02c': {'operation_id': 'junior_kx_wb_1down_61_b02c', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-002', 'component_id': 'kx115-wb-1down-6-1-section_basic-002-p03', 'skill_id': 'jh_數學1下_PointsLinesAnglesAndNotation', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b03': {'operation_id': 'junior_kx_wb_1down_61_b03', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-003', 'component_id': 'kx115-wb-1down-6-1-section_basic-003', 'skill_id': 'jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b04a': {'operation_id': 'junior_kx_wb_1down_61_b04a', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-004', 'component_id': 'kx115-wb-1down-6-1-section_basic-004-p01', 'skill_id': 'jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b04b': {'operation_id': 'junior_kx_wb_1down_61_b04b', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-004', 'component_id': 'kx115-wb-1down-6-1-section_basic-004-p02', 'skill_id': 'jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b04c': {'operation_id': 'junior_kx_wb_1down_61_b04c', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-004', 'component_id': 'kx115-wb-1down-6-1-section_basic-004-p03', 'skill_id': 'jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b04d': {'operation_id': 'junior_kx_wb_1down_61_b04d', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-004', 'component_id': 'kx115-wb-1down-6-1-section_basic-004-p04', 'skill_id': 'jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b04e': {'operation_id': 'junior_kx_wb_1down_61_b04e', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-004', 'component_id': 'kx115-wb-1down-6-1-section_basic-004-p05', 'skill_id': 'jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b04f': {'operation_id': 'junior_kx_wb_1down_61_b04f', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-004', 'component_id': 'kx115-wb-1down-6-1-section_basic-004-p06', 'skill_id': 'jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b05a': {'operation_id': 'junior_kx_wb_1down_61_b05a', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-005', 'component_id': 'kx115-wb-1down-6-1-section_basic-005-p01', 'skill_id': 'jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b05b': {'operation_id': 'junior_kx_wb_1down_61_b05b', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-005', 'component_id': 'kx115-wb-1down-6-1-section_basic-005-p02', 'skill_id': 'jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b06': {'operation_id': 'junior_kx_wb_1down_61_b06', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-006', 'component_id': 'kx115-wb-1down-6-1-section_basic-006', 'skill_id': 'jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b07a': {'operation_id': 'junior_kx_wb_1down_61_b07a', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-007', 'component_id': 'kx115-wb-1down-6-1-section_basic-007-p01', 'skill_id': 'jh_數學1下_ThreeViewDrawings', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b07b': {'operation_id': 'junior_kx_wb_1down_61_b07b', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-007', 'component_id': 'kx115-wb-1down-6-1-section_basic-007-p02', 'skill_id': 'jh_數學1下_ThreeViewDrawings', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b07c': {'operation_id': 'junior_kx_wb_1down_61_b07c', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-007', 'component_id': 'kx115-wb-1down-6-1-section_basic-007-p03', 'skill_id': 'jh_數學1下_ThreeViewDrawings', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b08a': {'operation_id': 'junior_kx_wb_1down_61_b08a', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-008', 'component_id': 'kx115-wb-1down-6-1-section_basic-008-p01', 'skill_id': 'jh_數學1下_ThreeViewDrawings', 'owner_section': '61'}, 'junior_kx_wb_1down_61_b08b': {'operation_id': 'junior_kx_wb_1down_61_b08b', 'source_anchor_id': 'kx115-wb-1down-6-1-section_basic-008', 'component_id': 'kx115-wb-1down-6-1-section_basic-008-p02', 'skill_id': 'jh_數學1下_ThreeViewDrawings', 'owner_section': '61'}, 'junior_kx_wb_1down_61_m01': {'operation_id': 'junior_kx_wb_1down_61_m01', 'source_anchor_id': 'kx115-wb-1down-6-1-section_mastery-001', 'component_id': 'kx115-wb-1down-6-1-section_mastery-001', 'skill_id': 'jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures', 'owner_section': '61'}, 'junior_kx_wb_1down_61_m02': {'operation_id': 'junior_kx_wb_1down_61_m02', 'source_anchor_id': 'kx115-wb-1down-6-1-section_mastery-002', 'component_id': 'kx115-wb-1down-6-1-section_mastery-002', 'skill_id': 'jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures', 'owner_section': '61'}, 'junior_kx_wb_1down_ch6_e01': {'operation_id': 'junior_kx_wb_1down_ch6_e01', 'source_anchor_id': 'kx115-wb-1down-6-C-exam_variant-001', 'component_id': 'kx115-wb-1down-6-C-exam_variant-001', 'skill_id': 'jh_數學1下_ThreeViewDrawings', 'owner_section': '61'}, 'junior_kx_wb_1down_ch6_l01': {'operation_id': 'junior_kx_wb_1down_ch6_l01', 'source_anchor_id': 'kx115-wb-1down-6-C-literacy-001', 'component_id': 'kx115-wb-1down-6-C-literacy-001', 'skill_id': 'jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures', 'owner_section': '61'}, 'junior_kx_wb_1down_ch6_l02': {'operation_id': 'junior_kx_wb_1down_ch6_l02', 'source_anchor_id': 'kx115-wb-1down-6-C-literacy-002', 'component_id': 'kx115-wb-1down-6-C-literacy-002', 'skill_id': 'jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures', 'owner_section': '61'}, 'junior_kx_wb_1down_ch6_l03': {'operation_id': 'junior_kx_wb_1down_ch6_l03', 'source_anchor_id': 'kx115-wb-1down-6-C-literacy-003', 'component_id': 'kx115-wb-1down-6-C-literacy-003', 'skill_id': 'jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures', 'owner_section': '61'}}
def source(owner):
    if owner!='61': raise KeyError(owner)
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
    diagrams=q.get("diagram") or []
    if isinstance(diagrams,str):diagrams=[diagrams]
    if q.get("cube_data"):
        # Render the single canonical cube model, never private post-removal projections.
        data=dict(q["cube_data"])
        if kind=="ch6_e01":data["view_masks"]=[]
        diagrams=cube_figures(data)
        if kind.startswith("61_b08"):
            stem=stem.replace("右圖", "下方")
            result["question"]=result["question_text"]=stem
    if diagrams:
        from core.junior_generated_visual import data_url
        result["image_base64"]=data_url([{"svg":v} if isinstance(v,str) else v for v in diagrams])
        result["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True,"choice_panels":True}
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
        if mode in ("point_path","grid_path","grid_fill"):
            checker,eq="text_short_checker","normalized_string"
            spec=dict(field["geometry"],mode=mode)
            if mode=="point_path":
                keyform={"segment":"junior_workbook_segment_path","ray":"junior_workbook_ray_path","polygon":"junior_workbook_polygon_path"}[spec["kind"]]
                assert len(set(value))==len(value)==spec["count"] and set(value)<={p["label"] for p in spec["points"]}
            elif mode=="grid_path":
                keyform="junior_workbook_grid_polygon";assert len(value)==spec["count"] and len({tuple(v) for v in value})==spec["count"]
            else:
                keyform="junior_workbook_grid_cell_set";assert value and len({tuple(v) for v in value})==len(value)
            part.update(input_type="canvas",required_form=keyform,canvas={"junior_workbook_geometry":spec})
            value=json.dumps(value,separators=(",",":"))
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
        result["table_data"]={"interaction_mode":"readonly","headers":headers,"rows":rows}
    result.update(answer_type="multi_part",presentation_mode="multiple_inputs",answer=answers,correct_answer=answers,
                  answer_contract={"answer_type":"multi_part","checker":"multi_part_answer_checker","parts":parts})
    return result
def build(*,seed,domain_operation,constraints=None):
    if constraints:raise ValueError("unsupported constraints")
    if seed is None:seed=SystemRandom().getrandbits(32)
    q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,seed=seed,source_anchor_id=q["component_id"],answer=q["correct_answer"],givens=q["metadata"]["givens"],validation_facts={"scope":"workbook/1down/chapter6"})
def validate(matrix):
    try:return matrix==build(seed=matrix["seed"],domain_operation=matrix["domain_operation"])
    except (KeyError,ValueError,TypeError):return False
def adapt(matrix,*,domain_operation,**kwargs):
    if matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("invalid workbook matrix")
    return generate(domain_operation,matrix["seed"])
