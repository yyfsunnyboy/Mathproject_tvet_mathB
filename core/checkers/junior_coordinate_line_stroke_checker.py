"""Deterministic grading of the existing junior coordinate canvas line strokes.

No language model, background grid, expected answer leakage, or browser claim of
correctness. Convert the actual transparent ink pixels to the trusted coordinate
system and check both distance from the expected line and continuous extent.
"""
from __future__ import annotations
import base64,io,math,statistics
from PIL import Image


def grade_line_strokes(stroke_data_url, spec):
    if not isinstance(stroke_data_url,str) or not stroke_data_url.startswith("data:image/png;base64,") or len(stroke_data_url)>3_000_000:
        return False
    try:
        arr=spec["axis_range"]; x0,x1,y0,y1=(float(arr[k]) for k in ("x_min","x_max","y_min","y_max"))
        p,q=spec["expected_line"]["points"]
        px,py=map(float,p); qx,qy=map(float,q);dx,dy=qx-px,qy-py;length=math.hypot(dx,dy)
        if not all(map(math.isfinite,(x0,x1,y0,y1,px,py,qx,qy))) or not (x0<x1 and y0<y1 and length>0):return False
        raw=base64.b64decode(stroke_data_url.split(',',1)[1],validate=True)
        with Image.open(io.BytesIO(raw)) as im:
            if im.format!="PNG" or not (40<=im.width<=2048 and 40<=im.height<=2048) or im.mode!="RGBA":return False
            # The existing independent part canvas produces a transparent RGBA ink layer.
            # Downsample high-DPI to its CSS size; never inspect or score the background grid.
            im=im.resize((300,260),Image.Resampling.LANCZOS)
            ink=im.getchannel("A");pixels=ink.tobytes()
        pts=[(x0+(i%300+0.5)*(x1-x0)/300,y1-(i//300+0.5)*(y1-y0)/260) for i,a in enumerate(pixels) if a>=96]
        if len(pts)<25 or len(pts)>12000:return False
        along=[((x-px)*dx+(y-py)*dy)/length for x,y in pts]
        distance=sorted(abs((x-px)*dy-(y-py)*dx)/length for x,y in pts)
        # The median prevents another nearby mathematical line from earning credit,
        # while the 90th percentile allows ordinary hand jitter and ink thickness.
        if statistics.median(distance)>0.20 or distance[int(.90*(len(distance)-1))]>0.36:return False
        a=sorted(along);lo=a[int(.02*(len(a)-1))];hi=a[int(.98*(len(a)-1))];span=hi-lo
        if span<max(1.5,.45*length):return False
        # Two isolated dots or a disjoint sequence must not count as a drawn line.
        bins={min(19,max(0,int((t-lo)/span*20))) for t in along if lo<=t<=hi}
        return len(bins)>=17
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,OSError,Image.DecompressionBombError):
        return False
