"""MathB Gencode V3 candidate: junior high 數學2上 1-2 多項式與其加減運算.

Deterministic, stdlib only.  All arithmetic is exact integer / Fraction
coefficient-list arithmetic; nothing is read from any serialized source.
"""
from __future__ import annotations

import random
import json
import re
import zlib
from fractions import Fraction

SCOPE = ("junior_high", "數學2上", "1 乘法公式與多項式", "1-2 多項式與其加減運算")
DOMAIN_KEY = "junior_high.kangxuan_2up_12_polynomial_add_subtract"
_SEED_NAMESPACE = "junior_kangxuan_2up_12_polynomial_add_subtract"

SK_DEF = "jh_數學2上_PolynomialDefinitionAndTerms"
SK_ADD = "jh_數學2上_PolynomialAdditionAndSubtraction"
SKILLS = (SK_DEF, SK_ADD)

_P = "junior_high_math_jh_2_up_1-2_"
# order -> (skill, anchor, stage, assessment_position)
_META_ROWS = (
    (SK_DEF, _P + "in_class_practice_001_001", "advanced", None),
    (SK_DEF, _P + "in_class_practice_002_002", "advanced", None),
    (SK_ADD, _P + "in_class_practice_003_003", "advanced", None),
    (SK_ADD, _P + "in_class_practice_004_004", "advanced", None),
    (SK_ADD, _P + "example_001_005", "basic", None),
    (SK_ADD, _P + "in_class_practice_005_006", "advanced", None),
    (SK_ADD, _P + "example_002_007", "basic", None),
    (SK_ADD, _P + "in_class_practice_006_008", "advanced", None),
    (SK_ADD, _P + "example_003_009", "basic", None),
    (SK_ADD, _P + "in_class_practice_007_010", "advanced", None),
    (SK_ADD, _P + "example_004_011", "basic", None),
    (SK_ADD, _P + "in_class_practice_008_012", "advanced", None),
    (SK_ADD, _P + "example_005_013", "basic", None),
    (SK_ADD, _P + "in_class_practice_009_014", "advanced", None),
    (SK_DEF, _P + "in_class_practice_010_015", "basic", None),
    (SK_DEF, _P + "in_class_practice_011_016", "basic", None),
    (SK_ADD, _P + "in_class_practice_012_017", "basic", None),
    (SK_ADD, _P + "in_class_practice_013_018", "basic", None),
    (SK_ADD, _P + "in_class_practice_014_019", "basic", None),
    (SK_DEF, _P + "exercise_001_020", "assessment", 1),
    (SK_ADD, _P + "exercise_002_021", "assessment", 2),
    (SK_DEF, _P + "exercise_003_022", "assessment", 3),
    (SK_ADD, _P + "exercise_004_023", "assessment", 4),
    (SK_ADD, _P + "exercise_005_024", "assessment", 5),
    (SK_ADD, _P + "exercise_006_025", "assessment", 6),
)
_OP_NAMES = tuple("junior_kx_2up_12_src%02d" % i for i in range(1, 26))
_ORDER = {op: i + 1 for i, op in enumerate(_OP_NAMES)}
YES, NO = "是", "否"


def _order_of(key):
    if isinstance(key, bool):
        raise KeyError(key)
    if isinstance(key, int):
        if 1 <= key <= len(_OP_NAMES):
            return key
        raise KeyError(key)
    if key in _ORDER:
        return _ORDER[key]
    raise KeyError(key)


def anchor(op):
    return _META_ROWS[_order_of(op) - 1][1]


def skill_for(op):
    return _META_ROWS[_order_of(op) - 1][0]


def stage(op):
    return _META_ROWS[_order_of(op) - 1][2]


def assessment_position(op):
    return _META_ROWS[_order_of(op) - 1][3]


# --------------------------------------------------------------------------
# exact polynomial arithmetic (coefficient list, index = power)
# --------------------------------------------------------------------------
def padd(a, b):
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]


def pneg(a):
    return [-c for c in a]


def psub(a, b):
    return padd(a, pneg(b))


def coef(p, k):
    return p[k] if 0 <= k < len(p) else 0


def deg(p):
    for k in range(len(p) - 1, -1, -1):
        if p[k]:
            return k
    return -1


def nzcount(p):
    return sum(1 for c in p if c)


def terms_asc(p):
    return [(k, p[k]) for k in range(len(p)) if p[k]]


def terms_desc(p):
    return [(k, p[k]) for k in range(len(p) - 1, -1, -1) if p[k]]


def _mag(c, k, latex):
    a = abs(c)
    if k == 0:
        return str(a)
    co = "" if a == 1 else str(a)
    if k == 1:
        return co + "x"
    return co + ("x^{%d}" % k if latex else "x^%d" % k)


def render(terms, latex):
    if not terms:
        return "0"
    out = ""
    for i, (k, c) in enumerate(terms):
        s = _mag(c, k, latex)
        if i == 0:
            out += ("-" if c < 0 else "") + s
        elif latex:
            out += (" - " if c < 0 else " + ") + s
        else:
            out += ("-" if c < 0 else "+") + s
    return out


def fd(p):
    return render(terms_desc(p), False)


def fa(p):
    return render(terms_asc(p), False)


def ld(p):
    return render(terms_desc(p), True)


def la(p):
    return render(terms_asc(p), True)


def shown(rng, p):
    """LaTeX with shuffled term order (never equal to the ascending form,
    and for 3+ terms never equal to the descending form either)."""
    t = terms_asc(p)
    asc = list(t)
    desc = terms_desc(p)
    if len(t) == 2:
        t = desc
    elif len(t) >= 3:
        for _ in range(50):
            rng.shuffle(t)
            if t != asc and t != desc:
                break
    return render(t, True)


def par(s):
    return "(" + s + ")"


def chain(items):
    """items: [(sign, latex)] -> '(A) - (B) + (C)'"""
    out = ""
    for i, (sg, s) in enumerate(items):
        if i == 0:
            out += ("-" if sg < 0 else "") + par(s)
        else:
            out += (" - " if sg < 0 else " + ") + par(s)
    return out


def num(v):
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else "%d/%d" % (v.numerator, v.denominator)


def nz(rng, lo=-9, hi=9):
    return rng.choice([v for v in range(lo, hi + 1) if v])


def rpoly(rng, d, zero_p=0.0, min_terms=None, lo=-9, hi=9):
    if min_terms is None:
        min_terms = 1 if d == 0 else 2
    while True:
        p = [0 if rng.random() < zero_p else nz(rng, lo, hi) for _ in range(d)] + [nz(rng, lo, hi)]
        if nzcount(p) >= min_terms:
            return p


def _signs(p):
    return {c > 0 for c in p if c}


# --------------------------------------------------------------------------
# linear forms in parameters (used by ops 2 and 22)
# --------------------------------------------------------------------------
def _pieces_render(ps):
    out = ""
    for i, (v, s) in enumerate(ps):
        body = str(abs(v)) if s == "" else ("" if abs(v) == 1 else str(abs(v))) + s
        if i == 0:
            out += ("-" if v < 0 else "") + body
        else:
            out += (" - " if v < 0 else " + ") + body
    return out


def form_poly(forms):
    """forms: [(pieces, xtext)] in display order -> LaTeX."""
    out = ""
    for i, (ps, xt) in enumerate(forms):
        if len(ps) >= 2:
            sign, body = 1, "(" + _pieces_render(ps) + ")" + xt
        else:
            v, s = ps[0]
            sign = -1 if v < 0 else 1
            body = (str(abs(v)) if s == "" else ("" if abs(v) == 1 else str(abs(v))) + s) + xt
        if i == 0:
            out += ("-" if sign < 0 else "") + body
        else:
            out += (" - " if sign < 0 else " + ") + body
    return out


def _pcs(*pairs):
    return [(v, s) for v, s in pairs if v]


# --------------------------------------------------------------------------
# generators: each returns dict(stem, fields, answers, ref, table)
# fields: [(mode, label)]
# --------------------------------------------------------------------------
def _spec(stem, fields, answers, ref, table=None):
    return {"stem": stem, "fields": fields, "answers": answers, "ref": ref, "table": table}


def g01(rng):
    polys = [rpoly(rng, d, 0.3) for d in (3, 3, 2)]
    rng.shuffle(polys)
    sh = [shown(rng, p) for p in polys]
    names = ["次數", "三次項係數", "二次項係數", "一次項係數", "常數項"]
    fields, ans, rows, ref, groups = [], [], [], [], []
    n = 0
    for i, p in enumerate(polys, 1):
        vals = [deg(p), coef(p, 3), coef(p, 2), coef(p, 1), coef(p, 0)]
        cells, g = [], []
        for nm, v in zip(names, vals):
            n += 1
            fields.append(("number", "第%d式的%s" % (i, nm)))
            ans.append(str(v))
            cells.append("【%d】" % n)
            g.append("【%d】%s" % (n, nm))
        rows.append(["(%d) $%s$" % (i, sh[i - 1])] + cells)
        groups.append("第%d式：" % i + "、".join(g))
        ref.append("第%d式 $%s$：次數 %d，係數由三次到常數依序為 %s。" % (
            i, ld(p), vals[0], "、".join(str(v) for v in vals[1:])))
    stem = ["判斷下列各多項式的次數與各項係數，缺項的係數填 0。"]
    stem += ["(%d) $%s$" % (i, s) for i, s in enumerate(sh, 1)]
    stem.append("共 15 格，依列由左到右（第1式、第2式、第3式）填寫：")
    stem += groups
    table = {"headers": ["多項式", "次數", "三次項係數", "二次項係數", "一次項係數", "常數項"], "rows": rows}
    return _spec(stem, fields, ans, ref, table)


def g02(rng):
    while True:
        k1, l1, k2, l2 = [rng.randint(-3, 3) for _ in range(4)]
        if (k1, l1) != (0, 0) and (k2, l2) != (0, 0) and k1 * l2 - k2 * l1 != 0:
            break
    a0, b0 = nz(rng, -6, 6), nz(rng, -6, 6)
    c1 = -(k1 * a0 + l1 * b0)
    c2 = -(k2 * a0 + l2 * b0)
    c0 = nz(rng)
    det = Fraction(k1 * l2 - k2 * l1)
    a = Fraction(-c1 * l2 + c2 * l1) / det
    b = Fraction(-k1 * c2 + k2 * c1) / det
    expr = form_poly([(_pcs((k1, "a"), (l1, "b"), (c1, "")), "x^{2}"),
                      (_pcs((k2, "a"), (l2, "b"), (c2, "")), "x"),
                      ([(c0, "")], "")])
    stem = ["若 $%s$ 為常數（不含 x 的數），且 a、b 為常數，求：" % expr,
            "(1) $a$ 的值", "(2) $b$ 的值"]
    ref = ["常數表示二次項與一次項係數都為 0，列出兩個一次式並解聯立。",
           "解得 a = %s，b = %s。" % (num(a), num(b))]
    return _spec(stem, [("number", "a 的值"), ("number", "b 的值")], [num(a), num(b)], ref)


def g03(rng):
    fields, ans, stem, ref = [], [], ["將下列多項式分別依升冪與降冪排列（只寫出係數不為 0 的項）。"], []
    for i in (1, 2):
        p = rpoly(rng, rng.randint(3, 4), 0.25, min_terms=3)
        stem.append("(%d) $%s$" % (i, shown(rng, p)))
        fields.append(("ascending_expression", "(%d) 升冪排列" % i))
        fields.append(("descending_expression", "(%d) 降冪排列" % i))
        ans += [fa(p), fd(p)]
        ref.append("(%d) 升冪 $%s$；降冪 $%s$" % (i, la(p), ld(p)))
    return _spec(stem, fields, ans, ref)


def g04(rng):
    n = rng.randint(2, 5)
    c = nz(rng)
    while True:
        k = rng.choice([1, 2, 3])
        cands = []
        ycs = rng.sample([v for v in range(-9, 10) if v and v != c], k)
        cands += [(v, n) for v in ycs]
        pool = [(n, 1), (n, 0), (nz(rng), n + 1), (nz(rng), n - 1), (nz(rng), 0), (nz(rng), 1)]
        pool = [t for t in pool if t[1] != n]
        cands += rng.sample(pool, 4 - k)
        if len(set(cands)) == 4:
            break
    rng.shuffle(cands)
    stem = ["已知單項式 $%s$，判斷下列各單項式的次數是否與它相同。" % render([(n, c)], True)]
    fields, ans = [], []
    for i, (cc, d) in enumerate(cands, 1):
        stem.append("(%d) $%s$" % (i, render([(d, cc)], True)))
        fields.append(("yes_no", "(%d) 次數是否相同" % i))
        ans.append(YES if d == n else NO)
    ref = ["次數看 x 的指數（常數為 0 次），與係數大小無關。目標次數為 %d。" % n]
    return _spec(stem, fields, ans, ref)


def g05(rng):
    while True:
        A, B = rpoly(rng, 2, 0.15, 3), rpoly(rng, 2, 0.15, 2)
        R = padd(A, B)
        if any(R):
            break
    stem = ["化簡 $%s$。" % chain([(1, shown(rng, A)), (1, shown(rng, B))])]
    return _spec(stem, [("expression", "化簡結果")], [fd(R)], ["同類項係數相加，得 $%s$。" % ld(R)])


def g06(rng):
    stem, fields, ans, ref = ["化簡下列各式。"], [], [], []
    for i, k in enumerate(rng.sample([0, 1, 2], 2), 1):
        while True:
            A = rpoly(rng, 2)
            B = rpoly(rng, 2)
            B[k] = -A[k]
            R = padd(A, B)
            if any(R) and len(_signs(A + B)) == 2:
                break
        stem.append("(%d) $%s$" % (i, chain([(1, shown(rng, A)), (1, shown(rng, B))])))
        fields.append(("expression", "(%d) 化簡結果" % i))
        ans.append(fd(R))
        ref.append("(%d) 有一項抵消，得 $%s$" % (i, ld(R)))
    return _spec(stem, fields, ans, ref)


def g07(rng):
    while True:
        D = rng.choice([2, 3])
        A = [nz(rng) for _ in range(D + 1)]
        B = [nz(rng) for _ in range(D + 1)]
        A[rng.randint(1, D - 1)] = 0
        B[rng.randint(0, D - 1)] = 0
        if rng.random() < 0.4:
            B[D] = -A[D]
        R = padd(A, B)
        if any(R):
            break
    stem = ["化簡 $%s$。（缺項的係數視為 0）" % chain([(1, shown(rng, A)), (1, shown(rng, B))])]
    return _spec(stem, [("expression", "化簡結果")], [fd(R)], ["缺項視為 0 後逐項相加，得 $%s$。" % ld(R)])


def g08(rng):
    stem, fields, ans, ref = ["化簡下列各式。"], [], [], []
    for i, D in enumerate((2, 3), 1):
        A = [nz(rng) for _ in range(D + 1)]
        A[rng.randint(1, D - 1)] = 0
        B = rpoly(rng, rng.randint(1, D - 1), 0.3)
        if rng.random() < 0.5:
            A, B = A, B
        R = padd(A, B)
        stem.append("(%d) $%s$" % (i, chain([(1, shown(rng, A)), (1, shown(rng, B))])))
        fields.append(("expression", "(%d) 化簡結果" % i))
        ans.append(fd(R))
        ref.append("(%d) 次數不同，缺項視為 0，得 $%s$" % (i, ld(R)))
    return _spec(stem, fields, ans, ref)


def g09(rng):
    while True:
        A = rpoly(rng, 2, 0.1, 2)
        B = rpoly(rng, 2, 0.1, 3)
        if sum(1 for c in B if c < 0) >= 2:
            R = psub(A, B)
            if any(R):
                break
    stem = ["化簡 $%s$。" % chain([(1, shown(rng, A)), (-1, shown(rng, B))])]
    return _spec(stem, [("expression", "化簡結果")], [fd(R)], ["減去整個括號，減式每一項變號，得 $%s$。" % ld(R)])


def g10(rng):
    stem, fields, ans, ref = ["化簡下列各式。"], [], [], []
    for i, D in enumerate((2, 3), 1):
        while True:
            A = rpoly(rng, D, 0.1, 2)
            B = rpoly(rng, D, 0.1, 3)
            if len(_signs(B)) == 2:
                R = psub(A, B)
                if any(R):
                    break
        stem.append("(%d) $%s$" % (i, chain([(1, shown(rng, A)), (-1, shown(rng, B))])))
        fields.append(("expression", "(%d) 化簡結果" % i))
        ans.append(fd(R))
        ref.append("(%d) 得 $%s$" % (i, ld(R)))
    return _spec(stem, fields, ans, ref)


def g11(rng):
    while True:
        A, B, C = rpoly(rng, 2, 0.1), rpoly(rng, 2, 0.1), rpoly(rng, 2, 0.1)
        R = padd(psub(A, B), C)
        if any(R):
            break
    expr = "%s - [%s - %s]" % (par(shown(rng, A)), par(shown(rng, B)), par(shown(rng, C)))
    return _spec(["化簡 $%s$。" % expr], [("expression", "化簡結果")], [fd(R)],
                 ["先去中括號：內層為減，外層減去後 C 的符號變為加。得 $%s$。" % ld(R)])


def g12(rng):
    while True:
        D = rng.choice([2, 3])
        A, B, C = rpoly(rng, D), rpoly(rng, D), rpoly(rng, D)
        if rng.random() < 0.5:
            C[1] = B[1] - A[1]
            if C[1] == 0 or abs(C[1]) > 12:
                continue
        R = padd(psub(A, B), C)
        if any(R):
            break
    expr = chain([(1, shown(rng, A)), (-1, shown(rng, B)), (1, shown(rng, C))])
    return _spec(["化簡 $%s$。" % expr], [("expression", "化簡結果")], [fd(R)],
                 ["減式變號後三式同類項合併，得 $%s$。" % ld(R)])


def g13(rng):
    while True:
        U, K = rpoly(rng, 2, 0.2), rpoly(rng, 2, 0.2)
        R = padd(U, K)
        if any(R):
            break
    stem = ["某多項式加上 $%s$ 的和為 $%s$，求此多項式。" % (shown(rng, K), shown(rng, R))]
    return _spec(stem, [("expression", "此多項式")], [fd(U)], ["所求 = 和 − 已知，得 $%s$。" % ld(U)])


def g14(rng):
    while True:
        U, K = rpoly(rng, 3, 0.2), rpoly(rng, rng.choice([2, 3]), 0.2)
        R = psub(U, K)
        if any(R):
            break
    stem = ["某多項式減去 $%s$ 的差為 $%s$，求此多項式。" % (shown(rng, K), shown(rng, R))]
    return _spec(stem, [("expression", "此多項式")], [fd(U)], ["所求 = 差 + 已知，得 $%s$。" % ld(U)])


_TERM_NAMES = ["常數項", "一次項", "二次項", "三次項", "四次項"]


def g15(rng):
    D = rng.choice([3, 4])
    p = rpoly(rng, D, 0.35, 3)
    k = rng.randint(0, D)
    c = coef(p, k)
    if rng.random() < 0.5:
        claim = c
    else:
        cands = {-c, c + 1, c - 1, 0, 1} | {coef(p, j) for j in range(D + 1) if j != k}
        cands.discard(c)
        claim = rng.choice(sorted(cands))
    if k == 0:
        s = "多項式 $%s$ 的常數項為 $%d$。這個敘述正確嗎？" % (shown(rng, p), claim)
    else:
        s = "多項式 $%s$ 的%s係數為 $%d$。這個敘述正確嗎？" % (shown(rng, p), _TERM_NAMES[k], claim)
    ref = ["實際的%s係數為 %d（缺項為 0），故敘述%s。" % (_TERM_NAMES[k], c, "正確" if claim == c else "不正確")]
    return _spec([s], [("yes_no", "敘述是否正確")], [YES if claim == c else NO], ref)


def g16(rng):
    while True:
        P = rpoly(rng, rng.randint(2, 3), 0.2)
        Q = rpoly(rng, rng.randint(2, 3), 0.2)
        if rng.random() < 0.3:
            P[0] = 0
        if rng.random() < 0.5:
            Q[0] = P[0]
        elif P[0] and rng.random() < 0.5:
            Q[0] = -P[0]
        elif P[0] and Q[1] == 0:
            Q[0] = 0
        if P[0] and rng.random() < 0.5 and len(Q) > 1:
            Q[1] = P[0] if Q[0] != P[0] else Q[1]
        if any(P) and any(Q) and deg(P) >= 1 and deg(Q) >= 1:
            break
    same = P[0] == Q[0]
    s = "判斷：$%s$ 與 $%s$ 的常數項相同嗎？（沒有常數項表示常數項為 0）" % (shown(rng, P), shown(rng, Q))
    ref = ["常數項分別為 %d 與 %d，故%s。" % (P[0], Q[0], "相同" if same else "不同")]
    return _spec([s], [("yes_no", "常數項是否相同")], [YES if same else NO], ref)


def g17(rng):
    p = rpoly(rng, rng.randint(2, 4), 0.2, 3)
    ok = rng.random() < 0.5
    t = terms_asc(p)
    if ok:
        claim = render(t, True)
    elif rng.random() < 0.5:
        claim = render(terms_desc(p), True)
    else:
        i = rng.randrange(len(t) - 1)
        t[i], t[i + 1] = t[i + 1], t[i]
        claim = render(t, True)
    s = "多項式 $%s$ 依升冪排列寫成 $%s$，這個寫法正確嗎？" % (shown(rng, p), claim)
    ref = ["升冪排列是次數由小到大，正確寫法為 $%s$。" % la(p)]
    return _spec([s], [("yes_no", "升冪排列是否正確")], [YES if ok else NO], ref)


def g18(rng):
    d1, d2 = rng.sample([1, 2, 3, 4], 2)
    P, Q = rpoly(rng, d1, 0.2), rpoly(rng, d2, 0.2)
    true_d = max(d1, d2)
    if rng.random() < 0.5:
        n = true_d
    else:
        n = rng.choice(sorted({min(d1, d2), true_d + 1, d1 + d2, true_d - 1} - {true_d} - {-1}))
    s = "$P=%s$，$Q=%s$。判斷：$P+Q$ 的次數是 %d 嗎？" % (shown(rng, P), shown(rng, Q), n)
    ref = ["次數不同，最高次項不會抵消，和的次數為 %d。" % true_d]
    return _spec([s], [("yes_no", "次數是否為 %d" % n)], [YES if n == true_d else NO], ref)


def g19(rng):
    n = rng.randint(2, 4)
    if rng.random() < 0.4:
        if rng.random() < 0.5:
            s = "兩個 %d 次多項式的和一定是 %d 次多項式。這個敘述正確嗎？" % (n, n)
            a = NO
            r = "最高次項可能抵消，例如 x^%d 與 −x^%d 相加為 0，所以不一定。" % (n, n)
        else:
            s = "兩個 %d 次多項式的和有可能不是 %d 次多項式。這個敘述正確嗎？" % (n, n)
            a = YES
            r = "最高次項係數互為相反數時會抵消，和的次數會變小。"
        return _spec([s], [("yes_no", "敘述是否正確")], [a], [r])
    while True:
        P, Q = rpoly(rng, n, 0.2), rpoly(rng, n, 0.2)
        if rng.random() < 0.5:
            Q[n] = -P[n]
        R = padd(P, Q)
        if any(R):
            break
    keep = deg(R) == n
    s = "$P=%s$，$Q=%s$ 都是 %d 次多項式。判斷：$P+Q$ 仍是 %d 次多項式嗎？" % (
        shown(rng, P), shown(rng, Q), n, n)
    ref = ["最高次項係數相加為 %d，和的次數為 %d。" % (P[n] + Q[n], deg(R))]
    return _spec([s], [("yes_no", "和是否仍為 %d 次" % n)], [YES if keep else NO], ref)


def g20(rng):
    degs = [3, 2, 1, 0]
    rng.shuffle(degs)
    polys = [rpoly(rng, d, 0.3) for d in degs]
    stem = ["有四個多項式，標號為 A、B、C、D："]
    for L, p in zip("ABCD", polys):
        stem.append("%s：$%s$" % (L, shown(rng, p)))
    stem.append("請選出符合下列次數的多項式標號：")
    req = [3, 2, 1, 0]
    rng.shuffle(req)
    fields, ans, ref = [], [], []
    for i, d in enumerate(req, 1):
        stem.append("(%d) 次數為 %d 的多項式是哪一個？" % (i, d))
        fields.append(("A_D", "次數為 %d 的多項式" % d))
        L = "ABCD"[degs.index(d)]
        ans.append(L)
        ref.append("(%d) %s 的次數為 %d" % (i, L, d))
    return _spec(stem, fields, ans, ref)


def g21(rng):
    polys = [rpoly(rng, rng.randint(1, 3), 0.3) for _ in range(3)]
    names = "甲乙丙"
    stem = ["三個多項式如下（甲、乙、丙各為表中的一欄）："]
    fields, ans, ref = [], [], []
    top, cols = [], [[], [], [], [], []]
    n = 0
    for nm, p in zip(names, polys):
        s = shown(rng, p)
        stem.append("%s：$%s$" % (nm, s))
        top.append("$%s$" % s)
        vals = [fa(p), str(deg(p)), str(coef(p, 2)), str(coef(p, 1)), str(coef(p, 0))]
        modes = ["ascending_expression", "number", "number", "number", "number"]
        labs = ["升冪排列", "次數", "二次項係數", "一次項係數", "常數項"]
        g = []
        for j in range(5):
            n += 1
            fields.append((modes[j], "%s的%s" % (nm, labs[j])))
            ans.append(vals[j])
            cols[j].append("【%d】" % n)
            g.append("【%d】%s" % (n, labs[j]))
        stem.append("　%s欄：" % nm + "、".join(g))
        ref.append("%s：升冪 $%s$，次數 %d，係數 %s、%s、%s" % (
            nm, la(p), deg(p), vals[2], vals[3], vals[4]))
    stem.insert(1, "缺項的係數填 0；共 15 格，依甲、乙、丙欄由上到下填寫。")
    table = {"headers": ["項目", "甲", "乙", "丙"],
             "rows": [["原式"] + top, ["升冪排列"] + cols[0], ["次數"] + cols[1],
                      ["二次項係數"] + cols[2], ["一次項係數"] + cols[3], ["常數項"] + cols[4]]}
    return _spec(stem, fields, ans, ref, table)


def g22(rng):
    m = rng.choice([1, 2, 3, -1, -2])
    a0 = nz(rng, -6, 6)
    m2 = rng.choice([1, 2, 3, -1, -2])
    b0 = nz(rng, -6, 6)
    r = rng.randint(-5, 5)
    expr = form_poly([(_pcs((m, "a"), (-m * a0, "")), "x^{2}"),
                      (_pcs((m2, "b"), (-m2 * b0, "")), "x"),
                      (_pcs((1, "c"), (r, "")), "")])
    a = Fraction(m * a0, m)
    b = Fraction(m2 * b0, m2)
    if rng.random() < 0.5:
        q, ans3 = "(3) $c$ 可以是任意數嗎？", YES
    else:
        q, ans3 = "(3) $c$ 必須是某個特定的數嗎？", NO
    stem = ["若 $%s$ 恰為 x 的一次多項式（a、b、c 為常數），則：" % expr,
            "(1) $a$ 的值", "(2) $b$ 不能等於多少", q]
    fields = [("number", "a 的值"), ("number", "b 不能等於的值"), ("yes_no", "(3) 的回答")]
    ref = ["二次項係數為 0 得 a = %s；一次項係數不為 0，故 b ≠ %s；常數項不影響次數。" % (num(a), num(b))]
    return _spec(stem, fields, [num(a), num(b), ans3], ref)


def g23(rng):
    stem, fields, ans, ref = ["化簡下列各式。"], [], [], []
    # (1) quadratic addition
    while True:
        A, B = rpoly(rng, 2, 0.1), rpoly(rng, 2, 0.1)
        R = padd(A, B)
        if any(R):
            break
    e1 = chain([(1, shown(rng, A)), (1, shown(rng, B))])
    r1 = R
    # (2) cancellation
    while True:
        D = rng.choice([2, 3])
        A, B = rpoly(rng, D), rpoly(rng, D)
        for k in rng.sample(range(D + 1), rng.choice([1, 2])):
            B[k] = -A[k]
        R = padd(A, B)
        if any(R):
            break
    e2 = chain([(1, shown(rng, A)), (1, shown(rng, B))])
    r2 = R
    # (3) three polynomials
    while True:
        A, B, C = rpoly(rng, 2, 0.1), rpoly(rng, 2, 0.1), rpoly(rng, 2, 0.1)
        sg = rng.choice([(1, 1, -1), (1, -1, 1), (-1, 1, 1)])
        R = [0, 0, 0]
        for s_, P in zip(sg, (A, B, C)):
            R = padd(R, [s_ * c for c in P])
        if any(R):
            break
    e3 = chain([(s_, shown(rng, P)) for s_, P in zip(sg, (A, B, C))])
    r3 = R
    # (4) outer minus nested plus
    while True:
        A, B, C = rpoly(rng, 2, 0.1), rpoly(rng, 2, 0.1), rpoly(rng, 2, 0.1)
        R = psub(A, padd(B, C))
        if any(R):
            break
    e4 = "%s - [%s + %s]" % (par(shown(rng, A)), par(shown(rng, B)), par(shown(rng, C)))
    r4 = R
    for i, (e, r) in enumerate(((e1, r1), (e2, r2), (e3, r3), (e4, r4)), 1):
        stem.append("(%d) $%s$" % (i, e))
        fields.append(("expression", "(%d) 化簡結果" % i))
        ans.append(fd(r))
        ref.append("(%d) 得 $%s$" % (i, ld(r)))
    return _spec(stem, fields, ans, ref)


def g24(rng):
    while True:
        A = rpoly(rng, 3, 0.2)
        U = rpoly(rng, rng.choice([2, 3]), 0.2)
        S = padd(A, U)
        if any(S):
            break
    stem = ["兩個多項式的和為 $%s$，其中一個多項式為 $%s$，求另一個多項式。" % (shown(rng, S), shown(rng, A))]
    return _spec(stem, [("expression", "另一個多項式")], [fd(U)], ["另一個 = 和 − 已知，得 $%s$。" % ld(U)])


def g25(rng):
    D = rng.choice([2, 3])
    while True:
        A, B = rpoly(rng, D, 0.1), rpoly(rng, D)
        R = psub(A, B)
        if any(R):
            break
    lead = list(R)
    lead[D] = A[D] + B[D]
    brest = list(B)
    brest[D] = 0
    sign = psub(psub(A, [0] * D + [B[D]]), pneg(brest))
    errs = [lead, sign]
    rng.shuffle(errs)
    stem = ["同學計算 $%s$，兩人的結果如下：" % chain([(1, shown(rng, A)), (-1, shown(rng, B))]),
            "甲的結果：$%s$" % ld(errs[0]),
            "乙的結果：$%s$" % ld(errs[1]),
            "(1) 甲的結果是否正確？", "(2) 乙的結果是否正確？",
            "(3) 寫出正確的化簡結果。（也可簡述錯誤原因，簡述不計分）"]
    ans = [YES if errs[0] == R else NO, YES if errs[1] == R else NO, fd(R)]
    pw = list(range(D, -1, -1))
    hdr = ["項目"] + [("x^%d" % k if k > 1 else ("x" if k == 1 else "常數")) for k in pw]
    table = {"headers": hdr,
             "rows": [["被減式"] + [str(coef(A, k)) for k in pw],
                      ["減式"] + [str(coef(B, k)) for k in pw],
                      ["甲的結果"] + [str(coef(errs[0], k)) for k in pw],
                      ["乙的結果"] + [str(coef(errs[1], k)) for k in pw]]}
    names = {id(lead): "首項係數算錯", id(sign): "去括號時只改了首項的符號"}
    ref = ["甲：%s。" % names[id(errs[0])], "乙：%s。" % names[id(errs[1])],
           "正確結果為 $%s$。" % ld(R)]
    fields = [("yes_no", "甲是否正確"), ("yes_no", "乙是否正確"), ("expression", "正確的化簡結果")]
    return _spec(stem, fields, ans, ref, table)


_GEN = (g01, g02, g03, g04, g05, g06, g07, g08, g09, g10, g11, g12, g13,
        g14, g15, g16, g17, g18, g19, g20, g21, g22, g23, g24, g25)

_CHECK = {
    "number": ("rational_checker", "numeric_equivalence"),
    "expression": ("expression_checker", "algebraic_equivalence"),
    "ascending_expression": ("expression_checker", "algebraic_equivalence"),
    "descending_expression": ("expression_checker", "algebraic_equivalence"),
    "yes_no": ("text_short_checker", "normalized_string"),
    "A_D": ("text_short_checker", "normalized_string"),
}


def _part(i, mode, label):
    chk, eq = _CHECK[mode]
    d = {"key": "part_%d" % i, "label": label, "checker": chk, "checker_key": chk,
         "equivalence_type": eq}
    if mode == "yes_no":
        d.update(input_type="select", choices=[YES, NO])
    elif mode == "A_D":
        d.update(input_type="select", choices=["A", "B", "C", "D"])
    elif mode == "ascending_expression":
        d["required_form"] = "junior_polynomial_ascending"
    elif mode == "descending_expression":
        d["required_form"] = "junior_polynomial_descending"
    return d


def _check_seed(seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be int")
    return seed


def _spec_for(order, seed):
    rng = random.Random("%s|%d|%d" % (_SEED_NAMESPACE, order, seed))
    return _GEN[order - 1](rng)


def _generate_raw(order, seed):
    order = _order_of(order)
    seed = _check_seed(seed)
    op = _OP_NAMES[order - 1]
    sp = _spec_for(order, seed)
    parts = [_part(i, m, lab) for i, (m, lab) in enumerate(sp["fields"], 1)]
    answer = {"part_%d" % i: v for i, v in enumerate(sp["answers"], 1)}
    text = "\n".join(sp["stem"])
    p = {
        "domain_operation": op,
        "question_text": text,
        "question": text,
        "correct_answer": "；".join("(%d) %s" % (i, v) for i, v in enumerate(sp["answers"], 1)),
        "answer": answer,
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "component_id": anchor(op),
        "problem_type_id": op,
        "source_kind": stage(op),
        "source_anchor_id": anchor(op),
        "skill_id": skill_for(op),
        "stage": stage(op),
        "source_order": order,
        "assessment_position": assessment_position(op),
        "variation_available": True,
        "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker",
                            "parts": parts},
        "reference_solution": list(sp["ref"]),
        "seed": seed,
    }
    if sp["table"] is not None:
        p["table_data"] = sp["table"]
    return p


def build(*, seed, domain_operation, constraints=None):
    order = _order_of(domain_operation)
    seed = _check_seed(random.SystemRandom().getrandbits(32) if seed is None else seed)
    op = _OP_NAMES[order - 1]
    sp = _spec_for(order, seed)
    return {
        "domain_operation": op,
        "answer": {"part_%d" % i: v for i, v in enumerate(sp["answers"], 1)},
        "givens": {"seed": seed, "source_anchor_id": anchor(op)},
    }


def validate(envelope, **_):
    try:
        if not isinstance(envelope, dict):
            return False
        op = envelope.get("domain_operation")
        giv = envelope.get("givens")
        if not isinstance(op, str) or op not in _ORDER or not isinstance(giv, dict):
            return False
        if giv.get("source_anchor_id") != anchor(op):
            return False
        seed = giv.get("seed")
        if isinstance(seed, bool) or not isinstance(seed, int):
            return False
        return envelope == build(seed=seed, domain_operation=op)
    except Exception:
        return False




# Host adapter: exact source mappings, real editable tables, validated envelopes.
FORMAL = {'junior_kx_2up_12_src01': {'order': 1, 'operation': 'junior_kx_2up_12_src01', 'skill_id': 'jh_數學2上_PolynomialDefinitionAndTerms', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_in_class_practice_001_001', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src02': {'order': 2, 'operation': 'junior_kx_2up_12_src02', 'skill_id': 'jh_數學2上_PolynomialDefinitionAndTerms', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_in_class_practice_002_002', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src03': {'order': 3, 'operation': 'junior_kx_2up_12_src03', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_in_class_practice_003_003', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src04': {'order': 4, 'operation': 'junior_kx_2up_12_src04', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_in_class_practice_004_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src05': {'order': 5, 'operation': 'junior_kx_2up_12_src05', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_example_001_005', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src06': {'order': 6, 'operation': 'junior_kx_2up_12_src06', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_in_class_practice_005_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src07': {'order': 7, 'operation': 'junior_kx_2up_12_src07', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_example_002_007', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src08': {'order': 8, 'operation': 'junior_kx_2up_12_src08', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_in_class_practice_006_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src09': {'order': 9, 'operation': 'junior_kx_2up_12_src09', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_example_003_009', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src10': {'order': 10, 'operation': 'junior_kx_2up_12_src10', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_in_class_practice_007_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src11': {'order': 11, 'operation': 'junior_kx_2up_12_src11', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_example_004_011', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src12': {'order': 12, 'operation': 'junior_kx_2up_12_src12', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_in_class_practice_008_012', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src13': {'order': 13, 'operation': 'junior_kx_2up_12_src13', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_example_005_013', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src14': {'order': 14, 'operation': 'junior_kx_2up_12_src14', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_in_class_practice_009_014', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src15': {'order': 15, 'operation': 'junior_kx_2up_12_src15', 'skill_id': 'jh_數學2上_PolynomialDefinitionAndTerms', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_in_class_practice_010_015', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src16': {'order': 16, 'operation': 'junior_kx_2up_12_src16', 'skill_id': 'jh_數學2上_PolynomialDefinitionAndTerms', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_in_class_practice_011_016', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src17': {'order': 17, 'operation': 'junior_kx_2up_12_src17', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_in_class_practice_012_017', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src18': {'order': 18, 'operation': 'junior_kx_2up_12_src18', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_in_class_practice_013_018', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src19': {'order': 19, 'operation': 'junior_kx_2up_12_src19', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_in_class_practice_014_019', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_12_src20': {'order': 20, 'operation': 'junior_kx_2up_12_src20', 'skill_id': 'jh_數學2上_PolynomialDefinitionAndTerms', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_exercise_001_020', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective'}, 'junior_kx_2up_12_src21': {'order': 21, 'operation': 'junior_kx_2up_12_src21', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_exercise_002_021', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective'}, 'junior_kx_2up_12_src22': {'order': 22, 'operation': 'junior_kx_2up_12_src22', 'skill_id': 'jh_數學2上_PolynomialDefinitionAndTerms', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_exercise_003_022', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective'}, 'junior_kx_2up_12_src23': {'order': 23, 'operation': 'junior_kx_2up_12_src23', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_exercise_004_023', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective'}, 'junior_kx_2up_12_src24': {'order': 24, 'operation': 'junior_kx_2up_12_src24', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_exercise_005_024', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective'}, 'junior_kx_2up_12_src25': {'order': 25, 'operation': 'junior_kx_2up_12_src25', 'skill_id': 'jh_數學2上_PolynomialAdditionAndSubtraction', 'source_anchor_id': 'junior_high_math_jh_2_up_1-2_exercise_006_025', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'mixed_objective_reference'}}
OPERATIONS = {name: op["order"] for name, op in FORMAL.items()}

def generate(order, seed):
    order = _order_of(order)
    result = _generate_raw(order, seed)
    op = FORMAL[result["problem_type_id"]]
    parts = result["answer_contract"]["parts"]
    result.update(domain_key=DOMAIN_KEY, grading=op["grading"],
                  correct_answer=dict(result["answer"]), reference_visibility="after_grade",
                  input_mapping={p["key"]:p["label"] for p in parts})
    result.pop("seed", None)
    result["answer_contract"].update(grading=op["grading"],presentation_mode="multiple_inputs")
    for part in parts:
        if part.get("input_type")!="select":
            part["input_type"]="number" if part["checker"]=="rational_checker" else "text"
    table=result.get("table_data")
    if order in (1,21):
        rows=table["rows"]; blanks=[]
        for i,row in enumerate(rows):
            for j,value in enumerate(row):
                match=re.fullmatch(r"【(\d+)】",str(value))
                if match:
                    field=parts[int(match[1])-1]
                    blanks.append(dict(row=i,col=j,field_key=field["key"],label=field["label"],input_type=field["input_type"]))
                    row[j]=""
        if {b["field_key"] for b in blanks}!={p["key"] for p in parts}:raise ValueError("table_binding_mismatch")
        table.update(type="table_fill",blank_cells=blanks,answer_order=[p["key"] for p in parts])
        result.update(presentation_mode="table_fill",question_text=(result["question_text"].splitlines()[0] + ("　缺項係數填 0。" if order==21 else "")))
        result["answer_contract"]["presentation_mode"]="table_fill"
        result["question"]=result["question_text"]
    elif table:
        # Keep only the actually needed stem, already containing both worked responses.
        result.pop("table_data")
    return result

def adapt(matrix, *, domain_operation, **_):
    if not isinstance(matrix,dict) or matrix.get("domain_operation")!=domain_operation or not validate(matrix):
        raise ValueError("wrong_operation_or_candidate_envelope")
    return generate(OPERATIONS[domain_operation],matrix["givens"]["seed"])

def mastery_for(order):
    return _OP_NAMES[_order_of(order)-1]

def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=SCOPE:return None
    try:
        source=json.loads(row.notes or "{}")["question_anchor"];order=source["source_order"]
        if source["publisher"]=="kangxuan" and source["anchor_id"]==anchor(order) and row.skill_id==skill_for(order) and entry_for_junior_reviewed_row(row):return order
    except (KeyError,ValueError,TypeError):return None
    return None

def resolve_catalog(rows):
    mapped={}
    for row in rows:
        n=reviewed_order(row)
        if n is None or n in mapped:return {}
        mapped[n]=row.id
    if set(mapped)!=set(OPERATIONS.values()):return {}
    return {anchor(n):dict(textbook_example_id=mapped[n],source_anchor_id=anchor(n),skill_id=skill_for(n),operation=mastery_for(n),mastery_type=mastery_for(n),stage=stage(n),worksheet_order=assessment_position(n),graded=True) for n in sorted(mapped)}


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
