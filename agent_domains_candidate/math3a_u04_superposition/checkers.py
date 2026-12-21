"""Candidate-local exact grading; no browser, database, or production registry."""
from __future__ import annotations

import re
from unicodedata import normalize

from sympy import pi, simplify
from core.checkers.math_input_normalization import latex_to_plain
from core.domain.promoted.math3a_u03_angle_formulas.candidates import checkers as exact
from .domain import coefficients


def _angle(value):
    s = re.sub(r"^x\s*=\s*", "", str(value).strip()).replace("−","-")
    if re.search(r"(?:°|度)$",s):
        return simplify(exact.parse_expr(s[:-1])*pi/180)
    return exact.parse_expr(s)


def _math_eq(value, expected, kind):
    if kind == "exact_radian":
        return simplify(_angle(value)-exact.parse_expr(expected)) == 0
    if kind == "exact_radian_set":
        got=exact._set_items(value)
        want=list(expected)
        if len(got)!=len(want):
            return False
        seen=[]
        for item in got:
            n=_angle(item)
            if any(simplify(n-m)==0 for m in seen):
                return False
            seen.append(n)
        return all(any(simplify(n-exact.parse_expr(w))==0 for n in seen) for w in want)
    if kind == "single_choice":
        return normalize("NFKC",str(value)).strip().upper()==expected
    if kind == "multi_choice":
        return sorted(x.strip().upper() for x in exact._set_items(value)) == sorted(expected)
    if kind == "sine_form":
        # A single sine term must remain: an equivalent uncombined sum is not the asked form.
        flat=latex_to_plain(str(value)).replace("−","-").replace("\\sin","sin")
        flat=re.sub(r"\s+","",flat)
        m=re.fullmatch(r"(?:y=)?(.*?)\*?sin\((.+)\)",flat)
        if not m:
            return False
        amp=exact.parse_expr({"":"1","-":"-1","+":"1"}.get(m[1],m[1]))
        arg=exact.parse_expr(m[2].replace("x","theta"))
        angle=arg.subs(exact.THETA,0)
        slope=simplify((arg-angle).coeff(exact.THETA))
        if (amp.free_symbols or amp.is_real is not True or angle.is_real is not True
                or slope not in {-1,1} or simplify(arg-angle-slope*exact.THETA)!=0):
            return False
        if slope==-1:
            amp,angle=-amp,-angle
        if amp < 0:
            amp,angle=-amp,angle+pi
        a,b=coefficients(amp,angle)
        return simplify(a-exact.parse_expr(expected[0]))==0 and simplify(b-exact.parse_expr(expected[1]))==0
    if kind == "trig_linear":
        translate=lambda x: str(x).strip().replace("−","-").replace("x","theta")
        return exact.check_scalar(translate(value),translate(expected))
    return exact.check_scalar(str(value).replace("−","-"),expected)


def grade_details(payload, submitted):
    parts=payload["answer_contract"]["parts"]
    if len(parts)==1 and not isinstance(submitted,dict):
        submitted={parts[0]["key"]:submitted}
    if not isinstance(submitted,dict) or len(str(submitted))>1500:
        return False,[]
    verdicts=[]
    for part in parts:
        key=part["key"]
        value=submitted.get(key)
        reason="incorrect"
        if value is None or (isinstance(value,str) and not value.strip()) or value in ([], ()):
            reason="missing_part"
        else:
            try:
                if _math_eq(value,payload["answer"][key],part["checker"]):
                    reason="correct"
            except (ArithmeticError,ValueError,TypeError,KeyError,SyntaxError):
                pass
        verdicts.append({"key":key,"label":part["label"],"correct":reason=="correct","reason":reason})
    return (set(submitted)=={part["key"] for part in parts} and all(v["correct"] for v in verdicts)),verdicts


def grade(payload, submitted):
    return grade_details(payload,submitted)[0]
