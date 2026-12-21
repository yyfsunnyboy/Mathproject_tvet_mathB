"""Exact U07 drawing originals, flat given artwork and separate solved references."""
from base64 import b64encode
from functools import lru_cache
from io import BytesIO
from math import log10

from PIL import Image, ImageDraw

SKILL = "gh_LogarithmicFunctionsAndTheirGraphs"
_PLOTS = {
    2101561: (1, -1, "\u4f8b\u984c1"),
    2101562: (1, 2, "\u4f8b\u984c2"),
    2101564: (None, 1, "\u96a8\u5802\u7df4\u7fd21"),
    2101566: (-1, -3, "\u96a8\u5802\u7df4\u7fd23"),
}


def location_ids():
    return tuple(_PLOTS)


def _png(data):
    return "data:image/png;base64," + b64encode(data).decode("ascii")


@lru_cache(maxsize=8)
def _grid(given, solved):
    image = Image.new("RGB", (560, 320), "white")
    draw = ImageDraw.Draw(image)
    x0,x1,y0,y1 = -1, 15, -4, 4
    left,right,top,bottom = 30, 530, 18, 298

    def xy(x,y):
        return (left+(x-x0)*(right-left)/(x1-x0), bottom-(y-y0)*(bottom-top)/(y1-y0))

    for x in range(0,16):
        draw.line([xy(x,y0),xy(x,y1)],fill="#e5e7eb")
        if x in {1,5,10,15}:
            xp,yp=xy(x,0)
            draw.text((xp-4,yp+4),str(x),fill="#475569")
    for y in range(-4,5):
        draw.line([xy(x0,y),xy(x1,y)],fill="#e5e7eb")
        if y:
            xp,yp=xy(0,y)
            draw.text((xp-20,yp-5),str(y),fill="#475569")
    draw.line([xy(x0,0),xy(x1,0)],fill="#1e293b",width=2)
    draw.line([xy(0,y0),xy(0,y1)],fill="#1e293b",width=2)
    draw.text((537,xy(0,0)[1]-7),"x",fill="#1e293b")
    draw.text((xy(0,0)[0]+6,4),"y",fill="#1e293b")

    def curve(coefficient,color):
        samples=[10**(-4 + (log10(x1)+4)*i/300) for i in range(301)]
        visible=[xy(x,coefficient*log10(x)) for x in samples if y0 <= coefficient*log10(x) <= y1]
        draw.line(visible,fill=color,width=3)
        # Coordinate checkpoints are useful only in the explicit reference,
        # except a marker which belongs to the already-given baseline.
        for x,y in ((1,0),(10,coefficient)):
            xp,yp=xy(x,y)
            draw.ellipse((xp-3,yp-3,xp+3,yp+3),fill=color)

    if given is not None:
        curve(given,"#64748b")
        draw.text((340,21),"Given: y = " + ("-" if given<0 else "") + "log x",fill="#475569")
    if solved is not None:
        curve(solved,"#1d4ed8")
        factor="" if solved==1 else "-" if solved==-1 else str(solved)
        draw.text((340,38),"y = "+factor+"log x",fill="#1d4ed8")
    out=BytesIO()
    image.save(out,format="PNG")
    return _png(out.getvalue())


def entry_for_plot(row):
    from core.math3a_u07_candidate_runtime import manual_plot_pin
    from core.domain.promoted.math3a_u07_logarithmic_functions.domain import _figure_loader, _resolve_source

    sid=getattr(row,"id",None)
    if sid not in _PLOTS or getattr(row,"skill_id",None)!=SKILL or not manual_plot_pin(sid):
        return None
    try:
        _,pin,_,assets=_resolve_source(sid)
        given,solved,label=_PLOTS[sid]
        if sid==2101566:
            if len(pin["figure_sha256"])!=1:
                return None
            initial=_png(_figure_loader(pin,assets)(sid,0,pin["figure_sha256"][0]))
        else:
            if pin["figure_sha256"]:
                return None
            initial=_grid(given,None)
    except (TypeError,ValueError,LookupError,OSError):
        return None
    return {
        "mode":"ungraded", "skill_id":SKILL,
        "label":label+" \u4f5c\u5716", "answer_input_type":"manual_drawing",
        "u07_manual_plot":True, "verified_figure_only":True,
        "figure_media":[{"url":initial,"alt":"\u984c\u76ee\u7d66\u7684\u5ea7\u6a19\u683c\uff0c\u53ef\u76f4\u63a5\u4f5c\u5716"}],
        "practice_scaffold":["\u5148\u5728\u5ea7\u6a19\u683c\u4e0a\u6a19\u9ede\uff0c\u518d\u9023\u6210\u66f2\u7dda\u3002\u9019\u984c\u4e0d\u81ea\u52d5\u8a55\u5206\u3002"],
        "reference_solution":[
            f"\u5148\u7528 \\(x=1,10\\) \u627e\u5230\u66f2\u7dda\u4e0a\u7684\u5169\u500b\u9ede\uff1a\\((1,0),(10,{solved})\\)\u3002",
            "\u66f2\u7dda\u53ea\u5728 \\(x>0\\)\uff0c\\(x=0\\)\u662f\u5782\u76f4\u6f38\u8fd1\u7dda\u3002",
        ],
        "reference_image":_grid(given,solved),
    }
