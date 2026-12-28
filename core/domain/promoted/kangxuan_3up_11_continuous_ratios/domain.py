# -*- coding: utf-8 -*-
"""Gencode V3 candidate for junior high 數學3上 1-1 連比例 (28 operations).

Standalone, standard library only.  Public API:
    generate(order, seed) -> payload dict
    build(*, seed, domain_operation, constraints=None) -> envelope dict
    validate(envelope, *, constraints=None) -> bool
    adapt(matrix, *, domain_operation, **_) -> payload dict
    describe(order, seed) -> dict(params, answers)   (server-side/test helper, not in payload)
"""
import base64
import random
from fractions import Fraction
from functools import reduce
from math import gcd

_RAW_DOMAIN_KEY = "junior_kangxuan_3up_11_continuous_ratios"
_PREFIX = "junior_high_math_jh_3_up_1-1_"
_RC = "jh_數學3上_ContinuousRatio"
_PA = "jh_數學3上_ContinuousProportionAndApplication"
NUM, YN, ABC = "number", "yes_no", "A_B_C"
_IP, _EX, _XR = "in_class_practice", "textbook_example", "textbook_exercise"

# order, anchor tail, source_kind, stage, assessment_position, skill, modes
_TABLE = [
    (1, "in_class_practice_001_001", _IP, "advanced", None, _RC, [NUM] * 7),
    (2, "in_class_practice_002_002", _IP, "advanced", None, _RC, [NUM] * 2),
    (3, "example_001_003", _EX, "basic", None, _RC, [NUM] * 3),
    (4, "in_class_practice_003_004", _IP, "advanced", None, _RC, [NUM] * 3),
    (5, "example_002_005", _EX, "basic", None, _RC, [NUM] * 3),
    (6, "in_class_practice_004_006", _IP, "advanced", None, _RC, [NUM] * 3),
    (7, "example_003_007", _EX, "basic", None, _RC, [NUM] * 7),
    (8, "in_class_practice_005_008", _IP, "advanced", None, _RC, [NUM] * 3),
    (9, "example_004_009", _EX, "basic", None, _PA, [NUM] * 2),
    (10, "in_class_practice_006_010", _IP, "advanced", None, _PA, [NUM] * 2),
    (11, "in_class_practice_007_011", _IP, "advanced", None, _PA, [YN, ABC]),
    (12, "example_005_012", _EX, "basic", None, _PA, [NUM] * 6),
    (13, "in_class_practice_008_013", _IP, "advanced", None, _PA, [NUM] * 6),
    (14, "example_006_014", _EX, "basic", None, _PA, [NUM] * 3),
    (15, "in_class_practice_009_015", _IP, "advanced", None, _PA, [NUM] * 3),
    (16, "example_007_016", _EX, "basic", None, _PA, [NUM] * 2),
    (17, "in_class_practice_010_017", _IP, "advanced", None, _PA, [NUM]),
    (18, "in_class_practice_011_018", _IP, "basic", None, _RC, [YN]),
    (19, "in_class_practice_012_019", _IP, "basic", None, _RC, [YN]),
    (20, "in_class_practice_013_020", _IP, "basic", None, _RC, [YN]),
    (21, "in_class_practice_014_021", _IP, "basic", None, _PA, [YN]),
    (22, "exercise_001_022", _XR, "assessment", 1, _RC, [NUM] * 6),
    (23, "exercise_002_023", _XR, "assessment", 2, _RC, [NUM] * 3),
    (24, "exercise_003_024", _XR, "assessment", 3, _PA, [NUM] * 4),
    (25, "exercise_004_025", _XR, "assessment", 4, _PA, [NUM] * 2),
    (26, "exercise_005_026", _XR, "assessment", 5, _PA, [NUM] * 3),
    (27, "exercise_006_027", _XR, "assessment", 6, _PA, [NUM]),
    (28, "exercise_007_028", _XR, "assessment", 7, _PA, [YN, ABC, YN, ABC]),
]

_INFO = {}
_BY_OP = {}
for _o, _tail, _sk, _st, _pos, _skill, _modes in _TABLE:
    _name = "junior_kx_3up_11_src%02d" % _o
    _INFO[_o] = {"order": _o, "operation": _name, "anchor": _PREFIX + _tail,
                 "source_kind": _sk, "stage": _st, "assessment_position": _pos,
                 "skill_id": _skill, "modes": _modes}
    _BY_OP[_name] = _INFO[_o]
VISUAL_ORDERS = (16, 17, 27)

# ---------------------------------------------------------------- helpers


def _lcm(a, b):
    return abs(a * b) // gcd(a, b)


def _gcd_all(xs):
    return reduce(gcd, [abs(int(x)) for x in xs], 0)


def _norm(vals):
    """Simplest integer ratio of rational values; first nonzero entry positive."""
    vals = [Fraction(v) for v in vals]
    den = reduce(_lcm, [v.denominator for v in vals], 1)
    ints = [int(v * den) for v in vals]
    g = _gcd_all(ints)
    if g == 0:
        raise ValueError("zero ratio")
    ints = [i // g for i in ints]
    for i in ints:
        if i != 0:
            if i < 0:
                ints = [-j for j in ints]
            break
    return tuple(ints)


def _f(q):
    """Display a rational inside LaTeX math: integer, terminating decimal, or fraction."""
    q = Fraction(q)
    if q.denominator == 1:
        return str(q.numerator)
    d = q.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    sign = "-" if q < 0 else ""
    if d == 1:
        k = 1
        while (q * 10 ** k).denominator != 1:
            k += 1
        n = abs(int(q * 10 ** k))
        s = str(n).rjust(k + 1, "0")
        return sign + s[:-k] + "." + s[-k:]
    return "%s\\frac{%d}{%d}" % (sign, abs(q.numerator), q.denominator)


def _tex(s):
    return "\\(" + s + "\\)"


def _R(vals):
    return ":".join(_f(v) for v in vals)


def _TR(vals):
    return _tex(_R(vals))


def _coef(c, v):
    return v if c == 1 else "%d%s" % (c, v)


def _lin(coefs, vs):
    out = ""
    for c, v in zip(coefs, vs):
        if c == 0:
            continue
        a = abs(c)
        term = v if a == 1 else "%d%s" % (a, v)
        if not out:
            out = ("-" if c < 0 else "") + term
        else:
            out += (" - " if c < 0 else " + ") + term
    return out


def _until(rng, make, ok, tries=5000):
    for _ in range(tries):
        v = make()
        if ok(v):
            return v
    raise RuntimeError("no valid parameters")


def _prop(u, v):
    n = len(u)
    return all(u[i] * v[j] == u[j] * v[i] for i in range(n) for j in range(n))


def _np(label):
    return {"mode": NUM, "label": label}


def _yn(label):
    return {"mode": YN, "label": label}


def _abc(label):
    return {"mode": ABC, "label": label}


def _options(rng, texts, correct):
    keys = list(texts)
    rng.shuffle(keys)
    lines = ["%s. %s" % ("ABC"[i], texts[k]) for i, k in enumerate(keys)]
    return keys, lines, "ABC"[keys.index(correct)]


def _yes(b):
    return "是" if b else "否"


LET = [("x", "y", "z"), ("a", "b", "c"), ("m", "n", "k")]
CTX3 = [
    ("果汁", "牛奶", "蜂蜜", "毫升", "調製一杯特調飲品"),
    ("紅色顏料", "黃色顏料", "白色顏料", "毫升", "調配油漆"),
    ("麵粉", "砂糖", "奶油", "公克", "製作餅乾麵團"),
    ("鹽", "糖", "醬油", "公克", "調製滷汁"),
    ("綠茶", "鮮奶", "糖漿", "毫升", "調製奶茶"),
    ("沙拉油", "醋", "檸檬汁", "毫升", "調製沙拉醬"),
]
_RATIO_NOTE = "（每格只填一個數；比要化成最簡整數比）"


def _coprime_triple(rng, lo=1, hi=9, distinct=False):
    def ok(t):
        return _gcd_all(t) == 1 and (len(set(t)) == 3 if distinct else len(set(t)) >= 2)
    return _until(rng, lambda: [rng.randint(lo, hi) for _ in range(3)], ok)


def _tri_labels(tag, names, extra=""):
    return [_np("%s %s 連比的第%d項（%s）%s" % (tag, ":".join(names), i + 1, names[i], extra))
            for i in range(3)]


# ---------------------------------------------------------------- operations


def _op01(rng, seed):
    names = list(CTX3[rng.randrange(len(CTX3))])
    n1, n2, n3, u, act = names
    nm = [n1, n2, n3]
    base = _until(rng, lambda: [rng.randint(1, 9) for _ in range(3)],
                  lambda b: len(set(b)) == 3 and _gcd_all(b) == 1)
    k = rng.randint(2, 6)
    qs = [b * k for b in base]
    pairs = sorted(rng.sample([(0, 1), (0, 2), (1, 2)], 2))
    ans = list(_norm(qs))
    parts = [_np("(1) %s：%s：%s 的第%d項（%s）" % (n1, n2, n3, i + 1, nm[i])) for i in range(3)]
    lines = ["(1) %s：%s：%s（第1～3格）" % (n1, n2, n3)]
    cell = 4
    for idx, (i, j) in enumerate(pairs):
        ans += list(_norm((qs[i], qs[j])))
        for t in range(2):
            parts.append(_np("(%d) %s：%s 的第%d項（%s）" % (idx + 2, nm[i], nm[j], t + 1, nm[(i, j)[t]])))
        lines.append("(%d) %s：%s（第%d、%d格）" % (idx + 2, nm[i], nm[j], cell, cell + 1))
        cell += 2
    text = ("%s時，用了%s %d%s、%s %d%s、%s %d%s。請把下列各比化成最簡整數比%s：\n%s"
            % (act, n1, qs[0], u, n2, qs[1], u, n3, qs[2], u, _RATIO_NOTE, "\n".join(lines)))
    g = _gcd_all(qs)
    sol = ["三種用量為 %s，最大公因數為 %d，同除後得 %s。" % (qs, g, _R(_norm(qs)))]
    for (i, j) in pairs:
        sol.append("%s：%s = %d：%d，約分得 %s。" % (nm[i], nm[j], qs[i], qs[j], _R(_norm((qs[i], qs[j])))))
    return {"text": text, "parts": parts, "answers": ans, "solution": sol,
            "params": {"quantities": qs, "pairs": [list(p) for p in pairs]}}


def _op02(rng, seed):
    t = _coprime_triple(rng, 2, 9)
    f = rng.randrange(3)
    k = t[f] * rng.randint(2, 9) if rng.random() < 0.6 else rng.randint(5, 60)
    unk = [i for i in range(3) if i != f]
    letters = iter(["x", "y"])
    right = [str(k) if i == f else next(letters) for i in range(3)]
    ans = [Fraction(k * t[i], t[f]) for i in unk]
    text = ("已知 %s，其中 x、y 為未知的數。求 x、y 的值（可填整數、分數或小數）。"
            % _tex(_R(t) + " = " + ":".join(right)))
    sol = ["比例中已知的一項為 %d，對應原比的 %d，倍率為 %d/%d。" % (k, t[f], k, t[f]),
           "x = %s，y = %s。" % (ans[0], ans[1])]
    return {"text": text, "parts": [_np("x 的值"), _np("y 的值")], "answers": ans, "solution": sol,
            "params": {"ratio": t, "fixed_index": f, "fixed_value": k}}


def _op03(rng, seed):
    v = rng.choice(LET)
    p, m, q = _until(rng, lambda: [rng.randint(1, 12) for _ in range(3)],
                     lambda t: t[0] != t[1] and t[1] != t[2] and t[1] >= 2)
    ans = _norm((p, m, q))
    text = ("已知 %s、%s，且 %s、%s、%s 皆不為 0。求 %s 的最簡整數比%s。"
            % (_tex("%s:%s = %d:%d" % (v[0], v[1], p, m)), _tex("%s:%s = %d:%d" % (v[1], v[2], m, q)),
               v[0], v[1], v[2], _tex(":".join(v)), _RATIO_NOTE))
    sol = ["兩個比中的 %s 同為 %d，可直接連接：%s。" % (v[1], m, _R((p, m, q))), "約分後得 %s。" % _R(ans)]
    return {"text": text, "parts": _tri_labels("", v), "answers": list(ans), "solution": sol,
            "params": {"pair1": [p, m], "pair2": [m, q]}}


def _op04(rng, seed):
    v = rng.choice(LET)
    p, q, m = _until(rng, lambda: [rng.randint(1, 12) for _ in range(3)],
                     lambda t: len(set(t)) >= 2 and t[2] >= 2)
    ans = _norm((p, q, m))
    text = ("已知 %s、%s，且 %s、%s、%s 皆不為 0。求 %s 的最簡整數比%s。"
            % (_tex("%s:%s = %d:%d" % (v[0], v[2], p, m)), _tex("%s:%s = %d:%d" % (v[1], v[2], q, m)),
               v[0], v[1], v[2], _tex(":".join(v)), _RATIO_NOTE))
    sol = ["兩個比中的 %s 同為 %d，因此 %s = %d:%d:%d。" % (v[2], m, ":".join(v), p, q, m),
           "約分後得 %s。" % _R(ans)]
    return {"text": text, "parts": _tri_labels("", v), "answers": list(ans), "solution": sol,
            "params": {"pair1": [p, m], "pair2": [q, m]}}


def _op05(rng, seed):
    v = rng.choice(LET)

    def mk():
        return [rng.randint(2, 9), rng.randint(1, 12), rng.randint(2, 9), rng.randint(1, 12)]

    def ok(t):
        p, q, s, r = t
        L = _lcm(p, s)
        return p != s and L != p and L != s
    p, q, s, r = _until(rng, mk, ok)
    L = _lcm(p, s)
    ans = _norm((L, q * L // p, r * L // s))
    text = ("已知 %s、%s，且 %s、%s、%s 皆不為 0。求 %s 的最簡整數比%s。"
            % (_tex("%s:%s = %d:%d" % (v[0], v[1], p, q)), _tex("%s:%s = %d:%d" % (v[0], v[2], s, r)),
               v[0], v[1], v[2], _tex(":".join(v)), _RATIO_NOTE))
    sol = ["%s 的係數 %d 與 %d 的最小公倍數為 %d。" % (v[0], p, s, L),
           "第一個比乘以 %d、第二個比乘以 %d，得 %s = %d:%d:%d。" % (L // p, L // s, ":".join(v), L, q * L // p, r * L // s),
           "最簡整數比為 %s。" % _R(ans)]
    return {"text": text, "parts": _tri_labels("", v), "answers": list(ans), "solution": sol,
            "params": {"pair1": [p, q], "pair2": [s, r]}}


def _op06(rng, seed):
    v = rng.choice(LET)
    want_simplify = rng.random() < 0.6

    def mk():
        return [rng.randint(1, 12), rng.randint(2, 9), rng.randint(2, 9), rng.randint(1, 12)]

    def ok(t):
        p, q, s, r = t
        if q == s:
            return False
        L = _lcm(q, s)
        raw = (p * L // q, L, r * L // s)
        return (_gcd_all(raw) > 1) == want_simplify
    p, q, s, r = _until(rng, mk, ok)
    L = _lcm(q, s)
    raw = (p * L // q, L, r * L // s)
    ans = _norm(raw)
    text = ("已知 %s、%s，且 %s、%s、%s 皆不為 0。求 %s 的最簡整數比%s。"
            % (_tex("%s:%s = %d:%d" % (v[0], v[1], p, q)), _tex("%s:%s = %d:%d" % (v[1], v[2], s, r)),
               v[0], v[1], v[2], _tex(":".join(v)), _RATIO_NOTE))
    sol = ["%s 的係數 %d 與 %d 的最小公倍數為 %d。" % (v[1], q, s, L),
           "兩個比分別乘以 %d、%d，得 %s = %d:%d:%d。" % (L // q, L // s, ":".join(v), raw[0], raw[1], raw[2]),
           "約分後得 %s。" % _R(ans)]
    return {"text": text, "parts": _tri_labels("", v), "answers": list(ans), "solution": sol,
            "params": {"pair1": [p, q], "pair2": [s, r]}}


def _pair_coprime(rng, lo=1, hi=9):
    return _until(rng, lambda: (rng.randint(lo, hi), rng.randint(lo, hi)),
                  lambda t: t[0] != t[1] and gcd(t[0], t[1]) == 1)


def _op07(rng, seed):
    x, y, z = rng.choice(LET)
    p, q = _pair_coprime(rng)
    r, s = _pair_coprime(rng)
    m1, m2 = rng.choice([1, 1, 2, 3]), rng.choice([1, 1, 2, 3])
    e1 = (m1 * q, m1 * p)  # e1[0]*x = e1[1]*y
    e2 = (m2 * s, m2 * r)  # e2[0]*y = e2[1]*z
    tri = _norm((Fraction(p, q), 1, Fraction(s, r)))
    ans = [p, q, r, s] + list(tri)
    text = ("已知 %s、%s、%s 皆不為 0，且 %s、%s。請以最簡整數比回答，每格只填一個數：\n"
            "(1) %s（第1、2格）\n(2) %s（第3、4格）\n(3) %s（第5～7格）"
            % (x, y, z, _tex("%s%s = %s%s" % (_coef(e1[0], x), "", _coef(e1[1], y), "")),
               _tex("%s = %s" % (_coef(e2[0], y), _coef(e2[1], z))),
               _tex("%s:%s" % (x, y)), _tex("%s:%s" % (y, z)), _tex("%s:%s:%s" % (x, y, z))))
    parts = [_np("(1) %s:%s 的第%d項" % (x, y, i + 1)) for i in range(2)]
    parts += [_np("(2) %s:%s 的第%d項" % (y, z, i + 1)) for i in range(2)]
    parts += [_np("(3) %s:%s:%s 的第%d項" % (x, y, z, i + 1)) for i in range(3)]
    sol = ["由 %d%s = %d%s 得 %s:%s = %d:%d。" % (e1[0], x, e1[1], y, x, y, p, q),
           "由 %d%s = %d%s 得 %s:%s = %d:%d。" % (e2[0], y, e2[1], z, y, z, r, s),
           "以 %s 的係數取最小公倍數合併，得 %s = %s。" % (y, ":".join((x, y, z)), _R(tri))]
    return {"text": text, "parts": parts, "answers": ans, "solution": sol,
            "params": {"eq1": list(e1), "eq2": list(e2)}}


def _op08(rng, seed):
    x, y, z = rng.choice(LET)

    def mk():
        return [rng.randint(2, 9), rng.randint(2, 9), rng.randint(1, 9), rng.randint(1, 9)]

    def ok(t):
        a, b, c, d = t
        return c != a and d != b and (c % a != 0 or d % b != 0)
    a, b, c, d = _until(rng, mk, ok)
    tri = _norm((Fraction(c, a), Fraction(d, b), 1))
    text = ("已知 %s、%s、%s 皆不為 0，且 %s、%s。求 %s 的最簡整數比%s。"
            % (x, y, z, _tex("%s = %s" % (_coef(a, x), _coef(c, z))), _tex("%s = %s" % (_coef(b, y), _coef(d, z))),
               _tex("%s:%s:%s" % (x, y, z)), _RATIO_NOTE))
    sol = ["由 %dx = %dz 得 x:z = %d:%d，即 x = (%d/%d)z。" % (a, c, c, a, c, a),
           "由 %dy = %dz 得 y:z = %d:%d，即 y = (%d/%d)z。" % (b, d, d, b, d, b),
           "x:y:z = %s:%s:1，同乘分母的最小公倍數後得 %s。" % (Fraction(c, a), Fraction(d, b), _R(tri))]
    return {"text": text, "parts": _tri_labels("", (x, y, z)), "answers": list(tri), "solution": sol,
            "params": {"eq1": [a, c], "eq2": [b, d]}}


def _op09(rng, seed):
    x, y, z = rng.choice(LET)
    v = (x, y, z)
    t = _coprime_triple(rng, 2, 9)
    f = rng.randrange(3)
    unk = [i for i in range(3) if i != f]

    def ok(k):
        return any((k * t[i]) % t[f] != 0 for i in unk)
    k = _until(rng, lambda: rng.randint(3, 40), ok)
    ans = [Fraction(k * t[i], t[f]) for i in unk]
    text = ("已知 %s，且 %s。求 %s、%s 的值（可填分數或小數）。"
            % (_tex("%s:%s:%s = %s" % (x, y, z, _R(t))), _tex("%s = %d" % (v[f], k)), v[unk[0]], v[unk[1]]))
    sol = ["%s : %s = %d : %d，所以 %s = %d × %d/%d = %s。" % (v[unk[0]], v[f], t[unk[0]], t[f], v[unk[0]], k, t[unk[0]], t[f], ans[0]),
           "同理 %s = %d × %d/%d = %s。" % (v[unk[1]], k, t[unk[1]], t[f], ans[1])]
    return {"text": text, "parts": [_np("%s 的值" % v[unk[0]]), _np("%s 的值" % v[unk[1]])], "answers": ans,
            "solution": sol, "params": {"ratio": t, "known_index": f, "known_value": k, "unknown_indices": unk}}


def _op10(rng, seed):
    n1, n2, n3, u, act = CTX3[rng.randrange(len(CTX3))]
    nm = [n1, n2, n3]
    t = _coprime_triple(rng, 2, 9, distinct=True)

    def amount():
        return Fraction(rng.randint(4, 60)) + (Fraction(1, 2) if rng.random() < 0.4 else 0)
    i1 = rng.randrange(3)
    j1 = rng.choice([i for i in range(3) if i != i1])
    while True:
        i2 = rng.randrange(3)
        j2 = rng.choice([i for i in range(3) if i != i2])
        if (i2, j2) != (i1, j1):
            break
    v1, v2 = amount(), amount()
    ans = [v1 * t[j1] / t[i1], v2 * t[j2] / t[i2]]
    text = ("%s時，%s、%s、%s 的用量比固定為 %s。\n"
            "(1) 若用了%s %s%s，則需要%s多少%s？（第1格）\n"
            "(2) 另一次用了%s %s%s，則需要%s多少%s？（第2格）\n可填整數、分數或小數。"
            % (act, n1, n2, n3, _TR(t), nm[i1], _tex(_f(v1)), u, nm[j1], u,
               nm[i2], _tex(_f(v2)), u, nm[j2], u))
    sol = ["(1) %s = %s × %d/%d = %s。" % (nm[j1], v1, t[j1], t[i1], ans[0]),
           "(2) %s = %s × %d/%d = %s。" % (nm[j2], v2, t[j2], t[i2], ans[1])]
    return {"text": text, "parts": [_np("(1) %s 的用量（%s）" % (nm[j1], u)), _np("(2) %s 的用量（%s）" % (nm[j2], u))],
            "answers": ans, "solution": sol,
            "params": {"ratio": t, "scenarios": [[i1, str(v1), j1], [i2, str(v2), j2]]}}


def _op11(rng, seed):
    a, b, c = rng.choice(LET)
    p, q, r = rng.sample(range(1, 10), 3)
    truth = (seed % 2 == 0)
    claim = "div" if truth else rng.choice(["swap", "mul"])
    claims = {
        "div": "\\frac{%s}{%d}=\\frac{%s}{%d}=\\frac{%s}{%d}" % (a, p, b, q, c, r),
        "swap": "\\frac{%s}{%d}=\\frac{%s}{%d}=\\frac{%s}{%d}" % (a, q, b, p, c, r),
        "mul": "%d%s=%d%s=%d%s" % (p, a, q, b, r, c),
    }
    reasons = {
        "div": "設 %s 時，各式皆等於 \\(k\\)，也就是每一項都除以自己對應的比值項。"
               % _tex("%s=%dk,\\ %s=%dk,\\ %s=%dk" % (a, p, b, q, c, r)),
        "swap": "各項必須除以自己對應的比值項；把 %d 與 %d 對調後，%s 與 %s 一般不相等。"
                % (p, q, _tex("\\frac{%s}{%d}" % (a, q)), _tex("\\frac{%s}{%d}" % (b, p))),
        "mul": "代入 %s 後，%s 一般不相等，只有相除才會得到相同的值 \\(k\\)。"
               % (_tex("%s=%dk,\\ %s=%dk,\\ %s=%dk" % (a, p, b, q, c, r)),
                  _tex("%d%s=%dk,\\ %d%s=%dk,\\ %d%s=%dk" % (p, a, p * p, q, b, q * q, r, c, r * r))),
    }
    order, lines, letter = _options(rng, reasons, claim)
    text = ("已知 %s（%s、%s、%s 皆不為 0）。小安主張：%s。\n"
            "請判斷這個主張是否一定成立（是＝成立，否＝不成立），再選出最能說明的理由。\n%s"
            % (_tex("%s:%s:%s = %d:%d:%d" % (a, b, c, p, q, r)), a, b, c, _tex(claims[claim]), "\n".join(lines)))
    sol = ["設 %s=%dk、%s=%dk、%s=%dk（k≠0）後代入主張中的式子檢查。" % (a, p, b, q, c, r),
           "主張%s，理由為選項 %s。" % ("成立" if truth else "不成立", letter)]
    return {"text": text, "parts": [_yn("主張是否成立"), _abc("最適當的理由")], "answers": [_yes(truth), letter],
            "solution": sol, "params": {"ratio": [p, q, r], "claim": claim, "option_order": order}}


def _op12(rng, seed):
    a, b, c = rng.choice(LET[:2])
    for _ in range(2000):
        p, q = _pair_coprime(rng, 1, 9)
        r, s = _pair_coprime(rng, 1, 9)
        X, Y, Z = _norm((Fraction(p, q), 1, Fraction(s, r)))
        if len({X, Y, Z}) == 3 and X + Y + Z <= 40:
            break
    mult = _until(rng, lambda: [rng.randint(1, 4) for _ in range(3)], lambda m: len(set(m)) >= 2)
    r1 = _norm((mult[0] * X, mult[1] * Y, mult[2] * Z))
    r2 = _norm((X - Y, Y - Z, Z - X))
    e1 = "%s:%s:%s" % (_coef(mult[0], a), _coef(mult[1], b), _coef(mult[2], c))
    text = ("已知 %s、%s（%s、%s、%s 皆為正數）。請求下列各比的最簡整數比，每格只填一個整數：\n"
            "(1) %s（第1～3格）\n(2) %s（第4～6格）\n"
            "符號規定：比中若有負數請保留負號；化成最簡整數比後，若第一個不為 0 的項是負數，請同乘 −1，使它為正。"
            % (_tex("%s:%s = %d:%d" % (a, b, p, q)), _tex("%s:%s = %d:%d" % (b, c, r, s)), a, b, c,
               _tex(e1), _tex("(%s-%s):(%s-%s):(%s-%s)" % (a, b, b, c, c, a))))
    parts = [_np("(1) %s 的第%d項" % (e1, i + 1)) for i in range(3)]
    parts += [_np("(2) (%s−%s):(%s−%s):(%s−%s) 的第%d項" % (a, b, b, c, c, a, i + 1)) for i in range(3)]
    sol = ["合併得 %s:%s:%s = %d:%d:%d。" % (a, b, c, X, Y, Z),
           "(1) %s = %s。" % (e1, _R(r1)),
           "(2) (%d−%d):(%d−%d):(%d−%d) = %d:%d:%d，約分並讓第一個非零項為正得 %s。"
           % (X, Y, Y, Z, Z, X, X - Y, Y - Z, Z - X, _R(r2))]
    return {"text": text, "parts": parts, "answers": list(r1) + list(r2), "solution": sol,
            "params": {"pair1": [p, q], "pair2": [r, s], "multipliers": mult}}


def _op13(rng, seed):
    a, b, c = rng.choice(LET[:2])
    for _ in range(2000):
        p, q = _pair_coprime(rng, 1, 9)
        r, s = _pair_coprime(rng, 1, 9)
        X, Y, Z = _norm((Fraction(p, q), 1, Fraction(s, r)))
        if X + Y + Z <= 40:
            break
    mult = _until(rng, lambda: [rng.randint(1, 4) for _ in range(3)], lambda m: len(set(m)) >= 2)
    r1 = _norm((mult[0] * X, mult[1] * Y, mult[2] * Z))
    r2 = _norm((X + Y, Y + Z, Z + X))
    e1 = "%s:%s:%s" % (_coef(mult[0], a), _coef(mult[1], b), _coef(mult[2], c))
    text = ("已知 %s、%s（%s、%s、%s 皆為正數）。請求下列各比的最簡整數比，每格只填一個整數：\n"
            "(1) %s（第1～3格）\n(2) %s（第4～6格）"
            % (_tex("%s:%s = %d:%d" % (a, b, p, q)), _tex("%s:%s = %d:%d" % (b, c, r, s)), a, b, c,
               _tex(e1), _tex("(%s+%s):(%s+%s):(%s+%s)" % (a, b, b, c, c, a))))
    parts = [_np("(1) %s 的第%d項" % (e1, i + 1)) for i in range(3)]
    parts += [_np("(2) (%s+%s):(%s+%s):(%s+%s) 的第%d項" % (a, b, b, c, c, a, i + 1)) for i in range(3)]
    sol = ["合併得 %s:%s:%s = %d:%d:%d。" % (a, b, c, X, Y, Z),
           "(1) %s = %s。" % (e1, _R(r1)),
           "(2) 兩兩相加得 %d:%d:%d，最簡整數比為 %s。" % (X + Y, Y + Z, Z + X, _R(r2))]
    return {"text": text, "parts": parts, "answers": list(r1) + list(r2), "solution": sol,
            "params": {"pair1": [p, q], "pair2": [r, s], "multipliers": mult}}


def _op14(rng, seed):
    ctxs = [("甲", "乙", "丙", "三人合夥開店，本月盈餘共 %d 元，依出資比 %s 分配。"),
            ("甲班", "乙班", "丙班", "三個班級共募得愛心捐款 %d 元，依各班人數比 %s 分配給三個社福團體。"),
            ("小明", "小華", "小美", "三位同學合買禮物共花 %d 元，依各人分攤比 %s 付款。")]
    n1, n2, n3, tmpl = rng.choice(ctxs)
    t = _until(rng, lambda: [rng.randint(1, 9) for _ in range(3)],
               lambda v: _gcd_all(v) == 1 and len(set(v)) >= 2)
    unit = rng.randint(2, 40) * 5
    total = unit * sum(t)
    ans = [unit * v for v in t]
    nm = [n1, n2, n3]
    text = ("%s 求%s、%s、%s 各是多少元？（每格填一人的金額，單位：元）"
            % (tmpl % (total, _TR(t)), n1, n2, n3))
    sol = ["比的總份數為 %d，每一份為 %d÷%d = %d 元。" % (sum(t), total, sum(t), unit),
           "%s = %d 元，%s = %d 元，%s = %d 元。" % (n1, ans[0], n2, ans[1], n3, ans[2])]
    return {"text": text, "parts": [_np("%s 的金額（元）" % n) for n in nm], "answers": ans, "solution": sol,
            "params": {"ratio": t, "total": total}}


def _op15(rng, seed):
    n1, n2, n3, u, act = CTX3[rng.randrange(len(CTX3))]
    nm = [n1, n2, n3]
    t = _until(rng, lambda: [rng.randint(1, 6) for _ in range(3)],
               lambda v: _gcd_all(v) == 1 and len(set(v)) >= 2)
    s = sum(t)
    per = rng.choice([5, 10, 15, 20, 25]) * s // gcd(5, s) if False else s * rng.choice([5, 10, 15, 20, 25])
    m = rng.randint(2, 8)
    unit_amt = per // s
    ans = [m * unit_amt * v for v in t]
    text = ("%s：每份共 %d %s，由%s、%s、%s 依 %s 的比例混合而成。若要一次做 %d 份，"
            "則%s、%s、%s 各需要多少%s？（每格填一種材料的量）"
            % (act, per, u, n1, n2, n3, _TR(t), m, n1, n2, n3, u))
    sol = ["每份 %d %s 分成 %d 等份，每等份 %d %s。" % (per, u, s, unit_amt, u),
           "%d 份共 %d %s，各材料為 %s、%s、%s %s。" % (m, m * per, u, ans[0], ans[1], ans[2], u)]
    return {"text": text, "parts": [_np("%s 的用量（%s）" % (n, u)) for n in nm], "answers": ans, "solution": sol,
            "params": {"ratio": t, "serving": per, "count": m}}


def _geo(rng):
    for _ in range(5000):
        p, q, r, s = [rng.randint(1, 9) for _ in range(4)]
        if q == r:
            continue
        X, Y, Z = _norm((Fraction(p, q), 1, Fraction(s, r)))
        S = X + Y + Z
        if S > 36 or min(X, Y, Z) * 10 < S:
            continue
        t = rng.randint(2, 9)
        return {"p": p, "q": q, "r": r, "s": s, "X": X, "Y": Y, "Z": Z, "S": S, "t": t, "T": S * t}
    raise RuntimeError("geometry parameters")


def _svg_wrap(w, h, body, label):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
            'role="img" aria-label="%s" font-family="sans-serif">%s</svg>' % (w, h, w, h, label, body))


def _n(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


def _txt(x, y, s, size=14, anchor="middle", halo=False):
    extra = ' stroke="#fff" stroke-width="3" paint-order="stroke"' if halo else ""
    return '<text x="%s" y="%s" font-size="%d" text-anchor="%s" fill="#222"%s>%s</text>' % (_n(x), _n(y), size, anchor, extra, s)


def _dot(name, x, y):
    return '<circle data-pt="%s" cx="%s" cy="%s" r="3.5" fill="#222"/>' % (name, _n(x), _n(y))


def _svg_overlap(X, Y, Z, T):
    S = X + Y + Z
    xa, L = 30.0, 300.0
    xb, xc, xd = xa + L * X / S, xa + L * (X + Y) / S, xa + L
    b = []
    for xx in (xb, xc):
        b.append('<line x1="%s" y1="34" x2="%s" y2="100" stroke="#999" stroke-width="1" stroke-dasharray="4 3"/>' % (_n(xx), _n(xx)))
    b.append('<rect x="%s" y="34" width="%s" height="18" fill="#cfe3ff" stroke="#2f6fb5" stroke-width="1.5"/>' % (_n(xa), _n(xc - xa)))
    b.append('<rect x="%s" y="58" width="%s" height="18" fill="#ffe2c4" stroke="#c26a12" stroke-width="1.5"/>' % (_n(xb), _n(xd - xb)))
    b.append(_txt((xa + xc) / 2, 48, "AC", 13, halo=True))
    b.append(_txt((xb + xd) / 2, 72, "BD", 13, halo=True))
    b.append('<line x1="%s" y1="100" x2="%s" y2="100" stroke="#333" stroke-width="2"/>' % (_n(xa), _n(xd)))
    for nm_, xx in zip("ABCD", (xa, xb, xc, xd)):
        b.append(_dot(nm_, xx, 100))
        b.append(_txt(xx, 122, nm_, 15))
    b.append('<path d="M%s 134 V142 H%s V134" fill="none" stroke="#333" stroke-width="1.5"/>' % (_n(xa), _n(xd)))
    b.append(_txt((xa + xd) / 2, 162, "AD = %d 公分" % T, 14))
    return _svg_wrap(360, 172, "".join(b), "兩段線段 AC 與 BD 部分重疊，A、B、C、D 依序排列")


def _svg_telescope(X, Y, Z, T):
    S = X + Y + Z
    xa, L = 30.0, 300.0
    xb, xc, xd = xa + L * X / S, xa + L * (X + Y) / S, xa + L
    cols = ("#9ec5fe", "#ffd699", "#b5e3b0")
    b = [_txt(xa, 20, "拉長時", 13, "start")]
    for (u, v), col in zip(((xa, xb), (xb, xc), (xc, xd)), cols):
        b.append('<rect x="%s" y="30" width="%s" height="16" fill="%s" stroke="#444" stroke-width="1.2"/>' % (_n(u), _n(v - u), col))
    for nm_, xx in zip("ABCD", (xa, xb, xc, xd)):
        b.append(_dot(nm_, xx, 46))
        b.append(_txt(xx, 66, nm_, 15))
    b.append('<path d="M%s 76 V84 H%s V76" fill="none" stroke="#333" stroke-width="1.5"/>' % (_n(xa), _n(xd)))
    b.append(_txt((xa + xd) / 2, 102, "AD = %d 公分" % T, 14))
    yc, xc2, xd2 = xa + L * Y / S, None, None
    xc2 = xa + L * Y / S
    xd2 = xa + L * (Y + Z) / S
    b.append(_txt(xa, 132, "收合後", 13, "start"))
    for (u, v), col in zip(((xa, xc2), (xc2, xd2)), cols[1:]):
        b.append('<rect x="%s" y="142" width="%s" height="16" fill="%s" stroke="#444" stroke-width="1.2"/>' % (_n(u), _n(v - u), col))
    for nm_, lab, xx in (("Ap", "A(B)", xa), ("Cp", "C′", xc2), ("Dp", "D′", xd2)):
        b.append(_dot(nm_, xx, 158))
        b.append(_txt(xx, 180, lab, 15))
    return _svg_wrap(360, 192, "".join(b), "伸縮桿拉長與收合示意圖")


def _data_url(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def _geo_params(g):
    return {"total": g["T"], "pair1": [g["p"], g["q"]], "pair2": [g["r"], g["s"]]}


def _op16(rng, seed):
    g = _geo(rng)
    X, Y, Z, t = g["X"], g["Y"], g["Z"], g["t"]
    ans = [t * (X + Y), t * (Y + Z)]
    svg = _svg_overlap(X, Y, Z, g["T"])
    text = ("兩根鐵條 AC 與 BD 沿同一直線放置，部分重疊，如圖：A、B、C、D 依序排列，重疊的部分是 BC。"
            "已知全長 %s，%s，%s。求(1) 鐵條 AC 的長度（第1格）、(2) 鐵條 BD 的長度（第2格），單位：公分。"
            % (_tex("AD=%d" % g["T"]), _tex("AB:BC=%d:%d" % (g["p"], g["q"])), _tex("BC:CD=%d:%d" % (g["r"], g["s"]))))
    sol = ["合併得 AB:BC:CD = %d:%d:%d，共 %d 份，每份 %d÷%d = %d 公分。" % (X, Y, Z, g["S"], g["T"], g["S"], t),
           "AC = AB+BC = %d 份 = %d 公分。" % (X + Y, ans[0]), "BD = BC+CD = %d 份 = %d 公分。" % (Y + Z, ans[1])]
    return {"text": text, "parts": [_np("鐵條 AC 的長度（公分）"), _np("鐵條 BD 的長度（公分）")], "answers": ans,
            "solution": sol, "params": _geo_params(g),
            "visual": {"svg": svg, "alt": "A、B、C、D 依序排列，AC 與 BD 兩段重疊於 BC，全長 AD 已標示"}}


def _op17(rng, seed):
    g = _geo(rng)
    X, Y, Z, t = g["X"], g["Y"], g["Z"], g["t"]
    ans = [t * (X + Y)]
    svg = _svg_overlap(X, Y, Z, g["T"])
    text = ("兩條彩帶 AC 與 BD 沿直線部分重疊黏貼，如圖：A、B、C、D 依序排列，BC 是黏貼重疊的部分。"
            "黏貼後全長 %s，且 %s，%s。求第一條彩帶 AC 的原長（公分）。"
            % (_tex("AD=%d" % g["T"]), _tex("AB:BC=%d:%d" % (g["p"], g["q"])), _tex("BC:CD=%d:%d" % (g["r"], g["s"]))))
    sol = ["合併得 AB:BC:CD = %d:%d:%d，每份 %d 公分。" % (X, Y, Z, t), "AC = AB+BC = %d 份 = %d 公分。" % (X + Y, ans[0])]
    return {"text": text, "parts": [_np("彩帶 AC 的原長（公分）")], "answers": ans, "solution": sol,
            "params": _geo_params(g),
            "visual": {"svg": svg, "alt": "兩條彩帶以 BC 重疊黏貼，全長 AD 已標示"}}


def _op27(rng, seed):
    g = _geo(rng)
    X, Y, Z, t = g["X"], g["Y"], g["Z"], g["t"]
    ans = [t * (Y + Z)]
    svg = _svg_telescope(X, Y, Z, g["T"])
    text = ("三節伸縮桿完全拉長時，A、B、C、D 依序排列，全長 %s，且 %s，%s。"
            "收合時把 B 沿桿滑到與 A 重合，C、D 隨之移到 C′、D′（如圖下方）。求收合後 AD′ 的長度（公分）。"
            % (_tex("AD=%d" % g["T"]), _tex("AB:BC=%d:%d" % (g["p"], g["q"])), _tex("BC:CD=%d:%d" % (g["r"], g["s"]))))
    sol = ["合併得 AB:BC:CD = %d:%d:%d，每份 %d 公分，AB = %d 公分。" % (X, Y, Z, t, t * X),
           "AD′ = AD − AB = %d − %d = %d 公分。" % (g["T"], t * X, ans[0])]
    return {"text": text, "parts": [_np("收合後 AD′ 的長度（公分）")], "answers": ans, "solution": sol,
            "params": _geo_params(g),
            "visual": {"svg": svg, "alt": "伸縮桿拉長時 A、B、C、D 依序排列，收合後 B 與 A 重合"}}


def _op18(rng, seed):
    truth = (seed % 2 == 0)
    nm = rng.choice([("甲", "乙", "丙", "袋糖果", "公斤"), ("甲", "乙", "丙", "桶水", "公升"), ("小明", "小華", "小美", "人的存款", "元")])
    p, q, r = rng.sample(range(1, 10), 3)
    n1, n2, n3, noun, unit = nm
    ratio = _tex("%d:%d:%d" % (p, q, r))
    head = "已知%s、%s、%s 的%s量比是 %s。" % (n1, n2, n3, noun, ratio)
    if noun == "人的存款":
        head = "已知%s、%s、%s 三人的存款比是 %s。" % (n1, n2, n3, ratio)
    elif noun == "桶水":
        head = "已知%s、%s、%s 三桶水的水量比是 %s。" % (n1, n2, n3, ratio)
    else:
        head = "已知%s、%s、%s 三袋糖果的重量比是 %s。" % (n1, n2, n3, ratio)
    false_bank = {
        "F1": "所以%s剛好是 %d %s、%s剛好是 %d %s、%s剛好是 %d %s。" % (n1, p, unit, n2, q, unit, n3, r, unit),
        "F2": "只憑這個連比，就能算出%s的實際數量。" % n1,
        "F3": "三者的總量一定是 %d %s。" % (p + q + r, unit),
    }
    true_bank = {
        "T1": "%s的量是%s的 %s 倍。" % (n2, n1, _tex(_f(Fraction(q, p)))),
        "T2": "只憑這個連比，無法算出%s的實際數量。" % n1,
        "T3": "若知道%s的實際數量，就能算出%s與%s的實際數量。" % (n1, n2, n3),
        "T4": "若三者的量都變成原來的 2 倍，連比仍是 %s。" % ratio,
    }
    bank = true_bank if truth else false_bank
    key = rng.choice(sorted(bank))
    text = head + "\n下列敘述是否正確（是＝正確，否＝不正確）？\n" + bank[key]
    sol = ["連比只表示各量之間的相對大小，並未決定實際數量。",
           "此敘述%s。" % ("正確" if truth else "不正確")]
    return {"text": text, "parts": [_yn("敘述是否正確")], "answers": [_yes(truth)], "solution": sol,
            "params": {"ratio": [p, q, r], "statement": key, "truth": truth}}


def _op19(rng, seed):
    truth = (seed % 2 == 0)
    base = _until(rng, lambda: [rng.randint(1, 9) for _ in range(3)], lambda t: len(set(t)) >= 2)
    if truth:
        k = rng.choice([2, 3, 4, 5])
        second = [k * v for v in base]
    else:
        mode = rng.choice(["tweak", "reverse", "shift"])
        k = rng.choice([1, 2, 3])
        if mode == "tweak":
            second = [k * v for v in base]
            i = rng.randrange(3)
            second[i] += rng.choice([1, 2, -1])
        elif mode == "reverse":
            second = [k * v for v in reversed(base)]
        else:
            d = rng.choice([1, 2, 3])
            second = [v + d for v in base]
        if _prop(base, second) or min(second) < 1:
            second = [k * base[0] + 1, k * base[1], k * base[2]]
    a, b, c = rng.choice(LET)
    tmpl = rng.choice([
        "甲同學算出 %s，乙同學算出 %s。兩人算出的連比是否表示同一個比？（是＝同一個比）",
        "有兩個連比：%s 與 %s。這兩個連比是否相等？（是＝相等）"])
    e1 = _tex("%s:%s:%s = %s" % (a, b, c, _R(base)))
    e2 = _tex("%s:%s:%s = %s" % (a, b, c, _R(second)))
    if tmpl.startswith("有兩個"):
        e1, e2 = _tex(_R(base)), _tex(_R(second))
    text = tmpl % (e1, e2)
    sol = ["兩個連比相等，需要對應的三項成同一個倍數。",
           "此題%s。" % ("成立，倍數相同" if truth else "不成立，對應項的倍數不一致")]
    return {"text": text, "parts": [_yn("兩連比是否相同")], "answers": [_yes(truth)], "solution": sol,
            "params": {"first": base, "second": second}}


def _op20(rng, seed):
    truth = (seed % 2 == 0)
    a, b, c = rng.choice(LET)
    p, q, r, s = _until(rng, lambda: [rng.randint(1, 9) for _ in range(4)], lambda t: t[1] != t[2])
    L = _lcm(q, r)
    X, Y, Z = _norm((p * L // q, L, s * L // r))
    if truth:
        k = rng.choice([1, 1, 2, 3])
        cand = [k * X, k * Y, k * Z]
        if rng.random() < 0.3:
            cand = [p * r, q * r, q * s]
    else:
        pool = [(p, q, s), (p * s, q * s, q * r), (p * r, q * s, q * r), (p, q, r), (p * q, q * r, r * s)]
        pool = [t for t in pool if not _prop(t, (X, Y, Z)) and min(t) >= 1]
        cand = list(rng.choice(pool)) if pool else [X + 1, Y, Z]
    text = ("已知 %s、%s。小華說 %s。他的說法是否正確？（是＝正確，否＝不正確）"
            % (_tex("%s:%s = %d:%d" % (a, b, p, q)), _tex("%s:%s = %d:%d" % (b, c, r, s)),
               _tex("%s:%s:%s = %s" % (a, b, c, _R(cand)))))
    sol = ["%s 的係數 %d、%d 的最小公倍數是 %d，合併得 %s:%s:%s = %d:%d:%d。" % (b, q, r, L, a, b, c, X, Y, Z),
           "小華的比%s與此結果相同。" % ("" if truth else "不")]
    return {"text": text, "parts": [_yn("小華的連比是否正確")], "answers": [_yes(truth)], "solution": sol,
            "params": {"pair1": [p, q], "pair2": [r, s], "candidate": cand}}


def _op21(rng, seed):
    truth = (seed % 2 == 0)
    x, y, z = rng.choice(LET)
    a, b, c = _until(rng, lambda: [rng.randint(2, 9) for _ in range(3)], lambda t: len(set(t)) >= 2)
    correct = _norm((b * c, a * c, a * b))
    if truth:
        if rng.random() < 0.5:
            cand = [Fraction(1, a), Fraction(1, b), Fraction(1, c)]
            cand_tex = ":".join("\\frac{1}{%d}" % v for v in (a, b, c))
        else:
            k = rng.choice([1, 1, 2])
            cand = [k * v for v in correct]
            cand_tex = _R(cand)
    else:
        pool = [(a, b, c), (c, b, a), (a * b, b * c, c * a), (b, c, a)]
        pool = [t for t in pool if not _prop(t, correct)]
        cand = list(rng.choice(pool))
        cand_tex = _R(cand)
    text = ("已知 %s，且 %s、%s、%s 皆不為 0。小志寫出 %s。這個結果是否正確？（是＝正確，否＝不正確）"
            % (_tex("%s = %s = %s" % (_coef(a, x), _coef(b, y), _coef(c, z))), x, y, z,
               _tex("%s:%s:%s = %s" % (x, y, z, cand_tex))))
    sol = ["%s = %s = %s 時，%s、%s、%s 與係數成反比。" % (_coef(a, x), _coef(b, y), _coef(c, z), x, y, z),
           "所以 %s:%s:%s = 1/%d : 1/%d : 1/%d = %s。" % (x, y, z, a, b, c, _R(correct))]
    return {"text": text, "parts": [_yn("小志的結果是否正確")], "answers": [_yes(truth)], "solution": sol,
            "params": {"coef": [a, b, c], "candidate": [str(Fraction(v)) for v in cand]}}


def _op22(rng, seed):
    v = ("x", "y", "z")
    w = ("a", "b", "c")
    p, q, m = _until(rng, lambda: [rng.randint(1, 12) for _ in range(3)], lambda t: len(set(t)) >= 2 and t[2] >= 2)
    want = rng.random() < 0.5

    def mk():
        return [rng.randint(1, 12), rng.randint(2, 9), rng.randint(2, 9), rng.randint(1, 12)]

    def ok(t):
        P, Q, S, R = t
        if Q == S:
            return False
        L = _lcm(Q, S)
        return (_gcd_all((P * L // Q, L, R * L // S)) > 1) == want
    P, Q, S, R = _until(rng, mk, ok)
    a1 = _norm((p, q, m))
    L = _lcm(Q, S)
    a2 = _norm((P * L // Q, L, R * L // S))
    text = ("請把下列各題化成最簡整數比，每格只填一個數：\n"
            "(1) 已知 %s、%s，求 %s（第1～3格）。\n"
            "(2) 已知 %s、%s，求 %s（第4～6格）。"
            % (_tex("x:z = %d:%d" % (p, m)), _tex("y:z = %d:%d" % (q, m)), _tex("x:y:z"),
               _tex("a:b = %d:%d" % (P, Q)), _tex("b:c = %d:%d" % (S, R)), _tex("a:b:c")))
    parts = _tri_labels("(1)", v) + _tri_labels("(2)", w)
    sol = ["(1) z 的項相同（皆為 %d），x:y:z = %d:%d:%d，約分得 %s。" % (m, p, q, m, _R(a1)),
           "(2) b 的係數 %d、%d 的最小公倍數為 %d，合併後約分得 %s。" % (Q, S, L, _R(a2))]
    return {"text": text, "parts": parts, "answers": list(a1) + list(a2), "solution": sol,
            "params": {"part1": {"pair1": [p, m], "pair2": [q, m]}, "part2": {"pair1": [P, Q], "pair2": [S, R]}}}


def _op23(rng, seed):
    names = rng.choice(LET)
    s = rng.randrange(3)
    others = [i for i in range(3) if i != s]
    al, be = _pair_coprime(rng, 1, 9)
    ga, de = _pair_coprime(rng, 1, 9)
    m1, m2 = rng.choice([1, 1, 2, 3]), rng.choice([1, 2])
    al, be, ga, de = al * m1, be * m1, ga * m2, de * m2
    vec = [None] * 3
    vec[s] = Fraction(1)
    vec[others[0]] = Fraction(al, be)
    vec[others[1]] = Fraction(ga, de)
    tri = _norm(vec)

    def eq(c1, v1, c2, v2):
        l, r_ = _coef(c1, v1), _coef(c2, v2)
        return "%s = %s" % ((l, r_) if rng.random() < 0.5 else (r_, l))
    e1 = eq(al, names[s], be, names[others[0]])
    e2 = eq(ga, names[s], de, names[others[1]])
    text = ("已知 %s、%s、%s 皆不為 0，且 %s、%s。求 %s 的最簡整數比%s。"
            % (names[0], names[1], names[2], _tex(e1), _tex(e2), _tex(":".join(names)), _RATIO_NOTE))
    sol = ["以共同出現的 %s 為基準：%s = (%d/%d)%s，%s = (%d/%d)%s。"
           % (names[s], names[others[0]], al, be, names[s], names[others[1]], ga, de, names[s]),
           "通分後得 %s = %s。" % (":".join(names), _R(tri))]
    return {"text": text, "parts": _tri_labels("", names), "answers": list(tri), "solution": sol,
            "params": {"shared": s, "others": others, "eq1": [al, be], "eq2": [ga, de]}}


def _frac_tex(fr):
    return "\\frac{%d}{%d}" % (fr.numerator, fr.denominator)


def _op24(rng, seed):
    t = _coprime_triple(rng, 2, 9)
    f = rng.randrange(3)
    k = t[f] * rng.randint(2, 7) if rng.random() < 0.6 else rng.randint(4, 40)
    unk1 = [i for i in range(3) if i != f]
    ans1 = [Fraction(k * t[i], t[f]) for i in unk1]
    names1 = ("a", "b", "c")

    def mkfr():
        return [Fraction(rng.randint(1, 4), rng.randint(2, 6)) for _ in range(3)]
    fr = _until(rng, mkfr, lambda v: len(set(v)) == 3 and any(x.denominator > 1 for x in v))
    simp = _norm(fr)
    g = rng.randrange(3)
    unk2 = [i for i in range(3) if i != g]
    val = simp[g] * rng.randint(2, 6) if rng.random() < 0.7 else rng.randint(3, 30)
    ans2 = [Fraction(val) * fr[i] / fr[g] for i in unk2]
    names2 = ("x", "y", "z")
    text = ("兩個獨立的問題，請求出各未知數的值（可填整數、分數或小數）：\n"
            "(1) 已知 %s，且 %s。求 %s、%s（第1、2格）。\n"
            "(2) 已知 %s，且 %s。求 %s、%s（第3、4格）。"
            % (_tex("a:b:c = %s" % _R(t)), _tex("%s = %d" % (names1[f], k)), names1[unk1[0]], names1[unk1[1]],
               _tex("x:y:z = %s" % ":".join(_frac_tex(v) for v in fr)), _tex("%s = %d" % (names2[g], val)),
               names2[unk2[0]], names2[unk2[1]]))
    parts = [_np("(1) %s 的值" % names1[i]) for i in unk1] + [_np("(2) %s 的值" % names2[i]) for i in unk2]
    sol = ["(1) %s = %d × %d/%d = %s，%s = %d × %d/%d = %s。"
           % (names1[unk1[0]], k, t[unk1[0]], t[f], ans1[0], names1[unk1[1]], k, t[unk1[1]], t[f], ans1[1]),
           "(2) 分數連比化成整數比 %s，再按比例求得 %s = %s、%s = %s。"
           % (_R(simp), names2[unk2[0]], ans2[0], names2[unk2[1]], ans2[1])]
    return {"text": text, "parts": parts, "answers": ans1 + ans2, "solution": sol,
            "params": {"s1": {"ratio": t, "known_index": f, "known_value": k, "unknown_indices": unk1},
                       "s2": {"ratio": [str(v) for v in fr], "known_index": g, "known_value": val, "unknown_indices": unk2}}}


def _op25(rng, seed):
    x, y, z = "x", "y", "z"
    t = _coprime_triple(rng, 1, 9)

    def mk():
        return [[rng.randint(-2, 4) for _ in range(3)] for _ in range(2)]

    def ok(cs):
        c1, c2 = cs
        if c1 == c2 or sum(1 for v in c1 if v) < 2 or sum(1 for v in c2 if v) < 2:
            return False
        v1 = sum(a * b for a, b in zip(c1, t))
        v2 = sum(a * b for a, b in zip(c2, t))
        return v1 != 0 and v2 != 0
    c1, c2 = _until(rng, mk, ok)
    v1 = sum(a * b for a, b in zip(c1, t))
    v2 = sum(a * b for a, b in zip(c2, t))
    ans = _norm((v1, v2))
    text = ("已知 %s。把 %s 化成最簡整數比，每格只填一個整數。若有負數請保留負號；化簡後若第一項為負數，請同乘 −1，使第一項為正。"
            % (_tex("x:y:z = %s" % _R(t)), _tex("(%s):(%s)" % (_lin(c1, (x, y, z)), _lin(c2, (x, y, z))))))
    sol = ["令 x = %dk、y = %dk、z = %dk。" % tuple(t),
           "第一式 = %dk，第二式 = %dk。" % (v1, v2), "最簡整數比為 %s。" % _R(ans)]
    return {"text": text, "parts": [_np("比的第1項"), _np("比的第2項")], "answers": list(ans), "solution": sol,
            "params": {"ratio": t, "c1": c1, "c2": c2}}


_ANGLES = None


def _angle_triples():
    global _ANGLES
    if _ANGLES is None:
        out = []
        for S in (6, 9, 10, 12, 15, 18, 20, 30):
            for X in range(1, S):
                for Y in range(1, S - X):
                    Z = S - X - Y
                    if Z >= 1 and len({X, Y, Z}) == 3 and _gcd_all((X, Y, Z)) == 1:
                        out.append((X, Y, Z))
        _ANGLES = out
    return _ANGLES


def _op26(rng, seed):
    X, Y, Z = rng.choice(_angle_triples())
    S = X + Y + Z
    ms = _until(rng, lambda: [rng.randint(1, 3) for _ in range(4)], lambda v: max(v) > 1)
    m, n, k, l = ms
    p, q = _norm((m * X, n * Y))
    r, s = _norm((k * Y, l * Z))
    ans = [Fraction(180 * X, S), Fraction(180 * Y, S), Fraction(180 * Z, S)]
    text = ("三角形 ABC 的三個內角滿足 %s、%s。求 ∠A、∠B、∠C 的度數（單位：度）。"
            % (_tex("%s:%s = %d:%d" % (_coef(m, "\\angle A"), _coef(n, "\\angle B"), p, q)),
               _tex("%s:%s = %d:%d" % (_coef(k, "\\angle B"), _coef(l, "\\angle C"), r, s))))
    sol = ["∠A:∠B = (%d/%d):(%d/%d)，∠B:∠C = (%d/%d):(%d/%d)，合併得 ∠A:∠B:∠C = %d:%d:%d。" % (p, m, q, n, r, k, s, l, X, Y, Z),
           "內角和 180°，每份 180÷%d = %d°。" % (S, 180 // S),
           "∠A = %d°，∠B = %d°，∠C = %d°。" % tuple(int(a) for a in ans)]
    return {"text": text, "parts": [_np("∠A 的度數"), _np("∠B 的度數"), _np("∠C 的度數")], "answers": ans,
            "solution": sol, "params": {"m": [m, n], "rel1": [p, q], "k": [k, l], "rel2": [r, s]}}


def _op28(rng, seed):
    x, y, z = "x", "y", "z"
    a, b, c = _until(rng, lambda: [rng.randint(2, 9) for _ in range(3)], lambda t: len(set(t)) >= 2)
    t1 = (seed % 2 == 0)
    t2 = ((seed // 2) % 2 == 0)
    chain = "%s = %s = %s" % (_coef(a, x), _coef(b, y), _coef(c, z))
    claim1 = ("\\frac{%s}{%d}=\\frac{%s}{%d}=\\frac{%s}{%d}" % (x, b * c, y, a * c, z, a * b)) if t1 else \
             ("\\frac{%s}{%d}=\\frac{%s}{%d}=\\frac{%s}{%d}" % (x, a, y, b, z, c))
    r1 = {
        "valid": "這個連等式是把原連等式同除以同一個非零數 %s 得到的，等式仍然保持。" % _tex("%d\\times%d\\times%d=%d" % (a, b, c, a * b * c)),
        "invalid": "這個連等式是把原式分別除以不同的數 %d、%d、%d 得到的，等式關係不會保留。" % (a, b, c),
        "distract": "因為 x、y、z 都不為 0，所以任何連等式都會成立。",
    }
    o1, l1, L1 = _options(rng, r1, "valid" if t1 else "invalid")
    correct = _norm((b * c, a * c, a * b))
    cand = correct if t2 else _norm((a, b, c))
    r2 = {
        "consistent": "代入候選連比後，%s、%s、%s 三者的比是 1:1:1，與已知相符。"
                      % (_tex(_coef(a, x)), _tex(_coef(b, y)), _tex(_coef(c, z))),
        "contradict": "代入候選連比後，%s、%s、%s 三者的比不是 1:1:1，與已知矛盾。"
                      % (_tex(_coef(a, x)), _tex(_coef(b, y)), _tex(_coef(c, z))),
        "distract": "只要連比的各項都是正整數，就一定符合已知。",
    }
    o2, l2, L2 = _options(rng, r2, "consistent" if t2 else "contradict")
    text = ("已知 %s、%s、%s 皆不為 0，且 %s。（是＝成立，否＝不成立）\n"
            "(1) 小安寫出 %s。這個連等式是否成立？（第1格）再選出最適當的理由（第2格）：\n%s\n"
            "(2) 小志寫出 %s。這個連比是否成立？（第3格）再選出最適當的理由（第4格）：\n%s"
            % (x, y, z, _tex(chain), _tex(claim1), "\n".join(l1),
               _tex("%s:%s:%s = %s" % (x, y, z, _R(cand))), "\n".join(l2)))
    sol = ["令 %s = K，則 x = K/%d、y = K/%d、z = K/%d，故 x:y:z = %s。" % (chain, a, b, c, _R(correct)),
           "(1) 小安的連等式%s；(2) 小志的連比%s。" % ("成立" if t1 else "不成立", "成立" if t2 else "不成立")]
    return {"text": text, "parts": [_yn("(1) 連等式是否成立"), _abc("(1) 最適當的理由"), _yn("(2) 連比是否成立"), _abc("(2) 最適當的理由")],
            "answers": [_yes(t1), L1, _yes(t2), L2], "solution": sol,
            "params": {"coef": [a, b, c], "claim1": t1, "claim2": t2, "candidate": list(cand),
                       "options1": o1, "options2": o2}}


_SPECS = {1: _op01, 2: _op02, 3: _op03, 4: _op04, 5: _op05, 6: _op06, 7: _op07, 8: _op08, 9: _op09,
          10: _op10, 11: _op11, 12: _op12, 13: _op13, 14: _op14, 15: _op15, 16: _op16, 17: _op17,
          18: _op18, 19: _op19, 20: _op20, 21: _op21, 22: _op22, 23: _op23, 24: _op24, 25: _op25,
          26: _op26, 27: _op27, 28: _op28}

# ---------------------------------------------------------------- public API


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _check_constraints(constraints):
    if constraints is not None and not isinstance(constraints, dict):
        raise ValueError("constraints must be None or dict")


def _spec(order, seed):
    if not _is_int(order) or order not in _INFO:
        raise ValueError("unknown order: %r" % (order,))
    if not _is_int(seed):
        raise ValueError("seed must be int")
    info = _INFO[order]
    rng = random.Random("kx11|%s|%d" % (info["operation"], seed))
    spec = _SPECS[order](rng, seed)
    if len(spec["parts"]) != len(info["modes"]) or [p["mode"] for p in spec["parts"]] != info["modes"]:
        raise RuntimeError("part modes mismatch for order %d" % order)
    if len(spec["answers"]) != len(spec["parts"]):
        raise RuntimeError("answer count mismatch for order %d" % order)
    return info, spec


def _ans_str(a):
    return a if isinstance(a, str) else str(Fraction(a))


def _answer_dict(spec):
    return {"part_%d" % (i + 1): _ans_str(a) for i, a in enumerate(spec["answers"])}


def describe(order, seed):
    """Server-side helper: generation parameters and answers (not part of the student payload)."""
    info, spec = _spec(order, seed)
    return {"params": spec["params"], "answers": [_ans_str(a) for a in spec["answers"]],
            "modes": [p["mode"] for p in spec["parts"]]}


def build(*, seed, domain_operation, constraints=None):
    _check_constraints(constraints)
    if domain_operation not in _BY_OP:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))
    info = _BY_OP[domain_operation]
    _, spec = _spec(info["order"], seed)
    return {"domain_operation": domain_operation, "answer": _answer_dict(spec),
            "givens": {"seed": seed, "source_anchor_id": info["anchor"]}}


def validate(envelope, *, constraints=None):
    try:
        _check_constraints(constraints)
        if not isinstance(envelope, dict):
            return False
        op = envelope.get("domain_operation")
        givens = envelope.get("givens")
        if not isinstance(op, str) or op not in _BY_OP or not isinstance(givens, dict):
            return False
        seed = givens.get("seed")
        if not _is_int(seed):
            return False
        return envelope == build(seed=seed, domain_operation=op, constraints=constraints)
    except Exception:
        return False


def _part_contract(key, p):
    if p["mode"] == NUM:
        return {"key": key, "label": p["label"], "checker": "rational_checker",
                "checker_key": "rational_checker", "equivalence_type": "numeric_equivalence"}
    choices = ["是", "否"] if p["mode"] == YN else ["A", "B", "C"]
    return {"key": key, "label": p["label"], "checker": "text_short_checker",
            "checker_key": "text_short_checker", "equivalence_type": "normalized_string",
            "input_type": "select", "choices": choices}


def generate(order, seed):
    info, spec = _spec(order, seed)
    answer = _answer_dict(spec)
    parts = [_part_contract("part_%d" % (i + 1), p) for i, p in enumerate(spec["parts"])]
    payload = {
        "question_text": spec["text"],
        "question": spec["text"],
        "correct_answer": "; ".join("%s=%s" % (k, v) for k, v in answer.items()),
        "answer": answer,
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "component_id": info["anchor"],
        "problem_type_id": info["operation"],
        "source_kind": info["source_kind"],
        "stage": info["stage"],
        "skill_id": info["skill_id"],
        "variation_available": True,
        "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker", "parts": parts},
        "reference_solution": list(spec["solution"]),
        "domain_operation": info["operation"],
        "givens": {"seed": seed, "source_anchor_id": info["anchor"]},
        "assessment_position": info["assessment_position"],
    }
    vis = spec.get("visual")
    if vis:
        url = _data_url(vis["svg"])
        payload["image"] = url
        payload["visual"] = {"type": "svg_schematic", "format": "svg", "image": url, "alt": vis["alt"],
                             "points": ["A", "B", "C", "D"]}
    return payload


def adapt(matrix, *, domain_operation, **_):
    if domain_operation not in _BY_OP:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))
    seed = 0
    if isinstance(matrix, dict):
        for key in ("seed", "variant_seed", "variation_seed"):
            if _is_int(matrix.get(key)):
                seed = matrix[key]
                break
    elif _is_int(matrix):
        seed = matrix
    return generate(_BY_OP[domain_operation]["order"], seed)


SCOPE=('junior_high', '數學3上', '1 相似形', '1-1 連比例')
DOMAIN_KEY='junior_high.kangxuan_3up_11_continuous_ratios'
FORMAL={v["operation"]:v for v in ({'order': 1, 'operation': 'junior_kx_3up_11_src01', 'skill_id': 'jh_數學3上_ContinuousRatio', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_in_class_practice_001_001', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number', 'number', 'number')}, {'order': 2, 'operation': 'junior_kx_3up_11_src02', 'skill_id': 'jh_數學3上_ContinuousRatio', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_in_class_practice_002_002', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 3, 'operation': 'junior_kx_3up_11_src03', 'skill_id': 'jh_數學3上_ContinuousRatio', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_example_001_003', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 4, 'operation': 'junior_kx_3up_11_src04', 'skill_id': 'jh_數學3上_ContinuousRatio', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_in_class_practice_003_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 5, 'operation': 'junior_kx_3up_11_src05', 'skill_id': 'jh_數學3上_ContinuousRatio', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_example_002_005', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 6, 'operation': 'junior_kx_3up_11_src06', 'skill_id': 'jh_數學3上_ContinuousRatio', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_in_class_practice_004_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 7, 'operation': 'junior_kx_3up_11_src07', 'skill_id': 'jh_數學3上_ContinuousRatio', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_example_003_007', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number', 'number', 'number')}, {'order': 8, 'operation': 'junior_kx_3up_11_src08', 'skill_id': 'jh_數學3上_ContinuousRatio', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_in_class_practice_005_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 9, 'operation': 'junior_kx_3up_11_src09', 'skill_id': 'jh_數學3上_ContinuousProportionAndApplication', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_example_004_009', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 10, 'operation': 'junior_kx_3up_11_src10', 'skill_id': 'jh_數學3上_ContinuousProportionAndApplication', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_in_class_practice_006_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 11, 'operation': 'junior_kx_3up_11_src11', 'skill_id': 'jh_數學3上_ContinuousProportionAndApplication', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_in_class_practice_007_011', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 12, 'operation': 'junior_kx_3up_11_src12', 'skill_id': 'jh_數學3上_ContinuousProportionAndApplication', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_example_005_012', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number', 'number')}, {'order': 13, 'operation': 'junior_kx_3up_11_src13', 'skill_id': 'jh_數學3上_ContinuousProportionAndApplication', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_in_class_practice_008_013', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number', 'number')}, {'order': 14, 'operation': 'junior_kx_3up_11_src14', 'skill_id': 'jh_數學3上_ContinuousProportionAndApplication', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_example_006_014', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 15, 'operation': 'junior_kx_3up_11_src15', 'skill_id': 'jh_數學3上_ContinuousProportionAndApplication', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_in_class_practice_009_015', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 16, 'operation': 'junior_kx_3up_11_src16', 'skill_id': 'jh_數學3上_ContinuousProportionAndApplication', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_example_007_016', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 17, 'operation': 'junior_kx_3up_11_src17', 'skill_id': 'jh_數學3上_ContinuousProportionAndApplication', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_in_class_practice_010_017', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 18, 'operation': 'junior_kx_3up_11_src18', 'skill_id': 'jh_數學3上_ContinuousRatio', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_in_class_practice_011_018', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 19, 'operation': 'junior_kx_3up_11_src19', 'skill_id': 'jh_數學3上_ContinuousRatio', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_in_class_practice_012_019', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 20, 'operation': 'junior_kx_3up_11_src20', 'skill_id': 'jh_數學3上_ContinuousRatio', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_in_class_practice_013_020', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 21, 'operation': 'junior_kx_3up_11_src21', 'skill_id': 'jh_數學3上_ContinuousProportionAndApplication', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_in_class_practice_014_021', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 22, 'operation': 'junior_kx_3up_11_src22', 'skill_id': 'jh_數學3上_ContinuousRatio', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_exercise_001_022', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number', 'number')}, {'order': 23, 'operation': 'junior_kx_3up_11_src23', 'skill_id': 'jh_數學3上_ContinuousRatio', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_exercise_002_023', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 24, 'operation': 'junior_kx_3up_11_src24', 'skill_id': 'jh_數學3上_ContinuousProportionAndApplication', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_exercise_003_024', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number')}, {'order': 25, 'operation': 'junior_kx_3up_11_src25', 'skill_id': 'jh_數學3上_ContinuousProportionAndApplication', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_exercise_004_025', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 26, 'operation': 'junior_kx_3up_11_src26', 'skill_id': 'jh_數學3上_ContinuousProportionAndApplication', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_exercise_005_026', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 27, 'operation': 'junior_kx_3up_11_src27', 'skill_id': 'jh_數學3上_ContinuousProportionAndApplication', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_exercise_006_027', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('number',)}, {'order': 28, 'operation': 'junior_kx_3up_11_src28', 'skill_id': 'jh_數學3上_ContinuousProportionAndApplication', 'source_anchor_id': 'junior_high_math_jh_3_up_1-1_exercise_007_028', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 7, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}

# Host integration: metadata derived from exact abstract contract, no raw source.
import json as _host_json
import re as _host_re
import base64 as _host_b64
import hashlib as _host_sha
import random as _host_random
_raw_generate=globals().get("generate")
_raw_build=build

OPERATIONS={k:v["order"] for k,v in FORMAL.items()}
_HOST_BY_ORDER={v["order"]:v for v in FORMAL.values()}
SKILLS=tuple(dict.fromkeys(v["skill_id"] for v in FORMAL.values()))
def anchor(order):return _HOST_BY_ORDER[order]["source_anchor_id"]
def skill_for(order):return _HOST_BY_ORDER[order]["skill_id"]
def stage(order):return _HOST_BY_ORDER[order]["stage"]
def mastery_for(order):return _HOST_BY_ORDER[order]["operation"]
def _host_tex(s):
    return _host_re.sub(r"\$([^$]+)\$",lambda m:r"\("+m.group(1)+r"\)",s)
def generate(order,seed):
    row=_HOST_BY_ORDER[order]
    payload=_raw_generate(order,seed) if _raw_generate is not None else _raw_build(seed=seed,domain_operation=row["operation"])
    if payload["component_id"]!=anchor(order) or payload["skill_id"]!=skill_for(order) or payload["problem_type_id"]!=row["operation"]:raise ValueError("source_binding_mismatch")
    parts=payload["answer_contract"]["parts"]
    if len(parts)!=len(row["modes"]):raise ValueError("part_count_mismatch")
    for part,mode in zip(parts,row["modes"]):
        part["mode"]=mode;part["label"]=_host_tex(part["label"])
        if "choices" not in part:part["input_type"]="number" if mode=="number" else "text"
    stem=_host_tex(payload["question_text"])
    payload.update(question=stem,question_text=stem,domain_key=DOMAIN_KEY,source_kind=row["stage"],stage=row["stage"],assessment_position=row["assessment_position"],source_order=order,grading=row["grading"],reference_visibility="after_grade",input_mapping={p["key"]:p["label"] for p in parts},visual_spec=None)
    payload["correct_answer"]=dict(payload["answer"])
    payload["reference_solution"]=[_host_tex(t) if isinstance(t,str) else t for t in payload["reference_solution"]]
    payload["answer_contract"].update(grading=row["grading"],presentation_mode="multiple_inputs")
    visual=payload.pop("visual",None) or {}
    uri=payload.pop("image",None) or visual.get("data_url") or visual.get("image")
    for key in ("svg","givens","params","problem_data","generation_fingerprint","contract_source_kind","order","debug"):
        payload.pop(key,None)
    if uri:
        from core.junior_generated_visual import data_url
        if not uri.startswith("data:image/svg+xml;base64,"):raise ValueError("unexpected_generated_visual")
        svg=_host_b64.b64decode(uri.split(",",1)[1],validate=True).decode("utf8")
        payload["image_base64"]=data_url([{"svg":svg}])
        payload["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True,"alt":visual.get("alt","本題原創示意圖")}
    return payload
def build(*,seed,domain_operation,constraints=None):
    if domain_operation not in OPERATIONS:raise ValueError("unknown operation")
    if seed is None:seed=_host_random.SystemRandom().getrandbits(32)
    if not isinstance(seed,int) or isinstance(seed,bool):raise ValueError("seed must be int")
    payload=generate(OPERATIONS[domain_operation],seed)
    return {"domain_operation":domain_operation,"answer":payload["answer"],"givens":{"seed":seed,"source_anchor_id":payload["component_id"]},"generation_fingerprint":_host_sha.sha256((str(domain_operation)+"|"+str(seed)).encode()).hexdigest()}
def validate(envelope,*,constraints=None):
    try:return build(seed=envelope["givens"]["seed"],domain_operation=envelope["domain_operation"],constraints=constraints)==envelope
    except (KeyError,TypeError,ValueError,AttributeError):return False
def adapt(matrix,*,domain_operation,**_):
    if not isinstance(matrix,dict) or matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("wrong_operation_or_candidate_envelope")
    return generate(OPERATIONS[domain_operation],matrix["givens"]["seed"])
def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=SCOPE:return None
    try:
        src=_host_json.loads(row.notes or "{}")["question_anchor"];n=src["source_order"]
        if src["publisher"]=="kangxuan" and src["anchor_id"]==anchor(n) and row.skill_id==skill_for(n) and entry_for_junior_reviewed_row(row):return n
    except (KeyError,ValueError,TypeError):return None
    return None
def resolve_catalog(rows):
    mapped={}
    for row in rows:
        n=reviewed_order(row)
        if n is None or n in mapped:return {}
        mapped[n]=row.id
    if set(mapped)!=set(OPERATIONS.values()):return {}
    return {anchor(n):dict(textbook_example_id=mapped[n],source_anchor_id=anchor(n),skill_id=skill_for(n),operation=mastery_for(n),mastery_type=mastery_for(n),stage=stage(n),worksheet_order=_HOST_BY_ORDER[n]["assessment_position"],graded=True) for n in sorted(mapped)}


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
