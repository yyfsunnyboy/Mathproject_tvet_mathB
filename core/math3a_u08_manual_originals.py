"""Four hash-bound vector originals declaring their proof/drawing ungraded."""
from base64 import b64encode
from functools import lru_cache
from io import BytesIO

from PIL import Image, ImageDraw

_SKILLS = {
    2101605: "gh_VectorAdditionAndSubtraction",
    2101613: "gh_ScalarMultiplicationOfVectors",
    2101617: "gh_LinearCombinationOfVectors",
    2101633: "gh_VectorSectionFormula",
}
_DRAWING = {2101605,2101617}


def skill_for_original(sid):
    return _SKILLS.get(sid)


def location_ids():
    return tuple(_SKILLS)


def _png(raw):
    return "data:image/png;base64,"+b64encode(raw).decode("ascii")


@lru_cache(maxsize=2)
def _example11_grid(solved=False):
    image=Image.new("RGB",(560,310),"white")
    draw=ImageDraw.Draw(image)
    origin=(90,228)
    step=61
    def xy(x,y):
        return origin[0]+step*x,origin[1]-step*y
    for value in range(-1,8):
        x,_=xy(value,0)
        draw.line((x,13,x,282),fill="#dbe2ea")
        if value!=0:
            draw.text((x-4,235),str(value),fill="#475569")
    for value in range(-1,4):
        _,y=xy(0,value)
        if y>13 and y<307:
            draw.line((20,y,538,y),fill="#dbe2ea")
            if value!=0:
                draw.text((70,y-5),str(value),fill="#475569")
    draw.line((20,228,537,228),fill="#1e293b",width=2)
    draw.line((90,279,90,24),fill="#1e293b",width=2)
    draw.text((539,214),"x",fill="#1e293b")
    draw.text((100,18),"y",fill="#1e293b")
    if solved:
        draw.polygon([xy(0,0),xy(3,0),xy(4,2),xy(1,2)],fill="#dbeafe")
        draw.line([xy(0,0),xy(3,0),xy(4,2),xy(1,2),xy(0,0)],fill="#2563eb",width=3)
        for x,y in ((0,0),(3,0),(4,2),(1,2)):
            px,py=xy(x,y)
            draw.ellipse((px-3,py-3,px+3,py+3),fill="#1e40af")
            draw.text((px+6,py-11),f"({x},{y})",fill="#1e40af")
    out=BytesIO()
    image.save(out,format="PNG")
    return _png(out.getvalue())


_REFERENCE={
    2101605:[
        "\u4ee5\u683c\u9ede\u5411\u53f3\u7684\u4e00\u683c\u4f5c\u70ba \\(u\\)\uff0c\u5411\u53f3\u4e0a\u7684\u4e00\u683c\u4f5c\u70ba \\(v\\)\u3002",
        "\\(a=3u,\\ b=2v,\\ c=-u-v\\)\uff1b\u7531 A \u51fa\u767c\u5206\u5225\u756b\u51fa \\(3u+2v\\) \u8207 \\(2u-v\\)\u3002",
    ],
    2101613:[
        "\u56e0 D\u3001E \u5206\u5225\u70ba AB\u3001AC \u7684\u4e2d\u9ede\uff0c\\(\\overrightarrow{DA}=\\tfrac12\\overrightarrow{BA}\\)\uff0c\\(\\overrightarrow{AE}=\\tfrac12\\overrightarrow{AC}\\)\u3002",
        "\\(\\overrightarrow{DE}=\\overrightarrow{DA}+\\overrightarrow{AE}=\\tfrac12(\\overrightarrow{BA}+\\overrightarrow{AC})=\\tfrac12\\overrightarrow{BC}\\)\u3002",
    ],
    2101617:[
        "\u9ede\u662f \\((4,2)\\)\uff1b\u7dda\u6bb5\u7531 \\((3,0)\\) \u9023\u5230 \\((4,2)\\)\u3002",
        "\u5c01\u9589\u5e73\u884c\u56db\u908a\u5f62\u7684\u9802\u9ede\u4e3a \\((0,0),(3,0),(4,2),(1,2)\\)\u3002",
    ],
    2101633:[
        "\u7528\u4efb\u4e00\u539f\u9ede O \u8868\u793a\u5411\u91cf\uff1a\\(\\overrightarrow{GA}=\\overrightarrow{OA}-\\overrightarrow{OG}\\)\uff0c\u53e6\u5169\u9805\u540c\u7406\u3002",
        "\u52a0\u8d77\u4f86\u662f \\(\\overrightarrow{OA}+\\overrightarrow{OB}+\\overrightarrow{OC}-3\\overrightarrow{OG}\\)\uff1b\u6309\u91cd\u5fc3\u516c\u5f0f\uff0c\u9019\u7b49\u65bc\u96f6\u5411\u91cf\u3002",
    ],
}


def entry_for_original(row):
    from core.math3a_u08_candidate_runtime import manual_plot_pin
    from core.domain.promoted.math3a_u08_plane_vectors.domain import _figure_loader,_resolve_source

    sid=getattr(row,"id",None)
    skill=skill_for_original(sid)
    if not skill or getattr(row,"skill_id",None)!=skill or not manual_plot_pin(sid):
        return None
    try:
        _,pin,_,assets=_resolve_source(sid)
        digests=pin["figure_sha256"]
        if sid==2101605:
            if len(digests)!=1:
                return None
            given=_png(_figure_loader(pin,assets)(sid,0,digests[0]))
        else:
            if digests:
                return None
            given=_example11_grid() if sid==2101617 else None
    except (OSError,ValueError,LookupError,TypeError):
        return None
    title=pin["source_label"]+(" \u4f5c\u5716" if sid in _DRAWING else " \u8b49\u660e")
    result={
        "mode":"ungraded","skill_id":skill,"label":title,
        "answer_input_type":"manual_drawing","u08_manual_original":True,
        "u08_manual_plot":sid in _DRAWING,
        "practice_scaffold":["\u8acb\u5728\u624b\u5beb\u5340\u5b8c\u6210\u9019\u984c\uff0c\u518d\u81ea\u5df1\u5c0d\u7167\u53c3\u8003\u89e3\u6cd5\u3002\u9019\u984c\u4e0d\u81ea\u52d5\u8a55\u5206\u3002"],
        "reference_solution":list(_REFERENCE[sid]),
    }
    if given:
        result.update(verified_figure_only=True,figure_media=[{"url":given,"alt":"\u4f5c\u5716\u5de5\u4f5c\u5340"}])
    if sid==2101617:
        result["reference_image"]=_example11_grid(True)
    return result
