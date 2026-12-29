"""Student-facing presentation repairs, never alter reviewed operation identity or answer.

Only exact, reviewed operation IDs are opted into a normalization. The
registered generator and its source/answer contract remain authoritative.
"""
import base64
from math import hypot
from xml.etree import ElementTree as ET
from fractions import Fraction
import re


def normalize_workbook_presentation(payload):
    op=payload.get("problem_type_id")
    skill=payload.get("skill_id","")
    if skill.startswith("jh_\u6578\u5b783\u4e0b_"):
        return normalize_book6_presentation(payload)
    if skill.startswith("jh_\u6578\u5b783\u4e0a_"):
        return normalize_book5_presentation(payload)
    if skill.startswith("jh_\u6578\u5b782\u4e0b_"):
        return normalize_book4_presentation(payload)
    if not skill.startswith("jh_\u6578\u5b782\u4e0a_"):
        return payload

    if isinstance(op,str) and re.fullmatch(r"junior_kx_wb_2up_(?:31|32|ch3)_\w+",op):
        # The current workbook generators use plain ASCII polynomial powers.
        # Render numerical exponents as superscripts only in student-facing
        # text, never in the answer, validation metadata, or existing TeX.
        supers=str.maketrans("0123456789","\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079")
        def readable(text):
            if not isinstance(text,str):
                return text
            segments=re.split(r"(\\\(.*?\\\)|\\\[.*?\\\]|\$\$.*?\$\$|\$[^$]*\$)",text,flags=re.S)
            for i in range(0,len(segments),2):
                segments[i]=re.sub(r"(?<=[a-zA-Z0-9)?])\^(\d+)(?![\d{])",lambda m:m[1].translate(supers),segments[i])
            return "".join(segments)
        out=dict(payload)
        cross=op in {"junior_kx_wb_2up_32_b01a","junior_kx_wb_2up_32_b01b"}
        for key in ("question","question_text","new_question_text"):
            if isinstance(out.get(key),str):
                text=out[key]
                if cross:
                    # Field labels already explain what each box means; do
                    # not force a programming multiplication symbol when the
                    # fully-factorized checker accepts juxtaposed factors.
                    givens=(payload.get("metadata") or {}).get("givens") or {}
                    expr=givens.get("expression")
                    if isinstance(expr,str) and expr in text and re.fullmatch(r"[0-9a-zA-Z+ ^-]+",expr):
                        rule=("\u898f\u5b9a (1) \u2264 (2)\u3002" if op.endswith("b01a") else "\u5de6\u5074\u4fc2\u6578\u5df2\u6a19\u5728\u5716\u4e2d\uff0c\u8acb\u4f9d\u7167\u5716\u793a\u9806\u5e8f\u586b\u5beb\u3002")
                        text="\u7528\u5341\u5b57\u4ea4\u4e58\u6cd5\u5c07 "+expr+" \u5b8c\u5168\u56e0\u5f0f\u5206\u89e3\u3002\u4f9d\u7167\u4e0b\u65b9\u624b\u5beb\u5340\u7684\u5716\u793a\uff0c\u586b\u5165 (1) \u81f3 (6)\u3002"+rule
                out[key]=readable(text)
        if isinstance(out.get("choices"),list):
            out["choices"]=[dict(c,text=readable(c["text"])) if isinstance(c,dict) and "text" in c else c for c in out["choices"]]
        if cross:
            image=out.get("image_base64") or ""
            if image.startswith("data:image/svg+xml;base64,"):
                try:
                    root=ET.fromstring(base64.b64decode(image.split(",",1)[1],validate=True))
                    for elem in root.iter("{http://www.w3.org/2000/svg}text"):
                        if elem.text:elem.text=readable(elem.text)
                    out["image_base64"]="data:image/svg+xml;base64,"+base64.b64encode(ET.tostring(root,encoding="utf-8")).decode("ascii")
                except (ValueError,TypeError,ET.ParseError):
                    pass
        return out

    if op in {"junior_kx_wb_2up_23_b01","junior_kx_wb_2up_ch2_u05"}:
        # Four alternatives are meaningfully separate, not one drawing surface.
        spec=payload.get("visual_spec") or {}
        if spec.get("kind")=="image" and payload.get("image_base64"):
            return dict(payload,visual_spec=dict(spec,choice_panels=True))
        return payload

    if op=="junior_kx_wb_2up_ch2_k05":
        # The original label is offset toward the right triangle, too close
        # to the horizontal leg. Relocate it toward the equilateral triangle
        # inside the square, and add a leader pointing at the true hypotenuse.
        image=payload.get("image_base64") or ""
        if not image.startswith("data:image/svg+xml;base64,"):
            return payload
        try:
            root=ET.fromstring(base64.b64decode(image.split(",",1)[1],validate=True))
            ns="{http://www.w3.org/2000/svg}"
            sub=list(root)
            if len(sub)!=1 or sub[0].tag!=ns+"svg":
                return payload
            panel=sub[0]
            polygons=panel.findall(ns+"polygon")
            texts=panel.findall(ns+"text")
            if len(polygons)!=5 or len(texts)!=1:
                return payload
            def points(node):
                return [tuple(map(float,t.split(","))) for t in node.get("points","").split()]
            square=points(polygons[0]);right=points(polygons[2])
            if len(square)!=4 or len(right)!=3:
                return payload
            common=[v for v in square if v in right]
            c=(payload.get("metadata") or {}).get("givens",{}).get("hypotenuse")
            if len(common)!=2 or str(c)!=(texts[0].text or "").strip():
                return payload
            x,y=((common[0][0]+common[1][0])/2,(common[0][1]+common[1][1])/2)
            cx,cy=(sum(v[0] for v in square)/4,sum(v[1] for v in square)/4)
            dx,dy=cx-x,cy-y
            d=hypot(dx,dy)
            if d<45:
                return payload
            nx,ny=dx/d,dy/d
            label=texts[0]
            label.set("x",f"{x+nx*36:.1f}");label.set("y",f"{y+ny*36:.1f}")
            label.set("font-size","17");label.set("dominant-baseline","middle")
            label.text=f"\u659c\u908a {c}"
            leader=ET.Element(ns+"line",{"x1":f"{x:.1f}","y1":f"{y:.1f}",
                 "x2":f"{x+nx*17:.1f}","y2":f"{y+ny*17:.1f}",
                 "stroke":"#222","stroke-width":"1.4","stroke-linecap":"round"})
            panel.insert(list(panel).index(label),leader)
            # SVG is still the reviewed generated figure, with unchanged
            # polygons and lengths; only its annotation is repaired.
            svg=ET.tostring(root,encoding="utf-8",default_namespace=None)
            return dict(payload,image_base64="data:image/svg+xml;base64,"+base64.b64encode(svg).decode("ascii"))
        except (ValueError,TypeError,ET.ParseError):
            return payload

    if op=="junior_kx_wb_2up_21_b01":
        # The dimensions are both positive, but the source generator samples
        # them independently. Avoid calling the shorter side the "length".
        out=dict(payload)
        pattern=r"\u9577\u65b9\u5f62\u7684\u9577\u70ba\s*(\d+)\u3001\u5bec\u70ba\s*(\d+)\u3002"
        for key in ("question","question_text","new_question_text"):
            if isinstance(out.get(key),str):
                out[key]=re.sub(pattern,lambda m:"\u9577\u65b9\u5f62\u7684\u5169\u908a\u9577\u70ba "+m.group(1)+"\u3001"+m.group(2)+"\u3002",out[key],count=1)
        return out

    if op=="junior_kx_wb_2up_21_b04":
        # A genuine given-value table should be native readable HTML, not a
        # giant rasterized worksheet. Inspect and verify every public value
        # before replacing the generated figure; otherwise retain fallback.
        givens=(payload.get("metadata") or {}).get("givens") or {}
        rows=givens.get("table_rows")
        if givens.get("table_header")!=["x","x^2"] or not isinstance(rows,list) or len(rows)!=4:
            return payload
        try:
            if any(not isinstance(row,list) or len(row)!=2 or
                   not all(isinstance(v,str) and re.fullmatch(r"\d+(?:\.\d+)?",v) for v in row)
                   or Fraction(row[1])!=Fraction(row[0])**2 for row in rows):
                return payload
            if any(Fraction(b[0])-Fraction(a[0])!=Fraction(1,10) for a,b in zip(rows,rows[1:])):
                return payload
        except (ValueError,ZeroDivisionError):
            return payload
        out=dict(payload)
        out["table_data"]={"type":"table","interaction_mode":"readonly",
                           "headers":[r"\(x\)",r"\(x^2\)"],"rows":[list(row) for row in rows],"blank_cells":[]}
        out.pop("image_base64",None);out.pop("visual_spec",None)
        for key in ("question","question_text","new_question_text"):
            if isinstance(out.get(key),str):
                out[key]=out[key].replace(" x2",r" \(x^2\)")
        return out

    return payload


def normalize_book4_presentation(payload):
    """Exact reviewed Book 4 display improvements, not a grading transformation."""
    op=payload.get("problem_type_id")
    if op=="junior_kx_wb_2down_11_b02c":
        return format_plain_radical_fields(payload)
    if op=="junior_kx_wb_2down_21_b05a":
        out=dict(payload)
        for key in ("question","question_text","new_question_text"):
            if isinstance(out.get(key),str):
                out[key]=out[key].replace("\uff08\u4e58\u865f\u8acb\u5beb *\uff09","")
        return out
    axes={"junior_kx_wb_2down_21_b07a","junior_kx_wb_2down_21_b07b","junior_kx_wb_2down_21_b08a","junior_kx_wb_2down_21_b08b"}
    if op not in axes|{"junior_kx_wb_2down_ch4_u03"}:
        return payload
    raw=payload.get("image_base64") or ""
    if not raw.startswith("data:image/svg+xml;base64,"):
        return payload
    ns="{http://www.w3.org/2000/svg}"
    try:
        root=ET.fromstring(base64.b64decode(raw.split(",",1)[1],validate=True))
        if root.tag!=ns+"svg" or len(root)!=1 or root[0].tag!=ns+"svg":return payload
        panel=root[0]
        if op in axes:
            # The coordinate plane labels x/y both at arrow tips and on the
            # outer border. Keep only the arrow labels; place y above the tip,
            # away from intercept-point labels. Preserve grid, points and lines.
            for name in ("x","y"):
                labels=[e for e in panel.iter(ns+"text") if e.text==name]
                if len(labels)!=2:return payload
                tip=[e for e in labels if e.get("paint-order")=="stroke"]
                if len(tip)!=1:return payload
                other=labels[1] if labels[0] is tip[0] else labels[0]
                if other not in list(panel):return payload
                panel.remove(other)
                if name=="y":
                    tip[0].set("y","27");tip[0].set("x",str(float(tip[0].get("x"))-12));tip[0].set("text-anchor","middle")
        else:
            # Four alternatives were painted into a single fixed canvas. At
            # some seeds the lower S label extends past the bottom border.
            # Split exact ordered groups into individual padded SVG viewports,
            # retaining line endpoints and all labels without changing values.
            groups=[];frame=None;nodes=[]
            for e in panel:
                if e.tag==ns+"rect" and e.get("fill")=="none" and e.get("stroke")=="#999":
                    if frame is not None:groups.append((frame,nodes))
                    frame=e;nodes=[]
                elif frame is not None:nodes.append(e)
            if frame is not None:groups.append((frame,nodes))
            if len(groups)!=4:return payload
            newroot=ET.Element(ns+"svg",root.attrib)
            for i,(frame,nodes) in enumerate(groups):
                tx=[e.text for e in nodes if e.tag==ns+"text"]
                if not tx or tx[0]!=f"({chr(65+i)})" or set(tx[1:6])!={"P","Q","R","S","M"} or len(tx)!=10:return payload
                x,y,width,height=(float(frame.get(k)) for k in ("x","y","width","height"))
                if width!=580 or height!=480:return payload
                # The padded viewBox includes all endpoints and text margins.
                # The existing responsive gallery provides separate panels.
                x0,y0,x1,y1=x-24,y-30,x+width+24,y+height+38
                for e in nodes:
                    if e.tag==ns+"text":
                        xx,yy=float(e.get("x")),float(e.get("y"));x0=min(x0,xx-42);x1=max(x1,xx+42);y0=min(y0,yy-38);y1=max(y1,yy+14)
                sub=ET.SubElement(newroot,ns+"svg",{"viewBox":f"{x0} {y0} {x1-x0} {y1-y0}","x":str(x),"y":str(y),"width":str(width),"height":str(height)})
                ET.SubElement(sub,ns+"rect",{"x":str(x0),"y":str(y0),"width":str(x1-x0),"height":str(y1-y0),"fill":"white"})
                for e in nodes:sub.append(e)
            root=newroot
        out=dict(payload,image_base64="data:image/svg+xml;base64,"+base64.b64encode(ET.tostring(root,encoding="utf-8")).decode("ascii"))
        if op.endswith("ch4_u03"):out["visual_spec"]=dict(payload.get("visual_spec") or {},choice_panels=True)
        return out
    except (ValueError,TypeError,ET.ParseError):
        return payload



def format_plain_radical_fields(payload):
    """Only presentation fields; leave math checker inputs and answer intact."""
    def display(text):
        return re.sub(r"\*?sqrt\((\d+)\)",lambda m:"\u221a"+m[1],text)
    out=dict(payload)
    for key in ("question","question_text","new_question_text"):
        if isinstance(out.get(key),str):out[key]=display(out[key])
    raw=out.get("image_base64") or ""
    if raw.startswith("data:image/svg+xml;base64,"):
        try:
            root=ET.fromstring(base64.b64decode(raw.split(",",1)[1],validate=True))
            for e in root.iter("{http://www.w3.org/2000/svg}text"):
                if e.text:e.text=display(e.text)
            out["image_base64"]="data:image/svg+xml;base64,"+base64.b64encode(ET.tostring(root,encoding="utf-8")).decode("ascii")
        except (ValueError,TypeError,ET.ParseError):pass
    return out


def normalize_book5_presentation(payload):
    op=payload.get("problem_type_id")
    if op in {"junior_kx_wb_3up_12_m01","junior_kx_wb_3up_ch2_k03"}:
        return format_plain_radical_fields(payload)
    if op not in {"junior_kx_wb_3up_ch1_u03","junior_kx_wb_3up_ch1_u04"}:return payload
    raw=payload.get("image_base64") or ""
    if not raw.startswith("data:image/svg+xml;base64,"):return payload
    ns="{http://www.w3.org/2000/svg}"
    try:
        root=ET.fromstring(base64.b64decode(raw.split(",",1)[1],validate=True))
        if root.tag!=ns+"svg" or len(root)!=1 or root[0].tag!=ns+"svg":return payload
        p=root[0]; groups=[];nodes=[]
        if op.endswith("u03"):
            # Source draws four independent polygons, each followed by heading
            # and its numeric labels. Preserve polygon and side data exactly.
            for e in p:
                if e.tag==ns+"polygon":
                    if nodes:groups.append(nodes)
                    nodes=[e]
                elif nodes:nodes.append(e)
            if nodes:groups.append(nodes)
            if len(groups)!=4:return payload
        else:
            # Original plus four 7x7 grids. Each group ends at its heading.
            for e in list(p)[1:]:
                nodes.append(e)
                if e.tag==ns+"text":groups.append(nodes);nodes=[]
            if len(groups)!=5 or nodes:return payload
        outroot=ET.Element(ns+"svg",root.attrib)
        for i,nodes in enumerate(groups):
            labels=[e for e in nodes if e.tag==ns+"text"]
            if op.endswith("u03"):
                if not labels or labels[0].text!=f"({chr(65+i)})" or nodes[0].tag!=ns+"polygon":return payload
                pts=[tuple(map(float,v.split(","))) for v in nodes[0].get("points").split()]
                if len(pts)!=3:return payload
                cx,cy=(sum(v[0] for v in pts)/3,sum(v[1] for v in pts)/3)
                angles=[e for e in labels[1:] if (e.text or "").endswith("\u00b0")]
                if len(angles) not in (1,2):return payload
                pos=[];leaders=[]
                for j,label in enumerate(angles):
                    x,y=pts[j];lx,ly=x+(cx-x)*.2,y+(cy-y)*.2
                    if pos and hypot(lx-pos[0][0],ly-pos[0][1])<65:
                        dx,dy=x-cx,y-cy;dist=hypot(dx,dy) or 1;lx,ly=x+dx/dist*42,y+dy/dist*42
                        leaders.append(ET.Element(ns+"line",{"x1":str(x),"y1":str(y),"x2":str(x+dx/dist*23),"y2":str(y+dy/dist*23),"stroke":"#64748b","stroke-width":"1.5"}))
                    pos.append((lx,ly));label.set("x",str(lx));label.set("y",str(ly));label.set("dominant-baseline","middle");label.set("stroke","white");label.set("stroke-width","3");label.set("paint-order","stroke")
                x,y,width,height=(i%2)*540,(i//2)*430,540,430
                # Crop excess empty worksheet margins so both mobile columns
                # remain legible. Heading moves with its own option, never
                # the triangle vertices or the displayed mathematical data.
                xmin,xmax=min(v[0] for v in pts),max(v[0] for v in pts)
                ymin,ymax=min(v[1] for v in pts),max(v[1] for v in pts)
                labels[0].set("x",str(xmin-18));labels[0].set("y",str(ymin-24))
                x0,y0,x1,y1=xmin-32,ymin-60,xmax+32,ymax+36
                for e in labels:
                    xx,yy=float(e.get("x")),float(e.get("y"));x0=min(x0,xx-50);x1=max(x1,xx+50);y0=min(y0,yy-35);y1=max(y1,yy+20)
                view=f"{x0} {y0} {x1-x0} {y1-y0}"
                nodes=nodes[:1]+leaders+nodes[1:]
            else:
                expected="\u539f\u5716" if i==0 else f"({chr(64+i)})"
                if len(labels)!=1 or labels[0].text!=expected:return payload
                x,y,width,height=(i%3)*380,(i//3)*400,380,400
                view=f"{x} {y} {width} {height}"
            sub=ET.SubElement(outroot,ns+"svg",{"viewBox":view,"x":str(x),"y":str(y),"width":str(width),"height":str(height)})
            for e in nodes:sub.append(e)
        return dict(payload,image_base64="data:image/svg+xml;base64,"+base64.b64encode(ET.tostring(outroot,encoding="utf-8")).decode("ascii"),visual_spec=dict(payload.get("visual_spec") or {},choice_panels=True))
    except (ValueError,TypeError,ET.ParseError):return payload



def normalize_book6_presentation(payload):
    """Keep comparison graphs together, clarify coincident boxplot medians."""
    op=payload.get("problem_type_id")
    if op not in {"junior_kx_wb_3down_21_b05","junior_kx_wb_3down_21_m01"}:return payload
    raw=payload.get("image_base64") or ""
    if not raw.startswith("data:image/svg+xml;base64,"):return payload
    ns="{http://www.w3.org/2000/svg}"
    try:
        root=ET.fromstring(base64.b64decode(raw.split(",",1)[1],validate=True))
        if root.tag!=ns+"svg" or len(root)!=1 or root[0].tag!=ns+"svg":return payload
        panel=root[0]
        medians=[e for e in panel.iter(ns+"line") if e.get("stroke")=="#193c4a" and e.get("stroke-width")=="4"]
        if len(medians)!=(2 if op.endswith("b05") else 1):return payload
        for line in medians:
            # Highlight the median even when it overlaps Q1 or Q3. The position
            # and coordinates remain exactly the original given statistic.
            line.set("stroke","#b45309");line.set("stroke-width","5")
        if op.endswith("b05"):
            ticks=[e for e in panel if e.tag==ns+"text" and e.get("y")=="274.00" and (e.text or "").isdigit()]
            values=[int(e.text) for e in ticks]
            if values!=list(range(0,101,5)):return payload
            for e in ticks:
                if int(e.text)%10:panel.remove(e)
        out=dict(payload,image_base64="data:image/svg+xml;base64,"+base64.b64encode(ET.tostring(root,encoding="utf-8")).decode("ascii"))
        note="\uff08\u6a58\u8272\u76f4\u7dda\u8868\u793a\u4e2d\u4f4d\u6578\uff1b\u5c0f\u523b\u5ea6\u6bcf\u683c 5\u3002\uff09" if op.endswith("b05") else "\uff08\u76d2\u72c0\u5716\u4e2d\u6a58\u8272\u76f4\u7dda\u8868\u793a\u4e2d\u4f4d\u6578\uff0c\u8207\u76d2\u908a\u91cd\u5408\u6642\u4e5f\u540c\u6a23\u3002\uff09"
        for k in ("question","question_text","new_question_text"):
            if isinstance(out.get(k),str):out[k]+=note
        return out
    except (ValueError,TypeError,ET.ParseError):return payload
