"""Trusted bridge from MathB independent ink canvas to Duet's offline grader."""
from __future__ import annotations
import base64, io, math
from fractions import Fraction
from PIL import Image
from core.checkers.junior_duet_numberline import NumberLineSpec, GraderConfig, Interval, INF, grade
from core.checkers.math_input_normalization import parse_exact_number

WIDTH,HEIGHT=300,170
AXIS_Y,X0,X1=110,22,278

def _interval(raw):
    if not isinstance(raw,dict) or set(raw)!={"lower","upper","lower_closed","upper_closed"}:
        raise ValueError("interval shape")
    if type(raw["lower_closed"]) is not bool or type(raw["upper_closed"]) is not bool:
        raise ValueError("interval marker")
    def value(x, fallback):
        if x is None:return fallback
        if isinstance(x,bool) or not isinstance(x,(str,int,float)) or len(str(x))>40:raise ValueError("number")
        n=parse_exact_number(str(x),allow_repeating=False)
        if n is None or abs(n)>1000:raise ValueError("number")
        return n
    return Interval(value(raw["lower"],-INF),value(raw["upper"],INF),raw["lower_closed"],raw["upper_closed"])

def grade_exact_numberline(submission,expected_spec):
    """Exact structured marker placement (for precise fractional endpoints on phones).
    The UI draws the actual selected marker and direction, not the answer.
    """
    try:
        if not isinstance(submission,dict) or set(submission)!={"segments"}:return False
        actual=submission["segments"]; expected=expected_spec["segments"]
        if not isinstance(actual,list) or not isinstance(expected,list) or len(actual)!=len(expected) or not 1<=len(actual)<=2:return False
        return sorted((_interval(x) for x in actual),key=lambda x:x.lo)==sorted((_interval(x) for x in expected),key=lambda x:x.lo)
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OverflowError):return False

def grade_numberline_ink(stroke_data_url,expected_spec):
    """Use only transparent student ink, with geometry fixed by trusted server spec."""
    try:
        if not isinstance(stroke_data_url,str) or not stroke_data_url.startswith("data:image/png;base64,") or len(stroke_data_url)>3_000_000:return False
        expected=[_interval(x) for x in expected_spec["segments"]]
        view=expected_spec["axis_range"]
        vmin,vmax,step=map(float,(view["min"],view["max"],view["tick_step"]))
        if not all(map(math.isfinite,(vmin,vmax,step))) or not -20<=vmin<vmax<=20 or not 0.25<=step<=2:return False
        # A freehand pixel cannot reliably distinguish close fractions on small screens.
        # For those cases the student uses the exact interactive endpoint placer instead.
        if any(isinstance(n,Fraction) and n.denominator>2 for i in expected for n in (i.lo,i.hi)):return False
        decoded=base64.b64decode(stroke_data_url.split(",",1)[1],validate=True)
        with Image.open(io.BytesIO(decoded)) as im:
            if im.format!="PNG" or im.mode!="RGBA" or not (40<=im.width<=2048 and 40<=im.height<=2048):return False
            if abs(im.width/im.height-WIDTH/HEIGHT)>0.035:return False
            alpha=im.resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS).getchannel("A").point(lambda n:255 if n>=96 else 0)
        spec=NumberLineSpec(WIDTH,HEIGHT,AXIS_Y,X0,X1,vmin,vmax,step,3.5,80,4,20,1)
        result=grade(expected,spec=spec,mask=alpha,config=GraderConfig(pos_tol_units=.25,pos_tol_min_px=3,pos_tol_max_px=6))
        return bool(result.correct)
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,OverflowError,OSError,Image.DecompressionBombError):return False
