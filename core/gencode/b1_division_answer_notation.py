"""Source-scoped answer notation for B1 3-2; no equation meaning is discarded."""
import re

_REMAINDER = "vh_數學B1_RemainderTheorem"
_FACTOR = "vh_數學B1_FactorTheorem"
_RULES = {
    (_REMAINDER, "src_4627"): ("a","b"),
    **{(_REMAINDER,f"src_{i}"):("a","b") for i in (4644,4658,4669)},
    **{(_FACTOR,f"src_{i}"):("a","b") for i in (4647,4652,4662)},
    **{(_FACTOR,f"src_{i}"):("k",) for i in (4646,4651,4661)},
    (_REMAINDER, "src_4641"): ("function",),
    **{(_FACTOR,f"src_{i}"):("function",) for i in (4648,4653,4663)},
    **{(_REMAINDER,f"src_{i}"):("remainder",) for i in (4645,4659,4670)},
    **{(_REMAINDER,f"src_{i}"):("symbolic","symbolic") for i in (4638,4640,4664,4666)},
}
_WIDE = str.maketrans("ａｂｋｆｒｘｙＦ（ ）＝－＋", "abkfrxyF( )=-+")


def notation_for(skill_id, component_id, key):
    rules = _RULES.get((skill_id, component_id), ())
    match = re.fullmatch(r"part_([1-9]\d*)", key)
    idx = int(match[1])-1 if match else -1
    return rules[idx] if 0 <= idx < len(rules) else ""


def annotate_contract(ac, skill_id, component_id):
    if (skill_id, component_id) not in _RULES or not isinstance(ac.get("parts"),list):
        return ac
    out=dict(ac)
    out["parts"]=[]
    for part in ac["parts"]:
        if isinstance(part,dict):
            part=dict(part)
            notation=notation_for(skill_id,component_id,part.get("key",""))
            if notation:
                part["b1_32_notation"]=notation
                if notation in ("a","b","k"):
                    part["label"]=part["display_label"]=f"{notation} 之值"
        out["parts"].append(part)
    return out


def _outer_math(text):
    for start,end in (("$$","$$"),("\\(","\\)"),("\\[","\\]"),("$","$")):
        if text.startswith(start) and text.endswith(end) and len(text)>len(start)+len(end):
            return text[len(start):-len(end)].strip()
    return text


def clean_allowed_notation(value, label):
    """None means a leading assignment is not a permitted label for this field."""
    if not isinstance(value,str):
        return value
    text=_outer_math(value.strip()).translate(_WIDE)
    if "=" not in text:
        return text
    if text.count("=")!=1:
        return None
    lhs,rhs=text.split("=",1)
    lhs=re.sub(r"\s|\\(?:left|right)\b","",lhs)
    choices={"function":{"f(x)","y"},"remainder":{"r(x)","餘式"}}
    accepted=choices.get(label,{label} if label in ("a","b","k") else set())
    return rhs.strip() if lhs in accepted and rhs.strip() else None
