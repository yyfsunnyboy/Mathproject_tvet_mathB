"""Gencode V3 candidate: junior_high / 數學1下 / 3 比與比例式 / 3-2 正比與反比.

STATUS: implementer candidate built from a GPT-drafted contract whose independent
source QA is still PENDING.  Nothing here claims that QA passed.  Not run by the
implementer (no shell access); the accompanying tests must be run by the integrator.

Design (same as the 3-1 candidate; this file is deliberately standalone)
------------------------------------------------------------------------
* Python stdlib only (``fractions.Fraction`` / ``random.Random``).
* 30 operations, ``src01`` .. ``src30``, one per formal parent.
* Deterministic ``Random("<domain>|<order>|<seed>|<attempt>")``; new values per seed.
  Contract ``reference_example_only`` answers are used only to reject a variant that
  would equal the source example; they are never an oracle.
* Exact grading, no tolerance.  Equation parts are graded by exact rational sampling of
  the solution curve (``_eq_equiv``), with ``pi`` kept symbolic.
* Table questions give complete readable rows (text + structured ``tables``) with no
  verdict in them.  Proportional / inverse classification of every table, scenario and
  claim is COMPUTED from the generated values, never fixed.

INTEGRATION NOTES: see INTEGRATION_NOTES.
"""
import random
import re
from fractions import Fraction
from math import gcd

DOMAIN_KEY = "junior_high.kangxuan_1down_32_direct_inverse_proportion"
OPERATION_PREFIX = "junior_kx_1down_32"
SCOPE = ("junior_high", "數學1下", "3 比與比例式", "3-2 正比與反比")
SOURCE_QA_STATUS = "GPT draft contract; independent source QA pending (NOT QA-passed)"

INTEGRATION_NOTES = (
    "expression_equivalence_checker must accept an equation response ('y=6x', 'y=24/x', "
    "'2y=12x', 'y=2\\pi x') as equivalent to the canonical string stored in `answer` "
    "(e.g. 'y=6*x', 'x*y=24', 'y=2*pi*x'): same solution curve, exact rational arithmetic, "
    "pi symbolic (3.14 is NOT pi).  Reference implementation: _eq_equiv() / check_part().  "
    "If the host checker only compares simplified expressions it must be extended.",
    "rational_checker: 'rational_equivalent' = exact value equality (integer/decimal/fraction).",
    "text_short_checker: select parts with choices ['正比','反比'] (equivalence 'exact_choice') "
    "and ['yes','no'] (equivalence 'yes_no'; 是/否/true/false accepted by check_part only).",
    "multi_choice_checker (multiple=True select) compares an unordered set of letters; the "
    "host checker name is an assumption.",
    "Written reasons are self-study only (self_study_reference) and never graded.",
    "build() supports no constraints: a non-empty `constraints` raises ValueError.",
)

_PFX = "junior_high_math_jh_1_down_3-2_"
_SK = {"D": "jh_數學1下_DirectProportion", "I": "jh_數學1下_InverseProportion"}
_ROWS = (
    (1, "D", "example_001_001", "textbook_example", "basic", None, "兩組數值表判斷正比，一常數比一非正比"),
    (2, "D", "in_class_practice_001_002", "in_class_practice", "advanced", None, "原量與時間表判斷非正比，已消耗量與時間表判斷正比"),
    (3, "D", "example_002_003", "textbook_example", "basic", None, "固定寬矩形長和面積，式與正比例判斷"),
    (4, "D", "in_class_practice_002_004", "in_class_practice", "advanced", None, "圓半徑與圓周長，含π式與正比判斷"),
    (5, "D", "example_003_005", "textbook_example", "basic", None, "正比一組已知求方程式和給x求y"),
    (6, "D", "in_class_practice_003_006", "in_class_practice", "advanced", None, "帶負正比一組已知求方程式和給y求x"),
    (7, "D", "in_class_practice_004_007", "thinking", "advanced", None, "正比單調性與單調反推正比兩項真假，理由不自動評分"),
    (8, "D", "example_004_008", "textbook_example", "basic", None, "時薪固定求工作時數與薪資關係及新薪資"),
    (9, "D", "in_class_practice_005_009", "in_class_practice", "advanced", None, "固定濃度兩液體容量正比，式與新容量"),
    (10, "I", "example_005_010", "textbook_example", "basic", None, "固定預算單價數量表判反比，贈品後非反比"),
    (11, "I", "in_class_practice_006_011", "in_class_practice", "advanced", None, "固定目標存款表與合計固定兩量表判反比"),
    (12, "I", "example_006_012", "textbook_example", "basic", None, "矩形面積固定長寬關係式與反比判斷"),
    (13, "I", "in_class_practice_007_013", "in_class_practice", "advanced", None, "總任務固定每天完成量與天數式與反比"),
    (14, "I", "example_007_014", "textbook_example", "basic", None, "反比含負常數，一組已知求式、給y求x"),
    (15, "I", "in_class_practice_008_015", "in_class_practice", "advanced", None, "反比含負常數，一組已知求式、給x求y"),
    (16, "I", "in_class_practice_009_016", "thinking", "advanced", None, "反比單調性與單調反推反比判斷，理由不自動評分"),
    (17, "I", "example_008_017", "textbook_example", "basic", None, "固定路程速度時間，式與新時間"),
    (18, "I", "in_class_practice_010_018", "in_class_practice", "advanced", None, "固定費用人數每人金額反比，式與新分攤人數"),
    (19, "D", "in_class_practice_011_019", "in_class_practice", "advanced", None, "兩情境分辨正比或反比"),
    (20, "D", "in_class_practice_012_020", "concept_check", "basic", None, "正比必定同向增加真偽，考負係數"),
    (21, "D", "in_class_practice_013_021", "concept_check", "basic", None, "仿射非過原點式非正比真偽"),
    (22, "D", "in_class_practice_014_022", "concept_check", "basic", None, "正比商固定，非零定義域真偽"),
    (23, "I", "in_class_practice_015_023", "concept_check", "basic", None, "和固定且反向變化不能推出反比真偽"),
    (24, "I", "in_class_practice_016_024", "concept_check", "basic", None, "非零常數除x式為反比真偽"),
    (25, "D", "exercise_001_025", "section_assessment", "assessment", 1, "五情境分類正比及反比選項"),
    (26, "D", "exercise_002_026", "section_assessment", "assessment", 2, "每項固定秒數、總分鐘，求比例式、分類及新總時間"),
    (27, "D", "exercise_003_027", "section_assessment", "assessment", 3, "固定折扣，求式和給成交價反求原價"),
    (28, "D", "exercise_004_028", "section_assessment", "assessment", 4, "正比和反比各一組已知，分別求y、求x"),
    (29, "I", "exercise_005_029", "section_assessment", "assessment", 5, "固定體積形變，底面積和高式、分類及新高"),
    (30, "I", "exercise_006_030", "challenge", "assessment", 6, "兩人正反比例觀念聲稱真假（理由自學）"),
)

ORDERS = tuple(row[0] for row in _ROWS)
SKILLS = tuple(sorted({_SK[row[1]] for row in _ROWS}))
FORMAL = {
    row[0]: {
        "order": row[0],
        "domain_operation": "%s_src%02d" % (OPERATION_PREFIX, row[0]),
        "source_anchor_id": _PFX + row[2],
        "skill_id": _SK[row[1]],
        "contract_source_kind": row[3],
        "stage": row[4],
        "assessment_position": row[5],
        "question_type": row[6],
    }
    for row in _ROWS
}
OPERATIONS = {FORMAL[o]["domain_operation"]: o for o in ORDERS}
OPERATION_BY_ORDER = {o: FORMAL[o]["domain_operation"] for o in ORDERS}


def _check_order(order):
    if isinstance(order, bool) or order not in FORMAL:
        raise ValueError("unknown order: %r" % (order,))
    return order


def anchor(order):
    return FORMAL[_check_order(order)]["source_anchor_id"]


def skill_for(order):
    return FORMAL[_check_order(order)]["skill_id"]


def stage(order):
    return FORMAL[_check_order(order)]["stage"]


def mastery_for(order):
    f = FORMAL[_check_order(order)]
    return {
        "skill_id": f["skill_id"],
        "stage": f["stage"],
        "assessment_position": f["assessment_position"],
        "source_anchor_id": f["source_anchor_id"],
        "mastery_key": "%s:%s" % (f["skill_id"], f["stage"]),
    }


# ----------------------------------------------------------------------------
# formatting helpers
# ----------------------------------------------------------------------------
F = Fraction


def _m(s):
    return "$%s$" % (s,)


def _tex(x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return ("-" if x < 0 else "") + "\\frac{%d}{%d}" % (abs(x.numerator), x.denominator)


def _is_dec(x):
    return (Fraction(x) * 100).denominator == 1


def _dec_text(x):
    x = Fraction(x)
    s = x * 100
    if s.denominator != 1:
        raise ValueError("not a two-place decimal")
    w, f = divmod(abs(int(s)), 100)
    if f == 0:
        body = str(w)
    elif f % 10 == 0:
        body = "%d.%d" % (w, f // 10)
    else:
        body = "%d.%02d" % (w, f)
    return ("-" if x < 0 else "") + body


def _cell(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else _dec_text(x)


def _lin(a, b, var="x"):
    s = ""
    if a == 1:
        s = var
    elif a == -1:
        s = "-" + var
    elif a != 0:
        s = "%d%s" % (a, var)
    if b > 0:
        s = (s + "+%d" % b) if s else str(b)
    elif b < 0:
        s = (s + "-%d" % (-b)) if s else str(b)
    return s or "0"


def _nz(lo, hi):
    return [i for i in range(lo, hi + 1) if i != 0]


def _eq_direct(k):
    """canonical 'y=k*x' string"""
    k = Fraction(k)
    n, d = k.numerator, k.denominator
    num = "x" if n == 1 else ("-x" if n == -1 else "%d*x" % n)
    return "y=%s" % (num if d == 1 else "%s/%d" % (num, d))


def _eq_inv(K):
    return "x*y=%s" % Fraction(K)


def _eq_pi(c):
    c = Fraction(c)
    n, d = c.numerator, c.denominator
    num = "pi" if n == 1 else "%d*pi" % n
    return "y=%s*x" % (num if d == 1 else "%s/%d" % (num, d))


# ----------------------------------------------------------------------------
# proportionality tests on computed values (never fixed verdicts)
# ----------------------------------------------------------------------------
def _is_direct(xs, ys):
    xs, ys = [Fraction(v) for v in xs], [Fraction(v) for v in ys]
    return all(x != 0 for x in xs) and len({y / x for x, y in zip(xs, ys)}) == 1


def _is_inverse(xs, ys):
    xs, ys = [Fraction(v) for v in xs], [Fraction(v) for v in ys]
    return all(x != 0 and y != 0 for x, y in zip(xs, ys)) and len({x * y for x, y in zip(xs, ys)}) == 1


def _samples(fn, xs=(1, 2, 3, 4, 5)):
    return [[str(Fraction(x)), str(fn(Fraction(x)))] for x in xs]


def _classify(samples):
    xs = [Fraction(a) for a, _ in samples]
    ys = [Fraction(b) for _, b in samples]
    if _is_direct(xs, ys):
        return "正比"
    if _is_inverse(xs, ys):
        return "反比"
    return "neither"


# ----------------------------------------------------------------------------
# answer part constructors
# ----------------------------------------------------------------------------
YN = ["yes", "no"]
REL = ["正比", "反比"]


def _P_num(label, val):
    return {"label": label, "input_type": "text", "checker": "rational_checker",
            "equivalence_type": "rational_equivalent", "expected": str(Fraction(val))}


def _P_yn(label, truth):
    return {"label": label, "input_type": "select", "checker": "text_short_checker",
            "equivalence_type": "yes_no", "choices": list(YN), "expected": "yes" if truth else "no"}


def _P_rel(label, rel):
    return {"label": label, "input_type": "select", "checker": "text_short_checker",
            "equivalence_type": "exact_choice", "choices": list(REL), "expected": rel}


def _P_set(label, letters, choices):
    return {"label": label, "input_type": "select", "checker": "multi_choice_checker",
            "equivalence_type": "unordered_choice_set", "choices": list(choices),
            "multiple": True, "expected": ",".join(sorted(letters))}


def _P_eq(label, eq):
    return {"label": label, "input_type": "text", "checker": "expression_equivalence_checker",
            "equivalence_type": "expression_equivalent", "expected": eq}


def _spec(intro, parts, variables, extra=None):
    labels = [p["label"] for p in parts if p["label"]]
    d = {"text": intro + ("\n" + "\n".join(labels) if labels else ""),
         "parts": parts, "variables": variables}
    if extra:
        d.update(extra)
    return d


def _tbl(title, xl, xs, yl, ys):
    cx, cy = [_cell(v) for v in xs], [_cell(v) for v in ys]
    text = "%s\n%s：%s\n%s：%s" % (title, xl, "、".join(cx), yl, "、".join(cy))
    struct = {"title": title, "rows": [{"label": xl, "values": cx}, {"label": yl, "values": cy}]}
    return text, struct


# ----------------------------------------------------------------------------
# exact checkers (reference implementation; no tolerance anywhere)
# ----------------------------------------------------------------------------
_NUM_RE = re.compile(r"^[+-]?(\d+(\.\d+)?|\d+/\d+)$")


def _clean(s):
    s = str(s).strip()
    for a, b in (("−", "-"), ("－", "-"), ("＋", "+"), ("／", "/"), ("：", ":"), ("，", ","),
                 ("　", ""), (" ", ""), ("$", ""), ("\\left", ""), ("\\right", "")):
        s = s.replace(a, b)
    return re.sub(r"\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}", r"\1/\2", s)


def parse_rational(s):
    t = _clean(s)
    if not _NUM_RE.match(t):
        return None
    try:
        if "/" in t:
            n, d = t.split("/")
            return Fraction(int(n), int(d))
        return Fraction(t)
    except (ValueError, ZeroDivisionError):
        return None


def _chk_rational(eq, expected, resp):
    exp = Fraction(expected)
    if eq == "reduced_fraction":
        return _clean(resp) == str(exp)
    v = parse_rational(resp)
    return v is not None and v == exp


_TOKRE = re.compile(r"\d+\.\d+|\d+|pi|[xy]|[()+\-*/^=]")


def _prep(s):
    s = str(s).strip().lower()
    for a, b in (("\\pi", "pi"), ("π", "pi"), ("\\cdot", "*"), ("\\times", "*"), ("×", "*"),
                 ("·", "*"), ("÷", "/"), ("−", "-"), ("＝", "="), ("（", "("), ("）", ")"),
                 ("\\left", ""), ("\\right", "")):
        s = s.replace(a, b)
    s = re.sub(r"\\d?frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s)
    return s.replace("{", "(").replace("}", ")").replace(" ", "").replace("$", "")


def _tokens(s):
    toks, pos = [], 0
    for m in _TOKRE.finditer(s):
        if m.start() != pos:
            raise ValueError("bad character")
        toks.append(m.group())
        pos = m.end()
    if pos != len(s):
        raise ValueError("bad character")
    return toks


class _Parser(object):
    def __init__(self, toks, env):
        self.t, self.i, self.env = toks, 0, env

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def eat(self):
        tok = self.peek()
        if tok is None:
            raise ValueError("unexpected end")
        self.i += 1
        return tok

    def parse_all(self):
        v = self.expr()
        if self.i != len(self.t):
            raise ValueError("trailing tokens")
        return v

    def expr(self):
        v = self.term()
        while self.peek() in ("+", "-"):
            op = self.eat()
            w = self.term()
            v = v + w if op == "+" else v - w
        return v

    def term(self):
        v = self.unary()
        while True:
            p = self.peek()
            if p == "*":
                self.eat()
                v = v * self.unary()
            elif p == "/":
                self.eat()
                v = v / self.unary()
            elif p is not None and (p in ("(", "x", "y", "pi") or p[0].isdigit()):
                v = v * self.power()
            else:
                return v

    def unary(self):
        p = self.peek()
        if p == "-":
            self.eat()
            return -self.unary()
        if p == "+":
            self.eat()
            return self.unary()
        return self.power()

    def power(self):
        base = self.atom()
        if self.peek() == "^":
            self.eat()
            e = self.unary()
            if e.denominator != 1 or abs(e) > 6:
                raise ValueError("bad exponent")
            return base ** int(e)
        return base

    def atom(self):
        tok = self.eat()
        if tok == "(":
            v = self.expr()
            if self.eat() != ")":
                raise ValueError("missing )")
            return v
        if tok[0].isdigit():
            return Fraction(tok)
        if tok in self.env:
            return self.env[tok]
        raise ValueError("unexpected token %r" % tok)


def _eq_fn(s):
    s = _prep(s)
    if s.count("=") != 1:
        raise ValueError("need exactly one '='")
    left, right = s.split("=")
    tl, tr = _tokens(left), _tokens(right)
    if not tl or not tr:
        raise ValueError("empty side")

    def f(x, y, pi):
        env = {"x": x, "y": y, "pi": pi}
        return _Parser(tl, env).parse_all() - _Parser(tr, env).parse_all()
    return f


def _safe(f, x, y, pi):
    try:
        return f(x, y, pi)
    except ZeroDivisionError:
        return None


_EQ_POINTS = ((Fraction(1), Fraction(22, 7)), (Fraction(2), Fraction(3)),
              (Fraction(3), Fraction(7, 2)), (Fraction(5, 2), Fraction(10, 3)),
              (Fraction(7), Fraction(31, 10)), (Fraction(-3), Fraction(9, 4)))


def _eq_equiv(student, target):
    """Exact equation equivalence (same solution curve) by exact rational sampling.

    The target must be linear in y.  pi is a symbol (several different rational
    stand-ins), so 3.14 / 22/7 never match pi.  No tolerance is used.
    """
    try:
        fs, ft = _eq_fn(student), _eq_fn(target)
        zero = Fraction(0)
        for x, pi in _EQ_POINTS:
            b = ft(x, zero, pi)
            a = ft(x, Fraction(1), pi) - b
            if a == 0:
                return False
            yt = -b / a
            if _safe(fs, x, yt, pi) != 0:
                return False
            for d in (1, -1, 2):
                v = _safe(fs, x, yt + d, pi)
                if v is not None and v == 0:
                    return False
            if yt != 0:
                v = _safe(fs, x, zero, pi)
                if v is not None and v == 0:
                    return False
        return True
    except (ValueError, IndexError, OverflowError, ZeroDivisionError):
        return False


def _yn(x):
    if isinstance(x, bool):
        return "yes" if x else "no"
    s = str(x).strip().lower()
    if s in ("yes", "y", "true", "t", "是", "對", "正確"):
        return "yes"
    if s in ("no", "n", "false", "f", "否", "錯", "不正確"):
        return "no"
    return None


def _letters(x):
    items = re.split(r"[,，、;\s]+", x.strip()) if isinstance(x, str) else list(x)
    return {str(i).strip().upper() for i in items if str(i).strip()}


def check_part(part, expected, response):
    """Exact grading of one part. Returns bool."""
    if response is None or (isinstance(response, str) and not response.strip()):
        return False
    ck, eq = part["checker"], part["equivalence_type"]
    if ck == "rational_checker":
        return _chk_rational(eq, expected, response)
    if ck == "expression_equivalence_checker":
        return _eq_equiv(str(response), expected)
    if ck == "text_short_checker":
        if eq == "yes_no":
            return _yn(response) == expected
        return str(response).strip() == expected
    if ck == "multi_choice_checker":
        return _letters(response) == _letters(expected)
    raise ValueError("unknown checker %r" % (ck,))


def grade(question, responses):
    res = {}
    for part in question["answer_contract"]["parts"]:
        k = part["key"]
        res[k] = check_part(part, question["answer"][k], responses.get(k))
    n = sum(1 for v in res.values() if v)
    return {"parts": res, "correct_count": n, "total": len(res), "all_correct": n == len(res)}


# ----------------------------------------------------------------------------
# scenario bank (relation y(x) described in words; verdict computed from samples)
# ----------------------------------------------------------------------------
def _d1(r):
    g = r.randint(2, 9) * 5
    return "每個零件重 %d 公克，零件個數 x 與總重量 y（公克）" % g, (lambda x, g=g: F(g) * x)


def _d2(r):
    v = r.randint(3, 12) * 5
    return "以每小時 %d 公里的固定速度行駛，時間 x（小時）與路程 y（公里）" % v, (lambda x, v=v: F(v) * x)


def _d3(r):
    n = r.randint(3, 8)
    return "正 %d 邊形的邊長 x（公分）與周長 y（公分）" % n, (lambda x, n=n: F(n) * x)


def _d4(r):
    c = r.randint(2, 9) * 5
    return "每杯飲料 %d 元，購買杯數 x 與總價 y（元）" % c, (lambda x, c=c: F(c) * x)


def _d5(r):
    w = r.randint(4, 15)
    return "每分鐘固定抄寫 %d 個字，時間 x（分鐘）與字數 y" % w, (lambda x, w=w: F(w) * x)


def _i1(r):
    D = r.choice([60, 90, 120, 180, 240, 300, 360])
    return "固定行駛 %d 公里，速度 x（公里/小時）與所需時間 y（小時）" % D, (lambda x, D=D: F(D) / x)


def _i2(r):
    N = r.choice([60, 90, 120, 150, 180, 240, 360])
    return "共有 %d 件工作要完成，每天完成 x 件與所需天數 y" % N, (lambda x, N=N: F(N) / x)


def _i3(r):
    A = r.choice([24, 30, 36, 48, 60, 72, 96])
    return "面積固定為 %d 平方公分的長方形，長 x（公分）與寬 y（公分）" % A, (lambda x, A=A: F(A) / x)


def _i4(r):
    B = r.choice([120, 180, 240, 360, 480, 600])
    return "預算固定為 %d 元，單價 x（元）與可購買的數量 y（個）" % B, (lambda x, B=B: F(B) / x)


def _n1(r):
    return "正方形的邊長 x（公分）與面積 y（平方公分）", (lambda x: x * x)


def _n2(r):
    L = r.randint(12, 40)
    return "一條長 %d 公分的繩子剪成兩段，第一段 x 公分、第二段 y 公分" % L, (lambda x, L=L: F(L) - x)


def _n3(r):
    d = r.randint(2, 9)
    return "弟弟 x 歲時哥哥 y 歲，兩人固定相差 %d 歲" % d, (lambda x, d=d: x + d)


def _n4(r):
    b, c = r.choice([20, 30, 50, 80]), r.randint(2, 6)
    return "電費的基本費為 %d 元，每度另收 %d 元，用電 x 度時電費 y 元" % (b, c), (lambda x, b=b, c=c: F(b) + c * x)


def _n5(r):
    s, w = r.randint(5, 30), r.randint(2, 9)
    return "水池原有 %d 公升的水，每分鐘再注入 %d 公升，x 分鐘後共有水量 y 公升" % (s, w), (lambda x, s=s, w=w: F(s) + w * x)


_DIRECT = [_d1, _d2, _d3, _d4, _d5]
_INVERSE = [_i1, _i2, _i3, _i4]
_NEITHER = [_n1, _n2, _n3, _n4, _n5]


# ----------------------------------------------------------------------------
# generators.  Each returns a spec dict or None (None => retry with next attempt)
# ----------------------------------------------------------------------------
_CTX = [("時間 x（小時）", "距離 y（公里）"), ("購買數量 x（個）", "總價 y（元）"),
        ("邊長 x（公分）", "周長 y（公分）"), ("工作天數 x（天）", "完成件數 y（件）"),
        ("重量 x（公斤）", "價錢 y（元）"), ("杯數 x（杯）", "總容量 y（毫升）")]


def _two_tables(intro, tabs, truths_fn, rel_word, variables_key="tables"):
    """tabs: list of (xlabel, xs, ylabel, ys); returns spec with yes/no parts"""
    texts, structs, parts, raw = [], [], [], []
    for i, (xl, xs, yl, ys) in enumerate(tabs, 1):
        t, s = _tbl("表%d" % i, xl, xs, yl, ys)
        texts.append(t)
        structs.append(s)
        parts.append(_P_yn("(%d) 表%d 的 y 與 x 是否成%s？（yes＝是，no＝否）" % (i, i, rel_word), truths_fn(xs, ys)))
        raw.append({"xs": [str(Fraction(v)) for v in xs], "ys": [str(Fraction(v)) for v in ys]})
    return _spec(intro + "\n" + "\n".join(texts), parts, {variables_key: raw}, {"tables": structs})


def _g01(r):
    i1,i2=r.sample(range(len(_CTX)),2)
    def table(index,direct):
        xs=sorted(r.sample(range(1,13),4))
        xl,yl=_CTX[index]
        rates=[range(4,16),range(10,81),range(3,9),range(2,16),range(20,81),range(150,501,25)]
        k=r.choice(list(rates[index]))
        if index==2:
            if direct:
                xl="正多邊形的邊長 x（公分）"
                ys=[k*x for x in xs]
            else:
                width=r.randint(2,10)
                xl="固定寬的長方形長 x（公分）"
                ys=[2*x+2*width for x in xs]
        else:
            ys=[k*x for x in xs]
            if not direct:
                if index==5:
                    # One count includes a different cup size; all totals remain plausible.
                    ys[r.randrange(4)]+=r.choice([-50,50])
                else:
                    # Distance / price / work count can include a prior quantity or fixed fee.
                    b=r.randint(1, max(1,k//2))
                    ys=[y+b for y in ys]
        return xl,xs,yl,ys
    tabs=[table(i1,True),table(i2,False)]
    if r.random()<0.5:tabs.reverse()
    intro="下面兩張表各記錄了兩個量的對應值。請判斷每張表中，%s 是否與 %s 成正比。"%(_m("y"),_m("x"))
    return _two_tables(intro,tabs,_is_direct,"正比")


_ITEMS2 = [("水桶", "水量", "公升"), ("油箱", "油量", "公升"), ("蓄水池", "水量", "立方公尺"), ("墨水瓶", "墨水量", "毫升")]


def _g02(r):
    item, qty, unit = r.choice(_ITEMS2)
    T = r.randint(40, 200)
    rate = F(r.randint(2, 9), r.choice([1, 2]))
    ts = r.choice([[1, 2, 3, 4], [2, 4, 6, 8], [1, 3, 5, 7], [5, 10, 15, 20]])
    rem = [T - rate * t for t in ts]
    used = [rate * t for t in ts]
    if min(rem) <= 0:
        return None
    tabs = [("時間 x（分鐘）", ts, "%s剩餘的%s y（%s）" % (item, qty, unit), rem),
            ("時間 x（分鐘）", ts, "%s已用掉的%s y（%s）" % (item, qty, unit), used)]
    if r.random() < 0.5:
        tabs.reverse()
    intro = "某%s原有固定的%s，之後持續穩定地使用。兩張表分別記錄不同的量，請判斷每張表中 %s 是否與 %s 成正比。" % (
        item, qty, _m("y"), _m("x"))
    return _two_tables(intro, tabs, _is_direct, "正比")


_NAMES = ["小安", "小晴", "阿哲", "小宇", "小琪", "阿廷", "小涵", "阿凱"]


def _g03(r):
    w = F(r.randint(4, 40), 2)
    noun = r.choice(["花圃", "地毯", "操場", "畫布", "桌面", "菜園"])
    intro = "有一個長方形的%s，寬固定為 %s 公分，長為 %s 公分，面積為 %s 平方公分。" % (noun, _m(_cell(w)), _m("x"), _m("y"))
    xs = [1, 2, 3, 4]
    truth = _is_direct(xs, [w * x for x in xs])
    parts = [_P_eq("(1) 寫出 y 與 x 的關係式（例如 y=…）", _eq_direct(w)),
             _P_yn("(2) y 與 x 是否成正比？（yes＝是，no＝否）", truth)]
    return _spec(intro, parts, {"w": str(w)})


def _g04(r):
    kind = r.choice(["circ", "diam", "arc"])
    pre = "%s量了一個圓形的%s：" % (r.choice(_NAMES), r.choice(["花壇", "餐盤", "鐵環", "鼓面", "鐘面", "輪胎", "圓桌", "池塘"]))
    if kind == "circ":
        c, intro = F(2), pre + "半徑為 %s 公分，圓周長為 %s 公分。" % (_m("x"), _m("y"))
    elif kind == "diam":
        c, intro = F(1), pre + "直徑為 %s 公分，圓周長為 %s 公分。" % (_m("x"), _m("y"))
    else:
        th = r.choice([30, 45, 60, 90, 120, 135, 150, 180, 240, 270])
        c = F(th, 180)
        intro = pre + "半徑為 %s 公分，圓心角 %s 度所對的弧長為 %s 公分。" % (_m("x"), _m(th), _m("y"))
    pi_ref = F(22, 7)
    xs = [1, 2, 3, 4]
    truth = _is_direct(xs, [c * pi_ref * x for x in xs])
    parts = [_P_eq("(1) 寫出 y 與 x 的關係式（圓周率用 π 或 pi 表示）", _eq_pi(c)),
             _P_yn("(2) y 與 x 是否成正比？（yes＝是，no＝否）", truth)]
    return _spec(intro, parts, {"kind": kind, "c": str(c)})


def _g05(r):
    while True:
        p, q = r.randint(1, 15), r.randint(2, 7)
        if gcd(p, q) == 1:
            break
    k, s = F(p, q), r.randint(1, 4)
    a, b, c = q * s, p * s, r.randint(2, 20)
    if c == a:
        return None
    intro = "已知 %s 與 %s 成正比，且當 %s 時 %s。" % (_m("y"), _m("x"), _m("x=%d" % a), _m("y=%d" % b))
    parts = [_P_eq("(1) 寫出 y 與 x 的關係式", _eq_direct(k)),
             _P_num("(2) 當 %s 時，%s 是多少？" % (_m("x=%d" % c), _m("y")), k * c)]
    return _spec(intro, parts, {"a": a, "b": b, "c": c})


def _g06(r):
    while True:
        p, q = r.randint(1, 9), r.choice([1, 2, 4, 5])
        if gcd(p, q) == 1:
            break
    k = -F(p, q)
    a, x0 = r.randint(1, 6), r.randint(2, 12)
    if x0 == a:
        return None
    b, d = k * a, k * x0
    intro = "已知 %s 與 %s 成正比，且當 %s 時 %s。" % (_m("y"), _m("x"), _m("x=%d" % a), _m("y=%s" % _dec_text(b)))
    parts = [_P_eq("(1) 寫出 y 與 x 的關係式", _eq_direct(k)),
             _P_num("(2) 當 %s 時，%s 是多少？" % (_m("y=%s" % _dec_text(d)), _m("x")), x0)]
    return _spec(intro, parts, {"a": a, "b": str(b), "d": str(d)})


def _g07(r):
    k = r.choice(_nz(-6, 6))
    a = r.randint(1, 5)
    b = 0 if r.random() < 0.25 else r.choice(_nz(-9, 9))
    xs = [1, 2, 3, 4]
    t1 = all(k * xs[i + 1] > k * xs[i] for i in range(3))
    t2 = _is_direct(xs, [a * x + b for x in xs])
    s1 = "已知 %s 與 %s 成正比，且比例常數為 %s，則 %s 變大時，%s 一定也變大。" % (_m("y"), _m("x"), _m(k), _m("x"), _m("y"))
    s2 = "已知 %s，因為 %s 變大時 %s 也變大，所以 %s 與 %s 成正比。" % (_m("y=%s" % _lin(a, b)), _m("x"), _m("y"), _m("y"), _m("x"))
    parts = [_P_yn("(1) %s（yes＝是，no＝否）" % s1, t1), _P_yn("(2) %s（yes＝是，no＝否）" % s2, t2)]
    n1 = ("取 x=1、2 得 y=%d、%d，x 變大時 y 反而變小。" % (k, 2 * k)) if k < 0 else "y=%dx 且 %d>0，x 變大時 y 也變大。" % (k, k)
    n2 = ("x=0 時 y=%d≠0（或 y÷x 的值不固定），所以不是正比。" % b) if b != 0 else "y=%dx，y÷x 的值固定為 %d，是正比。" % (a, a)
    return _spec("請判斷下列兩個說法，並簡述理由（理由僅供自學，不計分）。", parts, {"k": k, "a": a, "b": b},
                 {"self_study_reference": [n1, n2]})


def _g08(r):
    w, h = r.choice(range(120, 401, 10)), r.randint(20, 200)
    intro = "某工讀生的時薪固定為 %s 元，工作 %s 小時可領薪資 %s 元。" % (_m(w), _m("x"), _m("y"))
    parts = [_P_eq("(1) 寫出 y 與 x 的關係式", _eq_direct(w)),
             _P_num("(2) 工作 %s 小時，薪資是多少元？" % _m(h), w * h)]
    return _spec(intro, parts, {"w": w, "h": h})


def _g09(r):
    while True:
        a, b = r.choice([4, 5, 6, 8, 10, 12, 15, 20, 25]), r.randint(1, 24)
        if b < a and gcd(a, b) == 1:
            break
    m = r.randint(2, 30)
    c = a * m
    intro = "某種調和飲料的濃度固定：每 %s 毫升飲料中含有 %s 毫升果汁原液。設飲料有 %s 毫升時含原液 %s 毫升。" % (
        _m(a), _m(b), _m("x"), _m("y"))
    parts = [_P_eq("(1) 寫出 y 與 x 的關係式", _eq_direct(F(b, a))),
             _P_num("(2) 飲料有 %s 毫升時，含原液多少毫升？" % _m(c), b * m)]
    return _spec(intro, parts, {"a": a, "b": b, "c": c})


def _g10(r):
    B = r.choice([120, 180, 240, 360, 420, 480, 600, 720, 840, 900, 1200])
    divs = [d for d in range(2, B // 2 + 1) if B % d == 0]
    xs = sorted(r.sample(divs, 4))
    g = r.randint(1, 3)
    y1 = [B // d for d in xs]
    y2 = [B // d + g for d in xs]
    tabs = [("單價 x（元）", xs, "可買數量 y（個）", y1),
            ("單價 x（元）", xs, "含贈品的總個數 y（個）", y2)]
    if r.random() < 0.5:
        tabs.reverse()
    intro = "小華用固定的預算買同一種商品。兩張表記錄不同的量，請判斷每張表中 %s 是否與 %s 成反比。" % (_m("y"), _m("x"))
    return _two_tables(intro, tabs, _is_inverse, "反比")


def _g11(r):
    G = r.choice([1200, 1800, 2400, 3000, 3600, 4800, 6000])
    divs = [d for d in range(20, 1201) if G % d == 0 and 2 <= G // d <= 60]
    if len(divs) < 4:
        return None
    xs1 = sorted(r.sample(divs, 4))
    ys1 = [G // d for d in xs1]
    S = r.randint(14, 40)
    xs2 = sorted(r.sample(range(2, S - 1), 4))
    ys2 = [S - x for x in xs2]
    tabs = [("每週存入金額 x（元）", xs1, "存滿目標所需週數 y（週）", ys1),
            ("男生人數 x（人）", xs2, "女生人數 y（人）", ys2)]
    if r.random() < 0.5:
        tabs.reverse()
    intro = "下面兩張表各記錄了兩個量的對應值。請判斷每張表中，%s 是否與 %s 成反比。" % (_m("y"), _m("x"))
    return _two_tables(intro, tabs, _is_inverse, "反比")


def _g12(r):
    kind = r.choice(["rect", "para", "tri"])
    A = r.randint(10, 150)
    if kind == "rect":
        intro, C = "長方形的面積固定為 %s 平方公分，長為 %s 公分，寬為 %s 公分。" % (_m(A), _m("x"), _m("y")), A
    elif kind == "para":
        intro, C = "平行四邊形的面積固定為 %s 平方公分，底為 %s 公分，高為 %s 公分。" % (_m(A), _m("x"), _m("y")), A
    else:
        intro, C = "三角形的面積固定為 %s 平方公分，底為 %s 公分，高為 %s 公分。" % (_m(A), _m("x"), _m("y")), 2 * A
    xs = [1, 2, 3, 4]
    truth = _is_inverse(xs, [F(C, x) for x in xs])
    parts = [_P_eq("(1) 寫出 x、y 的關係式（例如 xy=…）", _eq_inv(C)),
             _P_yn("(2) y 與 x 是否成反比？（yes＝是，no＝否）", truth)]
    return _spec(intro, parts, {"kind": kind, "area": A, "const": C})


def _g13(r):
    N = r.randrange(600, 4001, 50)
    noun = r.choice(["頁", "件", "個零件", "份文件"])
    intro = "某項工作總共要完成 %s %s，每天完成 %s %s，需要 %s 天才能完成。" % (_m(N), noun, _m("x"), noun, _m("y"))
    xs = [1, 2, 4, 5]
    truth = _is_inverse(xs, [F(N, x) for x in xs])
    parts = [_P_eq("(1) 寫出 x、y 的關係式（例如 xy=…）", _eq_inv(N)),
             _P_yn("(2) y 與 x 是否成反比？（yes＝是，no＝否）", truth)]
    return _spec(intro, parts, {"N": N})


def _signed_divisor(r, ab, avoid):
    f = r.choice([d for d in range(1, ab + 1) if ab % d == 0]) * r.choice([1, -1])
    return None if f == avoid else f


def _g14(r):
    a, b = r.randint(2, 9), r.randint(2, 9)
    K = -a * b
    x1, y1 = (a, -b) if r.random() < 0.5 else (-a, b)
    x0 = _signed_divisor(r, a * b, x1)
    if x0 is None:
        return None
    d = F(K, x0)
    intro = "已知 %s 與 %s 成反比，且當 %s 時 %s。" % (_m("y"), _m("x"), _m("x=%d" % x1), _m("y=%d" % y1))
    parts = [_P_eq("(1) 寫出 x、y 的關係式", _eq_inv(K)),
             _P_num("(2) 當 %s 時，%s 是多少？" % (_m("y=%d" % int(d)), _m("x")), x0)]
    return _spec(intro, parts, {"x1": x1, "y1": y1, "d": int(d)})


def _g15(r):
    a, b = r.randint(2, 9), r.randint(2, 9)
    K = -a * b
    x1, y1 = (a, -b) if r.random() < 0.5 else (-a, b)
    c = _signed_divisor(r, a * b, x1)
    if c is None:
        return None
    intro = "已知 %s 與 %s 成反比，且當 %s 時 %s。" % (_m("y"), _m("x"), _m("x=%d" % x1), _m("y=%d" % y1))
    parts = [_P_eq("(1) 寫出 x、y 的關係式", _eq_inv(K)),
             _P_num("(2) 當 %s 時，%s 是多少？" % (_m("x=%d" % c), _m("y")), F(K, c))]
    return _spec(intro, parts, {"x1": x1, "y1": y1, "c": c})


def _g16(r):
    k = r.choice(_nz(-9, 9))
    xs = [1, 2, 3, 4]
    t1 = all(F(k, xs[i + 1]) < F(k, xs[i]) for i in range(3))
    if r.random() < 0.7:
        a, b = r.randint(1, 5), r.randint(10, 30)
        stmt2, t2, n2 = _m("y=%s" % _lin(-a, b)), _is_inverse(xs, [-a * x + b for x in xs]), \
            "取 x=1、2 得 xy=%d、%d，乘積不固定，所以不是反比。" % (-a + b, 2 * (-2 * a + b))
        kind2 = "linear"
    else:
        c = r.randint(2, 12)
        stmt2, t2, n2 = _m("y=\\frac{%d}{x}" % c), _is_inverse(xs, [F(c, x) for x in xs]), \
            "xy=%d 為固定值，所以是反比。" % c
        kind2 = "inverse"
    s1 = "已知 %s 與 %s 成反比，且 %s，則 %s（%s>0）變大時，%s 一定變小。" % (
        _m("y"), _m("x"), _m("xy=%d" % k), _m("x"), _m("x"), _m("y"))
    s2 = "已知 %s，因為 %s（%s>0）變大時 %s 變小，所以 %s 與 %s 成反比。" % (stmt2, _m("x"), _m("x"), _m("y"), _m("y"), _m("x"))
    parts = [_P_yn("(1) %s（yes＝是，no＝否）" % s1, t1), _P_yn("(2) %s（yes＝是，no＝否）" % s2, t2)]
    n1 = ("xy=%d>0 時 x 變大，y=%d÷x 變小。" % (k, k)) if k > 0 else "xy=%d<0 時 x 變大，y=%d÷x 反而變大（由負的較小值向 0 靠近）。" % (k, k)
    return _spec("請判斷下列兩個說法，並簡述理由（理由僅供自學，不計分）。", parts, {"k": k, "kind2": kind2, "stmt": stmt2},
                 {"self_study_reference": [n1, n2]})


def _g17(r):
    D = r.choice([180, 240, 300, 360, 420, 480, 540, 600, 720, 840, 900])
    v = r.choice([d for d in range(10, 121) if D % d == 0])
    veh = r.choice(["火車", "公車", "貨車", "遊覽車", "高鐵列車"])
    intro = "某輛%s要行駛的路程固定為 %s 公里，行駛的速度為 %s（公里/小時），所需時間為 %s（小時）。" % (veh, _m(D), _m("x"), _m("y"))
    parts = [_P_eq("(1) 寫出 x、y 的關係式", _eq_inv(D)),
             _P_num("(2) 若速度為每小時 %s 公里，需要幾小時？" % _m(v), D // v)]
    return _spec(intro, parts, {"D": D, "v": v})


def _g18(r):
    C = r.choice([720, 900, 1080, 1200, 1440, 1800, 2400, 3600])
    y0 = r.choice([d for d in range(20, 1801) if C % d == 0 and 2 <= C // d <= 30])
    act = r.choice(["校外教學", "班級露營", "聚餐", "園遊會場地", "生日派對", "合購禮物"])
    intro = "%s的費用共 %s 元，由 %s 個人平均分攤，每人付 %s 元。" % (act, _m(C), _m("x"), _m("y"))
    parts = [_P_eq("(1) 寫出 x、y 的關係式", _eq_inv(C)),
             _P_num("(2) 若每人付 %s 元，共有幾個人分攤？" % _m(y0), C // y0)]
    return _spec(intro, parts, {"C": C, "y0": y0})


def _pick_scn(r, pools, n):
    idx = r.sample(range(len(pools)), n)
    out = []
    for i in idx:
        text, fn = pools[i](r)
        out.append((text, _samples(fn)))
    return out


def _g19(r):
    pool = _DIRECT + _INVERSE
    sc = _pick_scn(r, pool, 2)
    parts = [_P_rel("(%d) %s。%s 與 %s 成正比還是反比？" % (i, t, "y", "x"), _classify(s)) for i, (t, s) in enumerate(sc, 1)]
    if any(p["expected"] == "neither" for p in parts):
        return None
    intro = "判斷下列各情境中，%s 與 %s 的關係是正比還是反比。" % (_m("y"), _m("x"))
    return _spec(intro, parts, {"scenarios": [{"samples": s} for _, s in sc]})


def _g20(r):
    a, b = sorted(r.sample(range(1, 20), 2))
    if r.random() < 0.5:
        ks = [F(-2), F(-1, 2), F(1, 3), F(3)]
        truth = all(k * b > k * a for k in ks)
        text = "已知 %s 與 %s 成正比。當 %s 由 %s 增加為 %s 時，%s 一定也會變大。" % (
            _m("y"), _m("x"), _m("x"), _m(a), _m(b), _m("y"))
        mode, k = "unspecified", 0
    else:
        k = r.choice(_nz(-8, 8))
        truth = k * b > k * a
        text = "已知 %s 與 %s 成正比，且比例常數為 %s。當 %s 由 %s 增加為 %s 時，%s 一定也會變大。" % (
            _m("y"), _m("x"), _m(k), _m("x"), _m(a), _m(b), _m("y"))
        mode = "constant"
    return _spec(text, [_P_yn("此敘述是否正確？（yes＝是，no＝否）", truth)], {"mode": mode, "k": k, "a": a, "b": b})


def _g21(r):
    a = r.choice(_nz(-6, 6))
    b = 0 if r.random() < 0.25 else r.choice(_nz(-9, 9))
    xs = [1, 2, 3, 4]
    truth = _is_direct(xs, [a * x + b for x in xs])
    text = "已知 %s，則 %s 與 %s 成正比。" % (_m("y=%s" % _lin(a, b)), _m("y"), _m("x"))
    return _spec(text, [_P_yn("此敘述是否正確？（yes＝是，no＝否）", truth)], {"a": a, "b": b})


def _g22(r):
    a, k0 = r.randint(2, 9), r.choice(_nz(-7, 7))
    b = a * k0
    k = F(b, a)
    xs = [F(v) for v in (1, 2, 3, 4, 5)]
    ys = [k * x for x in xs]
    kind = r.choice(["yx_const", "yx_change", "xy_const"])
    if kind == "yx_const":
        stmt, truth = "只要 x 不為 0，%s 的值都一樣" % _m("y÷x"), len({y / x for x, y in zip(xs, ys)}) == 1
    elif kind == "yx_change":
        q = [y / x for x, y in zip(xs, ys)]
        stmt, truth = "當 x 不為 0 時，%s 的值會隨 %s 變大而變大" % (_m("y÷x"), _m("x")), all(q[i + 1] > q[i] for i in range(4))
    else:
        stmt, truth = "當 y 不為 0 時，%s 的值也都一樣" % _m("x÷y"), len({x / y for x, y in zip(xs, ys)}) == 1
    text = "已知 %s 與 %s 成正比，且 %s 時 %s。在這個關係中，%s。" % (_m("y"), _m("x"), _m("x=%d" % a), _m("y=%d" % b), stmt)
    return _spec(text, [_P_yn("此敘述是否正確？（yes＝是，no＝否）", truth)], {"a": a, "b": b, "kind": kind})


def _g23(r):
    if r.random() < 0.75:
        S = r.randint(10, 80)
        stmt, fn = "已知 %s，因為 %s 變大時 %s 變小，所以 %s 與 %s 成反比。" % (_m("x+y=%d" % S), _m("x"), _m("y"), _m("y"), _m("x")), \
            (lambda x, S=S: F(S) - x)
        kind, par = "sum", S
    else:
        C = r.randint(12, 120)
        stmt, fn = "已知 %s（x、y 皆為正數），因為 %s 變大時 %s 變小，所以 %s 與 %s 成反比。" % (
            _m("xy=%d" % C), _m("x"), _m("y"), _m("y"), _m("x")), (lambda x, C=C: F(C) / x)
        kind, par = "product", C
    sm = _samples(fn, (1, 2, 3, 4))
    truth = _classify(sm) == "反比"
    return _spec(stmt, [_P_yn("此敘述是否正確？（yes＝是，no＝否）", truth)], {"kind": kind, "param": par, "samples": sm})


def _g24(r):
    fam = r.choice(["k_over_x", "k_over_x", "plus_c", "shift", "x_over_k"])
    k, c = r.randint(2, 30), r.randint(1, 15)
    if fam == "k_over_x":
        form, fn = "y=\\frac{%d}{x}" % k, (lambda x: F(k) / x)
    elif fam == "plus_c":
        form, fn = "y=\\frac{%d}{x}+%d" % (k, c), (lambda x: F(k) / x + c)
    elif fam == "shift":
        form, fn = "y=\\frac{%d}{x+%d}" % (k, c), (lambda x: F(k) / (x + c))
    else:
        form, fn = "y=\\frac{x}{%d}" % k, (lambda x: x / k)
    sm = _samples(fn, (1, 2, 3, 4))
    truth = _classify(sm) == "反比"
    text = "已知 %s（x 不為 0），則 %s 與 %s 成反比。" % (_m(form), _m("y"), _m("x"))
    return _spec(text, [_P_yn("此敘述是否正確？（yes＝是，no＝否）", truth)], {"family": fam, "k": k, "c": c, "samples": sm})


def _g25(r):
    nd, ni = r.choice([1, 2]), r.choice([1, 2])
    kinds = ["D"] * nd + ["I"] * ni + ["N"] * (5 - nd - ni)
    r.shuffle(kinds)
    pools = {"D": _DIRECT, "I": _INVERSE, "N": _NEITHER}
    idx = {k: r.sample(range(len(pools[k])), kinds.count(k)) for k in pools}
    scn = []
    for k in kinds:
        text, fn = pools[k][idx[k].pop()](r)
        scn.append((text, _samples(fn)))
    letters = "ABCDE"
    cls = [_classify(s) for _, s in scn]
    dl = [letters[i] for i, c in enumerate(cls) if c == "正比"]
    il = [letters[i] for i, c in enumerate(cls) if c == "反比"]
    if not dl or not il or len(dl) + len(il) == 5:
        return None
    intro = "下列各情境中，兩個量分別以 %s、%s 表示：\n" % (_m("x"), _m("y")) + "\n".join(
        "(%s) %s" % (letters[i], scn[i][0]) for i in range(5))
    parts = [_P_set("(1) 成正比的選項（可複選）", dl, list(letters)), _P_set("(2) 成反比的選項（可複選）", il, list(letters))]
    return _spec(intro, parts, {"scenarios": [{"samples": s} for _, s in scn]})


def _g26(r):
    s = r.choice([10, 12, 15, 20, 24, 25, 30, 36, 40, 45, 48, 50])
    k = F(s, 60)
    step = 60 // gcd(s, 60)
    n = step * r.randint(1, max(1, 200 // step))
    sm = _samples(lambda x: k * x)
    intro = "某生產線每完成一項工作固定需要 %s 秒，完成 %s 項工作共需 %s 分鐘。" % (_m(s), _m("x"), _m("y"))
    parts = [_P_eq("(1) 寫出 y 與 x 的關係式", _eq_direct(k)),
             _P_rel("(2) y 與 x 成正比還是反比？", _classify(sm)),
             _P_num("(3) 完成 %s 項工作共需幾分鐘？" % _m(n), k * n)]
    return _spec(intro, parts, {"s": s, "n": n})


def _g27(r):
    p, name = r.choice([(60, "六折"), (65, "六五折"), (70, "七折"), (75, "七五折"), (80, "八折"), (85, "八五折"), (90, "九折")])
    x0 = 20 * r.randint(5, 60)
    k = F(p, 100)
    intro = "某商品以「%s」出售（成交價是原價的 %s）。設原價為 %s 元，成交價為 %s 元。" % (name, _m("\\frac{%d}{100}" % p), _m("x"), _m("y"))
    parts = [_P_eq("(1) 寫出 y 與 x 的關係式", _eq_direct(k)),
             _P_num("(2) 若成交價是 %s 元，原價是多少元？" % _m(int(k * x0)), x0)]
    return _spec(intro, parts, {"p": p, "x0": x0})


def _g28(r):
    while True:
        p, q = r.randint(1, 12), r.randint(2, 7)
        if gcd(p, q) == 1:
            break
    s, t = r.randint(1, 5), r.randint(2, 9)
    a, b, c = q * s, p * s, q * t
    d, e = r.randint(2, 12), r.randint(2, 12)
    K = d * e
    f = r.choice([v for v in range(2, K + 1) if K % v == 0 and v != e])
    parts = [_P_num("(1) 已知 %s 與 %s 成正比，且 %s 時 %s。當 %s 時，%s 是多少？" % (
        _m("y"), _m("x"), _m("x=%d" % a), _m("y=%d" % b), _m("x=%d" % c), _m("y")), F(b * c, a)),
        _P_num("(2) 已知 %s 與 %s 成反比，且 %s 時 %s。當 %s 時，%s 是多少？" % (
            _m("y"), _m("x"), _m("x=%d" % d), _m("y=%d" % e), _m("y=%d" % f), _m("x")), F(K, f))]
    return _spec("依題意回答下列問題。", parts, {"a": a, "b": b, "c": c, "d": d, "e": e, "f": f})


def _g29(r):
    V = r.choice([120, 150, 180, 240, 300, 360, 600, 720, 900, 1000])
    cone = r.random() < 0.4
    C = 3 * V if cone else V
    a_new = r.choice([d for d in range(5, 201) if C % d == 0])
    if cone:
        intro = "某錐體的體積固定為 %s 立方公分（錐體體積＝底面積×高÷3），底面積為 %s 平方公分，高為 %s 公分。" % (_m(V), _m("x"), _m("y"))
    else:
        intro = "某柱體的體積固定為 %s 立方公分，底面積為 %s 平方公分，高為 %s 公分。" % (_m(V), _m("x"), _m("y"))
    sm = _samples(lambda x: F(C) / x)
    parts = [_P_eq("(1) 寫出 x、y 的關係式（例如 xy=…）", _eq_inv(C)),
             _P_rel("(2) y 與 x 成正比還是反比？", _classify(sm)),
             _P_num("(3) 若底面積變為 %s 平方公分，高是多少公分？" % _m(a_new), F(C, a_new))]
    return _spec(intro, parts, {"cone": cone, "volume": V, "a_new": a_new})


def _g30(r):
    pool = _DIRECT + _INVERSE + _NEITHER
    sc = _pick_scn(r, pool, 2)
    parts, refs, claims = [], [], []
    for who, (text, sm) in zip(("甲", "乙"), sc):
        claimed = r.choice(REL)
        truth = _classify(sm) == claimed
        parts.append(_P_yn("%s說：%s，所以 y 與 x 成%s。（%s的說法是否正確？yes＝是，no＝否）" % (who, text, claimed, who), truth))
        rows = "；".join("x=%s 時 y=%s" % (a, b) for a, b in sm[:4])
        refs.append("取值檢驗：%s。檢查 y÷x 是否固定（正比）或 x×y 是否固定（反比）。" % rows)
        claims.append({"samples": sm, "claimed": claimed})
    intro = "甲、乙兩人各對一個情境提出看法（%s、%s 為情境中的兩個量）。請判斷兩人的說法，並簡述理由（理由僅供自學，不計分）。" % (_m("x"), _m("y"))
    return _spec(intro, parts, {"claims": claims}, {"self_study_reference": refs})


_GENS = {i: globals()["_g%02d" % i] for i in range(1, 31)}

# Source-example answer tuples: used ONLY to reject a variant identical to the source
# example (never as an oracle).  Boolean-only operations are intentionally absent.
_REFS = {
    3: ("y=6*x", "yes"), 4: ("y=2*pi*x", "yes"), 5: ("y=5*x/3", "50/3"), 6: ("y=-2*x", "3"),
    8: ("y=200*x", "24000"), 9: ("y=x/4", "60"), 12: ("x*y=24", "yes"), 13: ("x*y=2000", "yes"),
    14: ("x*y=-12", "3"), 15: ("x*y=-24", "-4"), 17: ("x*y=520", "20"), 18: ("x*y=1080", "6"),
    19: ("正比", "反比"), 25: ("B", "C,E"), 26: ("y=2*x/3", "正比", "40"), 27: ("y=4*x/5", "250"),
    28: ("12", "15"), 29: ("x*y=1000", "反比", "20"),
}


# ----------------------------------------------------------------------------
# public API
# ----------------------------------------------------------------------------
def _check_seed(seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an int")
    return seed


def _rng(order, seed, attempt):
    return random.Random("%s|%d|%d|%d" % (OPERATION_PREFIX, order, seed, attempt))


def _assemble(order, seed, spec):
    f = FORMAL[order]
    parts, answer = [], {}
    for i, p in enumerate(spec["parts"], 1):
        key = "part_%d" % i
        c = {"key": key, "label": p["label"], "input_type": p["input_type"],
             "checker": p["checker"], "equivalence_type": p["equivalence_type"]}
        if "choices" in p:
            c["choices"] = list(p["choices"])
            if p.get("multiple"):
                c["multiple"] = True
        parts.append(c)
        answer[key] = p["expected"]
    out = {
        "question_text": spec["text"],
        "question": spec["text"],
        "correct_answer": dict(answer),
        "answer": dict(answer),
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "component_id": f["source_anchor_id"],
        "problem_type_id": f["domain_operation"],
        "source_kind": f["stage"],
        "answer_contract": {"answer_type": "multi_part", "multi_part_answer_checker": "all_parts_correct",
                            "partial_credit": "per_part", "parts": parts},
        "domain_operation": f["domain_operation"],
        "source_anchor_id": f["source_anchor_id"],
        "skill_id": f["skill_id"],
        "stage": f["stage"],
        "assessment_position": f["assessment_position"],
        "seed": seed,
        "latex": True,
        "variables": spec["variables"],
        "source_qa_status": SOURCE_QA_STATUS,
    }
    for k in ("tables", "self_study_reference"):
        if k in spec:
            out[k] = spec[k]
    return out


def generate(order, seed):
    order = _check_order(order)
    seed = _check_seed(seed)
    for attempt in range(64):
        spec = _GENS[order](_rng(order, seed, attempt))
        if spec is None:
            continue
        ans = tuple(p["expected"] for p in spec["parts"])
        if _REFS.get(order) == ans:
            continue
        return _assemble(order, seed, spec)
    raise RuntimeError("no feasible variant for order %d seed %d" % (order, seed))


def _order_of(domain_operation):
    if domain_operation not in OPERATIONS:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))
    return OPERATIONS[domain_operation]


def build(seed, domain_operation, constraints=None):
    order = _order_of(domain_operation)
    if constraints:
        raise ValueError("this candidate supports no constraints; got %r" % (constraints,))
    g = generate(order, seed)
    return {"domain_operation": domain_operation, "answer": dict(g["answer"]),
            "givens": {"seed": seed, "source_anchor_id": anchor(order)}}


def validate(matrix):
    """True iff `matrix` is exactly what build() produces for its own seed/operation."""
    try:
        if not isinstance(matrix, dict) or set(matrix) != {"domain_operation", "answer", "givens"}:
            return False
        givens = matrix["givens"]
        if not isinstance(givens, dict) or set(givens) != {"seed", "source_anchor_id"}:
            return False
        return build(givens["seed"], matrix["domain_operation"]) == matrix
    except (ValueError, KeyError, TypeError):
        return False


def adapt(matrix, domain_operation, **kwargs):
    """Reconstruct the exact question payload for a validated matrix."""
    if kwargs:
        raise ValueError("unsupported adapt options: %s" % ", ".join(sorted(kwargs)))
    if not validate(matrix):
        raise ValueError("matrix failed exact-identity validation")
    if matrix["domain_operation"] != domain_operation:
        raise ValueError("domain_operation mismatch")
    return generate(_order_of(domain_operation), matrix["givens"]["seed"])


# MathB host integration; source QA is independently verified, Gencode QA pending.
import json
from random import SystemRandom
_source_generate=generate

def generate(order,seed):
    q=_source_generate(order,seed)
    q.pop("source_qa_status",None)
    q["variation_available"]=True
    q["handwriting_allowed"]=True
    c=q["answer_contract"]
    c["checker"]="multi_part_answer_checker"
    c["presentation_mode"]="multiple_inputs"
    for p in c["parts"]:
        eq=p["equivalence_type"]
        if eq in ("equivalent_ordered_ratio","simplest_integer_ratio"):
            p["required_form"]="junior_"+eq
        elif eq=="reduced_fraction":
            p["checker"]="simplest_fraction_checker"
            p["equivalence_type"]="simplest_fraction_exact"
        elif eq=="expression_equivalent":
            p["required_form"]="junior_proportional_equation"
        elif eq=="unordered_choice_set":
            p["checker"]="choice_label_checker"
            p["input_type"]="multi_select"
            p["required_form"]="junior_option_label_set"
            p["choices"]=[{"label":x,"value":x,"text":""} for x in p["choices"]]
        elif eq=="yes_no":
            p["label"]=p["label"].replace("（yes＝是，no＝否）","")
            p["choices"]=[{"label":"是","value":"是","text":"是"},{"label":"否","value":"否","text":"否"}]
            for k in ("correct_answer","answer"):
                q[k][p["key"]]={"yes":"是","no":"否"}[q[k][p["key"]]]
    prompt=q["question_text"].replace("（yes＝是，no＝否）","")
    tables=q.pop("tables",[])
    if tables:
        rows=[]
        for table in tables:
            title=table["title"]
            prompt=prompt.replace("\n"+title+"\n","\n",1)
            for row in table["rows"]:
                label=row["label"]
                values=row["values"]
                original=label+"："+ "、".join(values)
                prompt=prompt.replace("\n"+original,"",1)
                rows.append([title+" "+label,*values])
        q["table_data"]={"type":"table","interaction_mode":"readonly","rows":rows}
    q["question_text"]=q["question"]=prompt
    if "self_study_reference" in q:
        q["reference_solution"]="\n".join(q.pop("self_study_reference"))
        q["ungraded_components"]=[{"kind":"written_reason","graded":False,"reason":"reference_only"}]
    return q

def build(seed,domain_operation,constraints=None):
    if constraints:raise ValueError("unsupported constraints")
    seed=SystemRandom().getrandbits(32) if seed is None else seed
    order=_order_of(domain_operation)
    q=generate(order,seed)
    return {"domain_operation":domain_operation,"answer":q["answer"],"givens":{"seed":seed,"source_anchor_id":anchor(order)}}

def adapt(matrix,*,domain_operation,**_):
    if matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("wrong operation")
    return generate(_order_of(domain_operation),matrix["givens"]["seed"])

def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=SCOPE:return None
    try:
        s=json.loads(row.notes or "{}")["question_anchor"]
        i=s["source_order"]
        if s["publisher"]=="kangxuan" and s["anchor_id"]==anchor(i) and row.skill_id==skill_for(i) and entry_for_junior_reviewed_row(row):
            return i
    except (ValueError,KeyError,TypeError):pass
    return None

def resolve_catalog(rows):
    matched={}
    for row in rows:
        i=reviewed_order(row)
        if i is None or i in matched:return {}
        matched[i]=row.id
    if set(matched)!=set(FORMAL):return {}
    return {anchor(i):dict(textbook_example_id=matched[i],source_anchor_id=anchor(i),
                            skill_id=skill_for(i),operation=FORMAL[i]["domain_operation"],mastery_type=FORMAL[i]["domain_operation"],
                            stage=stage(i),worksheet_order=FORMAL[i]["assessment_position"],graded=True,
                            needs_drawing_review=False) for i in sorted(FORMAL)}


def grade(question,responses):
    """Host-equivalent helper for candidate integration tests."""
    from core.checkers.multi_part_answer_checker import _check_part
    result={}
    for part in question["answer_contract"]["parts"]:
        key=part["key"]
        result[key]=_check_part(student_answer=responses.get(key),expected_answer=question["correct_answer"][key],checker=part["checker"],equivalence_type=part.get("equivalence_type",""),part=part)
    correct=sum(result.values())
    return {"parts":result,"correct_count":correct,"total":len(result),"all_correct":correct==len(result)}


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
