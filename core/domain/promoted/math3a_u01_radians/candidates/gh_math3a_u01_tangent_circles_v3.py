"""Unpublished source-bound Math 3A U01 tangent-circle candidate payloads."""
import base64
import hashlib
import json
from io import BytesIO
from math import cos, radians, sin, sqrt
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFont
from sympy import Rational, latex, pi, sqrt as exact_sqrt

PIN = json.loads((Path(__file__).resolve().parents[1] /
                  "configs/general_high_math3a_u01_pilot_coverage.json").read_text(encoding="utf8"))
OPS = {2101362: "three_equal_tangent_circles", 2101367: "two_unequal_tangent_circles"}
SKILL = "gh_ArcLengthAndAreaOfASector"
ASSET_HASHES = {
    2101362: "d1fe265b1ea82ba9170be63ebf29804bccd3aff3ef7d3ccb4585ec3d6f031ed3",
    2101367: "733cba88c661bd3bd69e62c492f365b6679f44574fa0d39a207480cc80cc1943",
}
GAP = "#9ecbe5"
EDGE = "#284037"


def _arc(center, radius, start, end):
    cx, cy = center
    return [(cx + radius * cos(t), cy + radius * sin(t))
            for t in (radians(start+(end-start)*i/100) for i in range(101))]


def geometry(source_id, r):
    """Return common Cartesian positions used for the drawn and solved boundary."""
    if source_id == 2101362:
        a, b, c = (0, sqrt(3)*r), (-r, 0), (r, 0)
        arcs = [(a, r, 240, 300), (c, r, 120, 180), (b, r, 0, 60)]
        labels = {"A": a, "B": b, "C": c, "P": (-r/2, a[1]/2),
                  "Q": (r/2, a[1]/2), "R": (0, 0)}
        return [(a,r), (b,r),(c,r)], arcs, labels
    if source_id == 2101367:
        d = 2*sqrt(3)*r
        small, large = (0,r), (d,3*r)
        arcs = [(small, r, 270,390), (large,3*r,210,270)]
        return [(small,r),(large,3*r)], arcs, {"A": (0,0), "B": (d,0)}
    raise ValueError("unreviewed diagram")


def _png(source_id, r):
    circles, arcs, coords = geometry(source_id, r)
    w,h = 660,450
    image = Image.new("RGB", (w,h), "white")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.load_default(size=24)
    except TypeError:  # Pillow versions before scalable default fonts
        font = ImageFont.load_default()
    left = min(p[0]-rr for p,rr in circles)-.4*r
    right = max(p[0]+rr for p,rr in circles)+.4*r
    low = min(p[1]-rr for p,rr in circles)-.55*r
    high = max(p[1]+rr for p,rr in circles)+.25*r
    scale = min((w-32)/(right-left), (h-28)/(high-low))

    def screen(p):
        return (w/2+scale*(p[0]-(right+left)/2),h/2-scale*(p[1]-(high+low)/2))

    arc_paths = [[screen(p) for p in _arc(*arc)] for arc in arcs]
    draw.polygon([p for path in arc_paths for p in path], fill=GAP)
    for (x,y), rr in circles:
        draw.ellipse((*screen((x-rr,y+rr)), *screen((x+rr,y-rr))), outline="#293948",width=4)
    for path in arc_paths:
        draw.line(path, fill=EDGE, width=4)
    if source_id == 2101362:
        for a,b in (("A","B"),("B","C"),("C","A")):
            draw.line((screen(coords[a]),screen(coords[b])),fill="#455763",width=2)
        offsets = {"A": (0,-22), "B":(-22,15), "C": (22,15), "P":(-29,24),
                   "Q":(29,24), "R":(30,26)}
    else:
        draw.line((screen((left,0)),screen((right,0))),fill="#293948",width=3)
        draw.line((screen(coords["A"]),screen(coords["B"])),fill=EDGE,width=4)
        for (x,y),rr in circles:
            draw.line((screen((x,0)),screen((x,y))),fill="#455763",width=2)
            px,py=screen((x,y*.55))
            draw.text((px-23,py),str(rr),fill="#17263b",anchor="mm",font=font)
        offsets = {"A":(0,23),"B":(0,23)}
    for name,point in coords.items():
        x,y=screen(point)
        dx,dy=offsets[name]
        draw.ellipse((x-3,y-3,x+3,y+3),fill="#293948")
        draw.text((x+dx,y+dy),name,fill="#17263b",anchor="mm",font=font)
    f = BytesIO()
    image.save(f,format="PNG")
    return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode("ascii")


def _part(key,label,answer,choices=None):
    checker = "choice_label_checker" if choices else "expression_equivalence_checker"
    row = {"key":key,"label":label,"display_label":label,"checker":checker,"checker_key":checker,
           "answer_type":"single_choice" if choices else "expression",
           "equivalence_type":"choice_label" if choices else "algebraic_equivalent",
           "expected_answer":str(answer)}
    if choices:
        row.update(choices=choices,input_type="select")
    return row


def build(source,seed):
    """Candidate only: accept the exact current textbook owner, stem and source anchor."""
    sid = source.get("id")
    if sid not in OPS:
        raise ValueError("unreviewed source for tangent circles")
    pin=PIN["sources"][str(sid)]
    if (source.get("skill_id")!=pin["skill"]
            or source.get("source_description")!=pin["source_label"]
            or any(source.get(f"source_{key}")!=PIN[key] for key in ("curriculum","volume","chapter"))
            or hashlib.sha256(source["problem_text"].encode("utf8")).hexdigest()!=pin["stem_sha256"]):
        raise ValueError("tangent-circle source changed")
    rng=Random(seed)
    r=2 if seed==0 and sid==2101362 else 1 if seed==0 else rng.randint(1,12)
    if sid==2101362:
        labels=[2,3,4,5]
        if seed!=0:
            rng.shuffle(labels)
        choices=[{"label":l,"value":l,"text":f"{l}：π/{den} 弳"} for l,den in zip("ABCD",labels)]
        angle="ABCD"[labels.index(3)]
        perimeter=pi*r
        area=r*r*(exact_sqrt(3)-pi/2)
        stem=(f"如圖，三個半徑都是 {r} 的圓兩兩外切。A、B、C 是圓心，P、Q、R 是切點。"
              "藍色區域是三圓之間的空隙。")
        parts=[_part("angle","(1) 選出 ∠A 的弧度值。",angle,choices),
               _part("perimeter","(2) 藍色區域的周長。",perimeter),
               _part("area","(3) 藍色區域的面積。",area)]
        steps=[rf"兩圓外切時圓心距等於半徑和，因此三邊都是 \({2*r}\)，△ABC 是正三角形，\(\angle A=\pi/3\) 弳。",
               rf"邊界由三段半徑為 \({r}\)、圓心角為 \(\pi/3\) 的弧組成。周長是 \(3\cdot {r}\cdot\pi/3={latex(perimeter)}\)。",
               rf"正三角形面積為 \(\sqrt{{3}}\cdot({2*r})^2/4\)，減掉三個面積各為 \(({r})^2\cdot\pi/6\) 的扇形，得到 \({latex(area)}\)。"]
    else:
        perimeter=2*exact_sqrt(3)*r+Rational(5,3)*pi*r
        area=r*r*(4*exact_sqrt(3)-Rational(11,6)*pi)
        stem=(f"如圖，半徑分別是 {r} 和 {3*r} 的兩圓外切，直線 AB 為外公切線。"
              "求兩圓與線段 AB 圍出的藍色區域的周長與面積。")
        parts=[_part("perimeter","周長",perimeter),_part("area","面積",area)]
        steps=[rf"兩圓心的距離為 \({4*r}\)，離外公切線的高度差是 \({2*r}\)。由畢氏定理，\(AB=\sqrt{{{4*r}^2-{2*r}^2}}={latex(2*exact_sqrt(3)*r)}\)。",
               r"圓心連線與外公切線夾角為 \(30^\circ\)，因此藍色邊界上的小圓弧張角為 \(120^\circ=2\pi/3\)，大圓弧張角為 \(60^\circ=\pi/3\)。",
               rf"周長為切線段加上兩弧長，即 \(AB+{r}\cdot(2\pi/3)+{3*r}\cdot(\pi/3)={latex(perimeter)}\)。",
               rf"用兩圓心與 A、B 構成的梯形減去兩個扇形：\(\frac{{{r}+{3*r}}}{{2}}AB-\frac{{1}}{{2}}({r})^2\cdot\frac{{2\pi}}{{3}}-\frac{{1}}{{2}}({3*r})^2\cdot\frac{{\pi}}{{3}}={latex(area)}\)。"]
    correct={part["key"]:part["expected_answer"] for part in parts}
    contract={"answer_type":"multi_part","presentation_mode":"multiple_inputs",
              "checker":"multi_part_answer_checker","checker_key":"multi_part_answer_checker",
              "equivalence_type":"multi_part_answer","parts":parts}
    return {"skill_id":SKILL,"component_id":f"src_{sid}","textbook_example_id":sid,
            "problem_type_id":OPS[sid],"question_text":stem,"question":stem,
            "answer_type":"multi_part","presentation_mode":"multiple_inputs",
            "checker":"multi_part_answer_checker","checker_key":"multi_part_answer_checker",
            "equivalence_type":"multi_part_answer","answer_contract":contract,
            "answer":correct,"correct_answer":correct,"image_base64":_png(sid,r),
            "explanation_steps":steps,"reference_solution":steps,"radius":r}


def generate_candidate(source,*,seed):
    return build(source,seed)
