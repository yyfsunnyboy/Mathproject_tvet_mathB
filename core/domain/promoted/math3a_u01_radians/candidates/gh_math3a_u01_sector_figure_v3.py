"""Unpublished V3 sector candidates; diagrams drawn from the same geometry."""
import base64
from io import BytesIO
from math import cos, pi, sin

from PIL import Image, ImageDraw, ImageFont
from sympy import latex

from .gh_math3a_u01_sector_geometry import sector_variant
from .gh_math3a_u01_sector_guides import reference_steps
from core.gencode.domain_matrix_adapter import convert_domain_matrix_to_question_payload

OPS = {
    2101369:"gothic_arch_area", 2101374:"minor_circle_segment",
    2101375:"reuleaux_triangle", 2101376:"major_circle_segment",
    2101377:"annular_sector", 2101378:"sector_minus_inscribed_square",
    2101379:"octagonal_circle_band",
}
FILL, EDGE, LABEL = "#b6d7f2", "#3576a6", "#182b43"


def _figure(s, g):
    im = Image.new("RGB",(530,350), "white")
    draw = ImageDraw.Draw(im)
    font = ImageFont.load_default(size=16)
    def px(xy):
        x,y=xy
        return 265+130*x, 181-130*y
    def point(c, r, a):
        return c[0]+r*cos(a),c[1]+r*sin(a)
    def arc(c,r,a,b):
        return [point(c,r,a+(b-a)*i/96) for i in range(97)]
    def line(points, color=LABEL):
        draw.line([px(p) for p in points],fill=color,width=3)
    def shade(points):
        draw.polygon([px(p) for p in points],fill=FILL)
        line([*points,points[0]],EDGE)
    def mark(p, name, dx=0,dy=0):
        x,y=px(p); draw.text((x+dx,y+dy),name,fill=LABEL,anchor="mm",font=font)
    o=(0,0)
    if s in (2101374,2101376):
        h=float(g["central_angle"] if s==2101374 else g["minor_central_angle"])/2
        middle=0 if s==2101374 else 3*pi/2
        a,b=middle-h,middle+h
        line(arc(o,1,0,2*pi))
        shade(arc(o,1,a,b) if s==2101374 else arc(o,1,b,a+2*pi))
        p,q=point(o,1,a),point(o,1,b)
        line([p,o,q]); mark(o,"O",-10,0)
        mark(p,"B" if s==2101374 else "A",0,15)
        mark(q,"A" if s==2101374 else "B",0,-15 if s==2101374 else 15)
    elif s==2101375:
        a,b,c=(0,0.73),(-.84,-.73),(.84,-.73)
        # Equilateral exactly: retain the left/right x chosen for the framing.
        a=(0,b[1]+.84*3**.5)
        shade(arc(c,1.68,2*pi/3,pi)+arc(a,1.68,4*pi/3,5*pi/3)+arc(b,1.68,0,pi/3))
        line([a,b,c,a]); mark(a,"A",0,-12); mark(b,"B",-12,6); mark(c,"C",12,6)
    elif s==2101377:
        u=float(g["inner_radius"]/g["outer_radius"])
        h=float(g["inner_arc_length"]/g["inner_radius"])/2
        line(arc(o,1,0,2*pi)); line(arc(o,u,0,2*pi))
        shade(arc(o,1,-h,h)+arc(o,u,h,-h))
        line([point(o,u,-h),o,point(o,u,h)])
        mark(o,"O",-11,0)
        for r,a,name,dx in ((u,-h,"A",-8),(u,h,"D",-8),(1,-h,"B",10),(1,h,"C",10)):
            mark(point(o,r,a),name,dx,11 if a<0 else -11)
    elif s==2101378:
        # Recenter sector; original 45 degree ray and square sides preserved.
        o=(-.6,-.55); r=1.48; edge=r/5**.5
        d=(o[0]+edge,o[1]); e=(o[0]+2*edge,o[1])
        f=(e[0],o[1]+edge); gg=(d[0],f[1])
        b=point(o,r,0); c=point(o,r,pi/4)
        shade([e,*arc(o,r,0,pi/4),gg,f,e])
        line([b,o,c]); line([d,e,f,gg,d])
        for pos,name,dy in ((o,"A",12),(b,"B",12),(c,"C",-12),(d,"D",12),(e,"E",12),(f,"F",-10),(gg,"G",-10)):
            mark(pos,name,0,dy)
    elif s==2101379:
        line(arc(o,1,0,2*pi))
        shade(arc(o,1,pi/2,3*pi/4)+arc(o,1,3*pi/2,7*pi/4))
        for i in range(8):
            angle=pi/2+i*pi/4
            mark(point(o,1.13,angle),f"A{i+1}")
    else:
        # Normalized r=1, scale-independent fixed geometry of Ex8 figure (b).
        d=float((2*g["radius"]-g["base_width"])/(2*g["radius"]))
        left,right=(-d,-.45),(d,-.45)
        apex=(0,-.45+(1-d*d)**.5)
        a=point(right,1,pi); b=point(left,1,0)
        angle=pi/4
        shade(arc(left,1,0,angle)+arc(right,1,pi-angle,pi))
        line([left,apex,right]); line([left,right])
        for pos,name,dy in ((left,"O1",12),(right,"O2",12),(apex,"C",-12),(a,"A",12),(b,"B",12)):
            mark(pos,name,0,dy)
    out=BytesIO()
    im.save(out,format="PNG")
    return "data:image/png;base64,"+base64.b64encode(out.getvalue()).decode("ascii")


def generate_candidate(source_id, *, seed):
    c=sector_variant(source_id,seed=seed)
    s,g=c.source_id,c.givens
    def tex(key):
        return rf"\({latex(g[key])}\)"
    if s==2101369:
        stem=(f"承例題 8 的尖拱構造：以 O₁、O₂ 為圓心、以同樣半徑 {tex('radius')} 作弧 BC、AC。"
              f"兩弧交於 C，與中心連線依圖分別交於 B、A，且 AB 長為 {tex('base_width')}。求圖 (b) 鋪色面積。")
        method="由中心距與半徑求兩圓心角；兩扇形面積和減去三角形 O₁O₂C。"
    elif s==2101374:
        stem=rf"圓 O 的半徑為 {tex('radius')}，\(\angle AOB=60^\circ\)，求圖中鋪色區域的周長與面積。"
        method="周長是小弧與弦的長度和；面積是小扇形減去三角形 AOB。"
    elif s==2101375:
        stem=(f"正三角形 ABC 的邊長為 {tex('equilateral_side')}。分別以 A、B、C 為圓心、以邊長為半徑畫對邊圓弧。"
              "求圖中鋪色區域的周長與面積。")
        method="周長為三段 60° 圓弧；面積為中央正三角形加上三個弓形。"
    elif s==2101376:
        stem=rf"圓形婚禮貼紙的圓心為 O，半徑為 {tex('radius_cm')} 公分，\(\angle AOB=120^\circ\)。求圖中貼紙的周長與面積。"
        method="鋪色區域是大弓形；周長用大弧加弦，面積用整圓減小弓形。"
    elif s==2101377:
        stem=(f"兩同心圓的半徑為 {tex('inner_radius')} 與 {tex('outer_radius')}，內弧 AD 長為 {tex('inner_arc_length')}。"
              "求圖中鋪色區域的周長與面積。")
        method="用內弧長除以內半徑求圓心角；周長含內外弧和兩段半徑差，面積為兩扇形差。"
    elif s==2101378:
        stem=rf"扇形圓心角 \(\angle A=45^\circ\)，半徑 AB 為 {tex('radius')}。DEFG 為圖示內接正方形，求鋪色區域的面積。"
        method="若正方形邊長 s，則 F 的水平、垂直位移分別為 2s、s。求出 s 後，扇形減正方形及左側直角三角形。"
    else:
        stem=(f"A₁ 至 A₈ 將圓周八等分，半徑為 {tex('radius')}。依圖連接 A₁A₆ 及 A₂A₅，求鋪色區域的周長與面積。")
        method="周長為兩條弦與兩段八分之一圓弧；面積為整圓減去兩個對應圓心角 135° 的小弓形。"
    guide = reference_steps(s)
    values={k:str(v) for k,v in c.answers.items()}
    op=OPS[s]
    matrix={"givens":{"question_text":stem},"answer":{"value":values,"canonical_form":values},
            "visual_spec":{},"distractors":[],"validation_facts":{"domain_operation":op},
            "explanation_steps":[method] + guide}
    q=convert_domain_matrix_to_question_payload(
        matrix,presentation_mode="short_answer",answer_type="multi_part",
        answer_schema_key="multi_part_scalar",domain_operation=op,problem_type_id=op,
        component_id=f"src_{s}",textbook_example_id=s,
    )
    labels={"perimeter":"周長","area":"面積"}
    for p in q["answer_contract"]["parts"]:
        p["label"]=p["display_label"]=labels[p["key"]]
    q["image_base64"]=_figure(s,g)
    q["reference_solution"]=[method,*[
        rf"{labels[k]}：\({latex(v)}\)" for k,v in c.answers.items()
    ] + guide]
    return q
