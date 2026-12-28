# -*- coding: utf-8 -*-
"""MathB Gencode V3 candidate: 康軒 數學1下 4-1 認識一元一次不等式.

Pure stdlib (fractions / random).  No textbook wording, no source figure.

HOST SUPPORT NOTES (nothing below is assumed to exist in the host):
* Part checker names (inequality_expression_checker, inequality_symbol_checker,
  linear_expression_checker, numeric_equivalence_checker) are PROPOSED names.
  Only multi_part_answer_checker / choice_label_checker (required_form
  junior_option_label_set) are taken from the brief.  ``reference_grade`` in this
  file is a local reference grader used by the tests; it is not the host grader.
* number_line_canvas parts are NOT auto-graded.  checker is
  "reference_only_no_autograde"; the exact endpoints / open-closed / direction /
  range are supplied in ``reference_drawings`` for a generic grader (Duet).
* prerequisite_diagnostic parents (contract orders 1-3) are excluded.
"""
import copy
import random
import re
import unicodedata
from fractions import Fraction

DOMAIN_KEY = "junior_high.kangxuan_1down_41_inequality_intro"
S_INTRO = "jh_數學1下_IntroductionToOneVariableLinearInequalities"
S_SOL = "jh_數學1下_SolutionsAndGraphicalRepresentationOfOneVariableLinearInequalities"
_PREFIX = "junior_high_math_jh_1_down_4-1_"

DIAGNOSTIC_ANCHORS = {  # excluded from catalog / assessment / mastery
    1: _PREFIX + "in_class_practice_001_001",
    2: _PREFIX + "in_class_practice_002_002",
    3: _PREFIX + "in_class_practice_003_003",
}

_OBJ, _REF, _MIX = "objective", "reference_only", "mixed_objective_reference"
# order: (anchor suffix, skill, stage, assessment_position, grading)
_META = {
    4: ("in_class_practice_004_004", S_INTRO, "basic", None, _OBJ),
    5: ("example_001_005", S_INTRO, "basic", None, _OBJ),
    6: ("in_class_practice_005_006", S_INTRO, "advanced", None, _OBJ),
    7: ("example_002_007", S_INTRO, "basic", None, _OBJ),
    8: ("in_class_practice_006_008", S_INTRO, "advanced", None, _OBJ),
    9: ("example_003_009", S_SOL, "basic", None, _OBJ),
    10: ("in_class_practice_007_010", S_SOL, "advanced", None, _OBJ),
    11: ("example_004_011", S_SOL, "basic", None, _REF),
    12: ("in_class_practice_008_012", S_SOL, "advanced", None, _REF),
    13: ("example_005_013", S_SOL, "basic", None, _REF),
    14: ("in_class_practice_009_014", S_SOL, "advanced", None, _REF),
    15: ("in_class_practice_010_015", S_INTRO, "basic", None, _OBJ),
    16: ("in_class_practice_011_016", S_INTRO, "basic", None, _OBJ),
    17: ("in_class_practice_012_017", S_SOL, "basic", None, _OBJ),
    18: ("in_class_practice_013_018", S_SOL, "basic", None, _OBJ),
    19: ("in_class_practice_014_019", S_SOL, "basic", None, _OBJ),
    20: ("exercise_001_020", S_INTRO, "assessment", 1, _OBJ),
    21: ("exercise_002_021", S_INTRO, "assessment", 2, _OBJ),
    22: ("exercise_003_022", S_INTRO, "assessment", 3, _OBJ),
    23: ("exercise_004_023", S_SOL, "assessment", 4, _OBJ),
    24: ("exercise_005_024", S_SOL, "assessment", 5, _REF),
    25: ("exercise_006_025", S_SOL, "assessment", 6, _MIX),
}


def _op(n):
    return "junior_kx_1down_41_src%02d" % n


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
    if isinstance(x, int):
        if x in DIAGNOSTIC_ANCHORS:
            raise ValueError("prerequisite_diagnostic is excluded from the catalog")
        if x in _META:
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


def _expr_spec(i, var, ans):
    p = {"key": "p%d" % i, "label": "(%d)" % i, "checker": "linear_expression_checker",
         "equivalence_type": "linear_expression_equivalent", "input_type": "text", "variable": var}
    return (p, ans, ans.replace("*", ""), None)


def _num_spec(i, ans, integer_only=False, label=None):
    p = {"key": "p%d" % i, "label": label or "(%d)" % i, "checker": "numeric_equivalence_checker",
         "equivalence_type": "same_value_decimal_fraction", "input_type": "text",
         "integer_only": integer_only}
    return (p, ans, ans, None)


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


def _seg_disp(var, s, rev=False):
    lo, lc, up, uc = s
    if lo is None:
        return "%s %s %s" % (var, "≤" if uc else "<", _f(up))
    if up is None:
        return "%s %s %s" % (var, "≥" if lc else ">", _f(lo))
    if rev:
        return "%s %s %s %s %s" % (_f(up), "≥" if uc else ">", var, "≥" if lc else ">", _f(lo))
    return "%s %s %s %s %s" % (_f(lo), "≤" if lc else "<", var, "≤" if uc else "<", _f(up))


def _seg_dict(s):
    lo, lc, up, uc = s
    return {"lower": None if lo is None else _f(lo), "lower_closed": bool(lc),
            "upper": None if up is None else _f(up), "upper_closed": bool(uc)}


def _canvas_spec(i, var, s, rev=False):
    p = {"key": "p%d" % i, "label": "(%d) 畫出 %s 的解" % (i, _seg_disp(var, s, rev)),
         "checker": "reference_only_no_autograde", "equivalence_type": "none",
         "input_type": "number_line_canvas", "graded": False, "variable": var,
         "canvas": {"min": -8, "max": 8, "tick_step": 1, "initially_blank": True, "marks": []}}
    return (p, _seg_text(var, s), _seg_disp(var, s, rev), s)


def _ref_drawing(part, s):
    lo, lc, up, uc = s
    return {"part_key": part["key"], "variable": part["variable"],
            "inequality": _seg_text(part["variable"], s),
            "direction": "left" if lo is None else ("right" if up is None else "bounded"),
            "segments": [_seg_dict(s)], "view": {"min": -8, "max": 8},
            "grader": "not_implemented_reference_only"}


def _nl_svg(s, title=""):
    lo_v, hi_v, W, L, R, Y = -8, 8, 600, 30, 570, 60

    def X(v):
        return L + (float(v) - lo_v) / (hi_v - lo_v) * (R - L)

    lo, lc, up, uc = s
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d 110" width="%d" height="110">' % (W, W),
         '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#333" stroke-width="2"/>' % (L - 12, Y, R + 12, Y)]
    for t in range(lo_v, hi_v + 1):
        x = X(t)
        p.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#333"/>' % (x, Y - 5, x, Y + 5))
        p.append('<text x="%.1f" y="%d" font-size="12" text-anchor="middle">%d</text>' % (x, Y + 22, t))
    if title:
        p.append('<text x="8" y="16" font-size="14">%s</text>' % title)
    x0 = X(lo) if lo is not None else L - 12
    x1 = X(up) if up is not None else R + 12
    p.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#d33" stroke-width="5"/>' % (x0, Y, x1, Y))
    if lo is None:
        p.append('<polygon points="%d,%d %d,%d %d,%d" fill="#d33"/>' % (L - 22, Y, L - 8, Y - 8, L - 8, Y + 8))
    if up is None:
        p.append('<polygon points="%d,%d %d,%d %d,%d" fill="#d33"/>' % (R + 22, Y, R + 8, Y - 8, R + 8, Y + 8))
    for v, closed in ((lo, lc), (up, uc)):
        if v is not None:
            p.append('<circle cx="%.1f" cy="%d" r="6" fill="%s" stroke="#d33" stroke-width="2"/>'
                     % (X(v), Y, "#d33" if closed else "#fff"))
    p.append("</svg>")
    return "".join(p)


def _figure(fid, s, title):
    return {"id": fid, "type": "svg", "title": title, "svg": _nl_svg(s, title),
            "alt": "原創數線圖，請由圖中判讀範圍", "spec": {"segments": [_seg_dict(s)]}}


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


def _frac(r, qs=(2, 3, 4, 5), lim=5):
    while True:
        q = r.choice(qs)
        p = r.randint(-lim * q, lim * q)
        if p % q:
            return Fraction(p, q)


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


# ------------------------------------------------------------------ generators
def _g04(r):
    words = [("不超過", "<="), ("超過", ">"), ("不低於", ">="), ("未滿", "<")]
    r.shuffle(words)
    vs = r.sample(["x", "y", "a", "t", "n", "m"], 4)
    kinds = ["k", "k-", "k-", "k+"]
    lines, specs = [], []
    for i in range(4):
        w, op = words[i]
        v, k, root, b = vs[i], r.randint(2, 9), r.randint(4, 15), r.randint(1, 7)
        if kinds[i] == "k":
            c = k * root
            ans, s = "%d*%s%s%d" % (k, v, op, c), "%s 的 %d 倍%s %d" % (v, k, w, c)
        elif kinds[i] == "k-":
            c = k * root - b
            ans, s = "%d*%s-%d%s%d" % (k, v, b, op, c), "%s 的 %d 倍減 %d，所得結果%s %d" % (v, k, b, w, c)
        else:
            c = k * root + b
            ans, s = "%d*%s+%d%s%d" % (k, v, b, op, c), "%s 的 %d 倍加 %d，所得結果%s %d" % (v, k, b, w, c)
        specs.append(_ineq_spec(i + 1, v, ans))
        lines.append("(%d) %s" % (i + 1, s))
    return dict(text="用不等式表示下列各句（直接使用句中的字母當未知數，不用化簡或求解）：\n" + "\n".join(lines),
                specs=specs)


def _g05(r):
    nm = r.choice(["小安", "小美", "阿凱", "小雯"])
    nm2 = r.choice(["小傑", "小晴", "阿哲", "小琪"])
    item = r.choice(["原子筆", "筆記本", "橡皮擦", "便當", "蘋果派", "貼紙組"])
    n, m = r.randint(3, 7), r.choice(range(60, 320, 10))
    a = r.choice(range(100, 400, 10))
    b = a + r.choice(range(100, 500, 10))
    text = ("(1) %s帶了 %d 元去買%s，每個 x 元，要買 %d 個，現金不夠付。\n"
            "(2) %s有 x 元，再加上 %d 元，合計足夠買一件 %d 元的外套。\n"
            "請各列出一個不等式（不用求解）。" % (nm, m, item, n, nm2, a, b))
    return dict(text=text, specs=[_ineq_spec(1, "x", "%d*x>%d" % (n, m)),
                                  _ineq_spec(2, "x", "x+%d>=%d" % (a, b))])


def _g06(r):
    L, W, rr = r.randint(4, 12), r.randint(9, 16), r.randint(2, 6)
    A = L * (W - rr)
    s1, s2 = r.randint(60, 95), r.randint(60, 95)
    T = s1 + s2 + r.randint(40, 95)
    text = ("(1) 長方形的長是 %d 公分，寬是 (%d − x) 公分，面積小於 %d 平方公分。\n"
            "(2) 小明前兩次測驗分別得 %d 分和 %d 分，第三次得 x 分，三次的總分至少 %d 分。\n"
            "請各列出一個不等式（不用求解）。" % (L, W, A, s1, s2, T))
    return dict(text=text, specs=[_ineq_spec(1, "x", "%d*(%d-x)<%d" % (L, W, A)),
                                  _ineq_spec(2, "x", "%d+%d+x>=%d" % (s1, s2, T))])


def _g07(r):
    names = ["輕巧級", "標準級", "加大級", "特大級"]
    cur, bands = r.choice([1, 51, 101, 201, 301]), []
    for _ in range(4):
        w = r.choice([30, 40, 50, 60])
        bands.append((cur, cur + w - 1))
        cur += w
    i, j = r.sample(range(4), 2)
    rows = [["級別", "重量範圍（公克）"]] + [[names[k], "%d ～ %d" % bands[k]] for k in range(4)]
    text = ("下表是某物流公司的包裹分級，表中範圍兩端的數字都包含在內。\n"
            "(1) 一個包裹重 x 公克，屬於「%s」，用不等式表示 x 的範圍。\n"
            "(2) 另一個包裹重 y 公克，屬於「%s」，用不等式表示 y 的範圍。" % (names[i], names[j]))
    return dict(text=text, table=rows, specs=[
        _ineq_spec(1, "x", "%d<=x<=%d" % bands[i], "chain"),
        _ineq_spec(2, "y", "%d<=y<=%d" % bands[j], "chain")])


def _g08(r):
    names = ["甲級", "乙級", "丙級", "丁級"]
    style = r.choice(["lo_open", "hi_open"])
    edges = [r.choice([0, 50, 100])]
    for _ in range(4):
        edges.append(edges[-1] + r.choice([40, 50, 60, 100]))
    rows = [["費用等級", "外送距離範圍（公里）"]]
    for k in range(4):
        a, b = edges[k], edges[k + 1]
        rows.append([names[k], ("大於 %d，且小於或等於 %d" % (a, b)) if style == "lo_open"
                     else ("大於或等於 %d，且小於 %d" % (a, b))])
    k = r.randrange(4)
    a, b = edges[k], edges[k + 1]
    ans = ("%d<x<=%d" if style == "lo_open" else "%d<=x<%d") % (a, b)
    text = "下表是外送距離的收費分級。外送距離 x 公里的訂單屬於「%s」，用一個雙端不等式表示 x 的範圍。" % names[k]
    return dict(text=text, table=rows, specs=[_ineq_spec(1, "x", ans, "chain")])


def _sat_choice_pack(r, allow_neg, boundary, decimals, need_kinds, lo_ok, hi_ok):
    for _ in range(300):
        a = r.choice([2, 3, 4, 5]) * (r.choice([-1, 1]) if allow_neg else 1)
        rt = Fraction(r.randint(-12, 12), 2)
        if (a * rt).denominator != 1:
            continue
        b = r.choice([-1, 1]) * r.randint(1, 9)
        c = int(a * rt) + b
        op = r.choice(_OPS)
        pool = [rt + Fraction(k, 2) for k in range(-6, 7)]
        if boundary:
            cands = r.sample([v for v in pool if v != rt], 4) + [rt]
        else:
            cands = r.sample(pool, 5)
        r.shuffle(cands)
        ok = [i for i, v in enumerate(cands) if _sat(a * v + b, op, c)]
        if not lo_ok <= len(ok) <= hi_ok:
            continue
        if need_kinds and not (any(v < 0 for v in cands) and any(v.denominator != 1 for v in cands)):
            continue
        break
    else:
        a, b, c, op = 2, 1, 3, ">"
        cands = [Fraction(-1), Fraction(1, 2), Fraction(1), Fraction(3, 2), Fraction(2)]
        ok = [i for i, v in enumerate(cands) if _sat(a * v + b, op, c)]
    texts = []
    for v in cands:
        if v.denominator == 1:
            texts.append(str(int(v)))
        elif decimals and r.random() < 0.5:
            texts.append(str(float(v)))
        else:
            texts.append(_f(v))
    return a, b, c, op, texts, ok


def _choice_gen(r, **kw):
    a, b, c, op, texts, ok = _sat_choice_pack(r, **kw)
    ineq = "%s %s %d" % (_lin_str(a, b), _ds(op), c)
    text = "下列哪些數是不等式 %s 的解？（可複選）" % ineq
    return dict(text=text, specs=[_multi_spec("p1", "(1)", texts, ok)])


def _g09(r):
    return _choice_gen(r, allow_neg=False, boundary=False, decimals=False, need_kinds=True, lo_ok=2, hi_ok=3)


def _g10(r):
    return _choice_gen(r, allow_neg=False, boundary=True, decimals=False, need_kinds=False, lo_ok=1, hi_ok=3)


def _g23(r):
    return _choice_gen(r, allow_neg=True, boundary=False, decimals=True, need_kinds=True, lo_ok=2, hi_ok=3)


_NL_TEXT = "分別在空白數線上畫出下列不等式的解（要標出空心點或實心點，並畫出箭頭或線段的方向）。"


def _g11(r):
    c, d = r.randint(-5, 5), r.randint(-5, 5)
    return dict(text=_NL_TEXT, specs=[_canvas_spec(1, "x", _seg(None, False, c, False)),
                                      _canvas_spec(2, "x", _seg(d, True, None, False))])


def _g12(r):
    c = r.randint(-5, -1)
    return dict(text=_NL_TEXT, specs=[_canvas_spec(1, "x", _seg(c, False, None, False)),
                                      _canvas_spec(2, "x", _seg(None, False, _frac(r, lim=5), True))])


def _g13(r):
    lo = r.randint(-5, 0)
    hi = min(5, lo + r.randint(2, 6))
    s = _seg(lo, False, hi, True) if r.random() < 0.5 else _seg(lo, True, hi, False)
    return dict(text=_NL_TEXT, specs=[_canvas_spec(1, "x", s)])


def _g14(r):
    lo1 = r.randint(-5, -1)
    hi1 = min(6, lo1 + r.randint(2, 6))
    lo2 = r.randint(-4, 2)
    hi2 = min(6, lo2 + r.randint(2, 5))
    return dict(text=_NL_TEXT, specs=[_canvas_spec(1, "x", _seg(lo1, True, hi1, True)),
                                      _canvas_spec(2, "x", _seg(lo2, False, hi2, False), rev=True)])


def _valid_ineq(r):
    t, op = r.randint(0, 3), r.choice(_OPS)
    nz = lambda lo, hi: r.choice([v for v in range(lo, hi + 1) if v != 0])
    if t == 0:
        return "%s %s %d" % (_lin_str(nz(-6, 6), r.randint(-9, 9)), _ds(op), r.randint(-12, 20))
    if t == 1:
        return "%s %s %d" % (_lin_str(Fraction(nz(-1, 1), r.randint(2, 5)), r.randint(-9, 9)), _ds(op), r.randint(-6, 6))
    if t == 2:
        a = nz(1, 8)
        c = r.choice([v for v in range(1, 9) if v != a])
        return "%s %s %s" % (_lin_str(a, 0), _ds(op), _lin_str(c, r.randint(-9, 9)))
    return "%d(x %s %d) %s %d" % (r.randint(2, 5), r.choice(["+", "-"]), r.randint(1, 6), _ds(op), r.randint(-10, 20))


def _g15(r):
    exprs = [_valid_ineq(r) for _ in range(4)]
    allok = r.random() < 0.4
    if not allok:
        eq = "%s = %d" % (_lin_str(r.choice([2, 3, 4, 5, -2, -3]), r.randint(-9, 9)), r.randint(-12, 20))
        exprs[r.randrange(4)] = eq
    text = ("下面四個式子中，x 是未知數：\n" + "\n".join("(%d) %s" % (i + 1, e) for i, e in enumerate(exprs))
            + "\n這四個式子是否「全部」都是一元一次不等式？")
    return dict(text=text, specs=[_bool_spec("p1", "(1)", allok)])


def _g16(r):
    w, sym = r.choice([("至多", "<="), ("至少", ">=")])
    n = r.randint(-9, 15)
    if r.random() < 0.5:
        shown = sym
    else:
        shown = r.choice([_FLIP[sym], sym.replace("=", "")])
    text = "「x %s %d」可以寫成 x %s %d。這樣寫正確嗎？" % (w, n, _ds(shown), n)
    return dict(text=text, specs=[_bool_spec("p1", "(1)", shown == sym)])


def _g17(r):
    a = r.choice([-4, -3, -2, 2, 3, 4, 5])
    b = r.choice([-1, 1]) * r.randint(1, 8)
    t, op = r.randint(-6, 6), r.choice(_OPS)
    c = a * t + b if r.random() < 0.35 else a * t + b + r.choice([-6, -4, -3, -2, -1, 1, 2, 3, 4, 6])
    ok = _sat(a * t + b, op, c)
    text = "x = %d 是不等式 %s %s %d 的解嗎？" % (t, _lin_str(a, b), _ds(op), c)
    return dict(text=text, specs=[_bool_spec("p1", "(1)", ok)])


def _g18(r):
    lo, hi = r.randint(-4, 1), r.randint(4, 9)
    lc, uc = r.random() < 0.5, r.random() < 0.5

    def cnt(a, b):
        return sum(1 for n in range(1, hi + 2) if (n > lo or (a and n == lo)) and (n < hi or (b and n == hi)))

    true = cnt(lc, uc)
    alts = sorted({cnt(not lc, uc), cnt(lc, not uc), cnt(not lc, not uc), true + 1, hi - lo} - {true})
    claim = true if r.random() < 0.5 else r.choice(alts)
    text = "不等式 %s 的正整數解共有 %d 個。這個說法正確嗎？" % (_seg_disp("x", _seg(lo, lc, hi, uc)), claim)
    return dict(text=text, specs=[_bool_spec("p1", "(1)", claim == true)])


def _mutate_seg(r, s):
    lo, lc, up, uc = s
    opts = []
    if lo is None:
        opts = [_seg(None, False, up, not uc), _seg(up, uc, None, False),
                _seg(None, False, -up if up != 0 else up + 1, uc)]
    elif up is None:
        opts = [_seg(lo, not lc, None, False), _seg(None, False, lo, lc),
                _seg(-lo if lo != 0 else lo + 1, lc, None, False)]
    else:
        opts = [_seg(lo, not lc, up, uc), _seg(lo, lc, up, not uc),
                _seg(lo + 1, lc, up, uc) if lo + 1 < up else _seg(lo, not lc, up, uc),
                _seg(lo, lc, up - 1, uc) if up - 1 > lo else _seg(lo, lc, up, not uc)]
    opts = [o for o in opts if o != s]
    return r.choice(opts)


def _rand_seg(r):
    k = r.randint(0, 3)
    n = r.randint(-5, 5)
    if k == 0:
        return _seg(None, False, n, r.random() < 0.5)
    if k == 1:
        return _seg(n, r.random() < 0.5, None, False)
    lo = r.randint(-5, 2)
    return _seg(lo, r.random() < 0.5, min(6, lo + r.randint(2, 6)), r.random() < 0.5)


def _g19(r):
    s = _rand_seg(r)
    same = r.random() < 0.5
    stmt = s if same else _mutate_seg(r, s)
    text = "（見下方數線圖）不等式 %s 的解，與圖中畫出的範圍相同嗎？" % _seg_disp("x", stmt)
    return dict(text=text, specs=[_bool_spec("p1", "(1)", same)], figures=[_figure("fig1", s, "數線圖")])


def _g20(r):
    a, d = r.randint(8, 14), r.randint(3, 10)
    M, n, p, k = r.choice(range(300, 700, 50)), r.randint(2, 4), r.choice(range(30, 95, 5)), r.randint(2, 4)
    while M - p * n <= 0:
        p -= 5
    L, w, kk = r.choice(range(400, 1200, 100)), r.randint(20, 90), r.randint(3, 9)
    text = ("(1) 哥哥今年 x 歲，弟弟今年 %d 歲，兩人的年齡差至少 %d 歲。\n"
            "(2) 小明帶了 %d 元，買了 %d 本每本 %d 元的筆記本，剩下的錢不夠買 %d 支每支 x 元的筆。\n"
            "(3) 貨車已經載了 %d 公斤的貨物，再放 %d 箱每箱 x 公斤的貨，總重量至多 %d 公斤。\n"
            "請各列出一個不等式（照題意列式，不用化簡或求解）。" % (a, d, M, n, p, k, w, kk, L))
    return dict(text=text, specs=[
        _ineq_spec(1, "x", "x-%d>=%d" % (a, d)),
        _ineq_spec(2, "x", "%d-%d*%d<%d*x" % (M, p, n, k)),
        _ineq_spec(3, "x", "%d+%d*x<=%d" % (w, kk, L))])


def _g21(r):
    p = r.randint(10, 20)
    v = r.randint(3, p - 4)
    f = r.choice(range(500, 1600, 100))
    g = r.choice(range(300, 1100, 100))
    rows = [["項目", "內容"], ["每個售價", "%d 元" % p], ["固定成本", "%d 元" % f], ["每個變動成本", "%d 元" % v]]
    text = ("某店賣出 x 個商品，價格與成本如上表（成本 = 固定成本 + 每個變動成本 × 個數；利潤 = 收入 − 成本）。\n"
            "(1) 用 x 表示收入（元）。\n(2) 用 x 表示總成本（元）。\n"
            "(3) 利潤超過 %d 元，列出一個含 x 的不等式（不用求解）。" % g)
    return dict(text=text, table=rows, specs=[
        _expr_spec(1, "x", "%d*x" % p), _expr_spec(2, "x", "%d*x+%d" % (v, f)),
        _ineq_spec(3, "x", "%d*x-(%d*x+%d)>%d" % (p, v, f, g))])


def _g22(r):
    b = r.choice([5, 6, 7, 8, 9, 11, 13, 15])
    A1 = r.randint(15, 40)
    A2 = A1 + r.randint(10, 30)
    d = r.choice([9, 11, 13, 15, 17, 19, 21])
    v1 = r.choice([40, 50, 60, 70])
    v2 = v1 + r.choice([10, 20, 30])
    text = ("(1) 三角形的底是 %d 公分、高是 x 公分，面積介於 %d 與 %d 平方公分之間（含 %d 和 %d）。\n"
            "(2) 騎車走 %d 公里，時速介於 %d 與 %d 公里之間（含 %d 和 %d），所需時間是 x 小時（x 為正數）。\n"
            "請各列出一個雙端不等式（中間放 x 或含 x 的式子，不用求解；分數請寫成分數）。"
            % (b, A1, A2, A1, A2, d, v1, v2, v1, v2))
    return dict(text=text, specs=[
        _ineq_spec(1, "x", "%d<=%d*x/2<=%d" % (A1, b, A2), "chain"),
        _ineq_spec(2, "x", "%d/%d<=x<=%d/%d" % (d, v2, d, v1), "chain")])


def _g24(r):
    p = r.choice(range(-11, 12, 2))
    lo = Fraction(r.choice(range(-11, 0, 2)), 2)
    hi = r.choice([Fraction(r.randint(1, 4)), Fraction(r.choice([1, 3, 5, 7]), 2)])
    s2 = _seg(lo, True, hi, False) if r.random() < 0.5 else _seg(lo, False, hi, True)
    return dict(text=_NL_TEXT, specs=[_canvas_spec(1, "x", _seg(None, False, Fraction(p, 2), True)),
                                      _canvas_spec(2, "x", s2)])


def _seg_from(sym, n):
    n = Fraction(n)
    return {"<": _seg(None, False, n, False), "<=": _seg(None, False, n, True),
            ">": _seg(n, False, None, False), ">=": _seg(n, True, None, False)}[sym]


def _g25(r):
    who = "甲乙丙丁"
    ok = [r.random() < 0.5 for _ in range(4)]
    if all(ok):
        ok[r.randrange(4)] = False
    if not any(ok):
        ok[r.randrange(4)] = True
    words = [("至少", ">="), ("至多", "<="), ("不大於", "<="), ("不小於", ">="), ("超過", ">"),
             ("未滿", "<"), ("不超過", "<="), ("不低於", ">=")]
    ws = r.sample(words, 2)
    lines, specs, reasons, figures = [], [], [], []
    for i in range(4):
        if i < 2:
            w, sym = ws[i]
            n = r.randint(-6, 9)
            shown = sym if ok[i] else r.choice([o for o in _OPS if o != sym])
            lines.append("(%d) %s說：「x %s %d」可以寫成 x %s %d。" % (i + 1, who[i], w, n, _ds(shown), n))
            reasons.append("「%s」%s等號，應寫成 x %s %d。" % (w, "包含" if "=" in sym else "不包含", _ds(sym), n))
        else:
            sym = r.choice(_OPS)
            n = r.choice([Fraction(r.randint(-5, 5)), Fraction(r.choice([-5, -3, -1, 1, 3, 5]), 2)])
            true_seg = _seg_from(sym, n)
            drawn = true_seg if ok[i] else _mutate_seg(r, true_seg)
            lines.append("(%d) %s要畫出 x %s %s 的解，畫在圖(%d)。" % (i + 1, who[i], _ds(sym), _f(n), i + 1))
            figures.append(_figure("fig%d" % (i + 1), drawn, "圖(%d)" % (i + 1)))
            reasons.append("端點應為%s、方向向%s，正確寫法是 %s。" % (
                "實心" if "=" in sym else "空心", "右" if ">" in sym else "左", _seg_disp("x", true_seg)))
        specs.append(_bool_spec("j%d" % (i + 1), "(%d) %s的說法／畫法" % (i + 1, who[i]), ok[i]))
    for i in range(4):
        specs.append(_reason_spec("r%d" % (i + 1), "(%d) 簡短寫出理由（不計分）" % (i + 1), reasons[i]))
    text = "四位同學的說法或畫法如下，請判斷每一位是否正確，並可寫下理由（理由不計分）。\n" + "\n".join(lines)
    return dict(text=text, specs=specs, figures=figures)


_GEN = {4: _g04, 5: _g05, 6: _g06, 7: _g07, 8: _g08, 9: _g09, 10: _g10, 11: _g11, 12: _g12, 13: _g13,
        14: _g14, 15: _g15, 16: _g16, 17: _g17, 18: _g18, 19: _g19, 20: _g20, 21: _g21, 22: _g22,
        23: _g23, 24: _g24, 25: _g25}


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
SCOPE=('junior_high','數學1下','4 一元一次不等式','4-1 認識一元一次不等式')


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
