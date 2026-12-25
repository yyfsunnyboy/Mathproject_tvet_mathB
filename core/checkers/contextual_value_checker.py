"""Exact contextual answer: a positive age, month/day, or impossibility.

Used only for explicit multi-part contextual contracts. Never infer an expected
answer from the learner's text or accept a numeric value for an impossible case.
"""
import re
from core.checkers.math_input_normalization import latex_to_plain,parse_exact_number

_NO_SOLUTION={"無解","此題無解","沒有解","無合理解","不可能","不存在","∅"}


def _parse(value,kind):
    raw=latex_to_plain(value).strip()
    if raw in _NO_SOLUTION:return "無解"
    if kind=="age":
        number=parse_exact_number(re.sub(r"\s*歲$","",raw))
        return number if number is not None and number.denominator==1 and number>0 else None
    if kind=="date":
        match=re.fullmatch(r"(\d{1,2})\s*月\s*(\d{1,2})\s*(?:日|號)",raw)
        if not match:match=re.fullmatch(r"(\d{1,2})\s*/\s*(\d{1,2})",raw)
        if not match:return None
        month,day=map(int,match.groups())
        days=(31,29,31,30,31,30,31,31,30,31,30,31)
        return (month,day) if 1<=month<=12 and 1<=day<=days[month-1] else None
    return None


def check_contextual_value_answer(student,expected,*,kind):
    a,b=_parse(student,kind),_parse(expected,kind)
    return bool(a is not None and b is not None and a==b)
