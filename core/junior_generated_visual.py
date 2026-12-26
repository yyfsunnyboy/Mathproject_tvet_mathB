"""Whitelisted original SVG charts, no external resources or source images."""
from __future__ import annotations
import base64,math
from xml.etree import ElementTree as ET
NS="{http://www.w3.org/2000/svg}"
_TAGS={NS+x for x in ("svg","g","rect","line","polyline","polygon","circle","ellipse","path","text","tspan","title","desc")}
def _heading_text(element):
    # Only centered text near the top of its own SVG is a panel heading.
    # Never deduplicate axis tick labels or repeated geometric measurements.
    if element.tag!=NS+"text" or element.get("text-anchor")!="middle":return ""
    try:
        if not 0<=float(element.get("y","-1"))<=40:return ""
    except ValueError:return ""
    return " ".join("".join(element.itertext()).split())


def _remove_duplicate_panel_headings(root):
    # The geometry composer wraps some SVGs with a caption. If the nested
    # visual already has precisely that heading, retain the outer heading only.
    # Different headings (e.g. reference panel versus figure title) remain.
    outer={_heading_text(c) for c in root if _heading_text(c)}
    for child in list(root):
        if child.tag==NS+"svg":
            for element in list(child):
                if _heading_text(element) and _heading_text(element) in outer:
                    child.remove(element)
            _remove_duplicate_panel_headings(child)
    return root


def data_url(figures):
    ET.register_namespace("",NS[1:-1])
    roots=[];widths=[];heights=[]
    for item in figures:
        raw=item["svg"]
        if not isinstance(raw,str) or len(raw)>200000:raise ValueError("svg size")
        r=ET.fromstring(raw)
        if r.tag!=NS+"svg":raise ValueError("svg root")
        for e in r.iter():
            if e.tag not in _TAGS or any(k.lower().startswith("on") or "href" in k.lower() or "url(" in v.lower() or "javascript:" in v.lower() for k,v in e.attrib.items()):raise ValueError("unexpected svg primitive")
        x,y,w,h=map(float,r.attrib["viewBox"].split())
        if not all(map(math.isfinite,(x,y,w,h))) or x!=0 or y!=0 or not 40<=w<=1200 or not 40<=h<=1000:raise ValueError("svg viewbox")
        roots.append(_remove_duplicate_panel_headings(r));widths.append(w);heights.append(h)
    width=max(widths);height=sum(h*width/w for h,w in zip(heights,widths))
    out=ET.Element(NS+"svg",{"viewBox":f"0 0 {width:g} {height:g}","width":f"{width:g}","height":f"{height:g}"})
    y=0
    for r,w,h in zip(roots,widths,heights):
        r.set("x","0");r.set("y",f"{y:g}");r.set("width",f"{width:g}");r.set("height",f"{h*width/w:g}")
        out.append(r);y+=h*width/w
    return "data:image/svg+xml;base64,"+base64.b64encode(ET.tostring(out,encoding="utf-8")).decode()
