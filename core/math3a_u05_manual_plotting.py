"""Four exact U05 textbook drawing originals; no grading or answer on first render."""
from base64 import b64encode
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from math import log
from fractions import Fraction

from PIL import Image, ImageDraw

_PLOTS={
    2101491: ("例題1｜指數函數作圖",Fraction(2)),
    2101494: ("隨堂練習1｜指數函數作圖",Fraction(3)),
    2101492: ("例題2｜指數函數作圖",Fraction(1,2)),
    2101495: ("隨堂練習2｜指數函數作圖",Fraction(1,3)),
}
SKILL="gh_ExponentialFunctionsAndTheirGraphs"


def location_ids():
    return tuple(_PLOTS)


@lru_cache(maxsize=8)
def _draw_grid(base,solved):
    width,height=560,310
    x0,x1,y0,y1=-3,3,-.45,9.4
    left,right,top,bottom=34,width-27,16,height-23
    def xy(x,y):
        return (left+(x-x0)*(right-left)/(x1-x0),bottom-(y-y0)*(bottom-top)/(y1-y0))
    image=Image.new("RGB",(width,height),"white")
    draw=ImageDraw.Draw(image)
    for x in range(-3,4):
        draw.line([xy(x,y0),xy(x,y1)],fill="#e5e7eb")
        if x:
            xp,yp=xy(x,0)
            draw.text((xp-7,yp+5),str(x),fill="#475569")
    for y in range(10):
        draw.line([xy(x0,y),xy(x1,y)],fill="#e5e7eb")
        xp,yp=xy(0,y)
        draw.text((xp-15,yp-6),str(y),fill="#475569")
    draw.line([xy(x0,0),xy(x1,0)],fill="#1e293b",width=2)
    draw.line([xy(0,y0),xy(0,y1)],fill="#1e293b",width=2)
    xp,yp=xy(x1,0)
    draw.text((xp+6,yp-8),"x",fill="#1e293b")
    xp,yp=xy(0,y1)
    draw.text((xp+9,yp-4),"y",fill="#1e293b")
    if solved:
        limit=log(y1,float(base))
        lo,hi=(x0,min(x1,limit)) if base>1 else (max(x0,limit),x1)
        draw.line([xy(lo+(hi-lo)*i/180,float(base)**(lo+(hi-lo)*i/180)) for i in range(181)],
                  fill="#1d4ed8",width=3)
        for x,y in ((0,Fraction(1)),(1,base),(-1,1/base)):
            px,py=xy(x,y)
            draw.ellipse((px-3,py-3,px+3,py+3),fill="#1d4ed8")
    out=BytesIO()
    image.save(out,format="PNG")
    return "data:image/png;base64,"+b64encode(out.getvalue()).decode("ascii")


def _frac(n):
    if n.denominator==1:
        return str(n.numerator)
    return rf"\frac{{{n.numerator}}}{{{n.denominator}}}"


def entry_for_plot(row):
    if (getattr(row,"id",None) not in _PLOTS or getattr(row,"skill_id",None)!=SKILL
            or getattr(row,"source_curriculum",None)!="general"):
        return None
    from core.math3a_u05_candidate_runtime import manual_plot_pin

    pin=manual_plot_pin(row.id)
    if not pin or row.source_volume!=pin["volume"] or row.source_chapter!=pin["chapter"]:
        return None
    if (row.source_description!=pin["source_description"]
            or sha256(row.problem_text.encode("utf8")).hexdigest()!=pin["stem_sha256"]):
        return None
    label,base=_PLOTS[row.id]
    grow=base>1
    direction="遞增" if grow else "遞減"
    side="左" if grow else "右"
    return {"mode":"ungraded","skill_id":SKILL,"label":label,"answer_input_type":"manual_drawing",
            "u05_manual_plot":True,"verified_figure_only":True,
            "figure_media":[{"url":_draw_grid(base,False),"alt":"空白坐標格，作圖用"}],
            "practice_scaffold":["請先在空白坐標格上描點再連成平滑曲線。此題不自動評分。"],
            "reference_solution":[
                rf"把 \(x=-1,0,1\) 代入：可標出 \((-1,{_frac(1/base)}),(0,1),(1,{_frac(base)})\)。",
                rf"連成{direction}的平滑曲線，始終在 \(x\) 軸上方；向{side}延伸時越來越靠近 \(x\) 軸。",
            ],
            "reference_image":_draw_grid(base,True)}
