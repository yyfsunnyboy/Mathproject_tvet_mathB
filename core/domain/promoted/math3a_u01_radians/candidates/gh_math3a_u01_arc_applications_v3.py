"""Review-only V3 variants for Earth radius and the Gothic arch."""

import base64
from io import BytesIO
from math import cos, radians, sin
from random import Random

from PIL import Image, ImageDraw
from sympy import Rational, cos as exact_cos, floor, latex, pi, sqrt

from core.gencode.domain_matrix_adapter import convert_domain_matrix_to_question_payload


OPS = {2101363: "earth_radius_from_solar_angle", 2101364: "gothic_arch_length"}


def _png(image):
    out=BytesIO()
    image.save(out,format="PNG")
    return "data:image/png;base64,"+base64.b64encode(out.getvalue()).decode("ascii")


def _earth(degrees):
    image=Image.new("RGB",(610,366),"white")
    dr=ImageDraw.Draw(image)
    x,y,r=226,183,145
    da=radians(degrees)
    a=(x+r*cos(da),y-r*sin(da))
    b=(x+r,y)
    dr.ellipse((x-r,y-r,x+r,y+r),fill="#edf6ff",outline="#263753",width=4)
    dr.line((x,y,*a),fill="#263753",width=4)
    dr.line((x,y,*b),fill="#263753",width=4)
    dr.arc((x-r,y-r,x+r,y+r),360-degrees,360,fill="#356db6",width=6)
    for k,pt in [("A",a),("B",b)]:
        px,py=pt
        dr.line((px,py,542,py),fill="#bb780e",width=4)
        dr.polygon(((px+12,py),(px+23,py-5),(px+23,py+5)),fill="#bb780e")
        dr.text((px-12,py-14 if k=="A" else py+15),k,anchor="mm",fill="#17263b")
        dr.ellipse((px-4,py-4,px+4,py+4),fill="#263753")
        if k=="A":
            dr.line((px,py,px+68*cos(da),py-68*sin(da)),fill="#263753",width=2)
    dr.text((x-9,y+14),"O",fill="#17263b")
    return _png(image)


def _arch(degrees):
    img=Image.new("RGB",(620,310),"white")
    dr=ImageDraw.Draw(img)
    r=230
    t=radians(degrees)
    mid,y=310,255
    x1,x2=mid-r*cos(t),mid+r*cos(t)
    def point(center,i):
        return center+r*cos(i),y-r*sin(i)
    points1=[point(x1,t*j/48) for j in range(49)]
    points2=[point(x2,radians(180)-t*j/48) for j in range(49)]
    a,b=points2[0],points1[0]
    c=points1[-1]
    dr.polygon(points1+list(reversed(points2)),fill="#bacfee")
    dr.line((x1,y,x2,y),fill="#263753",width=3)
    dr.line((x1,y,*c),fill="#8293a8",width=3)
    dr.line((x2,y,*c),fill="#8293a8",width=3)
    dr.line(points1,fill="#263753",width=4)
    dr.line(points2,fill="#263753",width=4)
    for name,(x,y0),side in [("O1",(x1,y),"b"),("O2",(x2,y),"b"),("A",a,"b"),("B",b,"b"),("C",c,"t")]:
        dr.ellipse((x-3,y0-3,x+3,y0+3),fill="#263753")
        dr.text((x,y0+(17 if side=="b" else -15)),name,anchor="mm",fill="#17263b")
    return _png(img)


def generate_candidate(source_id, *, seed):
    rng=Random(seed)
    op=OPS[source_id]
    if source_id==2101363:
        d,angle=(800,Rational(36,5)) if seed is None else (
             rng.choice((590,680,740,800,890,940,1080)),Rational(rng.choice((60,72,80,90,108,120,144,150)),10))
        theta=angle*pi/180
        answer={"angle":str(theta),"radius":str(floor(d/theta+Rational(1,2)))}
        shown=str(float(angle)).removesuffix(".0")
        stem=(rf"如圖，O 為地球球心。A、B 兩地相距 \({d}\) 公里（沿地表量距），"
              rf"平行太陽光在 A、B 的入射角分別是 \({shown}^\circ\) 和 \(0^\circ\)。"
              "\n(1) 求圓心角 ∠AOB 的弧度。\n(2) 求地球半徑（公里，四捨五入到整數位）。")
        explanations=[r"太陽光線互相平行；B 的入射角為 0，所以 A 的入射角等於圓心角。",
                      rf"換成弳：\(\theta={latex(theta)}\)。將地表距離視為弧長，\(r=s/\theta\)，再取整數。"]
        visual=_earth(float(angle))
        labels={"angle":"圓心角（弳）","radius":"地球半徑（公里）"}
    else:
        degrees,k=(45,5) if seed is None else (rng.choice((30,45)),rng.randrange(2,15))
        theta=Rational(degrees,180)*pi
        radius=k*sqrt(2) if degrees==45 else k
        center_dist=2*radius*exact_cos(theta)
        ab=2*radius-center_dist
        values={"centers":center_dist,"angle":theta,"arc":radius*theta}
        answer={key:str(val.expand()) for key,val in values.items()}
        stem=(r"如圖，哥德式尖拱可用兩段圓弧描述。在同一水平線上，以 \(O_1,O_2\) 為圓心、"
              r"以同一半徑作弧 \(\overset{\frown}{BC}\)、\(\overset{\frown}{AC}\)，兩弧交於 C。"
              rf"已知半徑 \(r={latex(radius)}\)，\(AB={latex(ab.expand())}\)。"
              "\n(1) 求兩圓圓心的距離。\n(2) 求弧 BC 所對的圓心角 θ（弳）。\n(3) 求弧 BC 的長度。")
        explanations=[r"沿底邊相加與相減：\(O_1O_2=2r-AB\)。",
                      r"由等腰三角形的對稱性，\(\cos\theta=O_1O_2/(2r)\)。求得角後用 \(s=r\theta\)。"]
        visual=_arch(degrees)
        labels={"centers":"圓心距","angle":"圓心角（弳）","arc":"弧 BC 長度"}
    data={"givens":{"question_text":stem},"answer":{"value":answer,"canonical_form":answer},
          "distractors":[],"visual_spec":{},"explanation_steps":explanations,
          "validation_facts":{"domain_operation":op}}
    q=convert_domain_matrix_to_question_payload(
        data,presentation_mode="multiple_inputs",answer_type="multi_part",problem_type_id=op,
        domain_operation=op,answer_schema_key="multi_part_scalar",component_id=f"src_{source_id}",
        textbook_example_id=source_id)
    for p in q["answer_contract"]["parts"]:
        p["label"]=p["display_label"]=labels[p["key"]]
    q["image_base64"]=visual
    q["explanation_steps"] = explanations
    return q
