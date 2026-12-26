"""Exact ordered single-variable polynomial notation; no expression evaluation."""
from fractions import Fraction
import re
from core.checkers.math_input_normalization import latex_to_plain, parse_exact_number


def _terms(value):
    raw=latex_to_plain(value)
    if re.search(r"\d\s+\d",raw):return None
    raw=re.sub(r"\s+","",raw).replace("{","(").replace("}",")")
    if not raw or len(raw)>200 or not re.fullmatch(r"[0-9x+\-*/^().]+",raw):return None
    # Split only at top-level signed terms, not within a fraction or power.
    terms=[];depth=0;start=0
    for i,ch in enumerate(raw):
        if ch=="(":depth+=1
        elif ch==")":depth-=1
        elif ch in "+-" and depth==0 and i>start:
            if raw[i-1] in "*/^+-":return None
            terms.append(raw[start:i]);start=i
        if depth<0:return None
    if depth:return None
    terms.append(raw[start:])
    out=[]
    for t in terms:
        if "x" not in t:
            coef=parse_exact_number(t,allow_repeating=False);power=0
        else:
            m=re.fullmatch(r"(.*?)x(?:\^(?:\((\d+)\)|(\d+)))?(?:/(.+))?",t)
            if not m:return None
            prefix,paren,plain,den=m.groups()
            power=int(paren or plain or "1")
            if not 1<=power<=20:return None
            prefix=prefix.removesuffix("*")
            coef=Fraction(1) if prefix in ("","+") else Fraction(-1) if prefix=="-" else parse_exact_number(prefix,allow_repeating=False)
            if den is not None:
                divisor=parse_exact_number(den,allow_repeating=False)
                if coef is None or not divisor:return None
                coef/=divisor
        if coef is None or (coef==0 and len(terms)>1):return None
        out.append((power,coef))
    return out


def check_ordered_polynomial(student,expected,ascending):
    try:
        actual,target=_terms(student),_terms(expected)
        if not actual or not target:return False
        powers=[p for p,_ in actual]
        if len(set(powers))!=len(powers):return False
        if powers!=sorted(powers,reverse=not ascending):return False
        return dict(actual)==dict(target)
    except (ValueError,TypeError,ZeroDivisionError,OverflowError):
        return False
