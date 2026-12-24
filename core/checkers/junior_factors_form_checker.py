"""Exact input representations for authored junior-high factors activities."""
from math import isqrt
import re
import unicodedata


def _normal(value):
    if not isinstance(value,str) or len(value)>512:
        return ""
    text=unicodedata.normalize("NFKC",value)
    for x in (r"\left",r"\right",r"\(",r"\)","$"):
        text=text.replace(x,"")
    text=text.replace(r"\times","*").replace(r"\cdot","*").replace("×","*")
    return "".join(text.split())


def _prime(n):
    return 2<=n<=10000 and all(n%d for d in range(2,isqrt(n)+1))


def _canonical_factorization(value):
    parts=_normal(value).split("*")
    result={}
    for part in parts:
        match=re.fullmatch(r"([1-9][0-9]{0,4})(?:\^(?:[{]([1-9][0-9]?)[}]|[(]([1-9][0-9]?)[)]|([1-9][0-9]?)))?",part)
        if not match:
            return None
        prime=int(match.group(1)); exp=int(next((v for v in match.groups()[1:] if v),"1"))
        if prime in result or not _prime(prime):
            return None
        result[prime]=exp
    return result


def _pairs(value):
    text=_normal(value).replace("、",",").replace("；",",").replace(";",",")
    if not text:return None
    pattern=r"[(]([1-9][0-9]*),([1-9][0-9]*)[)]|([1-9][0-9]*)[*]([1-9][0-9]*)"
    pairs=[]
    start=0
    for m in re.finditer(pattern,text):
        if text[start:m.start()]!=("," if pairs else ""):
            return None
        a,b=(int(x) for x in m.groups() if x)
        pairs.append(tuple(sorted((a,b))))
        start=m.end()
    return frozenset(pairs) if text[start:]=="" and pairs and len(set(pairs))==len(pairs) else None


def _ordered(value):
    text=_normal(value).replace("、",",")
    return tuple(map(int,text.split(","))) if re.fullmatch(r"[1-9][0-9]*(?:,[1-9][0-9]*)*",text) else None


def check_junior_factors_form(student, expected, form):
    if form=="canonical_prime_factorization":
        parser=_canonical_factorization
    elif form=="positive_factor_pairs":
        parser=_pairs
    elif form=="ascending_integer_list":
        parser=_ordered
    elif form=="fixed_four_digits":
        parser=lambda value: unicodedata.normalize("NFKC",value.strip()) if isinstance(value,str) and re.fullmatch(r"[0-9０-９]{4}",value.strip()) else None
    else:
        return False
    reference=parser(expected)
    return reference is not None and parser(student)==reference
