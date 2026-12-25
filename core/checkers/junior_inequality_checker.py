"""Exact scoped junior inequality checker, using audited Fraction-only parser."""
from __future__ import annotations
import re
from core.checkers.math_input_normalization import latex_to_plain, parse_exact_number

def _normalize(s):
    raw=latex_to_plain(s)
    if not isinstance(raw,str) or not 1<=len(raw)<=160:raise ValueError("length")
    raw=raw.replace("≤","<=").replace("≥",">=").replace("≦","<=").replace("≧",">=")
    pieces=re.split(r"(<=|>=|<|>)",raw)
    for i in range(0,len(pieces),2):
        x=pieces[i].strip(); number=parse_exact_number(x,allow_repeating=False)
        if number is not None:pieces[i]=str(number)
        elif re.search(r"\d\s+\d",x):raise ValueError("ambiguous spacing")
    return "".join(pieces)

def check_junior_inequality(student,expected,form,variable="x"):
    from core.junior_kangxuan_1down_41_candidate import check_inequality,check_expr
    try:
        if not isinstance(student,str) or not isinstance(expected,str):return False
        if form=="symbol":
            return _normalize(student)==_normalize(expected) and _normalize(expected) in ("<",">","<=",">=")
        if not isinstance(variable,str) or not re.fullmatch("[a-z]",variable):return False
        if form=="linear_expr":return check_expr(_normalize(student),_normalize(expected),variable)
        if form not in ("solution","setup","chain"):return False
        return check_inequality(_normalize(student),_normalize(expected),variable,form)
    except (ValueError,TypeError,OverflowError,ZeroDivisionError,RecursionError):return False
