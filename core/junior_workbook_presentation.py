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