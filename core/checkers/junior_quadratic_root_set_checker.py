"""Exact real quadratic root sets, including unordered, shifted ±, and no solution."""
import re
from core.checkers.math_input_normalization import latex_to_plain

def check_quadratic_root_set(student,expected):
    from core.junior_kangxuan_2up_42_candidate import parse_root_set,ParseError
    def normalize(value):
        text=latex_to_plain(re.sub(r"\\(?:pm|mp)(?![A-Za-z])", "±", str(value))).strip().replace("和",",").replace("∓","±").replace("+-","±").replace("-+","±")
        if text in ("無解","无解","無實數解","沒有實數解","∅","無實數根","沒有實數根","無實根"):return "無解"
        if not text or len(text)>160 or len(re.findall(r"\d+",text))>16:return None
        if not re.fullmatch(r"[\d\s.,;；、+\-*/()=xX√±sSqrtROOT或or]+",text):return None
        if any(len(n)>8 for n in re.findall(r"\d+",text)):return None
        # Avoid expensive, excessively large radical computations.
        if text.count("√")+text.lower().count("sqrt")>4 or text.count("(")>12:return None
        if re.search(r"[,;；、]\s*(?:[,;；、]|$)",text):return None
        return text
    try:
        s,e=normalize(student),normalize(expected)
        return s is not None and e is not None and parse_root_set(s)==parse_root_set(e)
    except (ValueError,TypeError,ZeroDivisionError,OverflowError,RecursionError,IndexError,ParseError):
        return False
