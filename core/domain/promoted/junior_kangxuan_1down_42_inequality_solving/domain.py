# -*- coding: utf-8 -*-
"""MathB Gencode V3 candidate: 康軒 數學1下 4-2 解一元一次不等式.

Pure stdlib (fractions / random).  No textbook wording, no source figure.

HOST SUPPORT NOTES (nothing below is assumed to exist in the host):
* Part checker names (inequality_expression_checker, inequality_symbol_checker,
  numeric_equivalence_checker) are PROPOSED names.  Only multi_part_answer_checker /
  choice_label_checker (required_form junior_option_label_set) come from the brief.
  ``reference_grade`` here is a local reference grader for the tests, not the host's.
* number_line_canvas parts are NOT auto-graded (checker "reference_only_no_autograde");
  exact endpoint / open-closed / direction / range are in ``reference_drawings``.
* Written reasons are reference-only (not scored).
"""
import copy
import random
import re
import unicodedata
from fractions import Fraction
from math import gcd

DOMAIN_KEY = "junior_high.kangxuan_1down_42_inequality_solving"
S_PROP = "jh_數學1下_PropertiesOfInequalities"
S_WORD = "jh_數學1下_WordProblems"
_PREFIX = "junior_high_math_jh_1_down_4-2_"

_OBJ, _REF, _MIX = "objective", "reference_only", "mixed_objective_reference"
P, W = S_PROP, S_WORD
# order: (anchor suffix, skill, stage, assessment_position, grading)
_META = {
    1: ("in_class_practice_001_001", P, "basic", None, _OBJ),
    2: ("in_class_practice_002_002", P, "basic", None, _OBJ),
    3: ("in_class_practice_003_003", P, "advanced", None, _OBJ),
    4: ("example_001_004", P, "basic", None, _OBJ),
    5: ("in_class_practice_004_005", P, "advanced", None, _OBJ),
    6: ("example_002_006", P, "basic", None, _OBJ),
    7: ("in_class_practice_005_007", P, "advanced", None, _OBJ),
    8: ("example_003_008", P, "basic", None, _OBJ),
    9: ("in_class_practice_006_009", P, "advanced", None, _OBJ),
    10: ("example_004_010", P, "basic", None, _OBJ),
    11: ("in_class_practice_007_011", P, "advanced", None, _OBJ),
    12: ("example_005_012", P, "basic", None, _OBJ),
    13: ("in_class_practice_008_013", P, "advanced", None, _OBJ),
    14: ("example_006_014", P, "basic", None, _MIX),
    15: ("in_class_practice_009_015", P, "advanced", None, _MIX),
    16: ("example_007_016", W, "basic", None, _OBJ),
    17: ("in_class_practice_010_017", W, "advanced", None, _OBJ),
    18: ("example_008_018", W, "basic", None, _OBJ),
    19: ("in_class_practice_011_019", W, "advanced", None, _OBJ),
    20: ("example_009_020", W, "basic", None, _OBJ),
    21: ("in_class_practice_012_021", W, "advanced", None, _OBJ),
    22: ("in_class_practice_013_022", P, "basic", None, _OBJ),
    23: ("in_class_practice_014_023", P, "basic", None, _OBJ),
    24: ("in_class_practice_015_024", P, "basic", None, _OBJ),
    25: ("in_class_practice_016_025", P, "basic", None, _OBJ),
    26: ("in_class_practice_017_026", P, "basic", None, _OBJ),
    27: ("exercise_001_027", P, "assessment", 1, _MIX),
    28: ("exercise_002_028", W, "assessment", 2, _OBJ),
    29: ("exercise_003_029", W, "assessment", 3, _OBJ),
    30: ("exercise_004_030", P, "assessment", 4, _MIX),
}


def _op(n):
    return "junior_kx_1down_42_src%02d" % n


FORMAL = {}
for _n, _m in _META.items():
    FORMAL[_op(_n)] = {
        "order": _n, "domain_operation": _op(_n),
        "source_anchor_id": _PREFIX + _m[0], "skill_id": _m[1], "stage": _m[2],
        "assessment_position": _m[3], "grading_proposal": _m[4],
    }
OPERATIONS = tuple(FORMAL)
SKILLS = {op: v["skill_id"] for op, v in FORMAL.items()}
_ORDER_OF = {op: v["order"] for op, v in FORMAL.items()}


def _order(x):
    if isinstance(x, bool):
        raise ValueError("bad order")
    if isinstance(x, str):
        if x in _ORDER_OF:
            return _ORDER_OF[x]
        raise ValueError("unknown operation: %r" % (x,))
    if isinstance(x, int) and x in _META:
        return x
    raise ValueError("unknown order: %r" % (x,))


def _seed(s):
    if isinstance(s, bool) or not isinstance(s, int):
        raise ValueError("seed must be int")
    return s


def anchor(op):
    return FORMAL[_op(_order(op))]["source_anchor_id"]


def skill_for(op):
    return FORMAL[_op(_order(op))]["skill_id"]


def stage(op):
    return FORMAL[_op(_order(op))]["stage"]


def assessment_position(op):
    return FORMAL[_op(_order(op))]["assessment_position"]


def mastery_for(op):
    """Stable operation string used as the mastery key."""
    return _op(_order(op))


# ----------------------------------------------------------------- shared core
_MAP = {ord(k): v for k, v in {
    "−": "-", "–": "-", "—": "-", "×": "*", "÷": "/",
    "≤": "<=", "≦": "<=", "⩽": "<=", "≥": ">=", "≧": ">=", "⩾": ">=",
}.items()}
_FLIP = {"<": ">", ">": "<", "<=": ">=", ">=": "<="}
_OPS = ["<", "<=", ">", ">="]
_CMP = re.compile(r"(<=|>=|<|>|=)")
_TOK = re.compile(r"\d+(?:\.\d+)?|\.\d+|[A-Za-z]|[-+*/()]")


def _norm(s):
    s = unicodedata.normalize("NFKC", str(s)).translate(_MAP)
    s = re.sub(r"\s+", "", s)
    return s.replace("=<", "<=").replace("=>", ">=")


def _f(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def _ds(s):
    return s.replace("<=", "≤").replace(">=", "≥")


def _yn(b):
    return "是" if b else "否"


def _sat(v, op, c):
    v, c = Fraction(v), Fraction(c)
    return {"<": v < c, "<=": v <= c, ">": v > c, ">=": v >= c}[op]


def _tokens(expr, var):
    pos, out = 0, []
    while pos < len(expr):
        m = _TOK.match(expr, pos)
        if not m:
            raise ValueError("bad char")
        t = m.group()
        pos = m.end()
        if t[0].isalpha():
            if t.lower() != var.lower():
                raise ValueError("bad variable")
            out.append(("v", None))
        elif t[0].isdigit() or t[0] == ".":
            out.append(("n", Fraction(t)))
        else:
            out.append((t, None))
    res = []
    for tk in out:
        if res:
            p, k = res[-1][0], tk[0]
            if (p in ("n", "v", ")") and k in ("v", "(")) or (p == ")" and k == "n"):
                res.append(("*", None))
        res.append(tk)
    return res


def _parse(text, var):
    toks = _tokens(text, var)
    pos = [0]

    def peek():
        return toks[pos[0]][0] if pos[0] < len(toks) else None

    def take():
        t = toks[pos[0]]
        pos[0] += 1
        return t

    def atom():
        k = peek()
        if k == "n":
            return ("n", take()[1])
        if k == "v":
            take()
            return ("v",)
        if k == "(":
            take()
            e = expr()
            if peek() != ")":
                raise ValueError("paren")
            take()
            return e
        raise ValueError("atom")

    def unary():
        k = peek()
        if k == "-":
            take()
            return ("neg", unary())
        if k == "+":
            take()
            return unary()
        return atom()

    def term():
        e = unary()
        while peek() in ("*", "/"):
            k = take()[0]
            e = ("mul" if k == "*" else "div", e, unary())
        return e

    def expr():
        e = term()
        while peek() in ("+", "-"):
            k = take()[0]
            e = ("add" if k == "+" else "sub", e, term())
        return e

    e = expr()
    if pos[0] != len(toks):
        raise ValueError("trailing")
    return e


def _has_var(n):
    if n[0] == "v":
        return True
    if n[0] == "n":
        return False
    return any(_has_var(c) for c in n[1:])


def _lin(n):
    k = n[0]
    if k == "n":
        return (Fraction(0), n[1])
    if k == "v":
        return (Fraction(1), Fraction(0))
    if k == "neg":
        a, b = _lin(n[1])
        return (-a, -b)
    la, lb = _lin(n[1])
    ra, rb = _lin(n[2])
    if k == "add":
        return (la + ra, lb + rb)
    if k == "sub":
        return (la - ra, lb - rb)
    if k == "mul":
        if not _has_var(n[1]):
            return (ra * lb, rb * lb)
        if not _has_var(n[2]):
            return (la * rb, lb * rb)
        raise ValueError("nonlinear")
    if k == "div":
        if _has_var(n[2]) or rb == 0:
            raise ValueError("bad divisor")
        return (la / rb, lb / rb)
    raise ValueError("bad node")


def _split_cmp(s):
    parts = _CMP.split(s)
    exprs, ops = parts[0::2], parts[1::2]
    if not ops or any(o == "=" for o in ops) or any(e == "" for e in exprs):
        raise ValueError("not an inequality")
    return exprs, ops


def _sol(l, op, r):
    la, lb = _lin(l)
    ra, rb = _lin(r)
    a, b = la - ra, lb - rb
    if a == 0:
        raise ValueError("no variable")
    return (op if a > 0 else _FLIP[op], -b / a)


def _solved(l, r):
    return (l == ("v",) and not _has_var(r)) or (r == ("v",) and not _has_var(l))


def check_inequality(student, reference, var, form):
    """form: setup (must not be already solved) / solution (must be x op number)
    / chain (a<=expr<=b, compared as two constraints).  '=' is always rejected."""
    try:
        se, so = _split_cmp(_norm(student))
        re_, ro = _split_cmp(_norm(reference))
        if len(se) != len(re_):
            return False
        sa = [_parse(e, var) for e in se]
        ra = [_parse(e, var) for e in re_]
        if len(sa) == 2:
            if _sol(sa[0], so[0], sa[1]) != _sol(ra[0], ro[0], ra[1]):
                return False
            if form == "solution":
                return _solved(sa[0], sa[1])
            return _solved(sa[0], sa[1]) == _solved(ra[0], ra[1])
        if len(sa) == 3:
            sc = {_sol(sa[0], so[0], sa[1]), _sol(sa[1], so[1], sa[2])}
            rc = {_sol(ra[0], ro[0], ra[1]), _sol(ra[1], ro[1], ra[2])}
            return sc == rc and (sa[1] == ("v",)) == (ra[1] == ("v",))
        return False
    except Exception:
        return False


def check_expr(student, reference, var):
    try:
        s = _norm(student)
        if "<" in s or ">" in s or "=" in s:
            return False
        return _lin(_parse(s, var)) == _lin(_parse(_norm(reference), var))
    except Exception:
        return False


def parse_number(text):
    s = _norm(text)
    if not re.fullmatch(r"[-+]?\d+(\.\d+)?(/\d+(\.\d+)?)?", s):
        raise ValueError("not a number")
    if "/" in s:
        n, d = s.split("/")
        if Fraction(d) == 0:
            raise ValueError("zero denominator")
        return Fraction(n) / Fraction(d)
    return Fraction(s)


def check_number(student, reference, integer_only=False):
    try:
        v = parse_number(student)
        if integer_only and v.denominator != 1:
            return False
        return v == parse_number(reference)
    except Exception:
        return False


def _sym(v):
    s = _norm(v)
    return s if s in ("<", ">", "<=", ">=") else None


def _labels(v):
    if v is None:
        return None
    if isinstance(v, (list, tuple, set, frozenset)):
        out = {str(x).strip().upper() for x in v}
    else:
        out = set(re.findall(r"[A-Z]", str(v).upper()))
    out.discard("")
    return out or None


def _check_part(part, ref, student):
    ck = part["checker"]
    try:
        if ck == "inequality_symbol_checker":
            return _sym(student) is not None and _sym(student) == _sym(ref)
        if ck == "inequality_expression_checker":
            return check_inequality(student, ref, part["variable"], part["form"])
        if ck == "linear_expression_checker":
            return check_expr(student, ref, part["variable"])
        if ck == "numeric_equivalence_checker":
            return check_number(student, ref, part.get("integer_only", False))
        if ck == "choice_label_checker":
            if part["input_type"] == "multi_select":
                s = _labels(student)
                return s is not None and s == set(ref)
            return str(student).strip() == str(ref)
    except Exception:
        return False
    return False


def reference_grade(item, responses):
    """Local reference grader (NOT the host checker).  Missing/blank graded
    parts count as wrong; ungraded (reference-only) parts return None."""
    correct = item["correct_answer"]
    out = {}
    for part in item["answer_contract"]["parts"]:
        key = part["key"]
        if not part.get("graded", True):
            out[key] = None
            continue
        v = responses.get(key)
        if v is None or (isinstance(v, str) and not v.strip()):
            out[key] = False
        else:
            out[key] = bool(_check_part(part, correct[key], v))
    graded = [v for v in out.values() if v is not None]
    return {"parts": out, "all_correct": bool(graded) and all(graded)}


# part builders -------------------------------------------------------------
def _ineq_spec(i, var, ans, form="setup"):
    p = {"key": "p%d" % i, "label": "(%d)" % i, "checker": "inequality_expression_checker",
         "equivalence_type": "linear_inequality_equivalent", "input_type": "text",
         "variable": var, "form": form, "hint": "可用 <、>、≤、≥（或 <=、>=）輸入"}
    return (p, ans, _ds(ans.replace("*", "")), None)


def _sol_spec(i, op, root, form="solution"):
    return _ineq_spec(i, "x", "x%s%s" % (op, _f(root)), form)


def _sym_spec(i, rel):
    p = {"key": "p%d" % i, "label": "(%d)" % i, "checker": "inequality_symbol_checker",
         "equivalence_type": "symbol_alias", "input_type": "text",
         "hint": "填入 <、>、≤ 或 ≥（也可輸入 <=、>=）"}
    return (p, rel, _ds(rel), None)


def _num_spec(i, ans, integer_only=True, label=None):
    p = {"key": "p%d" % i, "label": label or "(%d)" % i, "checker": "numeric_equivalence_checker",
         "equivalence_type": "same_value_decimal_fraction", "input_type": "text",
         "integer_only": integer_only}
    return (p, str(ans), str(ans), None)


def _bool_spec(key, label, flag):
    p = {"key": key, "label": label, "checker": "choice_label_checker",
         "equivalence_type": "option_label", "input_type": "single_select",
         "required_form": "junior_option_label",
         "choices": [{"label": "是", "value": "是", "text": "是"},
                     {"label": "否", "value": "否", "text": "否"}]}
    return (p, _yn(flag), _yn(flag), None)


def _multi_spec(key, label, texts, ok_idx):
    ls = "ABCDE"
    p = {"key": key, "label": label, "checker": "choice_label_checker",
         "equivalence_type": "option_label_set", "input_type": "multi_select",
         "required_form": "junior_option_label_set",
         "choices": [{"label": ls[i], "value": t, "text": "x = " + t} for i, t in enumerate(texts)]}
    corr = sorted(ls[i] for i in ok_idx)
    return (p, corr, "、".join(corr), None)


def _reason_spec(key, label, text):
    p = {"key": key, "label": label, "checker": "reference_only_no_autograde",
         "equivalence_type": "none", "input_type": "textarea", "graded": False, "optional": True}
    return (p, text, text, None)


def _rekey(spec, key, label):
    spec[0]["key"] = key
    spec[0]["label"] = label
    return spec


def _seg(lower=None, lc=False, upper=None, uc=False):
    return (None if lower is None else Fraction(lower), lc,
            None if upper is None else Fraction(upper), uc)


def _seg_text(var, s):
    lo, lc, up, uc = s
    if lo is None:
        return "%s%s%s" % (var, "<=" if uc else "<", _f(up))
    if up is None:
        return "%s%s%s" % (var, ">=" if lc else ">", _f(lo))
    return "%s%s%s%s%s" % (_f(lo), "<=" if lc else "<", var, "<=" if uc else "<", _f(up))


def _seg_disp(var, s):
    lo, lc, up, uc = s
    if lo is None:
        return "%s %s %s" % (var, "≤" if uc else "<", _f(up))
    if up is None:
        return "%s %s %s" % (var, "≥" if lc else ">", _f(lo))
    return "%s %s %s %s %s" % (_f(lo), "≤" if lc else "<", var, "≤" if uc else "<", _f(up))


def _seg_dict(s):
    lo, lc, up, uc = s
    return {"lower": None if lo is None else _f(lo), "lower_closed": bool(lc),
            "upper": None if up is None else _f(up), "upper_closed": bool(uc)}


def _seg_from(sym, n):
    n = Fraction(n)
    return {"<": _seg(None, False, n, False), "<=": _seg(None, False, n, True),
            ">": _seg(n, False, None, False), ">=": _seg(n, True, None, False)}[sym]


def _canvas_spec(i, var, s, label=None):
    """hide the answer: when ``label`` is given it must not reveal the solution."""
    p = {"key": "p%d" % i, "label": label or "(%d) 畫出 %s 的解" % (i, _seg_disp(var, s)),
         "checker": "reference_only_no_autograde", "equivalence_type": "none",
         "input_type": "number_line_canvas", "graded": False, "variable": var,
         "canvas": {"min": -8, "max": 8, "tick_step": 1, "initially_blank": True, "marks": []}}
    return (p, _seg_text(var, s), _seg_disp(var, s), s)


def _ref_drawing(part, s):
    lo, lc, up, uc = s
    return {"part_key": part["key"], "variable": part["variable"],
            "inequality": _seg_text(part["variable"], s),
            "direction": "left" if lo is None else ("right" if up is None else "bounded"),
            "segments": [_seg_dict(s)], "view": {"min": -8, "max": 8},
            "grader": "not_implemented_reference_only"}


def _coef(a, var):
    a = Fraction(a)
    if a == 1:
        return var
    if a == -1:
        return "-" + var
    if a.denominator == 1:
        return "%d%s" % (a.numerator, var)
    if abs(a.numerator) == 1:
        return "%s%s/%d" % ("-" if a < 0 else "", var, a.denominator)
    return "(%d/%d)%s" % (a.numerator, a.denominator, var)


def _lin_str(a, b, var="x"):
    a, b = Fraction(a), Fraction(b)
    if a == 0:
        return _f(b)
    s = _coef(a, var)
    if b != 0:
        s += (" + " if b > 0 else " - ") + _f(abs(b))
    return s


def _nz(r, lo, hi):
    return r.choice([v for v in range(lo, hi + 1) if v != 0])


def _finish(op, m, seed, text, specs, table=None, figures=None):
    parts = [s[0] for s in specs]
    correct = {s[0]["key"]: s[1] for s in specs}
    shown = "；".join("%s %s" % (s[0]["label"].split(" ")[0], s[2]) for s in specs)
    graded = [p for p in parts if p.get("graded", True)]
    mode = _OBJ if len(graded) == len(parts) else (_REF if not graded else _MIX)
    refs = [_ref_drawing(s[0], s[3]) for s in specs if s[3] is not None]
    notes = ["part checker names other than multi_part_answer_checker / choice_label_checker are proposals, "
             "not verified in host"]
    if refs:
        notes.append("number_line_canvas has no host grader; reference_drawings only, never auto-graded")
    if any(not p.get("graded", True) and p["input_type"] == "textarea" for p in parts):
        notes.append("written reasons are reference-only and not scored")
    item = {
        "question_text": text, "question": text, "answer": shown, "correct_answer": correct,
        "answer_type": "multi_part", "presentation_mode": "multiple_inputs",
        "component_id": FORMAL[op]["source_anchor_id"], "problem_type_id": op,
        "source_kind": m[2], "variation_available": True, "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker",
                            "presentation_mode": "multiple_inputs", "parts": parts},
        "domain_operation": op, "source_anchor_id": FORMAL[op]["source_anchor_id"],
        "skill_id": m[1], "stage": m[2], "assessment_position": m[3],
        "grading_mode": mode, "seed": seed, "host_support_notes": notes,
    }
    if table is not None:
        item["table_data"] = {"type": "table", "interaction_mode": "readonly", "rows": table}
    item["figures"] = figures or []
    item["figure"] = item["figures"][0] if item["figures"] else None
    if refs:
        item["reference_drawings"] = refs
    return item


# ------------------------------------------------------------ problem builders
_LET = ["a", "b", "m", "n", "p", "q", "s", "t"]
_PQ = [(2, 3), (3, 4), (3, 5), (1, 2), (2, 5), (4, 3), (5, 2), (3, 2), (5, 3), (1, 3), (5, 7), (7, 5)]


def _toggle(rel):
    return rel.replace("=", "") if "=" in rel else rel + "="


def _one_step(r, op, lim=8):
    sg, a = r.choice(["+", "-"]), r.randint(2, 15)
    root = _nz(r, -lim, lim)
    c = root + a if sg == "+" else root - a
    return "x %s %d %s %d" % (sg, a, _ds(op), c), (op, Fraction(root))


def _ab(r, neg):
    a = r.randint(2, 7) * (-1 if neg else 1)
    b, root, op = _nz(r, -9, 9), _nz(r, -6, 9), r.choice(_OPS)
    return "%s %s %d" % (_lin_str(a, b), _ds(op), a * root + b), (op if a > 0 else _FLIP[op], Fraction(root))


def _two_side(r, sign, lim=8):
    for _ in range(300):
        a, c = r.randint(1, 8), r.randint(1, 8)
        N = a - c
        if N == 0 or (sign and (N > 0) != (sign > 0)):
            continue
        root, b, op = _nz(r, -lim, lim), r.randint(-6, 6), r.choice(_OPS)
        d = b + N * root
        return ("%s %s %s" % (_lin_str(a, b), _ds(op), _lin_str(c, d)),
                (op if N > 0 else _FLIP[op], Fraction(root)))
    return "3x + 1 > x + 5", (">", Fraction(2))


def _paren(r, frac, sign, lim=6):
    for _ in range(600):
        p, rr = r.randint(2, 7), r.randint(1, 8)
        N = p - rr
        if N == 0 or (sign and (N > 0) != (sign > 0)):
            continue
        q, s = r.choice([-1, 1]) * r.randint(1, 6), r.randint(-12, 12)
        root = Fraction(s - p * q, N)
        if (root.denominator != 1) != frac or root == 0 or abs(root) > lim:
            continue
        op = r.choice(_OPS)
        return ("%d(x %s %d) %s %s" % (p, "+" if q > 0 else "-", abs(q), _ds(op), _lin_str(rr, s)),
                (op if N > 0 else _FLIP[op], root))
    return "3(x + 2) > x + 7", (">", Fraction(1, 2))


def _frac_both(r, sign):
    for _ in range(800):
        a, c = r.choice([2, 3, 4, 5, 6, 8]), r.choice([2, 3, 4, 5, 6, 8])
        N = Fraction(1, a) - Fraction(1, c)
        if N == 0 or (sign and (N > 0) != (sign > 0)):
            continue
        root = _nz(r, -6, 6)
        R = N * root
        if R.denominator != 1:
            continue
        b = r.randint(-4, 4)
        d = b + int(R)
        if abs(d) > 9:
            continue
        op = r.choice(_OPS)
        return ("%s %s %s" % (_lin_str(Fraction(1, a), b), _ds(op), _lin_str(Fraction(1, c), d)),
                (op if N > 0 else _FLIP[op], Fraction(root)))
    return "x/2 > x/3 + 1", (">", Fraction(6))


def _solve_text(text):
    return "解不等式 %s，並把解寫成「x 與一個數比大小」的不等式。" % text


# ------------------------------------------------------------------ generators
def _g01(r):
    lines, specs = [], []
    for i in range(1, 4):
        rel, c, sg = r.choice(_OPS), r.randint(2, 19), r.choice(["+", "-"])
        a, b = r.sample(_LET, 2)
        lines.append("(%d) 若 %s %s %s，則 %s %s %d □ %s %s %d" % (i, a, _ds(rel), b, a, sg, c, b, sg, c))
        specs.append(_sym_spec(i, rel))
    a, b = r.sample(_LET, 2)
    rel = r.choice(_OPS)
    lines.append("(4) 若 %s %s %s，則 %s - %s □ 0" % (a, _ds(rel), b, a, b))
    specs.append(_sym_spec(4, rel))
    return dict(text="在每個 □ 填入適當的不等號（<、>、≤、≥）：\n" + "\n".join(lines), specs=specs)


def _g02(r):
    lines, specs = [], []
    k1, k2 = r.randint(2, 9), r.randint(2, 9)
    p, q = r.choice([x for x in _PQ if x[0] != x[1]])
    for i in range(1, 4):
        rel = r.choice(_OPS)
        a, b = r.sample(_LET, 2)
        if i == 1:
            body = "%d%s □ %d%s" % (k1, a, k1, b)
        elif i == 2:
            body = "%s ÷ %d □ %s ÷ %d" % (a, k2, b, k2)
        else:
            body = "(%d/%d)%s □ (%d/%d)%s" % (p, q, a, p, q, b)
        lines.append("(%d) 若 %s %s %s，則 %s" % (i, a, _ds(rel), b, body))
        specs.append(_sym_spec(i, rel))
    return dict(text="在每個 □ 填入適當的不等號（<、>、≤、≥）：\n" + "\n".join(lines), specs=specs)


def _g03(r):
    lines, specs = [], []
    k1, k2 = r.randint(2, 9), r.randint(2, 9)
    p, q = r.choice([x for x in _PQ if x[0] != x[1]])
    for i in range(1, 4):
        rel = r.choice(_OPS)
        a, b = r.sample(_LET, 2)
        if i == 1:
            body = "-%d%s □ -%d%s" % (k1, a, k1, b)
        elif i == 2:
            body = "%s ÷ (-%d) □ %s ÷ (-%d)" % (a, k2, b, k2)
        else:
            body = "(-%d/%d)%s □ (-%d/%d)%s" % (p, q, a, p, q, b)
        lines.append("(%d) 若 %s %s %s，則 %s" % (i, a, _ds(rel), b, body))
        specs.append(_sym_spec(i, _FLIP[rel]))
    return dict(text="在每個 □ 填入適當的不等號（<、>、≤、≥）：\n" + "\n".join(lines), specs=specs)


def _g04(r):
    t, s = _one_step(r, r.choice(_OPS))
    return dict(text=_solve_text(t), specs=[_sol_spec(1, *s)])


def _g05(r):
    t1, s1 = _one_step(r, "<=", 10)
    t2, s2 = _one_step(r, ">=", 10)
    return dict(text="解下列不等式，並把解寫成「x 與一個數比大小」的不等式。\n(1) %s\n(2) %s" % (t1, t2),
                specs=[_sol_spec(1, *s1), _sol_spec(2, *s2)])


def _g06(r):
    k, op = r.randint(2, 9), r.choice(_OPS)
    if r.random() < 0.5:
        root = _nz(r, -9, 9)
        text = "%s %s %d" % (_lin_str(-k, 0), _ds(op), -k * root)
    else:
        c0 = _nz(r, -6, 6)
        root = -k * c0
        text = "x ÷ (-%d) %s %d" % (k, _ds(op), c0)
    return dict(text=_solve_text(text), specs=[_sol_spec(1, _FLIP[op], root)])


def _g07(r):
    p, q = r.choice([(1, 2), (1, 3), (2, 3), (3, 4), (1, 4), (2, 5), (3, 5)])
    u, op1, op2 = _nz(r, -4, 4), r.choice(_OPS), r.choice(_OPS)
    t1 = "%s %s %d" % (_coef(Fraction(p, q), "x"), _ds(op1), p * u)
    p2, q2 = r.choice([(5, 7), (3, 4), (2, 3), (5, 6), (3, 5), (4, 7), (7, 5), (5, 3)])
    c = r.choice([v for v in range(-6, 7) if v != 0 and (v * q2) % p2])  # solution is not an integer
    t2 = "%s %s %d" % (_coef(Fraction(-p2, q2), "x"), _ds(op2), c)
    return dict(text="解下列不等式，並把解寫成「x 與一個數比大小」的不等式（解可以是分數）。\n(1) %s\n(2) %s" % (t1, t2),
                specs=[_sol_spec(1, op1, q * u), _sol_spec(2, _FLIP[op2], Fraction(-c * q2, p2))])


def _g08(r):
    t, s = _ab(r, False)
    return dict(text=_solve_text(t), specs=[_sol_spec(1, *s)])


def _g09(r):
    t1, s1 = _ab(r, False)
    t2, s2 = _ab(r, True)
    return dict(text="解下列不等式，並把解寫成「x 與一個數比大小」的不等式。\n(1) %s\n(2) %s" % (t1, t2),
                specs=[_sol_spec(1, *s1), _sol_spec(2, *s2)])


def _g10(r):
    t, s = _two_side(r, 1)
    return dict(text=_solve_text(t), specs=[_sol_spec(1, *s)])


def _g11(r):
    t1, s1 = _two_side(r, 1)
    t2, s2 = _two_side(r, -1)
    return dict(text="解下列不等式，並把解寫成「x 與一個數比大小」的不等式。\n(1) %s\n(2) %s" % (t1, t2),
                specs=[_sol_spec(1, *s1), _sol_spec(2, *s2)])


def _g12(r):
    t, s = _paren(r, False, 1)
    return dict(text=_solve_text(t), specs=[_sol_spec(1, *s)])


def _g13(r):
    t1, s1 = _paren(r, True, 0)
    t2, s2 = _paren(r, False, -1)
    return dict(text="解下列不等式，並把解寫成「x 與一個數比大小」的不等式（解可以是分數）。\n(1) %s\n(2) %s" % (t1, t2),
                specs=[_sol_spec(1, *s1), _sol_spec(2, *s2)])


def _solve_and_draw(r, sign):
    t, s = _frac_both(r, sign)
    seg = _seg_from(*s)
    return dict(text="解不等式 %s，把解寫成「x 與一個數比大小」的不等式，再到空白數線上畫出解。" % t,
                specs=[_sol_spec(1, *s),
                       _canvas_spec(2, "x", seg, label="(2) 在空白數線上畫出 (1) 的解")])


def _g14(r):
    return _solve_and_draw(r, 1)


def _g15(r):
    return _solve_and_draw(r, -1)


def _g16(r):
    S0, s, x0 = r.choice(range(1000, 9001, 500)), r.randint(20, 150), r.randint(20, 200)
    diff = s * x0 if r.random() < 0.35 else s * x0 - r.randint(1, s - 1)
    G = S0 + diff
    text = ("小明的存款有 %d 元，之後每天再存 %d 元。存了 x 天後，存款要至少 %d 元。\n"
            "(1) 列出不等式（不用化簡）。\n(2) 最少要存幾天？（天數是整數）" % (S0, s, G))
    return dict(text=text, specs=[_ineq_spec(1, "x", "%d+%d*x>=%d" % (S0, s, G)),
                                  _num_spec(2, -((-diff) // s))])


def _g17(r):
    T, c, x0 = r.choice(range(500, 2001, 50)), r.randint(20, 80), r.randint(20, 90)
    diff = c * (x0 - 1) if r.random() < 0.4 else c * x0 - r.randint(1, c - 1)
    S = T + diff
    text = ("小華的帳戶有 %d 元，之後每天花 %d 元。花了 x 天後，餘額要少於 %d 元。\n"
            "(1) 列出不等式（不用化簡）。\n(2) 最少要過幾天？（天數是整數）" % (S, c, T))
    return dict(text=text, specs=[_ineq_spec(1, "x", "%d-%d*x<%d" % (S, c, T)),
                                  _num_spec(2, diff // c + 1)])


_DRINKS = ["紅茶", "綠茶", "奶茶", "豆漿", "咖啡", "柳橙汁", "可可", "檸檬茶"]


def _price_pack(r, distinct):
    for _ in range(300):
        names = r.sample(_DRINKS, 6)
        orig = [r.choice(range(30, 131, 10)) for _ in range(6)]
        ks = [r.choice([6, 7, 8, 9]) for _ in range(6)]
        price = [o * k // 10 for o, k in zip(orig, ks)]
        if distinct:
            b = r.sample(range(6), 2)
            rest = [i for i in range(6) if i not in b]
        else:
            b = [r.randrange(6), r.randrange(6)]
            rest = list(range(6))
        ps = sorted(price[i] for i in rest)
        cs = [c for c in range(1, len(ps)) if ps[c - 1] < ps[c]]
        if not cs:
            continue
        c = r.choice(cs)
        rem = ps[c - 1] if r.random() < 0.4 else ps[c - 1] + r.randint(0, ps[c] - ps[c - 1] - 1)
        budget = rem + sum(price[i] for i in b)
        rows = [["品項", "原價（元）", "折扣"]] + [[names[i], str(orig[i]), "%d 折" % ks[i]] for i in range(6)]
        return names, b, budget, rows, c
    raise ValueError("price pack failed")


def _g18(r):
    names, b, budget, rows, ans = _price_pack(r, True)
    text = ("上表是某飲料店的價目表（「8 折」表示原價的 80%%）。小琪的預算共 %d 元（可以剛好用完），"
            "她已經各買了 1 杯「%s」和「%s」。她還想再買 1 杯，而且要和前面兩種都不同。"
            "有幾種飲料可以選？" % (budget, names[b[0]], names[b[1]]))
    return dict(text=text, table=rows, specs=[_num_spec(1, ans)])


def _g19(r):
    names, b, budget, rows, ans = _price_pack(r, False)
    bought = ("2 杯「%s」" % names[b[0]]) if b[0] == b[1] else ("1 杯「%s」和 1 杯「%s」" % (names[b[0]], names[b[1]]))
    text = ("上表是某飲料店的價目表（「8 折」表示原價的 80%%）。小琪的預算共 %d 元（可以剛好用完），"
            "她已經買了%s。她想再買第三杯，這一杯可以和前面買過的相同。"
            "有幾種飲料可以選？" % (budget, bought))
    return dict(text=text, table=rows, specs=[_num_spec(1, ans)])


def _g20(r):
    for _ in range(200):
        p, k = r.choice([40, 50, 60, 80, 100, 120, 150]), r.randint(6, 9)
        N = r.choice([30, 40, 50, 60, 70, 80]) if r.random() < 0.4 else r.randint(30, 80)
        d = p * k // 10
        ans = (d * N) // p + 1
        if ans < N:
            break
    rows = [["購買數量", "每個單價（元）"], ["不到 %d 個" % N, str(p)], ["%d 個以上" % N, str(d)]]
    text = ("某店的價格如上表。小華原本想買的數量比 %d 個少，他發現改買 %d 個的總價，"
            "比原本想買的數量的總價還便宜（不是相等）。原本最少是想買幾個？" % (N, N))
    return dict(text=text, table=rows, specs=[_num_spec(1, ans)])


def _g21(r):
    for _ in range(300):
        a1 = r.randint(10, 20)
        a2 = a1 + r.randint(8, 25)
        p2, k = r.choice([60, 80, 100, 120]), r.randint(6, 9)
        p3 = p2 * k // 10
        p1 = p2 + r.choice([10, 20, 30])
        n = ((a2 + 1) * p3) // p2 + 1
        if a1 + 1 <= n <= a2:
            break
    else:
        a1, a2, p1, p2, p3, n = 10, 30, 120, 100, 80, 25
    rows = [["購買數量", "每個單價（元）"], ["1 ～ %d 個" % a1, str(p1)],
            ["%d ～ %d 個" % (a1 + 1, a2), str(p2)], ["%d 個以上" % (a2 + 1), str(p3)]]
    text = ("某店的分級價格如上表（同一次買的全部商品都用所屬那一級的單價）。小美原本想買的數量在第二級"
            "（%d ～ %d 個），她發現改買 %d 個（第三級）的總價，比原本想買的總價還便宜（不是相等）。"
            "原本最少是想買幾個？" % (a1 + 1, a2, a2 + 1))
    return dict(text=text, table=rows, specs=[_num_spec(1, n)])


def _concept(r, stmt, flag):
    return dict(text=stmt + "這個說法正確嗎？", specs=[_bool_spec("p1", "(1)", flag)])


def _g22(r):
    rel, k = r.choice(_OPS), r.randint(2, 15)
    shown = rel if r.random() < 0.5 else r.choice([_FLIP[rel], _toggle(rel)])
    return _concept(r, "已知 a %s b，則 a - %d %s b - %d。" % (_ds(rel), k, _ds(shown), k), shown == rel)


def _g23(r):
    rel = r.choice(_OPS)
    k = r.choice([2, 3, 4, 5, 6, 7, Fraction(1, 2), Fraction(2, 3), Fraction(3, 4)])
    shown = rel if r.random() < 0.5 else r.choice([_FLIP[rel], _toggle(rel)])
    return _concept(r, "已知 a %s b，則 %s %s %s。" % (_ds(rel), _coef(k, "a"), _ds(shown), _coef(k, "b")),
                    shown == rel)


def _g24(r):
    rel, k = r.choice(_OPS), r.randint(2, 9)
    shown = _FLIP[rel] if r.random() < 0.5 else r.choice([rel, _toggle(_FLIP[rel])])
    return _concept(r, "已知 a %s b，則 a ÷ (-%d) %s b ÷ (-%d)。" % (_ds(rel), k, _ds(shown), k),
                    shown == _FLIP[rel])


def _g25(r):
    k, op, root = r.randint(2, 9), r.choice(_OPS), _nz(r, -9, 9)
    good = (_FLIP[op], root)
    claim = good if r.random() < 0.5 else r.choice([(op, root), (_FLIP[op], -root)])
    return _concept(r, "不等式 %s %s %d 的解是 x %s %d。" % (_lin_str(-k, 0), _ds(op), -k * root,
                                                          _ds(claim[0]), claim[1]), claim == good)


def _g26(r):
    t, good = _two_side(r, r.choice([-1, 1]))
    claim = good if r.random() < 0.5 else r.choice([(_FLIP[good[0]], good[1]), (good[0], -good[1])])
    return _concept(r, "不等式 %s 的解是 x %s %s。" % (t, _ds(claim[0]), _f(claim[1])), claim == good)


def _g27(r):
    probs = [_one_step(r, r.choice(_OPS), 5), _two_side(r, 0, 5),
             _paren(r, r.random() < 0.5, 0, 5), _frac_both(r, 0)]
    lines, specs = [], []
    for i, (t, s) in enumerate(probs, 1):
        lines.append("(%d) %s" % (i, t))
        specs.append(_rekey(_sol_spec(1, *s), "s%d" % i, "(%d) 解" % i))
        specs.append(_rekey(_canvas_spec(1, "x", _seg_from(*s), label="(%d) 在空白數線上畫出 (%d) 的解" % (i, i)),
                            "c%d" % i, "(%d) 在空白數線上畫出 (%d) 的解" % (i, i)))
    text = "解下列不等式，把解寫成「x 與一個數比大小」的不等式，並在各自的空白數線上畫出解。\n" + "\n".join(lines)
    return dict(text=text, specs=specs)


def _g28(r):
    p1, p2, N = r.randint(55, 80), r.randint(30, 50), r.randint(10, 20)
    d, x0 = p1 - p2, r.randint(2, N - 3)
    T = p2 * N + d * x0 if r.random() < 0.4 else p2 * N + d * x0 - r.randint(1, d - 1)
    ans = -((-(T - p2 * N)) // d)
    text = ("飲料店有紅茶（每杯 %d 元）和綠茶（每杯 %d 元）。小傑要買共 %d 杯，而且總金額至少要 %d 元才能免運費。"
            "紅茶至少要買幾杯？" % (p1, p2, N, T))
    return dict(text=text, specs=[_num_spec(1, ans)])


def _g29(r):
    for _ in range(300):
        m = r.randint(2, 4)
        n = m + r.randint(1, 3)
        D = (m * n // gcd(m, n)) * r.randint(1, 6)
        hi, lo = D // m, D // n
        if hi - lo >= 4 and D <= 300:
            break
    else:
        m, n, D, hi, lo = 2, 4, 100, 50, 25
    Wt = r.choice([40, 50, 60, 80, 100, 120])
    C = Wt + D
    nm = r.choice(["彈珠", "小鋼珠", "小石頭"])
    rows = [["放入的%s個數" % nm, "觀察結果"],
            [str(m), "水面還低於 %d 毫升的刻度，沒有溢出" % C],
            [str(n), "水面高過 %d 毫升的刻度，水已經溢出" % C]]
    imp = sorted({lo, hi, hi + r.randint(1, 6), max(1, lo - r.randint(1, 4))})
    kimp = r.randint(1, 2)
    chosen = r.sample(imp, kimp) + r.sample(list(range(lo + 1, hi)), 4 - kimp)
    r.shuffle(chosen)
    ok = [i for i, v in enumerate(chosen) if v <= lo or v >= hi]
    text = ("量杯原來有 %d 毫升的水，最多可以裝到 %d 毫升的刻度。每顆%s的體積都一樣，是 x 毫升（x 是正數）。"
            "依上表的觀察結果回答：\n"
            "(1) 根據放入 %d 個的結果，寫出 x 的範圍。\n(2) 根據放入 %d 個的結果，寫出 x 的範圍。\n"
            "(3) 下列哪些數不可能是 x？（可複選）" % (Wt, C, nm, m, n))
    return dict(text=text, table=rows, specs=[
        _sol_spec(1, "<", hi), _sol_spec(2, ">", lo),
        _multi_spec("p3", "(3)", [str(v) for v in chosen], ok)])


def _g30(r):
    a = -r.randint(2, 9)
    j = r.choice([-2, -1, 1, 2])
    b, root, op = a * j, _nz(r, -6, 6), r.choice(_OPS)
    c = a * root + b
    wa, wb = r.random() < 0.75, r.random() < 0.75
    if not wa and not wb:
        if r.random() < 0.5:
            wa = True
        else:
            wb = True
    cf = _coef(a, "x")
    sgn_b, sgn_inv = ("+", "-") if b > 0 else ("-", "+")
    if wa:
        A = ["%s %s %d %s %d" % (cf, op, c, sgn_b, abs(b)), "%s %s %d" % (cf, op, c + b),
             "x %s %d" % (_FLIP[op], root + 2 * j)]
        ra = "移項時 %s%d 要變號，右邊應該 %s %d。" % (sgn_b, abs(b), "減" if b > 0 else "加", abs(b))
    else:
        A = ["%s %s %d %s %d" % (cf, op, c, sgn_inv, abs(b)), "%s %s %d" % (cf, op, c - b),
             "x %s %d" % (_FLIP[op], root)]
        ra = "解法正確。"
    if wb:
        B = ["%s %s %d" % (cf, op, c - b), "x %s %d" % (op, root)]
        rb = "兩邊同除以負數 %d 時，不等號要反向。" % a
    else:
        B = ["%s %s %d" % (cf, op, c - b), "x %s %d" % (_FLIP[op], root)]
        rb = "解法正確。"
    text = ("小安和小華都在解不等式 %s %s %d，過程如下：\n小安：%s\n小華：%s\n"
            "(1) 小安的解法是否正確？\n(2) 小華的解法是否正確？\n(3) 寫出這個不等式正確的解。"
            % (_lin_str(a, b), _ds(op), c, _ds(" → ".join(A)), _ds(" → ".join(B))))
    specs = [_bool_spec("j1", "(1) 小安的解法", not wa), _bool_spec("j2", "(2) 小華的解法", not wb),
             _rekey(_sol_spec(3, _FLIP[op], root), "s3", "(3) 正確的解"),
             _reason_spec("r1", "(1) 簡短寫出理由（不計分）", ra),
             _reason_spec("r2", "(2) 簡短寫出理由（不計分）", rb)]
    return dict(text=text, specs=specs)


_GEN = {1: _g01, 2: _g02, 3: _g03, 4: _g04, 5: _g05, 6: _g06, 7: _g07, 8: _g08, 9: _g09, 10: _g10,
        11: _g11, 12: _g12, 13: _g13, 14: _g14, 15: _g15, 16: _g16, 17: _g17, 18: _g18, 19: _g19,
        20: _g20, 21: _g21, 22: _g22, 23: _g23, 24: _g24, 25: _g25, 26: _g26, 27: _g27, 28: _g28,
        29: _g29, 30: _g30}


# --------------------------------------------------------------------- host API
def generate(order, seed):
    n = _order(order)
    sd = _seed(seed)
    r = random.Random("%s|%d|%d" % (DOMAIN_KEY, n, sd))
    g = _GEN[n](r)
    return _finish(_op(n), _META[n], sd, **g)


def build(seed, domain_operation, constraints=None):
    if constraints:
        raise ValueError("constraints are not supported by this candidate")
    if not isinstance(domain_operation, str):
        raise ValueError("domain_operation must be a stable operation string")
    n = _order(domain_operation)
    item = generate(n, seed)
    return {"domain_operation": _op(n), "answer": item["correct_answer"],
            "givens": {"seed": seed, "source_anchor_id": item["source_anchor_id"]}}


def validate(matrix):
    try:
        if not isinstance(matrix, dict) or set(matrix) != {"domain_operation", "answer", "givens"}:
            return False
        g = matrix["givens"]
        if not isinstance(g, dict) or set(g) != {"seed", "source_anchor_id"}:
            return False
        op = matrix["domain_operation"]
        if not isinstance(op, str) or op not in FORMAL:
            return False
        if g["source_anchor_id"] != FORMAL[op]["source_anchor_id"]:
            return False
        return build(g["seed"], op)["answer"] == matrix["answer"]
    except Exception:
        return False


def adapt(matrix, *, domain_operation, **_):
    if not validate(matrix) or matrix["domain_operation"] != domain_operation:
        raise ValueError("matrix failed exact validation")
    return copy.deepcopy(matrix)

# Verified host translation (source mathematics from the independent Sonnet candidate).
from random import SystemRandom
from core.junior_kangxuan_1down_ch4_host import adapt_question, resolve_catalog as _resolve
_raw_generate=generate
SKILLS=tuple(sorted(set(v["skill_id"] for v in FORMAL.values())))
OPERATIONS={key:v["order"] for key,v in FORMAL.items()}

def generate(order,seed):
    return adapt_question(_raw_generate(order,seed))

def build(seed,domain_operation,constraints=None):
    if constraints:raise ValueError("unsupported constraints")
    seed=SystemRandom().getrandbits(32) if seed is None else seed
    q=generate(domain_operation,seed)
    return {"domain_operation":domain_operation,"answer":q["correct_answer"],"givens":{"seed":seed,"source_anchor_id":q["source_anchor_id"]}}

def adapt(matrix,*,domain_operation,**_):
    if not validate(matrix) or matrix["domain_operation"]!=domain_operation:raise ValueError("matrix identity")
    return generate(domain_operation,matrix["givens"]["seed"])

def resolve_catalog(rows):
    return _resolve(rows,FORMAL,SCOPE)
SCOPE=('junior_high','數學1下','4 一元一次不等式','4-2 解一元一次不等式')


from . import workbook_adapter as _workbook_adapter
WORKBOOK_OPERATIONS = dict(_workbook_adapter.BINDINGS)
_legacy_build, _legacy_validate, _legacy_adapt = build, validate, adapt
def build(seed,domain_operation,constraints=None):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.build(seed=seed,domain_operation=domain_operation,constraints=constraints)
    return _legacy_build(seed=seed,domain_operation=domain_operation,constraints=constraints)
def validate(matrix):
    if matrix.get("domain_operation") in WORKBOOK_OPERATIONS:return _workbook_adapter.validate(matrix)
    return _legacy_validate(matrix)
def adapt(matrix,*,domain_operation,**kwargs):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.adapt(matrix,domain_operation=domain_operation,**kwargs)
    return _legacy_adapt(matrix,domain_operation=domain_operation,**kwargs)
