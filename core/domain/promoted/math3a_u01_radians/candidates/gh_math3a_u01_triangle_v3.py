"""Source-pinned native V3 candidates for two distinct equilateral-triangle figures."""
import base64
import hashlib
import json
from io import BytesIO
from math import sqrt as fsqrt
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFont
from sympy import latex, pi, sqrt
from core.gencode.domain_matrix_adapter import convert_domain_matrix_to_question_payload

OPS = {2101366: "equilateral_circumcircle_angle_arc_chord",
       2101371: "equilateral_incircle_reverse_side"}
FIGURES = {
    2101366: "a71b4324d73cf87ce606be65b3f2f4661a5a38038b4fe5f4741d0c1226b64601",
    2101371: "188321a5bf82d81e52b01fd5ab7edc75f2d3138cb4f9d9d8b8d4d9bbc4420021",
}
PIN = json.loads((Path(__file__).resolve().parents[1] /
                  "configs/general_high_math3a_u01_pilot_coverage.json").read_text(encoding="utf8"))


def _geometry(sid):
    a, b, c = ((-fsqrt(3)/2, .5), (fsqrt(3)/2, .5), (0, -1))
    if sid == 2101366:
        return {"A": a, "B": b, "C": c, "O": (0, 0)}, ("O", "A")
    return {"A": (0, -2), "B": (-fsqrt(3), 1), "C": (fsqrt(3), 1),
            "O": (0, 0), "D": (-fsqrt(3)/2, -.5)}, ("O", "D")


def _plot(sid, radius):
    image = Image.new("RGB", (420, 365), "white")
    draw = ImageDraw.Draw(image)
    points, segment = _geometry(sid)
    font = ImageFont.load_default(size=20)
    is_incircle = sid == 2101371
    scale, cy = (77, 201) if is_incircle else (136, 180)
    xy = lambda t: (210 + scale*t[0], cy + scale*t[1])
    coords = {name: xy(p) for name, p in points.items()}
    draw.ellipse((210-scale,cy-scale,210+scale,cy+scale),outline="#243041",width=4)
    draw.line([coords[name] for name in "ABCA"], fill="#0076a8", width=4)
    for end in ("A","B","D") if is_incircle else ("A","B","C"):
        draw.line((*coords["O"],*coords[end]), fill="#243041", width=3)
    if is_incircle:
        dx,dy=points["D"]
        tx,ty=.5,-fsqrt(3)/2
        corner=[(dx-.15*dx,dy-.15*dy),
                (dx-.15*dx+.15*tx,dy-.15*dy+.15*ty),
                (dx+.15*tx,dy+.15*ty)]
        draw.line([xy(p) for p in corner], fill="#243041", width=2)
    offsets = {"A":(0,-15),"B":(-14,14),"C":(15,14),"O":(13,10),"D":(-18,-6)} if is_incircle else {
        "A":(-16,10),"B":(16,10),"C":(0,-17),"O":(14,1)}
    for k, (x,y) in coords.items():
        ox,oy=offsets[k]
        draw.text((x+ox,y+oy),k,font=font,fill="#17263b",anchor="mm")
    a,b=[coords[k] for k in segment]
    draw.text(((a[0]+b[0])/2, (a[1]+b[1])/2-16),str(radius),font=font,fill="#17263b",anchor="mm")
    out=BytesIO()
    image.save(out,format="PNG")
    return "data:image/png;base64," + base64.b64encode(out.getvalue()).decode("ascii")


def generate_candidate(row, *, seed):
    sid = row.get("id")
    pin = PIN["sources"].get(str(sid), {})
    note = row.get("notes") or {}
    if isinstance(note, str):
        note = json.loads(note)
    assets = note.get("image_assets") or []
    if (sid not in OPS or row.get("skill_id") != pin.get("skill")
            or hashlib.sha256(row.get("problem_text","").encode()).hexdigest() != pin.get("stem_sha256")
            or any(row.get("source_" + k) != PIN[k] for k in ("curriculum","volume","chapter"))
            or not any(asset.get("sha256") == FIGURES[sid] for asset in assets)):
        raise ValueError("Triangle source or figure not verified")
    r = Random(seed).randint(1,12)
    if sid == 2101366:
        stem = (f"如圖，正三角形 ABC 的外接圓半徑為 {r}，圓心為 O。試求：\n"
                "(1) 圓心角 ∠AOB 的弧度量與扇形 AOB 的弧長。\n(2) 正三角形的邊長 AB。")
        actual = {"angle":2*pi/3, "arc":2*pi*r/3, "side":sqrt(3)*r}
        labels = {"angle":"(1) 圓心角（弧度）", "arc":"(1) 弧長", "side":"(2) 邊長 AB"}
        steps = [r"三條等長弦把圓分成三等份，所以 \(\angle AOB=2\pi/3\) 弧度。",
                 r"扇形弧長為 \(r\theta\)。",
                 r"由 O 向 AB 作垂線平分弦與圓心角，半邊長是 \(r\sin(\pi/3)\)。"]
    else:
        stem = (f"如圖，正三角形 ABC 的內切圓半徑為 {r}，O 為圓心，D 為 AB 的切點。"
                "求正三角形的邊長 AB。")
        actual = {"side":2*sqrt(3)*r}
        labels = {"side":"邊長 AB"}
        steps = [r"OD 垂直 AB，且 D 為 AB 中點。AO 平分 A 的 \(60^\circ\) 內角。",
                 r"在直角三角形 ADO，\(AD=OD/\tan 30^\circ=r\sqrt3\)，故 \(AB=2AD\)。"]
    values = {k:str(v) for k,v in actual.items()}
    scalar = sid == 2101371
    answer = values["side"] if scalar else values
    matrix = {"givens":{"question_text":stem},"answer":{"value":answer,"canonical_form":answer},
              "visual_spec":{},"distractors":[],"explanation_steps":steps,
              "validation_facts":{"domain_operation":OPS[sid]}}
    q = convert_domain_matrix_to_question_payload(
        matrix, presentation_mode="short_answer" if scalar else "multiple_inputs",
        answer_type="expression" if scalar else "multi_part",
        problem_type_id=OPS[sid],domain_operation=OPS[sid],
        answer_schema_key="numeric_scalar" if scalar else "multi_part_scalar",
        component_id=f"src_{sid}",textbook_example_id=sid)
    for part in q["answer_contract"].get("parts", ()):
        part["label"] = part["display_label"] = labels[part["key"]]
    q["image_base64"]=_plot(sid,r)
    q["reference_solution"]=steps+[labels[k]+rf"：\({latex(v)}\)" for k,v in actual.items()]
    return q
