# -*- coding: utf-8 -*-
"""Gencode V3 isolated candidate: junior high 數學3上 1-2 比例線段 (26 abstract operations).

Standard library only. Exact Fraction arithmetic, random.Random seeded per (operation, seed).
Not release approval.
"""
import base64
import random
from fractions import Fraction as F
from math import gcd, hypot, sqrt

_RAW_DOMAIN_KEY = "junior_kangxuan_3up_12_proportional_segments"
SK1 = "jh_數學3上_ParallelLinesProportionalSegmentsProperty"
SK2 = "jh_數學3上_ApplicationOfParallelLinesProportionalSegmentsProperty"
_PFX = "junior_high_math_jh_3_up_1-2_"
N4, N3, N2, N1 = ["number"] * 4, ["number"] * 3, ["number"] * 2, ["number"]
ABC2, YN = ["A_B_C", "A_B_C"], ["yes_no"]

# (order, anchor suffix, source_kind, stage, assessment_position, skill, modes)
_ROWS = [
    (1, "example_001_001", "textbook_example", "basic", None, SK1, N4),
    (2, "in_class_practice_001_002", "in_class_practice", "advanced", None, SK1, N3),
    (3, "example_002_003", "textbook_example", "basic", None, SK1, N1),
    (4, "in_class_practice_002_004", "in_class_practice", "advanced", None, SK1, N2),
    (5, "example_003_005", "textbook_example", "basic", None, SK1, N1),
    (6, "in_class_practice_003_006", "in_class_practice", "advanced", None, SK1, N2),
    (7, "in_class_practice_004_007", "in_class_practice", "advanced", None, SK1, N1),
    (8, "example_004_008", "textbook_example", "basic", None, SK1, N1),
    (9, "in_class_practice_005_009", "in_class_practice", "advanced", None, SK1, N1),
    (10, "in_class_practice_006_010", "in_class_practice", "advanced", None, SK1, N2),
    (11, "in_class_practice_007_011", "in_class_practice", "advanced", None, SK2, N1),
    (12, "example_005_012", "textbook_example", "basic", None, SK2, N1),
    (13, "in_class_practice_008_013", "in_class_practice", "advanced", None, SK2, N1),
    (14, "example_006_014", "textbook_example", "basic", None, SK2, ABC2),
    (15, "in_class_practice_009_015", "in_class_practice", "advanced", None, SK2, ABC2),
    (16, "in_class_practice_010_016", "concept_check", "basic", None, SK1, YN),
    (17, "in_class_practice_011_017", "concept_check", "basic", None, SK1, YN),
    (18, "in_class_practice_012_018", "concept_check", "basic", None, SK1, YN),
    (19, "in_class_practice_013_019", "concept_check", "basic", None, SK2, YN),
    (20, "exercise_001_020", "section_assessment", "assessment", 1, SK1, N2),
    (21, "exercise_002_021", "section_assessment", "assessment", 2, SK1, N3),
    (22, "exercise_003_022", "section_assessment", "assessment", 3, SK1, N1),
    (23, "exercise_004_023", "section_assessment", "assessment", 4, SK2, N1),
    (24, "exercise_005_024", "section_assessment", "assessment", 5, SK2, N2),
    (25, "exercise_006_025", "section_assessment", "assessment", 6, SK2, ABC2),
    (26, "exercise_007_026", "challenge", "assessment", 7, SK2, ["yes_no", "A_B_C", "number"]),
]
OPS = {}
for _o, _s, _k, _st, _pos, _sk, _m in _ROWS:
    OPS["junior_kx_3up_12_src%02d" % _o] = dict(
        order=_o, anchor=_PFX + _s, source_kind=_k, stage=_st, position=_pos, skill=_sk, modes=list(_m))
_RAW_OPERATIONS = sorted(OPS, key=lambda k: OPS[k]["order"])
NO_VISUAL = {"junior_kx_3up_12_src17", "junior_kx_3up_12_src18"}


# ----------------------------------------------------------------- text helpers
def fs(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def tx(x):
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    return "%s\\frac{%d}{%d}" % ("-" if x < 0 else "", abs(x.numerator), x.denominator)


def V(s):
    return "\\(" + s + "\\)"


def S(n):
    return V("\\overline{" + n + "}")


def T(n):
    return V("\\triangle " + n)


def LN(n, val):
    return V("\\overline{" + n + "}=" + str(val))


def cop(r, lo, hi):
    while True:
        p, q = r.randint(lo, hi), r.randint(lo, hi)
        if p < q and gcd(p, q) == 1:
            return p, q


def shuf(pos, r, correct, wrongs):
    w = list(wrongs)
    r.shuffle(w)
    w.insert(pos % 3, correct)
    return w, "ABC"[pos % 3]


def optl(opts):
    return "\n".join("%s. %s" % ("ABC"[i], o) for i, o in enumerate(opts))


# ----------------------------------------------------------------- svg helpers
def lerp(p, q, t):
    t = float(t)
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def inter(p, q, r, s):
    d = (p[0] - q[0]) * (r[1] - s[1]) - (p[1] - q[1]) * (r[0] - s[0])
    t = ((p[0] - r[0]) * (r[1] - s[1]) - (p[1] - r[1]) * (r[0] - s[0])) / d
    return (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))


class Cv:
    def __init__(self, w=480, h=295):
        self.w, self.h, self.e, self.labels = w, h, [], []

    def line(self, p, q, c="#243b6b", w=2.5, dash=False):
        self.e.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"%s/>' % (
            p[0], p[1], q[0], q[1], c, w, ' stroke-dasharray="6 5"' if dash else ""))

    def dot(self, p, r=3.5, c="#c0392b"):
        self.e.append('<circle cx="%.1f" cy="%.1f" r="%s" fill="%s"/>' % (p[0], p[1], r, c))

    def txt(self, p, t, size=15, c="#111111"):
        self.labels.append(t)
        self.e.append('<text x="%.1f" y="%.1f" font-size="%d" font-family="sans-serif" text-anchor="middle" '
                      'fill="%s">%s</text>' % (p[0], p[1], size, c, t))

    def pt(self, name, p, cen, d=17):
        v = (p[0] - cen[0], p[1] - cen[1])
        n = hypot(*v) or 1.0
        self.dot(p)
        self.txt((p[0] + v[0] / n * d, p[1] + v[1] / n * d + 5), name, 16, "#8e1b1b")

    def side(self, p, q, t, cen, d=44):
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        v = (m[0] - cen[0], m[1] - cen[1])
        n = hypot(*v) or 1.0
        self.txt((m[0] + v[0] / n * d, m[1] + v[1] / n * d + 5), t, 14)

    def url(self):
        s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="100%%" '
             'preserveAspectRatio="xMidYMid meet" role="img"><rect x="0" y="0" width="%d" height="%d" '
             'fill="#ffffff"/>%s</svg>' % (self.w, self.h, self.w, self.h, "".join(self.e)))
        return "data:image/svg+xml;base64," + base64.b64encode(s.encode("utf-8")).decode("ascii")


TA, TB, TC = (200.0, 35.0), (50.0, 235.0), (340.0, 235.0)
TCEN = ((TA[0] + TB[0] + TC[0]) / 3, (TA[1] + TB[1] + TC[1]) / 3)


def tri_cv(h=295):
    cv = Cv(480, h)
    cv.line(TA, TB)
    cv.line(TB, TC)
    cv.line(TC, TA)
    return cv


def tri_pts(cv, extra=()):
    for nm, p in (("A", TA), ("B", TB), ("C", TC)) + tuple(extra):
        cv.pt(nm, p, TCEN)


def trap(a, b, top=55.0, bot=235.0, cx=240.0, skew=18.0, maxw=300.0):
    sc = maxw / float(max(a, b))
    aw, bw = float(a) * sc, float(b) * sc
    return ((cx - aw / 2 + skew, top), (cx - bw / 2, bot), (cx + bw / 2, bot), (cx + aw / 2 + skew, top))


def trap_cv(A, B, C, D, h=295):
    cv = Cv(480, h)
    for p, q in ((A, B), (B, C), (C, D), (D, A)):
        cv.line(p, q)
    return cv


def vis(cv, alt):
    return {"type": "svg", "format": "data_url", "alt": alt, "responsive": True, "labels": list(cv.labels)}


def num(k, label, v):
    return (k, label, "number", F(v))


def yn(k, label, v):
    return (k, label, "yes_no", v)


def abc(k, label, v):
    return (k, label, "A_B_C", v)


def three_lines(cv, ys, lab_left, lab_right, pts=("A", "B", "C", "D", "E", "F")):
    """Three horizontal parallel lines crossed by two non-parallel transversals."""
    for i, y in enumerate(ys):
        cv.line((30, y), (455, y), "#6b7a99", 2)
        cv.txt((16, y - 8), "L%d" % (i + 1), 13, "#444444")
    xl = [118 + 0.28 * (y - ys[0]) for y in ys]
    xr = [335 - 0.18 * (y - ys[0]) for y in ys]
    cv.line((xl[0], ys[0]), (xl[2], ys[2]))
    cv.line((xr[0], ys[0]), (xr[2], ys[2]))
    for i in range(3):
        cv.dot((xl[i], ys[i]))
        cv.dot((xr[i], ys[i]))
        cv.txt((xl[i] + 17, ys[i] - 7), pts[i], 16, "#8e1b1b")
        cv.txt((xr[i] - 17, ys[i] - 7), pts[3 + i], 16, "#8e1b1b")
    for i in range(2):
        ym = (ys[i] + ys[i + 1]) / 2 + 5
        if lab_left[i]:
            cv.txt(((xl[i] + xl[i + 1]) / 2 - 58, ym), lab_left[i], 14)
        if lab_right[i]:
            cv.txt(((xr[i] + xr[i + 1]) / 2 + 58, ym), lab_right[i], 14)


def ys_for(u, v, y0=45.0, span=170.0):
    k = span / float(u + v)
    return [y0, y0 + u * k, y0 + (u + v) * k]


# ----------------------------------------------------------------- generators 1-10
NOTE_R = "請以最簡整數比作答(前項、後項皆為正整數),前項與後項分開填寫。"
NOTE_L = "長度單位為公分;答案可填整數、分數或小數。"


def g01(r, seed):
    m, n = cop(r, 1, 6)
    k = r.randint(2, 4)
    a, b = m * k, n * k
    cv = tri_cv()
    D = lerp(TB, TC, F(a, a + b))
    cv.line(TA, D)
    tri_pts(cv)
    cv.dot(D)
    cv.txt((D[0], D[1] + 20), "D", 16, "#8e1b1b")
    cv.txt(((TB[0] + D[0]) / 2, 280), "BD=%d" % a, 14)
    cv.txt(((D[0] + TC[0]) / 2, 280), "DC=%d" % b, 14)
    stem = ("如圖,點 %s 在 %s 上,%s,%s,且 %s、%s、%s 都以 %s 為頂點。\n%s\n"
            "(1) %s : %s = ( 第1格 ) : ( 第2格 )\n(2) %s : %s = ( 第3格 ) : ( 第4格 )" % (
                V("D"), S("BC"), LN("BD", a), LN("DC", b), T("ABD"), T("ADC"), T("ABC"), V("A"), NOTE_R,
                T("ABD") + " 面積", T("ADC") + " 面積", T("ABD") + " 面積", T("ABC") + " 面積"))
    parts = [num("part_1", "(1) 前項(△ABD 的比值)", m), num("part_2", "(1) 後項(△ADC 的比值)", n),
             num("part_3", "(2) 前項(△ABD 的比值)", F(a, gcd(a, a + b))),
             num("part_4", "(2) 後項(△ABC 的比值)", F(a + b, gcd(a, a + b)))]
    sol = ["三個三角形的高都是 A 到直線 BC 的距離,高相同,所以面積比等於底邊長的比。",
           "(1) " + V("BD:DC=%d:%d=%d:%d" % (a, b, m, n)) + "。",
           "(2) " + V("BD:BC=%d:%d=%d:%d" % (a, a + b, m, m + n)) + "。"]
    return dict(params=dict(a=a, b=b), stem=stem, parts=parts, sol=sol, cv=cv, alt="三角形 ABC,D 在 BC 上並連接 AD")


def g02(r, seed):
    u, v = r.randint(2, 7), r.randint(2, 7)
    while u == v:
        v = r.randint(2, 7)
    g = r.randint(1, 2)
    ad, bc = 2 * u * g, v * g
    A, B, C, D = trap(ad, bc)
    M = lerp(A, D, F(1, 2))
    cv = trap_cv(A, B, C, D)
    cv.line(B, M)
    cv.line(C, M)
    cen = ((A[0] + B[0] + C[0] + D[0]) / 4, (A[1] + B[1] + C[1] + D[1]) / 4)
    for nm, p in (("A", A), ("B", B), ("C", C), ("D", D), ("M", M)):
        cv.pt(nm, p, cen)
    cv.txt((M[0], 20), "AD=%d" % ad, 14)
    cv.txt((240, 283), "BC=%d" % bc, 14)
    d = gcd(u, v)
    stem = ("梯形 %s 中,%s,%s,%s,%s 為 %s 的中點,連接 %s、%s,得到三個三角形。\n"
            "%s\n請求出 %s : %s : %s 的最簡整數比。" % (
                V("ABCD"), V("\\overline{AD}\\parallel\\overline{BC}"), LN("AD", ad), LN("BC", bc), V("M"), S("AD"),
                S("BM"), S("CM"), "三個比值皆為正整數,由左至右分別填寫。", T("ABM") + " 面積", T("MBC") + " 面積",
                T("MCD") + " 面積"))
    parts = [num("part_1", "△ABM 的比值", F(u, d)), num("part_2", "△MBC 的比值", F(v, d)),
             num("part_3", "△MCD 的比值", F(u, d))]
    sol = ["梯形的高處處相等,三個三角形的底分別在 " + V("AD") + "、" + V("BC") + " 上,高都等於梯形的高。",
           V("AM=MD=%d" % (u * g)) + ",所以面積比等於底邊比 " + V("AM:BC:MD=%d:%d:%d" % (u * g, bc, u * g)) + "。",
           "約分後為 " + V("%d:%d:%d" % (u // d, v // d, u // d)) + "。"]
    return dict(params=dict(ad=ad, bc=bc), stem=stem, parts=parts, sol=sol, cv=cv, alt="梯形 ABCD,M 為上底中點")


def g03(r, seed):
    a, b = r.randint(2, 8), r.randint(2, 9)
    c = (a // gcd(a, b)) * r.randint(1, 4)
    ans = F(c * b, a)
    t = F(a, a + b)
    D, E = lerp(TA, TB, t), lerp(TA, TC, t)
    cv = tri_cv()
    cv.line(D, E)
    tri_pts(cv, (("D", D), ("E", E)))
    cv.side(TA, D, "AD=%d" % a, TCEN)
    cv.side(D, TB, "DB=%d" % b, TCEN)
    cv.side(TA, E, "AE=%d" % c, TCEN)
    stem = ("如圖,%s 中,%s 在 %s 上,%s 在 %s 上,%s,%s,%s,%s。%s\n求 %s 的長。" % (
        T("ABC"), V("D"), S("AB"), V("E"), S("AC"), V("\\overline{DE}\\parallel\\overline{BC}"), LN("AD", a),
        LN("DB", b), LN("AE", c), NOTE_L, S("EC")))
    sol = [V("DE\\parallel BC") + ",所以 " + V("AD:DB=AE:EC") + "。",
           V("%d:%d=%d:EC" % (a, b, c)) + ",得 " + V("EC=\\frac{%d\\times %d}{%d}=%s" % (c, b, a, tx(ans))) + "。"]
    return dict(params=dict(ad=a, db=b, ae=c), stem=stem, parts=[num("part_1", "EC 的長(公分)", ans)], sol=sol,
                cv=cv, alt="三角形 ABC 被平行於 BC 的 DE 截出")


def g04(r, seed):
    p, q = cop(r, 1, 7)
    k1, k2 = r.randint(1, 3), r.randint(1, 3)
    ab, ad, ac = q * k1, p * k1, q * k2
    ae, ec = F(p * k2), F((q - p) * k2)
    t = F(ad, ab)
    D, E = lerp(TA, TB, t), lerp(TA, TC, t)
    cv = tri_cv()
    cv.line(D, E)
    tri_pts(cv, (("D", D), ("E", E)))
    cv.side(TA, D, "AD=%d" % ad, TCEN)
    cv.side(TA, TB, "AB=%d" % ab, TCEN, 78)
    cv.side(TA, TC, "AC=%d" % ac, TCEN, 78)
    stem = ("如圖,%s 中,%s 在 %s 上,%s 在 %s 上,%s,%s,%s,%s。%s\n求 %s、%s 的長。" % (
        T("ABC"), V("D"), S("AB"), V("E"), S("AC"), V("\\overline{DE}\\parallel\\overline{BC}"), LN("AB", ab),
        LN("AC", ac), LN("AD", ad), NOTE_L, S("AE"), S("EC")))
    sol = [V("AD:AB=AE:AC") + ",即 " + V("%d:%d=AE:%d" % (ad, ab, ac)) + ",得 " + V("AE=%s" % tx(ae)) + "。",
           V("EC=AC-AE=%d-%s=%s" % (ac, tx(ae), tx(ec))) + "。"]
    return dict(params=dict(ab=ab, ac=ac, ad=ad), stem=stem,
                parts=[num("part_1", "AE 的長(公分)", ae), num("part_2", "EC 的長(公分)", ec)], sol=sol, cv=cv,
                alt="三角形 ABC,DE 平行 BC,已知兩邊全長與 AD")


def g05(r, seed):
    p, q = cop(r, 1, 7)
    k, s = r.randint(1, 4), r.randint(1, 4)
    de, bc, db = p * s, q * s, (q - p) * k
    ans = F(p * k)
    t = F(p, q)
    D, E = lerp(TA, TB, t), lerp(TA, TC, t)
    cv = tri_cv()
    cv.line(D, E)
    tri_pts(cv, (("D", D), ("E", E)))
    cv.side(D, TB, "DB=%d" % db, TCEN)
    cv.txt((E[0] + 64, E[1] + 5), "DE=%d" % de, 14)
    cv.txt((195, 280), "BC=%d" % bc, 14)
    stem = ("如圖,%s 中,%s 在 %s 上,%s 在 %s 上,%s,%s,%s,%s。%s\n求 %s 的長。" % (
        T("ABC"), V("D"), S("AB"), V("E"), S("AC"), V("\\overline{DE}\\parallel\\overline{BC}"), LN("DE", de),
        LN("BC", bc), LN("DB", db), NOTE_L, S("AD")))
    sol = [V("DE\\parallel BC") + ",所以 " + V("AD:AB=DE:BC=%d:%d" % (de, bc)) + "。",
           "設 " + V("AD=x") + ",則 " + V("AB=x+%d" % db) + ",列式 " + V("\\frac{x}{x+%d}=\\frac{%d}{%d}" % (db, de, bc)) + "。",
           "解得 " + V("x=%s" % tx(ans)) + "。"]
    return dict(params=dict(de=de, bc=bc, db=db), stem=stem, parts=[num("part_1", "AD 的長(公分)", ans)], sol=sol,
                cv=cv, alt="三角形 ABC,DE 平行 BC,DB 已知")


def g06(r, seed):
    bc = r.randint(7, 48)
    D, E = lerp(TA, TB, F(1, 3)), lerp(TA, TC, F(1, 3))
    Fp, G = lerp(TA, TB, F(2, 3)), lerp(TA, TC, F(2, 3))
    cv = tri_cv()
    cv.line(D, E)
    cv.line(Fp, G)
    tri_pts(cv, (("D", D), ("E", E), ("F", Fp), ("G", G)))
    cv.txt((195, 280), "BC=%d" % bc, 14)
    stem = ("如圖,%s 中,%s、%s 在 %s 上且 %s,%s 在 %s 上,%s,%s。%s\n求 %s、%s 的長。" % (
        T("ABC"), V("D"), V("F"), S("AB"), V("AD=DF=FB"), V("E、G"), S("AC"), V("\\overline{DE}\\parallel\\overline{FG}\\parallel\\overline{BC}"),
        LN("BC", bc), NOTE_L, S("DE"), S("FG")))
    parts = [num("part_1", "DE 的長(公分)", F(bc, 3)), num("part_2", "FG 的長(公分)", F(2 * bc, 3))]
    sol = [V("AD:AB=1:3") + ",由平行線性質 " + V("DE:BC=1:3") + ",所以 " + V("DE=\\frac{%d}{3}=%s" % (bc, tx(F(bc, 3)))) + "。",
           V("AF:AB=2:3") + ",所以 " + V("FG=\\frac{2\\times %d}{3}=%s" % (bc, tx(F(2 * bc, 3)))) + "。"]
    return dict(params=dict(bc=bc), stem=stem, parts=parts, sol=sol, cv=cv, alt="三角形 ABC 內兩條等距平行於 BC 的線段")


def g07(r, seed):
    p, q = cop(r, 1, 6)
    k1, k2 = r.randint(1, 3), r.randint(1, 3)
    a, b, c, d = p * k1, q * k1, p * k2, q * k2
    th = r.randint(35, 85)
    which = r.choice(["B", "C"])
    t = F(a, a + b)
    D, E = lerp(TA, TB, t), lerp(TA, TC, t)
    cv = tri_cv()
    cv.line(D, E)
    tri_pts(cv, (("D", D), ("E", E)))
    cv.side(TA, D, "AD=%d" % a, TCEN)
    cv.side(D, TB, "DB=%d" % b, TCEN)
    cv.side(TA, E, "AE=%d" % c, TCEN)
    cv.side(E, TC, "EC=%d" % d, TCEN)
    if which == "B":
        cv.txt((TB[0] + 48, 278), "∠B=%d°" % th, 14)
        ask, given, tgt = "\\angle ADE", "\\angle B", "ADE"
    else:
        cv.txt((TC[0] - 48, 278), "∠C=%d°" % th, 14)
        ask, given, tgt = "\\angle AED", "\\angle C", "AED"
    stem = ("如圖,%s 中,%s 在 %s 上,%s 在 %s 上,%s,%s,%s,%s,已知 %s。\n求 %s 的度數。" % (
        T("ABC"), V("D"), S("AB"), V("E"), S("AC"), LN("AD", a), LN("DB", b), LN("AE", c), LN("EC", d),
        V("%s=%d^\\circ" % (given, th)), V(ask)))
    sol = [V("AD:DB=%d:%d=%d:%d" % (a, b, p, q)) + "," + V("AE:EC=%d:%d=%d:%d" % (c, d, p, q)) + ",兩比相等。",
           "由平行線截比例線段的逆敘述得 " + V("\\overline{DE}\\parallel\\overline{BC}") + "。",
           "平行線的同位角相等,所以 " + V("%s=%s=%d^\\circ" % (ask, given, th)) + "。"]
    return dict(params=dict(ad=a, db=b, ae=c, ec=d, angle=th, which=which), stem=stem,
                parts=[num("part_1", "%s 的度數(度)" % ("∠" + tgt), th)], sol=sol, cv=cv, alt="三角形 ABC,D、E 分邊成比例")


def _mid_tri(extra_labels):
    D, E = lerp(TA, TB, F(1, 2)), lerp(TA, TC, F(1, 2))
    cv = tri_cv()
    cv.line(D, E)
    tri_pts(cv, (("D", D), ("E", E)))
    return cv, D, E


def g08(r, seed):
    x, y = r.randint(2, 15), r.randint(2, 15)
    which = r.choice(["AB", "AC"])
    cv, D, E = _mid_tri(None)
    cv.txt(((D[0] + E[0]) / 2, D[1] + 24), "DE=%d" % y, 14)
    if which == "AB":
        cv.side(TA, D, "AD=%d" % x, TCEN)
        given, whole = "AD", "AB"
    else:
        cv.side(TA, E, "AE=%d" % x, TCEN)
        given, whole = "AE", "AC"
    stem = ("如圖,%s 中,%s、%s 分別是 %s、%s 的中點,%s,%s。%s\n求 %s 的長度和。" % (
        T("ABC"), V("D"), V("E"), S("AB"), S("AC"), LN(given, x), LN("DE", y), NOTE_L, V("\\overline{%s}+\\overline{BC}" % whole)))
    ans = F(2 * x + 2 * y)
    sol = [V("D、E") + " 是中點,所以 " + V("%s=2\\times %d=%d" % (whole, x, 2 * x)) + "。",
           V("\\overline{DE}=\\frac{1}{2}\\overline{BC}") + ",所以 " + V("BC=2\\times %d=%d" % (y, 2 * y)) + "。",
           V("%s+BC=%d+%d=%d" % (whole, 2 * x, 2 * y, 2 * x + 2 * y)) + "。"]
    return dict(params=dict(x=x, y=y, which=which), stem=stem,
                parts=[num("part_1", "%s + BC 的長度和(公分)" % whole, ans)], sol=sol, cv=cv, alt="三角形 ABC,D、E 為兩邊中點")


def g09(r, seed):
    a = r.randint(4, 20)
    b = a + r.randint(1, 12)
    cv, D, E = _mid_tri(None)
    cv.side(TA, TC, "AC=%d" % b, TCEN, 78)
    cv.txt((195, 280), "BC=%d" % a, 14)
    ans = F(b - a, 2)
    stem = ("如圖,%s 中,%s、%s 分別是 %s、%s 的中點,%s,%s(%s)。%s\n求 %s 的值(結果為正數)。" % (
        T("ABC"), V("D"), V("E"), S("AB"), S("AC"), LN("AC", b), LN("BC", a), V("AC>BC"), NOTE_L, V("\\overline{AE}-\\overline{DE}")))
    sol = [V("AE=\\frac{1}{2}AC=%s" % tx(F(b, 2))) + "。",
           V("DE=\\frac{1}{2}BC=%s" % tx(F(a, 2))) + "(中點連線定理)。",
           V("AE-DE=%s-%s=%s" % (tx(F(b, 2)), tx(F(a, 2)), tx(ans))) + "。"]
    return dict(params=dict(ac=b, bc=a), stem=stem, parts=[num("part_1", "AE − DE(公分)", ans)], sol=sol, cv=cv,
                alt="三角形 ABC,D、E 為 AB、AC 的中點")


def g10(r, seed):
    m, n = r.randint(5, 30), r.randint(5, 30)
    cv, D, E = _mid_tri(None)
    cv.side(TA, TC, "AC=%d" % m, TCEN, 78)
    cv.txt((195, 280), "BC=%d" % n, 14)
    stem = ("如圖,%s 中,%s 是 %s 的中點,%s 在 %s 上且 %s,%s,%s。%s\n求 %s、%s 的長。" % (
        T("ABC"), V("D"), S("AB"), V("E"), S("AC"), V("\\overline{DE}\\parallel\\overline{BC}"), LN("AC", m), LN("BC", n),
        NOTE_L, S("AE"), S("DE")))
    sol = [V("AD:AB=1:2") + ",由 " + V("DE\\parallel BC") + " 得 " + V("AE:AC=1:2") + ",所以 " + V("AE=%s" % tx(F(m, 2))) + "。",
           V("DE:BC=1:2") + ",所以 " + V("DE=%s" % tx(F(n, 2))) + "。"]
    return dict(params=dict(ac=m, bc=n), stem=stem,
                parts=[num("part_1", "AE 的長(公分)", F(m, 2)), num("part_2", "DE 的長(公分)", F(n, 2))], sol=sol, cv=cv,
                alt="三角形 ABC,D 為 AB 中點,DE 平行 BC")


# ----------------------------------------------------------------- generators 11-19
def lin(m, c):
    return ("x" if m == 1 else "%dx" % m) + "+%d" % c


def g11(r, seed):
    while True:
        xs, m1, m2 = r.randint(2, 9), r.randint(1, 4), r.randint(1, 4)
        c1, c2 = r.randint(1, 6), r.randint(1, 6)
        ab, bc = m1 * xs + c1, m2 * xs + c2
        if m1 * c2 == m2 * c1 or ab == bc or max(ab, bc) > 4 * min(ab, bc):
            continue
        g, t = gcd(ab, bc), r.randint(1, 3)
        de, ef = ab // g * t, bc // g * t
        if max(de, ef) <= 30:
            break
    cv = Cv(480, 295)
    three_lines(cv, ys_for(ab, bc), ["AB=" + lin(m1, c1), "BC=" + lin(m2, c2)], ["DE=%d" % de, "EF=%d" % ef])
    stem = ("如圖,三條水平直線 %s 互相平行,兩條直線分別與它們交於 %s 與 %s。已知 %s,%s,%s,%s(單位:公分,且每一段長度都必須為正)。\n求 %s 的值。" % (
        V("L_1、L_2、L_3"), V("A、B、C"), V("D、E、F"), V("\\overline{AB}=" + lin(m1, c1)), V("\\overline{BC}=" + lin(m2, c2)),
        LN("DE", de), LN("EF", ef), V("x")))
    sol = ["三條平行線截兩條直線,對應線段成比例:" + V("AB:BC=DE:EF") + "。",
           V("(%s):(%s)=%d:%d" % (lin(m1, c1), lin(m2, c2), de, ef)) + ",交叉相乘後解一元一次方程式。",
           "得 " + V("x=%d" % xs) + ",代回確認各段長均為正。"]
    return dict(params=dict(m1=m1, c1=c1, m2=m2, c2=c2, de=de, ef=ef), stem=stem,
                parts=[num("part_1", "x 的值", xs)], sol=sol, cv=cv, alt="三條平行線與兩條截線,部分線段以 x 表示")


def _trap_ef(r, lo, hi, kmax):
    m, n = r.randint(1, 5), r.randint(1, 5)
    a = r.randint(lo, hi)
    k = r.randint(1, kmax)
    return m, n, a, a + (m + n) * k, a + m * k


def g12(r, seed):
    m, n, a, b, ans = _trap_ef(r, 4, 14, 4)
    A, B, C, D = trap(a, b)
    t = F(m, m + n)
    E, Fp = lerp(A, B, t), lerp(D, C, t)
    cv = trap_cv(A, B, C, D, 305)
    cv.line(E, Fp)
    cen = ((A[0] + B[0] + C[0] + D[0]) / 4, (A[1] + B[1] + C[1] + D[1]) / 4)
    for nm, p in (("A", A), ("B", B), ("C", C), ("D", D), ("E", E), ("F", Fp)):
        cv.pt(nm, p, cen)
    cv.txt((A[0] + (D[0] - A[0]) / 2, 20), "AD=%d" % a, 14)
    cv.txt((240, 280), "BC=%d" % b, 14)
    cv.txt((240, 298), "AE:EB=%d:%d" % (m, n), 14)
    stem = ("梯形 %s 中,%s,%s,%s。%s 在 %s 上,%s 在 %s 上,%s,且 %s。%s\n求 %s 的長。" % (
        V("ABCD"), V("\\overline{AD}\\parallel\\overline{BC}"), LN("AD", a), LN("BC", b), V("E"), S("AB"), V("F"), S("DC"),
        V("\\overline{EF}\\parallel\\overline{BC}"), V("AE:EB=%d:%d" % (m, n)), NOTE_L, S("EF")))
    sol = ["EF 的長會隨位置由 " + V("AD=%d" % a) + " 均勻變到 " + V("BC=%d" % b) + "。",
           "E 在 AB 上,從 A 起占全長的 " + V("\\frac{%d}{%d}" % (m, m + n)) + "。",
           V("EF=%d+\\frac{%d}{%d}(%d-%d)=%d" % (a, m, m + n, b, a, ans)) + "。"]
    return dict(params=dict(ad=a, bc=b, m=m, n=n), stem=stem, parts=[num("part_1", "EF 的長(公分)", ans)], sol=sol,
                cv=cv, alt="梯形 ABCD,EF 平行於上下底")


def g13(r, seed):
    m, n, a, b, ans = _trap_ef(r, 3, 12, 3)
    A, B, C, D = trap(a, b)
    P = (A[0] + C[0] - D[0], B[1])
    t = F(m, m + n)
    E, Fp, G = lerp(A, B, t), lerp(D, C, t), lerp(A, P, t)
    cv = trap_cv(A, B, C, D, 305)
    cv.line(A, P, "#b9770e", 2.5, True)
    cv.line(E, Fp)
    cen = ((A[0] + B[0] + C[0] + D[0]) / 4, (A[1] + B[1] + C[1] + D[1]) / 4)
    for nm, p in (("A", A), ("B", B), ("C", C), ("D", D), ("P", P), ("E", E), ("F", Fp)):
        cv.pt(nm, p, cen)
    cv.dot(G)
    cv.txt((G[0] + 3, G[1] - 10), "G", 16, "#8e1b1b")
    cv.txt((A[0] + (D[0] - A[0]) / 2, 20), "AD=%d" % a, 14)
    cv.txt((240, 280), "BC=%d" % b, 14)
    cv.txt((240, 298), "AE:EB=%d:%d" % (m, n), 14)
    stem = ("梯形 %s 中,%s,%s,%s。過 %s 作 %s 交 %s 於 %s,得到平行四邊形 %s。%s 在 %s 上,%s 在 %s 上,%s 交 %s 於 %s,%s,且 %s。%s\n求 %s 的長。" % (
        V("ABCD"), V("\\overline{AD}\\parallel\\overline{BC}"), LN("AD", a), LN("BC", b), V("A"),
        V("\\overline{AP}\\parallel\\overline{DC}"), S("BC"), V("P"), V("APCD"), V("E"), S("AB"), V("F"), S("DC"),
        S("EF"), S("AP"), V("G"), V("\\overline{EF}\\parallel\\overline{BC}"), V("AE:EB=%d:%d" % (m, n)), NOTE_L, S("EF")))
    sol = [V("APCD") + " 是平行四邊形,所以 " + V("PC=AD=%d" % a) + "、" + V("BP=%d-%d=%d" % (b, a, b - a)) + "、" + V("GF=AD=%d" % a) + "。",
           "在 " + T("ABP") + " 中," + V("EG\\parallel BP") + ",所以 " + V("EG=\\frac{%d}{%d}\\times %d=%s" % (m, m + n, b - a, tx(F(m * (b - a), m + n)))) + "。",
           V("EF=EG+GF=%s+%d=%d" % (tx(F(m * (b - a), m + n)), a, ans)) + "。"]
    return dict(params=dict(ad=a, bc=b, m=m, n=n), stem=stem, parts=[num("part_1", "EF 的長(公分)", ans)], sol=sol,
                cv=cv, alt="梯形 ABCD,過 A 作 DC 的平行線 AP,並有內部平行線段 EF")


def ray_cv(K, npts, names=True):
    cv = Cv(480, 300)
    A, B = (60.0, 240.0), (410.0, 240.0)
    stp = (310.0 / (K + 1), -150.0 / (K + 1))
    X = (A[0] + (K + 1) * stp[0], A[1] + (K + 1) * stp[1])
    cv.line(A, B)
    cv.line(A, X, "#6b7a99", 2)
    cv.dot(A)
    cv.dot(B)
    cv.txt((A[0] - 14, A[1] + 22), "A", 16, "#8e1b1b")
    cv.txt((B[0] + 14, B[1] + 22), "B", 16, "#8e1b1b")
    cv.txt((X[0] + 14, X[1] - 6), "X", 16, "#8e1b1b")
    for i in range(1, npts + 1):
        p = (A[0] + i * stp[0], A[1] + i * stp[1])
        cv.dot(p)
        cv.txt((p[0] - 15, p[1] - 11), "P%d" % i, 14, "#8e1b1b")
    return cv


def _pk(i):
    return V("P_{%d}" % i)


def _pb(i):
    return V("\\overline{P_{%d}B}" % i)


def g14(r, seed):
    m, n = r.randint(1, 5), r.randint(1, 5)
    while m == n:
        n = r.randint(1, 5)
    K = m + n
    cv = ray_cv(K, K)
    o1, l1 = shuf(seed, r, "連接 " + _pb(K), ["連接 " + _pb(m), "連接 " + _pb(n)])
    good = ("過 " + _pk(m) + " 作 " + _pb(K) + " 的平行線交 " + S("AB") + " 於 " + V("C") + ";平行線截出對應線段成比例,所以 " +
            V("AC:CB=%d:%d" % (m, n)))
    w1 = "過 " + _pk(m) + " 作平行線交 " + S("AB") + " 於 " + V("C") + ";因為射線上每段都等長,所以 " + V("AC:CB=1:1")
    w2 = ("過 " + _pk(m) + " 作 " + _pb(K) + " 的平行線交 " + S("AB") + " 於 " + V("C") + ";這樣得到的是整體比,所以 " +
          V("AC:CB=%d:%d" % (m, K)))
    o2, l2 = shuf(seed // 3, r, good, [w1, w2])
    stem = ("已知線段 %s。要在 %s 上作點 %s,使 %s。已完成:過 %s 作與 %s 不重合的射線 %s,並用圓規在 %s 上依序截取等長線段,得到 %s(%s)。\n"
            "(1) 下一步應該怎麼做?\n%s\n(2) 完成作圖後,下列哪一個理由正確說明 %s?\n%s\n請在每一小題選出 A、B 或 C。" % (
                S("AB"), S("AB"), V("C"), V("AC:CB=%d:%d" % (m, n)), V("A"), S("AB"), V("AX"), V("AX"),
                V("P_1,P_2,\\ldots,P_{%d}" % K), V("AP_1=P_1P_2=\\cdots=P_{%d}P_{%d}" % (K - 1, K)), optl(o1),
                V("AC:CB=%d:%d" % (m, n)), optl(o2)))
    sol = ["要把 " + S("AB") + " 分成 " + V("%d:%d" % (m, n)) + ",需要把射線分成 " + V("%d+%d=%d" % (m, n, K)) + " 等份。",
           "連接 " + _pb(K) + " 後,過 " + _pk(m) + " 作它的平行線交 " + S("AB") + " 於 " + V("C") + "。",
           "平行線截出的對應線段成比例:" + V("AC:CB=AP_{%d}:P_{%d}P_{%d}=%d:%d" % (m, m, K, m, n)) + "。"]
    return dict(params=dict(m=m, n=n), stem=stem, parts=[abc("part_1", "(1) 下一步動作", l1), abc("part_2", "(2) 正確理由", l2)],
                sol=sol, cv=cv, alt="線段 AB 與已截取等長點的輔助射線 AX(僅顯示已知步驟)")


def g15(r, seed):
    m, n = r.randint(1, 5), r.randint(1, 5)
    while m == n:
        n = r.randint(1, 5)
    K = m + n
    cv = ray_cv(K, 0)
    c1 = "用同一個圓規開口,在射線上連續截取 %d 段等長線段,到 %s" % (K, _pk(K))
    w1 = "先連續截取 %d 段,再改變圓規開口截取 %d 段" % (m, n)
    w2 = "用同一個圓規開口,在射線上連續截取 %d 段等長線段,到 %s" % (m * n, _pk(m * n))
    o1, l1 = shuf(seed, r, c1, [w1, w2])
    g2 = "連接 " + _pb(K) + ",過 " + _pk(m) + " 作 " + _pb(K) + " 的平行線交 " + S("AB") + " 於 " + V("C")
    v1 = "連接 " + _pb(K) + ",過 " + _pk(n) + " 作 " + _pb(K) + " 的平行線交 " + S("AB") + " 於 " + V("C")
    v2 = "連接 " + _pb(m) + ",過 " + _pk(K) + " 作 " + _pb(m) + " 的平行線交 " + S("AB") + " 於 " + V("C")
    o2, l2 = shuf(seed // 3, r, g2, [v1, v2])
    stem = ("已知線段 %s 與一條已作好的射線 %s(%s 不與 %s 重合)。要在 %s 上作點 %s,使 %s。\n"
            "(1) 在射線 %s 上應如何標出等距的點?\n%s\n(2) 之後應如何作平行線求出 %s?\n%s\n請在每一小題選出 A、B 或 C。" % (
                S("AB"), V("AX"), V("AX"), S("AB"), S("AB"), V("C"), V("AC:CB=%d:%d" % (m, n)), V("AX"), optl(o1), V("C"), optl(o2)))
    sol = ["比 " + V("%d:%d" % (m, n)) + " 的兩部分共 " + V("%d" % K) + " 份,所以射線上要用同一開口截取 " + V("%d" % K) + " 段。",
           "連接 " + _pb(K) + ",再過第 " + V("%d" % m) + " 個點 " + _pk(m) + " 作平行線,交點即為 " + V("C") + "。"]
    return dict(params=dict(m=m, n=n), stem=stem, parts=[abc("part_1", "(1) 等距點的標法", l1), abc("part_2", "(2) 平行線作法", l2)],
                sol=sol, cv=cv, alt="線段 AB 與尚未標點的輔助射線 AX(僅顯示已知步驟)")


TRUE16 = [("ACD", "ABC"), ("ABD", "BCD"), ("ABD", "ABC"), ("ACD", "BCD")]
FALSE16 = [("ABC", "ACD"), ("AOD", "BOC"), ("ABD", "ACD"), ("AOB", "AOD")]


def g16(r, seed):
    a, b = r.randint(3, 9), r.randint(3, 9)
    while a == b:
        b = r.randint(3, 9)
    truth = seed % 2 == 0
    t1, t2 = r.choice(TRUE16 if truth else FALSE16)
    A, B, C, D = trap(a, b)
    O = inter(A, C, B, D)
    cv = trap_cv(A, B, C, D)
    cv.line(A, C)
    cv.line(B, D)
    cen = ((A[0] + B[0] + C[0] + D[0]) / 4, (A[1] + B[1] + C[1] + D[1]) / 4)
    for nm, p in (("A", A), ("B", B), ("C", C), ("D", D)):
        cv.pt(nm, p, cen)
    cv.dot(O)
    cv.txt((O[0] + 4, O[1] + 24), "O", 16, "#8e1b1b")
    cv.txt((A[0] + (D[0] - A[0]) / 2, 20), "AD=%d" % a, 14)
    cv.txt((240, 283), "BC=%d" % b, 14)
    stem = ("梯形 %s 中,%s,對角線 %s、%s 相交於 %s,%s,%s。\n某生說:「%s 的面積 : %s 的面積 = %s」。\n這個說法正確嗎?(正確選「是」,不正確選「否」)" % (
        V("ABCD"), V("\\overline{AD}\\parallel\\overline{BC}"), S("AC"), S("BD"), V("O"), LN("AD", a), LN("BC", b),
        T(t1), T(t2), V("%d:%d" % (a, b))))
    if truth:
        sol = ["這兩個三角形的底分別落在 " + V("AD") + "、" + V("BC") + " 上,頂點到對邊的距離都等於梯形的高。",
               "高相同,所以面積比等於底的比 " + V("AD:BC=%d:%d" % (a, b)) + ",說法正確。"]
    else:
        sol = ["實際比值為:" + V("S_{%s}:S_{%s}" % (t1, t2)) + " 與 " + V("%d:%d" % (a, b)) + " 不同。",
               "只有底分別在兩平行線上、且高等於梯形高的三角形,面積比才等於 " + V("AD:BC") + ",所以說法不正確。"]
    return dict(params=dict(ad=a, bc=b, t1=t1, t2=t2, truth=truth), stem=stem,
                parts=[yn("part_1", "此說法是否正確", "是" if truth else "否")], sol=sol, cv=cv, alt="梯形 ABCD 與兩條對角線,交點 O")


def g17(r, seed):
    p, q = cop(r, 1, 6)
    k1, k2 = r.randint(1, 3), r.randint(1, 3)
    a, b, c, d = p * k1, q * k1, p * k2, q * k2
    truth = seed % 2 == 0
    if truth:
        kind = "two_sides"
        stem = ("在 %s 中,%s 在 %s 上,%s 在 %s 上,%s,%s,%s,%s。\n只根據這些條件,能否確定 %s?(能選「是」,不能選「否」)" % (
            T("ABC"), V("D"), S("AB"), V("E"), S("AC"), LN("AD", a), LN("DB", b), LN("AE", c), LN("EC", d),
            V("\\overline{DE}\\parallel\\overline{BC}")))
        sol = [V("AD:DB=%d:%d=%d:%d" % (a, b, p, q)) + "," + V("AE:EC=%d:%d=%d:%d" % (c, d, p, q)) + ",同一個角的兩邊被截成的對應線段成比例。",
               "由比例線段的逆敘述,可以確定 " + V("DE\\parallel BC") + "。"]
    else:
        kind = "one_side_third"
        stem = ("在 %s 中,%s 在 %s 上,%s 在 %s 上,%s,%s,%s,%s。\n只根據這些條件,是否對所有符合條件的圖形都能確定 %s?(一定能選「是」,不一定選「否」)" % (
            T("ABC"), V("D"), S("AB"), V("E"), S("AC"), LN("AD", a), LN("AB", b), LN("DE", c), LN("BC", d),
            V("\\overline{DE}\\parallel\\overline{BC}")))
        sol = [V("AD:AB=DE:BC=%d:%d" % (p, q)) + ",但這只是一條邊與第三邊的比,沒有說明 " + V("AE:AC") + "。",
               "逆敘述需要兩邊 " + V("AD:AB=AE:AC") + " 成比例,所以不一定能確定 " + V("DE\\parallel BC") + "。"]
    return dict(params=dict(kind=kind, a=a, b=b, c=c, d=d), stem=stem,
                parts=[yn("part_1", "是否能確定 DE ∥ BC", "是" if truth else "否")], sol=sol, cv=None, alt="")


def g18(r, seed):
    L = 2 * r.randint(2, 20)
    truth = seed % 2 == 0
    if truth:
        gn, gv, cn, cvv = r.choice([("BC", L, "DE", L // 2), ("DE", L // 2, "BC", L)])
    else:
        gn, gv, cn, cvv = r.choice([("BC", L, "DE", 2 * L), ("DE", L, "BC", L // 2)])
    stem = ("在 %s 中,%s、%s 分別是 %s、%s 的中點,%s。\n某生說:「%s」。這個說法正確嗎?(正確選「是」,不正確選「否」)" % (
        T("ABC"), V("D"), V("E"), S("AB"), S("AC"), LN(gn, gv), LN(cn, cvv)))
    sol = ["中點連線定理:" + V("\\overline{DE}\\parallel\\overline{BC}") + " 且 " + V("DE=\\frac{1}{2}BC") + "。",
           "所以 DE 的長是 BC 的一半(BC 是 DE 的兩倍)," + ("說法正確。" if truth else "說法把倍數關係弄反了,不正確。")]
    return dict(params=dict(given_name=gn, given=gv, claim_name=cn, claim=cvv), stem=stem,
                parts=[yn("part_1", "此說法是否正確", "是" if truth else "否")], sol=sol, cv=None, alt="")


def g19(r, seed):
    p, q = r.randint(1, 6), r.randint(1, 6)
    while max(p, q) > 4 * min(p, q):
        p, q = r.randint(1, 6), r.randint(1, 6)
    s1, s2 = r.randint(1, 4), r.randint(1, 4)
    a, b, c, d = p * s1, q * s1, p * s2, q * s2
    truth = seed % 2 == 0
    claim = d
    if not truth:
        claim = d + r.choice([-2, -1, 1, 2])
        while claim < 1 or claim == d:
            claim = d + r.choice([-2, -1, 1, 2])
    cv = Cv(480, 295)
    three_lines(cv, ys_for(a, b), ["AB=%d" % a, "BC=%d" % b], ["DE=%d" % c, "EF=%d" % claim])
    stem = ("如圖,三條水平直線 %s 互相平行,兩條直線分別與它們交於 %s 與 %s。已知 %s,%s,%s,某生算出 %s(單位:公分)。\n這個答案正確嗎?(正確選「是」,不正確選「否」)" % (
        V("L_1、L_2、L_3"), V("A、B、C"), V("D、E、F"), LN("AB", a), LN("BC", b), LN("DE", c), LN("EF", claim)))
    sol = ["平行線截出的對應線段成比例:" + V("AB:BC=DE:EF") + "。",
           V("EF=\\frac{%d\\times %d}{%d}=%s" % (b, c, a, tx(F(b * c, a)))) + ",與題目所給的 " + V("%d" % claim) + (" 相同,所以正確。" if truth else " 不同,所以不正確。")]
    return dict(params=dict(a=a, b=b, c=c, d=claim), stem=stem,
                parts=[yn("part_1", "EF 的值是否正確", "是" if truth else "否")], sol=sol, cv=cv, alt="三條平行線與兩條截線,已知三段並給出第四段")


# ----------------------------------------------------------------- generators 20-26
def g20(r, seed):
    m, n = r.randint(3, 8), r.randint(3, 8)
    while m == n:
        n = r.randint(3, 8)
    j, k = r.randint(1, m - 1), r.randint(1, n - 1)
    A, B, C, D = (70.0, 240.0), (300.0, 240.0), (390.0, 70.0), (160.0, 70.0)
    P, Q = lerp(A, B, F(j, m)), lerp(C, D, F(k, n))
    cv = Cv(480, 295)
    cv.e.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#cfe3ff" opacity="0.7"/>' % (A + P + D))
    cv.e.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#ffe0b8" opacity="0.7"/>' % (Q + C + B))
    for p, q in ((A, B), (B, C), (C, D), (D, A)):
        cv.line(p, q)
    cv.line(P, D, "#1f5fa8", 2)
    cv.line(Q, B, "#b9770e", 2)
    for i in range(1, m):
        t = lerp(A, B, F(i, m))
        cv.line(t, (t[0], t[1] + 8), "#243b6b", 2)
    for i in range(1, n):
        t = lerp(D, C, F(i, n))
        cv.line(t, (t[0], t[1] - 8), "#243b6b", 2)
    cen = (230.0, 155.0)
    for nm, p in (("A", A), ("B", B), ("C", C), ("D", D), ("P", P), ("Q", Q)):
        cv.pt(nm, p, cen, 20)
    stem = ("平行四邊形 %s 中,%s。%s 被分成 %d 等份,%s 是從 %s 起算的第 %d 個分點;%s 被分成 %d 等份,%s 是從 %s 起算的第 %d 個分點(如圖),連接 %s、%s。\n"
            "請求出 %s 的面積 : %s 的面積 的最簡整數比。%s" % (
                V("ABCD"), V("\\overline{AB}\\parallel\\overline{DC}"), S("AB"), m, V("P"), V("A"), j, S("CD"), n, V("Q"), V("C"), k,
                S("DP"), S("QB"), T("APD"), T("QCB"), NOTE_R))
    g = gcd(j * n, k * m)
    sol = ["兩個三角形的高都等於 " + V("AB") + " 與 " + V("DC") + " 之間的距離,所以面積比等於底的比。",
           V("AP=\\frac{%d}{%d}AB" % (j, m)) + "," + V("CQ=\\frac{%d}{%d}DC" % (k, n)) + ",而 " + V("AB=DC") + "。",
           V("AP:CQ=\\frac{%d}{%d}:\\frac{%d}{%d}=%d:%d" % (j, m, k, n, j * n // g, k * m // g)) + "。"]
    return dict(params=dict(m=m, n=n, j=j, k=k), stem=stem,
                parts=[num("part_1", "△APD 的比值", F(j * n, g)), num("part_2", "△QCB 的比值", F(k * m, g))], sol=sol, cv=cv,
                alt="平行四邊形 ABCD,AB、DC 分別被等分,標出 P、Q")


def g21(r, seed):
    p, q, rr = r.randint(1, 4), r.randint(1, 4), r.randint(1, 4)
    s, u = r.randint(1, 3), r.randint(1, 3)
    T3 = p + q + rr
    L, M = T3 * s, T3 * u
    D, Fp = lerp(TA, TB, F(p, T3)), lerp(TA, TB, F(p + q, T3))
    E, G = lerp(TA, TC, F(p, T3)), lerp(TA, TC, F(p + q, T3))
    cv = tri_cv(312)
    cv.line(D, E)
    cv.line(Fp, G)
    tri_pts(cv, (("D", D), ("E", E), ("F", Fp), ("G", G)))
    cv.side(TA, TC, "AC=%d" % L, TCEN, 78)
    cv.txt((195, 280), "BC=%d" % M, 14)
    cv.txt((240, 302), "AD:DF:FB=%d:%d:%d" % (p, q, rr), 14)
    stem = ("如圖,%s 中,%s、%s 在 %s 上且 %s,%s、%s 在 %s 上,%s,%s,%s。%s\n求 %s、%s、%s 的長。" % (
        T("ABC"), V("D"), V("F"), S("AB"), V("AD:DF:FB=%d:%d:%d" % (p, q, rr)), V("E"), V("G"), S("AC"),
        V("\\overline{DE}\\parallel\\overline{FG}\\parallel\\overline{BC}"), LN("AC", L), LN("BC", M), NOTE_L, S("EG"), S("DE"), S("FG")))
    parts = [num("part_1", "EG 的長(公分)", q * s), num("part_2", "DE 的長(公分)", p * u), num("part_3", "FG 的長(公分)", (p + q) * u)]
    sol = ["把 " + S("AB") + " 看成 " + V("%d+%d+%d=%d" % (p, q, rr, T3)) + " 份,平行線把 " + S("AC") + " 也分成同樣比例:" + V("AE:EG:GC=%d:%d:%d" % (p, q, rr)) + "。",
           V("EG=\\frac{%d}{%d}\\times %d=%d" % (q, T3, L, q * s)) + "。",
           V("DE=\\frac{%d}{%d}\\times %d=%d" % (p, T3, M, p * u)) + "," + V("FG=\\frac{%d}{%d}\\times %d=%d" % (p + q, T3, M, (p + q) * u)) + "。"]
    return dict(params=dict(p=p, q=q, r=rr, ac=L, bc=M), stem=stem, parts=parts, sol=sol, cv=cv, alt="三角形 ABC 內兩條平行於 BC 的線段,AB 被分成三段")


def g22(r, seed):
    while True:
        a, b, c = r.randint(6, 18), r.randint(6, 18), r.randint(6, 18)
        if min(a + b - c, a + c - b, b + c - a) >= 3:
            break
    x = F(a * a + c * c - b * b, 2 * a)
    y = sqrt(float(c * c - x * x))
    xs = [0.0, float(a), float(x)]
    sc = min(300.0 / (max(xs) - min(xs)), 190.0 / y)
    ox = 90.0 + (300.0 - (max(xs) - min(xs)) * sc) / 2
    Bp = (ox - min(xs) * sc, 40.0 + y * sc)
    Cp = (ox + (a - min(xs)) * sc, 40.0 + y * sc)
    Ap = (ox + (float(x) - min(xs)) * sc, 40.0)
    D, E = lerp(Ap, Bp, F(1, 2)), lerp(Ap, Cp, F(1, 2))
    cen = ((Ap[0] + Bp[0] + Cp[0]) / 3, (Ap[1] + Bp[1] + Cp[1]) / 3)
    cv = Cv(480, 295)
    cv.line(Ap, Bp)
    cv.line(Bp, Cp)
    cv.line(Cp, Ap)
    cv.line(D, E, "#b9770e", 2.5)
    for nm, p in (("A", Ap), ("B", Bp), ("C", Cp), ("D", D), ("E", E)):
        cv.pt(nm, p, cen)
    cv.side(Ap, Bp, "AB=%d" % c, cen, 52)
    cv.side(Ap, Cp, "AC=%d" % b, cen, 52)
    cv.side(Bp, Cp, "BC=%d" % a, cen, 42)
    ans = F(a + b + c, 2)
    stem = ("如圖,%s 中,%s,%s,%s,%s、%s 分別是 %s、%s 的中點,連接 %s。%s\n求 %s 的周長。" % (
        T("ABC"), LN("AB", c), LN("BC", a), LN("CA", b), V("D"), V("E"), S("AB"), S("AC"), S("DE"), NOTE_L, T("ADE")))
    sol = [V("AD=\\frac{1}{2}AB=%s" % tx(F(c, 2))) + "," + V("AE=\\frac{1}{2}AC=%s" % tx(F(b, 2))) + "。",
           "中點連線定理:" + V("DE=\\frac{1}{2}BC=%s" % tx(F(a, 2))) + "。",
           "周長 " + V("=\\frac{%d+%d+%d}{2}=%s" % (c, b, a, tx(ans))) + "。"]
    return dict(params=dict(a=a, b=b, c=c), stem=stem, parts=[num("part_1", "△ADE 的周長(公分)", ans)], sol=sol, cv=cv,
                alt="三角形 ABC,D、E 為 AB、AC 中點,標示三邊長")


def g23(r, seed):
    while True:
        u, p, s = r.randint(1, 8), r.randint(1, 6), r.randint(1, 6)
        K = (u + p) * (u + s)
        pairs = [(q, K // q) for q in range(1, K + 1) if K % q == 0 and q <= 60 and K // q <= 60
                 and max(u + p, q) <= 4 * min(u + p, q)]
        if pairs:
            q, rr = r.choice(pairs)
            break
    cv = Cv(480, 295)
    three_lines(cv, ys_for(u + p, q), ["AB=x+%d" % p, "BC=%d" % q], ["DE=%d" % rr, "EF=x+%d" % s])
    stem = ("如圖,三條水平直線 %s 互相平行,兩條直線分別與它們交於 %s 與 %s。已知 %s,%s,%s,%s(單位:公分,每一段長度都必須為正數)。\n求 %s 的值。" % (
        V("L_1、L_2、L_3"), V("A、B、C"), V("D、E、F"), V("\\overline{AB}=x+%d" % p), LN("BC", q), LN("DE", rr),
        V("\\overline{EF}=x+%d" % s), V("x")))
    sol = ["對應線段成比例:" + V("\\frac{x+%d}{%d}=\\frac{%d}{x+%d}" % (p, q, rr, s)) + "。",
           "展開得 " + V("x^2+%d x%s=0" % (p + s, ("%+d" % (p * s - q * rr)))) + ",即 " + V("(x-%d)(x+%d)=0" % (u, u + p + s)) + "。",
           V("x=-%d" % (u + p + s)) + " 會使 " + V("x+%d" % p) + " 為負,不合;所以 " + V("x=%d" % u) + "。"]
    return dict(params=dict(p=p, q=q, r=rr, s=s), stem=stem, parts=[num("part_1", "x 的值", u)], sol=sol, cv=cv,
                alt="三條平行線與兩條截線,部分線段含 x")


def g24(r, seed):
    m, n = cop(r, 1, 7)
    s = 1 if n * (m + n) > 30 else r.choice([1, 2])
    b = n * (m + n) * s
    a = F(m * b, n)
    ef = F(2 * m * b, m + n)
    A, B, C, D = trap(a, b)
    O = inter(A, C, B, D)
    t = F(m, m + n)
    E, Fp = lerp(A, B, t), lerp(D, C, t)
    cv = trap_cv(A, B, C, D, 305)
    cv.line(A, C)
    cv.line(B, D)
    cv.line(E, Fp, "#b9770e", 2.5)
    cen = ((A[0] + B[0] + C[0] + D[0]) / 4, (A[1] + B[1] + C[1] + D[1]) / 4)
    for nm, p in (("A", A), ("B", B), ("C", C), ("D", D), ("E", E), ("F", Fp)):
        cv.pt(nm, p, cen)
    cv.dot(O)
    cv.txt((O[0] + 4, O[1] + 24), "O", 16, "#8e1b1b")
    cv.txt((240, 280), "BC=%d" % b, 14)
    cv.txt((240, 298), "AE:EB=%d:%d" % (m, n), 14)
    stem = ("梯形 %s 中,%s,對角線 %s、%s 交於 %s。過 %s 作 %s 的平行線,分別交 %s、%s 於 %s、%s。已知 %s,%s。%s\n求 %s 與 %s 的長。" % (
        V("ABCD"), V("\\overline{AD}\\parallel\\overline{BC}"), S("AC"), S("BD"), V("O"), V("O"), S("BC"), S("AB"), S("DC"),
        V("E"), V("F"), V("AE:EB=%d:%d" % (m, n)), LN("BC", b), NOTE_L, S("AD"), S("EF")))
    sol = [V("AD\\parallel BC") + ",所以 " + V("DO:OB=AD:BC") + ";又 " + V("EO\\parallel AD") + ",得 " + V("AE:EB=DO:OB=AD:BC=%d:%d" % (m, n)) + "。",
           V("AD=\\frac{%d}{%d}\\times %d=%s" % (m, n, b, tx(a))) + "。",
           V("EO=\\frac{AD\\times BC}{AD+BC}") + ",同理 " + V("OF=EO") + ",所以 " + V("EF=\\frac{2\\times AD\\times BC}{AD+BC}=%s" % tx(ef)) + "。"]
    return dict(params=dict(m=m, n=n, bc=b), stem=stem,
                parts=[num("part_1", "AD 的長(公分)", a), num("part_2", "EF 的長(公分)", ef)], sol=sol, cv=cv,
                alt="梯形 ABCD,對角線交於 O,過 O 的平行線 EF")


def g25(r, seed):
    N = r.randint(3, 9)
    m = r.randint(1, N - 1)
    while 2 * m == N:
        m = r.randint(1, N - 1)
    cv = ray_cv(N, 1)
    c1 = "用同一個圓規開口,在射線上連續截取 %d 段等長線段,到 %s" % (N, _pk(N))
    w1 = "用同一個圓規開口,在射線上連續截取 %d 段等長線段,到 %s" % (m + N, _pk(m + N))
    w2 = "用同一個圓規開口,在射線上連續截取 %d 段等長線段,到 %s" % (N - m, _pk(N - m))
    o1, l1 = shuf(seed, r, c1, [w1, w2])
    g2 = "連接 " + _pb(N) + ",過 " + _pk(m) + " 作 " + _pb(N) + " 的平行線交 " + S("AB") + " 於 " + V("C")
    v1 = "連接 " + _pb(N) + ",過 " + _pk(N - m) + " 作 " + _pb(N) + " 的平行線交 " + S("AB") + " 於 " + V("C")
    v2 = "連接 " + _pb(m) + ",過 " + _pk(N) + " 作 " + _pb(m) + " 的平行線交 " + S("AB") + " 於 " + V("C")
    o2, l2 = shuf(seed // 3, r, g2, [v1, v2])
    stem = ("已知線段 %s,射線 %s 上已取好第一個單位點 %s。要在 %s 上作點 %s,使 %s(注意:是 %s 與整條 %s 的比,不是 %s)。\n"
            "(1) 射線上應如何標出等距的點?\n%s\n(2) 之後應如何作平行線求出 %s?\n%s\n請在每一小題選出 A、B 或 C。" % (
                S("AB"), V("AX"), V("P_1"), S("AB"), V("C"), V("AC:AB=%d:%d" % (m, N)), S("AC"), S("AB"), V("AC:CB"),
                optl(o1), V("C"), optl(o2)))
    sol = [V("AC:AB=%d:%d" % (m, N)) + " 表示整條 " + S("AB") + " 對應 " + V("%d" % N) + " 份,所以射線上要截取 " + V("%d" % N) + " 段。",
           "連接 " + _pb(N) + ",過 " + _pk(m) + " 作平行線,得 " + V("AC:AB=AP_{%d}:AP_{%d}=%d:%d" % (m, N, m, N)) + "。"]
    return dict(params=dict(m=m, N=N), stem=stem, parts=[abc("part_1", "(1) 等距點的標法", l1), abc("part_2", "(2) 平行線作法", l2)],
                sol=sol, cv=cv, alt="線段 AB 與已取第一個單位點 P1 的輔助射線 AX(僅顯示已知步驟)")


def g26(r, seed):
    while True:
        d1, d2 = r.randint(2, 4), r.randint(1, 6)
        step = d1 // gcd(d1, d2)
        s1 = r.randint(2, 8)
        s2 = s1 + step * r.randint(1, 3)
        if s2 * d1 != s1 * d2:
            break
    k = seed % 3
    s3 = s2 + F((s2 - s1) * d2, d1)
    bad = F(s2 * d2, d1)
    ys = ys_for(d1, d2, 50.0, 170.0)
    sc = 300.0 / float(s3)
    cv = Cv(480, 295)
    ws = [s1 * sc, s2 * sc, float(s3) * sc]
    L = [240 - w / 2 for w in ws]
    R = [240 + w / 2 for w in ws]
    cv.line((L[0], ys[0]), (L[2], ys[2]), "#243b6b", 2.5)
    cv.line((R[0], ys[0]), (R[2], ys[2]), "#243b6b", 2.5)
    for i, (nm1, nm2) in enumerate((("A", "D"), ("B", "E"), ("C", "F"))):
        cv.line((L[i], ys[i]), (R[i], ys[i]), "#6b7a99", 2.5)
        cv.dot((L[i], ys[i]))
        cv.dot((R[i], ys[i]))
        cv.txt((L[i] - 16, ys[i] - 6), nm1, 16, "#8e1b1b")
        cv.txt((R[i] + 16, ys[i] - 6), nm2, 16, "#8e1b1b")
    cv.txt((240, ys[0] - 10), "AD=%d" % s1, 14)
    cv.txt((240, ys[1] - 10), "BE=%d" % s2, 14)
    cv.txt((240, ys[2] - 10), "CF=?", 14)
    cv.txt((30, (ys[0] + ys[1]) / 2 + 5), "d1=%d" % d1, 14)
    cv.txt((30, (ys[1] + ys[2]) / 2 + 5), "d2=%d" % d2, 14)
    ratio = V("%d:%d" % (d1, d2))
    if k == 0:
        cl = ["三條橫線平行,橫線全長的比等於它們之間距離的比:" + V("AD:BE=%d:%d" % (d1, d2)) + "。",
              "同理 " + V("BE:CF=%d:%d" % (d1, d2)) + "。",
              "所以 " + V("CF=BE\\times\\frac{%d}{%d}=%s" % (d2, d1, tx(bad))) + "。"]
    elif k == 1:
        cl = ["兩條斜線被三條平行線截出的線段成比例,橫線長度隨與 " + V("L_1") + " 的距離均勻變化。",
              "因此橫線全長的比等於距離的比:" + V("BE:CF=%d:%d" % (d1, d2)) + "。",
              "所以 " + V("CF=BE\\times\\frac{%d}{%d}=%s" % (d2, d1, tx(bad))) + "。"]
    else:
        cl = ["兩條斜線被三條平行線截出的線段成比例,橫線長度隨與 " + V("L_1") + " 的距離均勻變化。",
              "橫線長度的增加量與距離成正比:" + V("(BE-AD):(CF-BE)=%d:%d" % (d1, d2)) + "。",
              "因此 " + V("CF:BE=%d:%d" % (d2, d1)) + ",得 " + V("CF=BE\\times\\frac{%d}{%d}=%s" % (d2, d1, tx(bad))) + "。"]
    stem = ("如圖,兩條不平行的直線被三條水平平行線 %s 所截,%s 與 %s 的距離為 %d,%s 與 %s 的距離為 %d,%s,%s(單位:公分)。\n"
            "某生為了求 %s 的長,寫出下列推理(這是待檢查的說法,不是解答):\nA. %s\nB. %s\nC. %s\n"
            "(1) 這位同學的推理與結果正確嗎?(正確選「是」,不正確選「否」)\n(2) 第一個出錯的步驟是 A、B 或 C 中的哪一個?\n"
            "(3) 請寫出 %s 的正確長度(公分)。" % (
                V("L_1、L_2、L_3"), V("L_1"), V("L_2"), d1, V("L_2"), V("L_3"), d2, LN("AD", s1), LN("BE", s2), S("CF"),
                cl[0], cl[1], cl[2], S("CF")))
    sol = ["正確關係:橫線長度對距離是一次(均勻)變化,所以增加量與距離成正比:" + V("(BE-AD):(CF-BE)=%d:%d" % (d1, d2)) + "。",
           V("CF=%d+\\frac{%d}{%d}(%d-%d)=%s" % (s2, d2, d1, s2, s1, tx(s3))) + "。",
           "該生把「距離比」當成「橫線全長比」,得到的 " + V("%s" % tx(bad)) + " 不等於正確的 " + V("%s" % tx(s3)) + "。"]
    return dict(params=dict(s1=s1, s2=s2, d1=d1, d2=d2, k=k), stem=stem,
                parts=[yn("part_1", "(1) 推理與結果是否正確", "否"), abc("part_2", "(2) 第一個錯誤的步驟", "ABC"[k]),
                       num("part_3", "(3) CF 的正確長度(公分)", s3)],
                sol=sol, cv=cv, alt="兩條斜線被三條水平平行線截出 AD、BE、CF,CF 長度待求")


GEN = {"junior_kx_3up_12_src%02d" % (i + 1): f for i, f in enumerate(
    [g01, g02, g03, g04, g05, g06, g07, g08, g09, g10, g11, g12, g13, g14, g15, g16, g17, g18, g19, g20, g21, g22,
     g23, g24, g25, g26])}


# ----------------------------------------------------------------- public API
def _spec(p):
    k, label, mode = p[0], p[1], p[2]
    if mode == "number":
        return dict(key=k, label=label, checker="rational_checker", checker_key="rational_checker",
                    equivalence_type="numeric_equivalence")
    return dict(key=k, label=label, checker="text_short_checker", checker_key="text_short_checker",
                equivalence_type="normalized_string", input_type="select",
                choices=["是", "否"] if mode == "yes_no" else ["A", "B", "C"])


def _make(op, seed):
    meta = OPS[op]
    r = random.Random("%s|%d" % (op, seed))
    g = GEN[op](r, seed)
    parts = g["parts"]
    if [p[2] for p in parts] != meta["modes"]:
        raise RuntimeError("part modes mismatch for " + op)
    answer = {p[0]: (fs(p[3]) if p[2] == "number" else p[3]) for p in parts}
    env = dict(
        domain_operation=op, answer=answer, givens=dict(seed=seed, source_anchor_id=meta["anchor"]),
        question_text=g["stem"], question=g["stem"], correct_answer=dict(answer), answer_type="multi_part",
        presentation_mode="multiple_inputs", component_id=meta["anchor"], problem_type_id=op,
        source_kind=meta["source_kind"], stage=meta["stage"], skill_id=meta["skill"],
        assessment_position=meta["position"], domain_key=_RAW_DOMAIN_KEY, variation_available=True,
        handwriting_allowed=True,
        answer_contract=dict(answer_type="multi_part", checker="multi_part_answer_checker", parts=[_spec(p) for p in parts]),
        reference_solution=list(g["sol"]), params=g["params"])
    if g["cv"] is not None:
        env["image"] = g["cv"].url()
        env["visual"] = vis(g["cv"], g["alt"])
    return env


def build(*, seed, domain_operation, constraints=None):
    if domain_operation not in OPS:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an int")
    return _make(domain_operation, seed)


def validate(envelope, *, constraints=None):
    """Rebuild deterministically; raise ValueError on any mismatch/tamper, return True when identical."""
    if not isinstance(envelope, dict):
        raise ValueError("envelope must be a dict")
    op, giv = envelope.get("domain_operation"), envelope.get("givens")
    if op not in OPS or not isinstance(giv, dict):
        raise ValueError("invalid operation or givens")
    seed = giv.get("seed")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("invalid seed")
    if giv.get("source_anchor_id") != OPS[op]["anchor"]:
        raise ValueError("invalid source anchor")
    if _make(op, seed) != envelope:
        raise ValueError("envelope does not match deterministic rebuild")
    return True


def adapt(matrix, *, domain_operation, **_):
    if domain_operation not in OPS:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))

    def generate(order, seed):
        return build(seed=seed, domain_operation=domain_operation)

    return generate


SCOPE=('junior_high', '數學3上', '1 相似形', '1-2 比例線段')
DOMAIN_KEY='junior_high.kangxuan_3up_12_proportional_segments'
FORMAL={v["operation"]:v for v in ({'order': 1, 'operation': 'junior_kx_3up_12_src01', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_example_001_001', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number')}, {'order': 2, 'operation': 'junior_kx_3up_12_src02', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_in_class_practice_001_002', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 3, 'operation': 'junior_kx_3up_12_src03', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_example_002_003', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 4, 'operation': 'junior_kx_3up_12_src04', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_in_class_practice_002_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 5, 'operation': 'junior_kx_3up_12_src05', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_example_003_005', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 6, 'operation': 'junior_kx_3up_12_src06', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_in_class_practice_003_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 7, 'operation': 'junior_kx_3up_12_src07', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_in_class_practice_004_007', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 8, 'operation': 'junior_kx_3up_12_src08', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_example_004_008', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 9, 'operation': 'junior_kx_3up_12_src09', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_in_class_practice_005_009', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 10, 'operation': 'junior_kx_3up_12_src10', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_in_class_practice_006_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 11, 'operation': 'junior_kx_3up_12_src11', 'skill_id': 'jh_數學3上_ApplicationOfParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_in_class_practice_007_011', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 12, 'operation': 'junior_kx_3up_12_src12', 'skill_id': 'jh_數學3上_ApplicationOfParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_example_005_012', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 13, 'operation': 'junior_kx_3up_12_src13', 'skill_id': 'jh_數學3上_ApplicationOfParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_in_class_practice_008_013', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 14, 'operation': 'junior_kx_3up_12_src14', 'skill_id': 'jh_數學3上_ApplicationOfParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_example_006_014', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 15, 'operation': 'junior_kx_3up_12_src15', 'skill_id': 'jh_數學3上_ApplicationOfParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_in_class_practice_009_015', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 16, 'operation': 'junior_kx_3up_12_src16', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_in_class_practice_010_016', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 17, 'operation': 'junior_kx_3up_12_src17', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_in_class_practice_011_017', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 18, 'operation': 'junior_kx_3up_12_src18', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_in_class_practice_012_018', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 19, 'operation': 'junior_kx_3up_12_src19', 'skill_id': 'jh_數學3上_ApplicationOfParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_in_class_practice_013_019', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 20, 'operation': 'junior_kx_3up_12_src20', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_exercise_001_020', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 21, 'operation': 'junior_kx_3up_12_src21', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_exercise_002_021', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 22, 'operation': 'junior_kx_3up_12_src22', 'skill_id': 'jh_數學3上_ParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_exercise_003_022', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('number',)}, {'order': 23, 'operation': 'junior_kx_3up_12_src23', 'skill_id': 'jh_數學3上_ApplicationOfParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_exercise_004_023', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('number',)}, {'order': 24, 'operation': 'junior_kx_3up_12_src24', 'skill_id': 'jh_數學3上_ApplicationOfParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_exercise_005_024', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 25, 'operation': 'junior_kx_3up_12_src25', 'skill_id': 'jh_數學3上_ApplicationOfParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_exercise_006_025', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 26, 'operation': 'junior_kx_3up_12_src26', 'skill_id': 'jh_數學3上_ApplicationOfParallelLinesProportionalSegmentsProperty', 'source_anchor_id': 'junior_high_math_jh_3_up_1-2_exercise_007_026', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 7, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')})}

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
