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


# Exact source and field allowlist: quotient/polynomial fields never run here.
_SYNTHETIC = "vh_數學B1_PolynomialSyntheticDivision"
_NUMERIC = {
    **{(_SYNTHETIC, f"src_{i}"): {"part_2", "part_4"} for i in (4616, 4626, 4637)},
    **{(_REMAINDER, f"src_{i}"): {"part_1", "part_2"} for i in (4639, 4642, 4643, 4665)},
    **{(_REMAINDER, f"src_{i}"): {"part_1"} for i in (4657, 4668)},
    **{(_REMAINDER, f"src_{i}"): {"part_1"} for i in (4649, 4654, 4656, 4667)},
    **{(_REMAINDER, f"src_{i}"): {"part_1", "part_2"} for i in (4627, 4644, 4658, 4669)},
    **{(_FACTOR, f"src_{i}"): {"part_1"} for i in (4646, 4651, 4661)},
    **{(_FACTOR, f"src_{i}"): {"part_1", "part_2"} for i in (4647, 4652, 4662)},
    (_REMAINDER, "src_4641"): {"part_2"},
}
_EVAL = {
    (_REMAINDER, "src_4641", "part_2"),
    *((_REMAINDER, f"src_{i}", "part_1") for i in (4643, 4657, 4668)),
}


def _numeric_text(value):
    from unicodedata import normalize

    text = str(value).strip()
    if len(text) > 160:
        raise ValueError("length")
    text = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]+", lambda m: "^" + m[0].translate(
        str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")), text)
    text = normalize("NFKC", _outer_math(text)).translate(str.maketrans("−×÷·", "-*/*"))
    text = re.sub(r"\\(?:left|right)\b", "", text)
    return re.sub(r"\\(?:cdot|times|div)\b", lambda m: "/" if m[0] == r"\div" else "*", text)


def _exact(text):
    """Small, bounded rational-arithmetic grammar; no Python/SymPy expression parser."""
    from fractions import Fraction

    def bounded(value):
        if max(value.numerator.bit_length(), value.denominator.bit_length()) > 256:
            raise ValueError("magnitude")
        return value

    pattern = re.compile(r"\s*(\\(?:dfrac|tfrac|frac)|(?:[0-9]{1,12}(?:\.[0-9]{0,12})?|\.[0-9]{1,12})(?:[eE][+-]?[0-9]{1,2})?|[()+*/^{}-])")
    tokens = []
    text = text.strip()
    while text:
        match = pattern.match(text)
        if not match or len(tokens) >= 48:
            raise ValueError("token")
        tokens.append(match[1])
        text = text[match.end():]
    tokens.append("")
    i = 0

    def take(token=None):
        nonlocal i
        val = tokens[i]
        if not val or (token is not None and val != token):
            raise ValueError("syntax")
        i += 1
        return val

    def atom():
        val = take()
        if val == "(":
            result = expr()
            take(")")
        elif val.startswith("\\"):
            take("{")
            num = expr()
            take("}")
            take("{")
            result = num / expr()
            take("}")
        elif val[0].isdigit() or val[0] == ".":
            if "e" in val.lower() and abs(int(val.lower().split("e")[1])) > 12:
                raise ValueError("decimal exponent")
            result = Fraction(val)
        else:
            raise ValueError("atom")
        return bounded(result)

    def signed():
        if tokens[i] in ("+", "-"):
            sign = take()
            result = signed()
            return -result if sign == "-" else result
        base = atom()
        if tokens[i] == "^":
            take("^")
            braced = tokens[i] == "{"
            if braced:
                take("{")
            sign = -1 if tokens[i] == "-" and take("-") else 1
            exponent = take()
            if not exponent.isdecimal() or int(exponent) > 12:
                raise ValueError("power")
            if braced:
                take("}")
            if not base and int(exponent) == 0:
                raise ValueError("undefined power")
            return bounded(base ** (sign * int(exponent)))
        return base

    def term():
        val = signed()
        while tokens[i] in ("*", "/"):
            op = take()
            arg = signed()
            val = bounded(val * arg if op == "*" else val / arg)
        return val

    def expr():
        val = term()
        while tokens[i] in ("+", "-"):
            op = take()
            arg = term()
            val = bounded(val + arg if op == "+" else val - arg)
        return val

    value = expr()
    if tokens[i]:
        raise ValueError("trailing input")
    return value


def is_scoped_numeric_field(skill_id, component_id, key):
    return key in _NUMERIC.get((skill_id, component_id), ())


def grade_scoped_numeric(student, expected, payload, key, checker):
    if (checker not in {"integer_checker", "numeric_checker", "rational_checker", "fraction_checker"}
            or not is_scoped_numeric_field(payload.get("skill_id"), payload.get("component_id"), key)):
        return None
    try:
        entered = _numeric_text(student)
        if "=" in entered:
            notation = notation_for(payload.get("skill_id"), payload.get("component_id"), key)
            if notation in {"a", "b", "k"}:
                cleaned = clean_allowed_notation(entered, notation)
                return cleaned is not None and _exact(cleaned) == _exact(_numeric_text(expected))
            lhs, rhs = entered.split("=", 1)
            spec = (payload.get("skill_id"), payload.get("component_id"), key)
            if spec not in _EVAL:
                return False
            # Use the persisted question actually issued, never a client field or
            # the static source example. Exactly one numeric f(c) target is expected.
            stem = payload.get("question_text") or ""
            targets = re.findall(r"f\(\s*(-?[0-9]{1,5})\s*\)", stem)
            lhs = re.fullmatch(r"\s*f\s*\(\s*([+-]?[0-9]{1,5})\s*\)\s*", lhs, re.I)
            if not lhs or len(set(targets)) != 1 or int(lhs[1]) != int(targets[0]):
                return False
            entered = rhs
        return _exact(entered) == _exact(_numeric_text(expected))
    except (ValueError, ZeroDivisionError, OverflowError):
        return False
