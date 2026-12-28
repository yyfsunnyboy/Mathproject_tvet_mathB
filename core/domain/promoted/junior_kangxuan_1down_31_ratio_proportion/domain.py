"""Gencode V3 candidate: junior_high / 數學1下 / 3 比與比例式 / 3-1 比例式.

STATUS: implementer candidate built from a GPT-drafted contract whose independent
source QA is still PENDING.  Nothing here claims that QA passed.  Not run by the
implementer (no shell access); the accompanying tests must be run by the integrator.

Design
------
* Standalone: Python stdlib only (``fractions.Fraction`` and ``random.Random``).
* One distinct operation per formal parent (35 operations, ``src01`` .. ``src35``).
* Every variant is drawn from ``Random("<domain>|<order>|<seed>|<attempt>")``;
  new numbers/contexts per seed, wording written fresh.  The contract's
  ``reference_example_only`` answers are used ONLY to reject a variant whose full
  answer tuple would equal the source example; they are never used as an oracle.
* Answers are exact (``Fraction``), serialised as canonical strings.
* Grading is exact (no tolerance anywhere): see ``grade`` / ``check_part``.

INTEGRATION NOTES (explicit; nothing is faked)
----------------------------------------------
INTEGRATION_NOTES below lists what the host checkers must support.  Self-contained
reference implementations of every checker used are provided in this file
(``check_part`` / ``grade``) so the integrator can compare behaviour.
"""
import random
import re
from fractions import Fraction
from math import gcd

DOMAIN_KEY = "junior_high.kangxuan_1down_31_ratio_proportion"
OPERATION_PREFIX = "junior_kx_1down_31"
SCOPE = ("junior_high", "數學1下", "3 比與比例式", "3-1 比例式")
SOURCE_QA_STATUS = "GPT draft contract; independent source QA pending (NOT QA-passed)"

INTEGRATION_NOTES = (
    "rational_checker: equivalence_type 'rational_equivalent' = exact value equality "
    "(integer/decimal/fraction forms all accepted); 'reduced_fraction' = response text must "
    "be exactly the canonical reduced form (decimals / unreduced forms rejected).",
    "coordinate_pair_checker is reused for ratio parts 'a:b'.  Its stock behaviour (pairwise "
    "equality) is NOT enough: this candidate needs equivalence_type modes "
    "'equivalent_ordered_ratio' (positive scalar multiple), 'simplest_integer_ratio' (integers, "
    "gcd 1, expected or its simultaneous sign reversal) and 'ordered_exact_values'.  Reference "
    "implementation: check_part().  Host checker must be extended or this module's check_part used.",
    "multi_choice_checker (multiple-select, input_type 'select', multiple=True) compares the "
    "response as an unordered set of letters.  Name of the host checker is an assumption.",
    "text_short_checker with equivalence_type 'yes_no' for true/false select parts "
    "(choices ['yes','no']); synonyms 是/否/true/false are accepted by check_part only.",
    "Written reasons are self-study only (self_study_reference) and are never graded.",
    "build() supports no constraints: a non-empty `constraints` raises ValueError.",
)

_PFX = "junior_high_math_jh_1_down_3-1_"
_SK = {
    "R": "jh_數學1下_RatioAndRatioValue",
    "A": "jh_數學1下_ApplicationProblems_v2",
    "P": "jh_數學1下_Proportion",
}
# order, skill, anchor suffix, contract source kind, stage, assessment_position, question type
_ROWS = (
    (1, "R", "example_001_001", "textbook_example", "basic", None, "配方兩物料實際重量比與兩方向倍數、比值"),
    (2, "R", "in_class_practice_001_002", "in_class_practice", "basic", None, "配方容量比較為幾倍"),
    (3, "A", "example_002_003", "textbook_example", "advanced", None, "命中比例與新增量達指定率，兩階段求值"),
    (4, "A", "in_class_practice_002_004", "in_class_practice", "advanced", None, "已知成功次數與百分率反求總次數"),
    (5, "R", "example_003_005", "textbook_example", "basic", None, "三種帶正負整數/分數/小數比求最簡分數比值"),
    (6, "R", "in_class_practice_003_006", "in_class_practice", "advanced", None, "另一組帶正負整數/分數/小數比求最簡分數比值"),
    (7, "R", "in_class_practice_004_007", "in_class_practice", "advanced", None, "四選多選等值比例，至少兩正確"),
    (8, "R", "example_004_008", "textbook_example", "basic", None, "兩比例式缺末項，一正一帶負"),
    (9, "R", "in_class_practice_005_009", "in_class_practice", "advanced", None, "兩比例式缺末項與第三項，含負號"),
    (10, "R", "in_class_practice_006_010", "in_class_practice", "basic", None, "三種整數含負及分數比求最簡整數比"),
    (11, "P", "example_005_011", "textbook_example", "basic", None, "比例式缺末項及單變數一次式分居兩邊"),
    (12, "P", "in_class_practice_007_012", "in_class_practice", "advanced", None, "比例式含分數係數與變數雙項求解"),
    (13, "P", "example_006_013", "textbook_example", "basic", None, "已知兩數比與和，求兩數"),
    (14, "P", "in_class_practice_008_014", "in_class_practice", "advanced", None, "已知兩數比與差，允許負數解"),
    (15, "P", "example_007_015", "textbook_example", "basic", None, "已知兩數倍數相等，求本身比與倍數比"),
    (16, "P", "in_class_practice_009_016", "in_class_practice", "advanced", None, "另一組倍數相等及倍數比"),
    (17, "P", "example_008_017", "textbook_example", "advanced", None, "已知和差比，求變數比與差式比值"),
    (18, "P", "in_class_practice_010_018", "in_class_practice", "advanced", None, "和差比反求變數比及線性式分式比值"),
    (19, "A", "example_009_019", "textbook_example", "basic", None, "金額倍數相等，求比與已知總額分配"),
    (20, "A", "in_class_practice_011_020", "in_class_practice", "advanced", None, "數量倍數相等及差額，求兩數"),
    (21, "A", "example_010_021", "textbook_example", "basic", None, "原始里程比同向增加不同量後比改變，反求原值"),
    (22, "A", "in_class_practice_012_022", "in_class_practice", "advanced", None, "兩類人數按不同量減少後比改變，反求原值"),
    (23, "A", "example_011_023", "textbook_example", "basic", None, "比例尺圖上長度到實際公里"),
    (24, "A", "in_class_practice_013_024", "in_class_practice", "advanced", None, "平面圖比例尺兩個長寬，厘米轉實際公尺"),
    (25, "R", "in_class_practice_014_025", "concept_check", "basic", None, "判斷比與其倒數的比值敘述"),
    (26, "R", "in_class_practice_015_026", "concept_check", "basic", None, "判斷分數比是否為最簡整數比"),
    (27, "R", "in_class_practice_016_027", "concept_check", "basic", None, "含負值等比例缺項真偽"),
    (28, "P", "in_class_practice_017_028", "concept_check", "basic", None, "比例式的未知項聲稱值真偽"),
    (29, "P", "in_class_practice_018_029", "concept_check", "basic", None, "比與交叉倍數相等的方向真偽"),
    (30, "R", "exercise_001_030", "section_assessment", "assessment", 1, "兩個等容量飲品之不同糖度比例，求最簡整數比"),
    (31, "P", "exercise_002_031", "section_assessment", "assessment", 2, "含負值未知中項比例式及兩邊一次式"),
    (32, "P", "exercise_003_032", "section_assessment", "assessment", 3, "兩變數與固定數比例式，線性組合比值及位移比值"),
    (33, "A", "exercise_004_033", "section_assessment", "assessment", 4, "兩正方形邊長倍數相等，求比、總周長反求邊長"),
    (34, "A", "exercise_005_034", "section_assessment", "assessment", 5, "兩類人數原比、一類固定另一類減少後新比，求原總數"),
    (35, "P", "exercise_006_035", "challenge", "assessment", 6, "兩種對比例中兩項同加常數的論斷真偽（理由自學）"),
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
def _m(s):
    return "$%s$" % (s,)


def _fr(n, d):
    return "\\frac{%d}{%d}" % (n, d)


def _tex(x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return ("-" if x < 0 else "") + _fr(abs(x.numerator), x.denominator)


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


def _auto(r, x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    if _is_dec(x) and r.random() < 0.5:
        return _dec_text(x)
    return _tex(x)


def _neg(t):
    return "(%s)" % t if t.startswith("-") else t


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


def _lin2(a, b):
    s = ""
    for coef, var in ((a, "x"), (b, "y")):
        if coef == 0:
            continue
        c = "" if abs(coef) == 1 else str(abs(coef))
        if not s:
            s = ("-" if coef < 0 else "") + c + var
        else:
            s += ("-" if coef < 0 else "+") + c + var
    return s or "0"


def _rt(a, b):
    return _m("%s:%s" % (a, b))


def _simp(a, b):
    a, b = int(a), int(b)
    g = gcd(abs(a), abs(b))
    a //= g
    b //= g
    if a < 0:
        a, b = -a, -b
    return a, b


def _ratio_ints(u, v):
    u, v = Fraction(u), Fraction(v)
    lcm = u.denominator * v.denominator
    return _simp(u * lcm, v * lcm)


def _coprime_pair(r, lo, hi, distinct=True):
    while True:
        a, b = r.randint(lo, hi), r.randint(lo, hi)
        if gcd(a, b) == 1 and (a != b or not distinct):
            return a, b


def _nz(lo, hi):
    return [i for i in range(lo, hi + 1) if i != 0]


# ----------------------------------------------------------------------------
# answer part constructors (expected is the canonical string)
# ----------------------------------------------------------------------------
YN = ["yes", "no"]


def _P_num(label, val, reduced=False):
    return {"label": label, "input_type": "text", "checker": "rational_checker",
            "equivalence_type": "reduced_fraction" if reduced else "rational_equivalent",
            "expected": str(Fraction(val))}


def _P_ratio(label, a, b, mode="simplest_integer_ratio"):
    return {"label": label, "input_type": "text", "checker": "coordinate_pair_checker",
            "equivalence_type": mode, "expected": "%d:%d" % (int(a), int(b))}


def _P_yn(label, truth):
    return {"label": label, "input_type": "select", "checker": "text_short_checker",
            "equivalence_type": "yes_no", "choices": list(YN),
            "expected": "yes" if truth else "no"}


def _P_set(label, letters, choices):
    return {"label": label, "input_type": "select", "checker": "multi_choice_checker",
            "equivalence_type": "unordered_choice_set", "choices": list(choices),
            "multiple": True, "expected": ",".join(sorted(letters))}


def _spec(intro, parts, variables, extra=None):
    labels = [p["label"] for p in parts if p["label"]]
    d = {"text": intro + ("\n" + "\n".join(labels) if labels else ""),
         "parts": parts, "variables": variables}
    if extra:
        d.update(extra)
    return d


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


def _parse_ratio(resp):
    t = _clean(resp).replace("(", "").replace(")", "").replace("比", ":")
    ps = re.split(r"[:,]", t)
    if len(ps) != 2:
        return None
    a, b = parse_rational(ps[0]), parse_rational(ps[1])
    if a is None or b is None:
        return None
    return a, b, ps


def _chk_rational(eq, expected, resp):
    exp = Fraction(expected)
    if eq == "reduced_fraction":
        return _clean(resp) == str(exp)
    v = parse_rational(resp)
    return v is not None and v == exp


def _chk_ratio(eq, expected, resp):
    A, B = [Fraction(x) for x in expected.split(":")]
    pr = _parse_ratio(resp)
    if pr is None:
        return False
    a, b, ps = pr
    if eq == "ordered_exact_values":
        return (a, b) == (A, B)
    if eq == "equivalent_ordered_ratio":
        if A != 0:
            lam = a / A
            ok = b == lam * B
        else:
            lam = b / B
            ok = a == 0
        return ok and lam > 0
    if eq == "simplest_integer_ratio":
        if not all(re.fullmatch(r"[+-]?\d+", p) for p in ps):
            return False
        ia, ib = int(a), int(b)
        if gcd(abs(ia), abs(ib)) != 1:
            return False
        return (ia, ib) in {(int(A), int(B)), (-int(A), -int(B))}
    raise ValueError("unknown ratio mode %r" % (eq,))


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

    pi is a symbol: it is evaluated at several different rational stand-ins, so a
    decimal such as 3.14 never matches pi.  Tolerance is never used.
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
    if ck == "coordinate_pair_checker":
        return _chk_ratio(eq, expected, response)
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
# generators.  Each returns a spec dict or None (None => retry with next attempt)
# ----------------------------------------------------------------------------
_NAMES = ["小安", "小晴", "阿哲", "小宇", "小琪", "阿廷", "小涵", "阿凱"]


def _term(r, kind, neg=False):
    if kind == "int":
        v = Fraction(r.randint(2, 18))
    elif kind == "frac":
        while True:
            n, d = r.randint(1, 11), r.randint(2, 9)
            if gcd(n, d) == 1:
                break
        v = Fraction(n, d)
    else:
        while True:
            i = r.randint(3, 39)
            if i % 10:
                break
        v = Fraction(i, 10)
    if neg:
        v = -v
    return v, _text_of(v, kind)


def _text_of(v, kind):
    if kind == "int":
        return str(int(v))
    if kind == "frac":
        return _tex(v)
    return _dec_text(v)


def _pair(r, k1, k2, n1=False, n2=False, want_int=False):
    for _ in range(400):
        a, b = _term(r, k1, n1), _term(r, k2, n2)
        val = a[0] / b[0]
        if want_int:
            if val.denominator == 1 and abs(val) >= 2:
                return a, b, val
        elif val.denominator > 1:
            return a, b, val
    return None


_PAIRS01 = [("清水", "膠水"), ("麵粉", "奶油"), ("白醋", "醬油"), ("砂糖", "食鹽"),
            ("牛奶", "咖啡液"), ("橄欖油", "檸檬汁")]


def _g01(r):
    p, q = _coprime_pair(r, 1, 9)
    s = r.choice([6, 8, 10, 12, 15, 20, 25, 30, 40, 50])
    A, B = r.choice(_PAIRS01)
    wa, wb = p * s, q * s
    intro = "某配方用了%s %s 公克、%s %s 公克。請回答下列問題。" % (A, _m(wa), B, _m(wb))
    parts = [
        _P_ratio("(1) %s重量與%s重量的比（前項:後項，可寫成等值比）" % (A, B), wa, wb, "equivalent_ordered_ratio"),
        _P_num("(2) 此比的比值（%s重量÷%s重量）" % (A, B), Fraction(wa, wb)),
        _P_num("(3) %s重量是%s重量的幾倍？" % (A, B), Fraction(wa, wb)),
        _P_num("(4) %s重量是%s重量的幾倍？" % (B, A), Fraction(wb, wa)),
    ]
    return _spec(intro, parts, {"wa": wa, "wb": wb})


_PAIRS02 = [("甲罐", "乙罐"), ("大瓶", "小瓶"), ("紅壺", "藍壺"), ("A 款量杯", "B 款量杯")]


def _g02(r):
    for _ in range(200):
        ca = Fraction(r.randint(3, 80), r.choice([2, 4, 5, 10]))
        cb = Fraction(r.randint(2, 50), r.choice([2, 4, 5, 10]))
        if ca != cb and (ca / cb).denominator > 1 and ca < 40 and cb < 40:
            break
    else:
        return None
    n1, n2 = r.choice(_PAIRS02)
    intro = "某食譜中，%s的容量是 %s 公升，%s的容量是 %s 公升。" % (n1, _m(_dec_text(ca)), n2, _m(_dec_text(cb)))
    parts = [_P_num("%s的容量是%s的幾倍？" % (n1, n2), ca / cb)]
    return _spec(intro, parts, {"ca": str(ca), "cb": str(cb)})


_RATES = [(3, 5), (2, 3), (3, 4), (4, 5), (5, 6), (7, 10), (9, 10), (5, 8), (7, 8), (3, 8), (1, 2), (4, 9)]


def _rate_text(R):
    if (R * 100).denominator == 1:
        return _m("%d\\%%" % int(R * 100))
    return _m(_tex(R))


def _g03(r):
    for _ in range(500):
        u, v = r.choice(_RATES)
        m, x = r.randint(2, 16), r.randint(2, 40)
        h, t = u * m - x, v * m - x
        if h >= 2 and 10 <= t <= 90:
            break
    else:
        return None
    R = Fraction(u, v)
    nm = r.choice(_NAMES)
    intro = "%s練習投籃，已投 %s 次，投進 %s 次。" % (nm, _m(t), _m(h))
    parts = [
        _P_num("(1) 目前的命中率（投進次數÷投籃次數）是多少？", Fraction(h, t)),
        _P_num("(2) 若之後每一球都投進，需再投幾次，整體命中率才恰好達到 %s？" % _rate_text(R), x),
    ]
    return _spec(intro, parts, {"hits": h, "shots": t, "target": str(R)})


def _g04(r):
    P = r.choice([15, 20, 24, 25, 30, 35, 36, 40, 45, 48, 60, 64, 65, 72, 75, 80, 84, 85])
    for _ in range(500):
        t = r.randint(12, 200)
        if (t * P) % 100 == 0 and t * P // 100 >= 3:
            break
    else:
        return None
    s = t * P // 100
    nm = r.choice(_NAMES)
    intro = "%s投籃命中 %s 次，命中率為 %s。" % (nm, _m(s), _m("%d\\%%" % P))
    return _spec(intro, [_P_num("%s一共投了幾次？" % nm, t)], {"success": s, "percent": P})


def _g05(r):
    nf = r.choice([(True, False), (False, True)])
    its = [_pair(r, "int", "int", *nf),
           _pair(r, "frac", "frac", r.random() < 0.4, r.random() < 0.4),
           _pair(r, "dec", "dec")]
    if any(i is None for i in its):
        return None
    parts, items = [], []
    for n, (a, b, val) in enumerate(its, 1):
        parts.append(_P_num("(%d) %s 的比值（以最簡分數表示）" % (n, _rt(_neg(a[1]), _neg(b[1]))), val, reduced=True))
        items.append({"a": str(a[0]), "b": str(b[0])})
    return _spec("求下列各比的比值。", parts, {"items": items})


def _g06(r):
    i1 = _pair(r, "dec", "dec", want_int=True)
    k2 = r.choice([("int", "frac"), ("frac", "int"), ("dec", "frac"), ("frac", "dec")])
    n2 = r.choice([(True, False), (False, True)])
    i2 = _pair(r, k2[0], k2[1], *n2)
    k3 = r.choice([("dec", "int"), ("int", "dec"), ("dec", "frac")])
    n3 = r.choice([(True, False), (False, True)])
    i3 = _pair(r, k3[0], k3[1], *n3)
    if i1 is None or i2 is None or i3 is None:
        return None
    parts, items = [], []
    for n, (a, b, val) in enumerate((i1, i2, i3), 1):
        lab = "(%d) %s 的比值" % (n, _rt(_neg(a[1]), _neg(b[1])))
        parts.append(_P_num(lab + "（整數）" if n == 1 else lab + "（以最簡分數表示）", val, reduced=(n != 1)))
        items.append({"a": str(a[0]), "b": str(b[0])})
    return _spec("求下列各比的比值。", parts, {"items": items})


def _g07(r):
    a, b = _coprime_pair(r, 2, 12)
    scales = [Fraction(2), Fraction(3), Fraction(4), Fraction(5), Fraction(10), Fraction(1, 2),
              Fraction(3, 2), Fraction(5, 2), Fraction(1, 3), Fraction(2, 3), Fraction(1, 4),
              Fraction(1, 5), Fraction(1, 10)]
    nc = r.choice([2, 3])
    good = [(a * s, b * s) for s in r.sample(scales, nc)]
    pool, seen = [], set()
    cand = [(b, a)]
    for k in (1, 2, 3):
        cand += [(a + k, b), (a, b + k), (a + k, b + k), (a * (k + 1), b), (a, b * (k + 1))]
    for x, y in cand:
        if x * b != y * a and (x, y) not in seen:
            seen.add((x, y))
            pool.append((Fraction(x), Fraction(y)))
    bad = r.sample(pool, 4 - nc)
    items = good + bad
    r.shuffle(items)
    texts = [_rt(_auto(r, x), _auto(r, y)) for x, y in items]
    if len(set(texts)) != 4 or _rt(a, b) in texts:
        return None
    letters = "ABCD"
    right = [letters[i] for i, (x, y) in enumerate(items) if x * b == y * a]
    if len(right) != nc:
        return None
    intro = "下列各比中，哪些與 %s 是相等的比？（可複選）\n" % _rt(a, b) + "\n".join(
        "(%s) %s" % (letters[i], texts[i]) for i in range(4))
    parts = [_P_set("請選出所有正確的選項。", right, list(letters))]
    return _spec(intro, parts, {"base": [a, b], "options": [[str(x), str(y)] for x, y in items]})


def _g08(r):
    m, n = _coprime_pair(r, 1, 9)
    k1, k2 = r.sample(range(1, 9), 2)
    t = (m * k1, n * k1, m * k2)
    x = Fraction(t[1] * t[2], t[0])
    m2, n2 = _coprime_pair(r, 1, 9)
    j1, j2 = r.sample(range(1, 9), 2)
    s = r.choice([(-1, 1, -1), (-1, 1, 1), (1, -1, 1), (-1, -1, 1), (1, -1, -1)])
    u = (s[0] * m2 * j1, s[1] * n2 * j1, s[2] * m2 * j2)
    y = Fraction(u[1] * u[2], u[0])
    parts = [
        _P_num("(1) 解比例式 %s，求 %s。" % (_m("%d:%d=%d:x" % t), _m("x")), x),
        _P_num("(2) 解比例式 %s，求 %s。" % (_m("%s:%s=%s:y" % tuple(_neg(str(v)) for v in u), ), _m("y")), y),
    ]
    return _spec("解下列比例式。", parts, {"p1": list(t), "p2": list(u)})


def _g09(r):
    m, n = _coprime_pair(r, 1, 9)
    k1, k2 = r.sample(range(1, 9), 2)
    sg = r.choice([(-1, 1), (1, -1), (-1, -1)])
    t = (sg[0] * m * k1, n * k1, sg[1] * m * k2)
    y = Fraction(t[1] * t[2], t[0])
    m2, n2 = _coprime_pair(r, 1, 9)
    j1, j2 = r.sample(range(1, 9), 2)
    tau = r.choice([(-1, 1, 1), (1, -1, 1), (1, 1, -1), (-1, -1, 1), (-1, 1, -1), (1, -1, -1)])
    s = (tau[0] * m2 * j1, tau[1] * n2 * j1, tau[2] * n2 * j2)
    x = Fraction(s[0] * s[2], s[1])
    parts = [
        _P_num("(1) 解 %s，求 %s。" % (_m("%s:%s=%s:y" % tuple(_neg(str(v)) for v in t)), _m("y")), y),
        _P_num("(2) 解 %s，求 %s。" % (_m("%s:%s=x:%s" % tuple(_neg(str(v)) for v in s)), _m("x")), x),
    ]
    return _spec("解下列含負數的比例式。", parts, {"p1": list(t), "p2": list(s)})


def _g10(r):
    a0, b0 = _coprime_pair(r, 1, 9)
    g = r.randint(2, 9)
    a1, b1 = _coprime_pair(r, 1, 9, distinct=False)
    g1 = r.randint(2, 9)
    x1, y1 = (-a1 * g1, b1 * g1) if r.random() < 0.5 else (a1 * g1, -b1 * g1)
    while True:
        p1, p2 = r.randint(1, 9), r.randint(1, 9)
        q1, q2 = r.randint(2, 9), r.randint(2, 9)
        if gcd(p1, q1) == 1 and gcd(p2, q2) == 1 and Fraction(p1, q1) != Fraction(p2, q2):
            break
    u, v = Fraction(p1, q1), Fraction(p2, q2)
    e1, e2, e3 = (a0, b0), _simp(x1, y1), _ratio_ints(u, v)
    parts = [
        _P_ratio("(1) %s" % _rt(a0 * g, b0 * g), *e1),
        _P_ratio("(2) %s" % _rt(_neg(str(x1)), _neg(str(y1))), *e2),
        _P_ratio("(3) %s" % _rt(_tex(u), _tex(v)), *e3),
    ]
    return _spec("把下列各比化成最簡整數比（前項:後項）。", parts,
                 {"items": [[str(a0 * g), str(b0 * g)], [str(x1), str(y1)], [str(u), str(v)]]})


def _g11(r):
    a, b, c = r.randint(3, 9), r.randint(2, 12), r.randint(2, 15)
    x1 = Fraction(b * c, a)
    if x1.denominator == 1:
        return None
    for _ in range(800):
        u, v = _coprime_pair(r, 1, 7)
        lam, q = r.randint(1, 6), r.choice(_nz(-9, 9))
        x2 = v * lam - q
        p = q + (u - v) * lam
        if x2 >= 1:
            break
    else:
        return None
    parts = [
        _P_num("(1) 解 %s，求 %s。" % (_m("%d:%d=%d:x" % (a, b, c)), _m("x")), x1),
        _P_num("(2) 解 %s，求 %s。" % (_m("(%s):(%s)=%d:%d" % (_lin(1, p), _lin(1, q), u, v)), _m("x")), x2),
    ]
    return _spec("解下列比例式。", parts, {"p1": [a, b, c], "p2": {"p": p, "q": q, "u": u, "v": v}})


def _g12(r):
    for _ in range(800):
        a, b = _coprime_pair(r, 1, 6, distinct=False)
        if b < 2:
            continue
        d, e = r.sample(range(2, 10), 2)
        k = r.randint(1, 8)
        if (d * k * b) % a == 0 and (d * k * b) // a <= 200:
            x1 = Fraction(d * k * b, a)
            c = e * k
            break
    else:
        return None
    for _ in range(800):
        al, ga = r.randint(1, 4), r.randint(1, 4)
        x2 = r.randint(1, 12)
        u, v = _coprime_pair(r, 1, 6)
        lam = r.randint(1, 5)
        be, de = u * lam - al * x2, v * lam - ga * x2
        if be != 0 and de != 0 and u * ga != v * al:
            break
    else:
        return None
    parts = [
        _P_num("(1) 解 %s，求 %s。" % (_m("%sx:%d=%d:%d" % (_fr(a, b), c, d, e)), _m("x")), x1),
        _P_num("(2) 解 %s，求 %s。" % (_m("(%s):(%s)=%d:%d" % (_lin(al, be), _lin(ga, de), u, v)), _m("x")), x2),
    ]
    return _spec("解下列比例式。", parts, {
        "p1": {"a": a, "b": b, "c": c, "d": d, "e": e},
        "p2": {"al": al, "be": be, "ga": ga, "de": de, "u": u, "v": v}})


def _g13(r):
    m, n = _coprime_pair(r, 1, 9)
    k = r.randint(2, 15)
    parts = [_P_num("甲數是多少？", m * k), _P_num("乙數是多少？", n * k)]
    return _spec("甲、乙兩數的比是 %s，且兩數的和是 %s。" % (_rt(m, n), _m((m + n) * k)), parts,
                 {"m": m, "n": n, "sum": (m + n) * k})


def _g14(r):
    m, n = _coprime_pair(r, 1, 9)
    k = r.choice(_nz(-20, 20))
    if abs(k) < 2:
        return None
    if r.random() < 0.6 and k > 0:
        k = -k
    D = (m - n) * k
    parts = [_P_num("甲數是多少？", m * k), _P_num("乙數是多少？", n * k)]
    return _spec("甲、乙兩數的比是 %s，且甲數減去乙數等於 %s。" % (_rt(m, n), _m(D)), parts,
                 {"m": m, "n": n, "diff": D})


def _g15(r):
    p, q, rr, s = [r.randint(2, 9) for _ in range(4)]
    if p == q or rr == s:
        return None
    ab = _simp(q, p)
    ac = _simp(q * s, p * rr)
    parts = [_P_ratio("(1) 甲數:乙數（最簡整數比）", *ab), _P_ratio("(2) 甲數:丙數（最簡整數比）", *ac)]
    intro = "已知甲數的 %s 倍等於乙數的 %s 倍，乙數的 %s 倍等於丙數的 %s 倍（三數皆為正數）。" % (
        _m(p), _m(q), _m(rr), _m(s))
    return _spec(intro, parts, {"p": p, "q": q, "r": rr, "s": s})


def _g16(r):
    for _ in range(300):
        a, c = r.randint(1, 9), r.randint(1, 9)
        b, d = r.randint(2, 9), r.randint(2, 9)
        e, f = r.sample(range(2, 10), 2)
        if gcd(a, b) != 1 or gcd(c, d) != 1:
            continue
        AB = Fraction(c, d) / Fraction(a, b)
        if AB != 1:
            break
    else:
        return None
    BC = Fraction(f, e)
    parts = [_P_ratio("(1) 甲數:乙數（最簡整數比）", *_ratio_ints(AB, 1)),
             _P_ratio("(2) 甲數:丙數（最簡整數比）", *_ratio_ints(AB * BC, 1))]
    intro = "已知甲數的 %s 倍等於乙數的 %s 倍，乙數的 %s 倍等於丙數的 %s 倍（三數皆為正數）。" % (
        _m(_fr(a, b)), _m(_fr(c, d)), _m(e), _m(f))
    return _spec(intro, parts, {"a": a, "b": b, "c": c, "d": d, "e": e, "f": f})


def _g17(r):
    for _ in range(800):
        m, n = r.randint(1, 9), r.choice(_nz(-9, 9))
        if gcd(m, abs(n)) != 1 or m == abs(n):
            continue
        U, V = m + n, m - n
        g = gcd(abs(U), abs(V))
        U, V = U // g, V // g
        if V < 0:
            U, V = -U, -V
        co = [r.randint(-4, 4) for _ in range(4)]
        num, den = co[0] * m + co[1] * n, co[2] * m + co[3] * n
        if num == 0 or den == 0 or Fraction(num, den).denominator == 1 or (co[0], co[1]) == (co[2], co[3]):
            continue
        break
    else:
        return None
    val = Fraction(num, den)
    parts = [_P_ratio("(1) x:y（最簡整數比）", m, n),
             _P_num("(2) %s 的值" % _m("\\frac{%s}{%s}" % (_lin2(co[0], co[1]), _lin2(co[2], co[3]))), val)]
    intro = "已知 x、y 皆不為 0，且 %s。" % _m("(x+y):(x-y)=%s:%s" % (_neg(str(U)), V))
    return _spec(intro, parts, {"u": U, "v": V, "coef": co})


def _g18(r):
    for _ in range(2000):
        m, n = r.randint(1, 9), r.choice(_nz(-9, 9))
        if gcd(m, abs(n)) != 1:
            continue
        a, b, c, d = [r.choice(_nz(-4, 4)) for _ in range(4)]
        Un, Vn = a * m + b * n, c * m + d * n
        if Un == 0 or Vn == 0:
            continue
        g = gcd(abs(Un), abs(Vn))
        u, v = Un // g, Vn // g
        if v < 0:
            u, v = -u, -v
        X, Y = u * d - v * b, v * a - u * c
        if X == 0 or Y == 0 or _simp(X, Y) != (m, n):
            continue
        co = [r.randint(-4, 4) for _ in range(4)]
        num, den = co[0] * m + co[1] * n, co[2] * m + co[3] * n
        if num == 0 or den == 0 or (co[0], co[1]) == (co[2], co[3]):
            continue
        break
    else:
        return None
    parts = [_P_ratio("(1) x:y（最簡整數比）", m, n),
             _P_num("(2) %s 的值" % _m("\\frac{%s}{%s}" % (_lin2(co[0], co[1]), _lin2(co[2], co[3]))),
                    Fraction(num, den))]
    intro = "已知 x、y 皆不為 0，且 %s。" % _m("(%s):(%s)=%s:%d" % (_lin2(a, b), _lin2(c, d), _neg(str(u)), v))
    return _spec(intro, parts, {"lin1": [a, b, c, d], "u": u, "v": v, "lin2": co})


def _g19(r):
    p, q = r.sample(range(2, 10), 2)
    a, b = _simp(q, p)
    k = r.randint(3, 30)
    T = 10 * (a + b) * k
    parts = [_P_ratio("(1) 甲:乙 的金額比（最簡整數比）", a, b),
             _P_num("(2) 甲有多少元？", 10 * a * k), _P_num("(3) 乙有多少元？", 10 * b * k)]
    intro = "甲的金額的 %s 倍等於乙的金額的 %s 倍，兩人金額合計 %s 元。" % (_m(p), _m(q), _m(T))
    return _spec(intro, parts, {"p": p, "q": q, "total": T})


def _g20(r):
    p, q = r.sample(range(2, 10), 2)
    a, b = _simp(q, p)
    if a == b:
        return None
    k = r.randint(2, 15)
    D = abs(a - b) * k
    phrase = "乙數比甲數多 %s" % _m(D) if b > a else "甲數比乙數多 %s" % _m(D)
    parts = [_P_num("甲數是多少？", a * k), _P_num("乙數是多少？", b * k)]
    intro = "甲數的 %s 倍等於乙數的 %s 倍，且%s。" % (_m(p), _m(q), phrase)
    return _spec(intro, parts, {"p": p, "q": q, "diff": D, "bigger": "B" if b > a else "A"})


def _g21(r):
    for _ in range(800):
        u, v = _coprime_pair(r, 2, 9)
        k = r.randint(2, 25)
        A, B = u * k, v * k
        a, b = r.sample(range(1, 41), 2)
        if (A + a) * v == (B + b) * u:
            continue
        U, V = _simp(A + a, B + b)
        if U > 60 or V > 60:
            continue
        if Fraction(U * b - V * a, V * u - U * v) != k:
            continue
        break
    else:
        return None
    parts = [_P_num("甲車原有累計里程是多少公里？", A), _P_num("乙車原有累計里程是多少公里？", B)]
    intro = "兩輛車原有累計里程的比是 %s（甲:乙）。之後甲車再行駛 %s 公里、乙車再行駛 %s 公里，累計里程的比變成 %s。" % (
        _rt(u, v), _m(a), _m(b), _rt(U, V))
    return _spec(intro, parts, {"u": u, "v": v, "a": a, "b": b, "U": U, "V": V})


def _g22(r):
    for _ in range(800):
        u, v = _coprime_pair(r, 2, 9)
        k = r.randint(4, 25)
        A, B = u * k, v * k
        a, b = r.randint(1, min(A - 1, 30)), r.randint(1, min(B - 1, 30))
        if (A - a) * v == (B - b) * u or a == b:
            continue
        U, V = _simp(A - a, B - b)
        if Fraction(V * a - U * b, V * u - U * v) != k:
            continue
        break
    else:
        return None
    parts = [_P_num("原來男生有幾人？", A), _P_num("原來女生有幾人？", B)]
    intro = "某社團原有男生與女生人數的比是 %s。之後男生減少 %s 人、女生減少 %s 人，人數的比變成 %s。" % (
        _rt(u, v), _m(a), _m(b), _rt(U, V))
    return _spec(intro, parts, {"u": u, "v": v, "a": a, "b": b, "U": U, "V": V})


def _g23(r):
    N = r.choice([50000, 100000, 200000, 250000, 400000, 500000, 1000000, 2000000, 2500000])
    cm = Fraction(r.randint(1, 60), 2)
    km = cm * N / 100000
    nm = r.choice(["山路", "海岸線", "鐵路", "河道"])
    intro = "某地圖的比例尺是 %s。圖上一條%s長 %s 公分。" % (_rt(1, N), nm, _m(_dec_text(cm)))
    return _spec(intro, [_P_num("這條%s的實際長度是多少公里？" % nm, km)], {"scale": N, "cm": str(cm)})


def _g24(r):
    N = r.choice([50, 100, 150, 200, 250, 300, 400, 500])
    L, W = Fraction(r.randint(4, 80), 2), Fraction(r.randint(4, 60), 2)
    if L == W:
        return None
    parts = [_P_num("實際的長是多少公尺？", L * N / 100), _P_num("實際的寬是多少公尺？", W * N / 100)]
    intro = "某長方形場地的平面圖比例尺是 %s。圖上長 %s 公分、寬 %s 公分。" % (
        _rt(1, N), _m(_dec_text(L)), _m(_dec_text(W)))
    return _spec(intro, parts, {"scale": N, "L": str(L), "W": str(W)})


def _g25(r):
    a, b = r.sample(range(2, 31), 2)
    kind = r.choice(["equal", "reciprocal", "inverse_of", "sum2"])
    A, B = Fraction(a, b), Fraction(b, a)
    if kind == "equal":
        text, truth = "比 %s 的比值，與比 %s 的比值相等。" % (_rt(a, b), _rt(b, a)), A == B
    elif kind == "reciprocal":
        text, truth = "比 %s 的比值與比 %s 的比值互為倒數。" % (_rt(a, b), _rt(b, a)), A * B == 1
    elif kind == "inverse_of":
        text, truth = "比 %s 的比值，是比 %s 的比值的倒數。" % (_rt(a, b), _rt(b, a)), A == 1 / B
    else:
        text, truth = "比 %s 的比值加上比 %s 的比值，恰好等於 %s。" % (_rt(a, b), _rt(b, a), _m(2)), A + B == 2
    parts = [_P_yn("此敘述是否正確？（yes＝是，no＝否）", truth)]
    return _spec(text, parts, {"a": a, "b": b, "kind": kind})


def _g26(r):
    while True:
        p1, p2 = r.randint(1, 9), r.randint(1, 9)
        q1, q2 = r.randint(2, 9), r.randint(2, 9)
        if gcd(p1, q1) == 1 and gcd(p2, q2) == 1 and Fraction(p1, q1) != Fraction(p2, q2):
            break
    u, v = Fraction(p1, q1), Fraction(p2, q2)
    X, Y = _ratio_ints(u, v)
    variant = r.choice(["right", "scaled", "swapped", "shifted"])
    k = r.randint(2, 3)
    cx, cy = {"right": (X, Y), "scaled": (X * k, Y * k), "swapped": (Y, X), "shifted": (X + 1, Y)}[variant]
    truth = gcd(cx, cy) == 1 and cx * v == cy * u and cx > 0
    text = "把比 %s 化成最簡整數比，結果是 %s。" % (_rt(_tex(u), _tex(v)), _rt(cx, cy))
    parts = [_P_yn("此敘述是否正確？（yes＝是，no＝否）", truth)]
    return _spec(text, parts, {"u": str(u), "v": str(v), "claim": [cx, cy]})


def _g27(r):
    a, b = r.randint(2, 9), r.randint(2, 9)
    t = r.randint(1, 6)
    s = [r.choice([1, -1]) for _ in range(3)]
    if all(v == 1 for v in s):
        return None
    t1, t2, t3 = s[0] * a, s[1] * b, s[2] * a * t
    true_x = Fraction(t2 * t3, t1)
    wrong = r.choice([-true_x, true_x + r.choice([1, -1, 2, -2]), Fraction(b * a * t)])
    claim = true_x if r.random() < 0.5 else wrong
    truth = t1 * claim == t2 * t3
    text = "若 %s，則 %s。" % (_m("%s:%s=%s:x" % (_neg(str(t1)), _neg(str(t2)), _neg(str(t3)))),
                           _m("x=%s" % _tex(claim)))
    parts = [_P_yn("此敘述是否正確？（yes＝是，no＝否）", truth)]
    return _spec(text, parts, {"t": [t1, t2, t3], "claim": str(claim)})


def _g28(r):
    q, s = r.randint(2, 9), r.randint(2, 9)
    t = r.randint(2, 8)
    p = r.choice(_nz(-9, 9))
    rr = s * t
    x0 = Fraction(q * t - p)
    if x0 == 0:
        return None
    claim = r.choice([x0, x0 + r.choice([1, -1, 2]), Fraction(q * t), -x0 if x0 != -x0 else x0 + 1])
    truth = (claim + p) * s == q * rr
    text = "若 %s，則 %s。" % (_m("(%s):%d=%d:%d" % (_lin(1, p), q, rr, s)), _m("x=%s" % _tex(claim)))
    parts = [_P_yn("此敘述是否正確？（yes＝是，no＝否）", truth)]
    return _spec(text, parts, {"p": p, "q": q, "r": rr, "s": s, "claim": str(claim)})


def _g29(r):
    m, n = _coprime_pair(r, 1, 9)
    k1, k2 = r.sample(range(2, 9), 2)
    a, b, c, d = m * k1, n * k1, m * k2, n * k2
    kind = r.choice(["ab_cd", "ad_bc", "ac_bd", "outer_inner"])
    if kind == "ab_cd":
        claim, truth = "%s×%s=%s×%s" % (a, b, c, d), a * b == c * d
    elif kind == "ad_bc":
        claim, truth = "%s×%s=%s×%s" % (a, d, b, c), a * d == b * c
    elif kind == "ac_bd":
        claim, truth = "%s×%s=%s×%s" % (a, c, b, d), a * c == b * d
    else:
        claim, truth = None, a * d == b * c
    if claim is None:
        text = "已知 %s，則外項 %s 與 %s 的乘積，等於內項 %s 與 %s 的乘積。" % (_m("%d:%d=%d:%d" % (a, b, c, d)), a, d, b, c)
    else:
        text = "已知 %s，則 %s。" % (_m("%d:%d=%d:%d" % (a, b, c, d)), _m(claim))
    parts = [_P_yn("此敘述是否正確？（yes＝是，no＝否）", truth)]
    return _spec(text, parts, {"nums": [a, b, c, d], "kind": kind})


def _g30(r):
    while True:
        n1, d1 = r.randint(1, 9), r.randint(4, 20)
        if gcd(n1, d1) == 1 and n1 < d1:
            break
    P = r.randint(5, 60)
    V = r.choice([250, 300, 350, 400, 450, 500, 600])
    fa, pa = Fraction(n1, d1), Fraction(P, 100)
    swap = r.random() < 0.5
    first, second = (pa, fa) if swap else (fa, pa)
    t1 = _m("%d\\%%" % P) if swap else _m(_fr(n1, d1))
    t2 = _m(_fr(n1, d1)) if swap else _m("%d\\%%" % P)
    intro = "甲、乙兩杯飲料的容量相同，各為 %s 毫升。甲杯的含糖量佔飲料容量的 %s，乙杯的含糖量佔飲料容量的 %s。" % (_m(V), t1, t2)
    parts = [_P_ratio("甲杯與乙杯所含糖量的最簡整數比（甲:乙）", *_ratio_ints(first, second))]
    return _spec(intro, parts, {"a": str(first), "b": str(second), "volume": V})


def _g31(r):
    for _ in range(500):
        a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 9)
        s = [r.choice([1, -1]) for _ in range(3)]
        if all(v == 1 for v in s):
            continue
        t1, t3, t4 = s[0] * a, s[1] * b, s[2] * c
        x1 = Fraction(t1 * t4, t3)
        if x1.denominator > 1:
            break
    else:
        return None
    for _ in range(1500):
        al, ga = r.choice(_nz(-4, 4)), r.choice(_nz(-4, 4))
        be, de = r.choice(_nz(-9, 9)), r.choice(_nz(-9, 9))
        u, v = _coprime_pair(r, 1, 9, distinct=False)
        den = v * al - u * ga
        if den == 0:
            continue
        x2 = Fraction(u * de - v * be, den)
        if ga * x2 + de == 0 or al * x2 + be == 0 or x2.denominator == 1:
            continue
        break
    else:
        return None
    parts = [
        _P_num("(1) 解 %s，求 %s。" % (_m("%s:x=%s:%s" % (_neg(str(t1)), _neg(str(t3)), _neg(str(t4)))), _m("x")), x1),
        _P_num("(2) 解 %s，求 %s。" % (_m("(%s):(%s)=%d:%d" % (_lin(al, be), _lin(ga, de), u, v)), _m("x")), x2),
    ]
    return _spec("解下列比例式。", parts, {
        "p1": [t1, t3, t4], "p2": {"al": al, "be": be, "ga": ga, "de": de, "u": u, "v": v}})


def _g32(r):
    for _ in range(3000):
        a, b = r.choice(_nz(-9, 9)), r.choice(_nz(-9, 9))
        c, c0 = r.randint(1, 9), r.randint(2, 24)
        x, y = Fraction(a * c0, c), Fraction(b * c0, c)
        co = [r.randint(-4, 4) for _ in range(4)]
        num, den = co[0] * x + co[1] * y, co[2] * x + co[3] * y
        t = r.choice(_nz(-6, 6))
        if num == 0 or den == 0 or y + t == 0 or x + t == 0 or (co[0], co[1]) == (co[2], co[3]):
            continue
        v1, v2 = num / den, (x + t) / (y + t)
        if v1.denominator == 1 and v2.denominator == 1:
            continue
        break
    else:
        return None
    parts = [
        _P_num("(1) %s 的值" % _m("\\frac{%s}{%s}" % (_lin2(co[0], co[1]), _lin2(co[2], co[3]))), v1),
        _P_num("(2) 若 x、y 兩數都再加上 %s，求 %s 的值" % (_m(t), _m("\\frac{%s}{%s}" % (_lin(1, t, "x"), _lin(1, t, "y")))), v2),
    ]
    intro = "已知 %s。" % _m("x:y:%d=%s:%s:%d" % (c0, _neg(str(a)), _neg(str(b)), c))
    return _spec(intro, parts, {"abc": [a, b, c], "c0": c0, "lin": co, "t": t})


def _g33(r):
    p, q = r.sample(range(2, 10), 2)
    a, b = _simp(q, p)
    k = r.randint(1, 12)
    s1, s2 = a * k, b * k
    P = 4 * (s1 + s2)
    parts = [_P_ratio("(1) 甲:乙 的邊長比（最簡整數比）", a, b),
             _P_num("(2) 甲正方形的邊長是多少公分？", s1), _P_num("(3) 乙正方形的邊長是多少公分？", s2)]
    intro = "甲正方形邊長的 %s 倍等於乙正方形邊長的 %s 倍，兩個正方形的周長合計 %s 公分。" % (_m(p), _m(q), _m(P))
    return _spec(intro, parts, {"p": p, "q": q, "perimeter": P})


def _g34(r):
    for _ in range(800):
        u, v = _coprime_pair(r, 2, 9)
        k = r.randint(5, 60)
        A, B = u * k, v * k
        d = r.randint(1, B - 1)
        if A * 1 == 0 or A * (B - d) == 0:
            continue
        U, V = _simp(A, B - d)
        if U * v == V * u or U > 60 or V > 60:
            continue
        if Fraction(U * d, U * v - V * u) != k:
            continue
        break
    else:
        return None
    intro = "某社團原有男生與女生人數的比是 %s。男生人數不變、女生減少 %s 人後，男生與女生人數的比變成 %s。" % (
        _rt(u, v), _m(d), _rt(U, V))
    return _spec(intro, [_P_num("原來全社團共有幾人？", A + B)], {"u": u, "v": v, "U": U, "V": V, "d": d})


def _g35(r):
    pattern = r.choice([("diff", "same"), ("same", "diff"), ("diff", "same"), ("same", "diff"), ("diff", "diff")])
    claims, parts, notes = [], [], []
    for who, kind in zip(("甲", "乙"), pattern):
        a = r.randint(1, 9)
        b = r.choice([i for i in range(1, 10) if i != a]) if kind == "diff" else a
        t = r.randint(1, 6)
        truth = all((a * rr + t) * b == (b * rr + t) * a for rr in range(1, 6))
        text = "%s說：已知 %s（x、y 皆不為 0），不論 x、y 實際是多少，%s 都仍然等於 %s。" % (
            who, _m("x:y=%d:%d" % (a, b)), _m("(x+%d):(y+%d)" % (t, t)), _rt(a, b))
        parts.append(_P_yn("%s的說法是否正確？（yes＝是，no＝否）" % who, truth))
        claims.append({"a": a, "b": b, "t": t, "who": who, "text": text})
        notes.append(("令 x=%dr、y=%dr（r≠0），則 (x+%d):(y+%d) 的比值 (%dr+%d)/(%dr+%d) 會隨 r 改變，不是固定值。" % (a, b, t, t, a, t, b, t))
                     if not truth else ("此時 a=b，x=y，所以 x+%d 與 y+%d 永遠相等，比恆為 1:1，結論成立。" % (t, t)))
    intro = "\n".join(c["text"] for c in claims) + "\n請判斷兩人的說法，並簡述理由（理由僅供自學，不計分）。"
    spec = _spec(intro, parts, {"claims": [{"a": c["a"], "b": c["b"], "t": c["t"]} for c in claims]},
                 {"self_study_reference": notes})
    return spec


_GENS = {
    1: _g01, 2: _g02, 3: _g03, 4: _g04, 5: _g05, 6: _g06, 7: _g07, 8: _g08, 9: _g09,
    10: _g10, 11: _g11, 12: _g12, 13: _g13, 14: _g14, 15: _g15, 16: _g16, 17: _g17,
    18: _g18, 19: _g19, 20: _g20, 21: _g21, 22: _g22, 23: _g23, 24: _g24, 25: _g25,
    26: _g26, 27: _g27, 28: _g28, 29: _g29, 30: _g30, 31: _g31, 32: _g32, 33: _g33,
    34: _g34, 35: _g35,
}

# Source-example answer tuples: used ONLY to reject a variant identical to the source
# example (never as an oracle).  Boolean-only operations are intentionally absent.
_REFS = {
    1: ("200:50", "4", "4", "1/4"), 2: ("15/4",), 3: ("1/4", "19"), 4: ("30",),
    5: ("-2/3", "-8/9", "7/13"), 6: ("2", "-3/4", "-1/8"), 7: ("A,C",), 8: ("9", "42"),
    9: ("-4", "-6"), 10: ("1:2", "2:-5", "2:3"), 11: ("63/4", "32"), 12: ("18", "1"),
    13: ("12", "8"), 14: ("-75", "-105"), 15: ("4:7", "8:21"), 16: ("5:3", "35:9"),
    17: ("1:5", "-5/4"), 18: ("3:7", "-4/3"), 19: ("3:2", "300", "200"), 20: ("84", "105"),
    21: ("30", "25"), 22: ("36", "28"), 23: ("150",), 24: ("48", "20"), 30: ("9:4",),
    31: ("-18/5", "-8/7"), 32: ("-11/5", "4/3"), 33: ("5:3", "25", "15"), 34: ("500",),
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
