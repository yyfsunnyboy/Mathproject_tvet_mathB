import random
from fractions import Fraction
from math import isqrt, gcd


def _m(s):
    return "\\(" + s + "\\)"


def _simp(D):
    """D = s*s*r with r squarefree."""
    s = 1
    r = D
    i = 2
    while i * i <= r:
        while r % (i * i) == 0:
            r //= i * i
            s *= i
        i += 1
    return s, r


def _sqrt_tex(r):
    return "\\sqrt{" + str(r) + "}"


def _b01(rng):
    if rng.random() < 0.35:
        y = rng.randint(1, 9)
        x = y + rng.randint(1, 9)
        d, p = x - y, x * y
    else:
        while True:
            d = rng.randint(1, 9)
            p = rng.randint(2, 40)
            D = d * d + 4 * p
            if isqrt(D) ** 2 != D:
                break
    D = d * d + 4 * p
    s, r = _simp(D)
    if r == 1:
        val = Fraction(d + s, 2)
        ans = str(val)
        tex = str(val)
        root_txt = "\\sqrt{%d}=%d" % (D, s)
    else:
        root_txt = "\\sqrt{%d}=%s" % (D, ("" if s == 1 else str(s)) + _sqrt_tex(r))
        if d % 2 == 0 and s % 2 == 0:
            c = s // 2
            ans = "%d+%ssqrt(%d)" % (d // 2, "" if c == 1 else "%d*" % c, r)
            tex = "%d+%s%s" % (d // 2, "" if c == 1 else str(c), _sqrt_tex(r))
        else:
            ans = "(%d+%ssqrt(%d))/2" % (d, "" if s == 1 else "%d*" % s, r)
            tex = "\\frac{%d+%s%s}{2}" % (d, "" if s == 1 else str(s), _sqrt_tex(r))
    stem = "兩個正數的差為 %s，乘積為 %s，求其中較大的數。（答案請化為最簡根式）" % (_m(str(d)), _m(str(p)))
    steps = [
        "設較大的數為 %s，則較小的數為 %s，且 %s。" % (_m("x"), _m("x-%d" % d), _m("x>%d" % d)),
        "列式：%s，整理得 %s。" % (_m("x(x-%d)=%d" % (d, p)), _m("x^2-%dx-%d=0" % (d, p))),
        "判別式 %s，%s。" % (_m("\\Delta=%d^2+4\\cdot %d=%d" % (d, p, D)), _m(root_txt)),
        "%s，其中 %s 的根小於 0，不合。" % (_m("x=\\frac{%d\\pm\\sqrt{%d}}{2}" % (d, D)), _m("-")),
        "取正根，較大的數為 %s。" % _m(tex),
    ]
    return stem, "expression", ans, {"difference": d, "product": p, "ask": "larger number"}, steps, None


def _b02(rng):
    triples = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29),
               (9, 40, 41), (12, 35, 37), (11, 60, 61)]
    a, b, c = rng.choice(triples)
    t = rng.randint(1, 3)
    a, b, c = a * t, b * t, c * t
    k = b - a
    area = Fraction(a * b, 2)
    stem = "一個直角三角形的兩股長相差 %s 公分，斜邊長 %s 公分，求此三角形的面積（平方公分）。" % (_m(str(k)), _m(str(c)))
    steps = [
        "設較短股長 %s 公分，則另一股 %s 公分。" % (_m("x"), _m("x+%d" % k)),
        "畢氏定理：%s，即 %s。" % (_m("x^2+(x+%d)^2=%d^2" % (k, c)), _m("2x^2+%dx+%d=%d" % (2 * k, k * k, c * c))),
        "解得 %s，其中 %s，故 %s。" % (_m("x=\\frac{-%d\\pm\\sqrt{%d}}{2}" % (k, 2 * c * c - k * k)),
                                      _m("\\sqrt{%d}=%d" % (2 * c * c - k * k, a + b)),
                                      _m("x=%d" % a + "\\text{ 或 }x=%s" % Fraction(-k - a - b, 2))),
        "邊長必為正，負值不合，所以兩股為 %d、%d。" % (a, b),
        "面積 %s。" % _m("\\frac{1}{2}\\times %d\\times %d=%s" % (a, b, area)),
    ]
    return stem, "number", str(area), {"leg_difference": k, "hypotenuse": c}, steps, None


def _b03(rng):
    y = rng.randint(3, 15)
    d = rng.randint(1, 8)
    x = y + d
    r = rng.randint(1, 5)
    T = 2 * x * y + r
    P = x * y
    stem = ("甲、乙兩組各有若干人。發紀念章時，甲組每人領到的枚數等於乙組的人數，"
            "乙組每人領到的枚數等於甲組的人數。共準備 %s 枚，發完後剩下 %s 枚，"
            "且甲組比乙組多 %s 人。求兩組的總人數。") % (_m(str(T)), _m(str(r)), _m(str(d)))
    steps = [
        "設乙組 %s 人，則甲組 %s 人。" % (_m("y"), _m("y+%d" % d)),
        "發出的枚數 %s，所以 %s，即 %s。" % (_m("2y(y+%d)" % d), _m("2y(y+%d)=%d-%d=%d" % (d, T, r, T - r)),
                                         _m("y^2+%dy-%d=0" % (d, P))),
        "判別式 %s，%s。" % (_m("%d^2+4\\cdot %d=%d" % (d, P, d * d + 4 * P)), _m("\\sqrt{%d}=%d" % (d * d + 4 * P, 2 * y + d))),
        "%s，負值不合，得乙組 %d 人，甲組 %d 人。" % (_m("y=\\frac{-%d\\pm %d}{2}" % (d, 2 * y + d)), y, x),
        "總人數 %s。" % _m("%d+%d=%d" % (x, y, x + y)),
    ]
    return stem, "number", str(x + y), {"total_items": T, "leftover": r, "size_difference": d}, steps, None


def _b04(rng):
    c = rng.randint(2, 6)
    w = rng.randint(2, 12)
    L = w + 2 * c
    V = c * w * w
    stem = ("如圖，一張正方形紙板，在四個角各剪去一個邊長 %s 公分的小正方形，"
            "再沿虛線摺起，做成無蓋的長方體盒子，其體積為 %s 立方公分。求原正方形紙板的邊長（公分）。"
            "（圖為示意圖，不按比例）") % (_m(str(c)), _m(str(V)))
    sz = 60
    x0, y0, S = 60, 50, 280
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 410" width="400" height="410">',
             '<rect x="0" y="0" width="400" height="410" fill="white"/>',
             '<rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="black" stroke-width="2"/>' % (x0, y0, S, S)]
    for cx in (x0, x0 + S - sz):
        for cy in (y0, y0 + S - sz):
            parts.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#dddddd" stroke="black" stroke-width="2"/>' % (cx, cy, sz, sz))
            parts.append('<text x="%d" y="%d" font-size="22" text-anchor="middle" font-family="sans-serif">%d</text>' % (cx + sz // 2, cy + sz // 2 + 8, c))
    parts.append('<line x1="%d" y1="350" x2="%d" y2="350" stroke="black" stroke-width="2"/>' % (x0, x0 + S))
    parts.append('<line x1="%d" y1="340" x2="%d" y2="360" stroke="black" stroke-width="2"/>' % (x0, x0))
    parts.append('<line x1="%d" y1="340" x2="%d" y2="360" stroke="black" stroke-width="2"/>' % (x0 + S, x0 + S))
    parts.append('<text x="%d" y="382" font-size="22" text-anchor="middle" font-family="sans-serif">x 公分</text>' % (x0 + S // 2))
    parts.append('<rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="#306c97" stroke-width="2" stroke-dasharray="6,4"/>' % (x0+sz,y0+sz,S-2*sz,S-2*sz))
    parts.append('<text x="%d" y="%d" font-size="22" text-anchor="middle">盒底</text>' % (x0+S//2,y0+S//2))
    parts.append('<text x="200" y="25" font-size="18" text-anchor="middle">灰色剪去，藍色虛線摺起</text>')
    parts.append('</svg>')
    diagram = "".join(parts)
    steps = [
        "設原邊長 %s 公分，則盒底邊長 %s 公分，高 %d 公分。" % (_m("x"), _m("x-%d" % (2 * c)), c),
        "體積：%s，所以 %s。" % (_m("%d(x-%d)^2=%d" % (c, 2 * c, V)), _m("(x-%d)^2=%d" % (2 * c, w * w))),
        "%s，即 %s 或 %s。" % (_m("x-%d=\\pm %d" % (2 * c, w)), _m("x=%d" % L), _m("x=%d" % (2 * c - w))),
        "盒底邊長 %s 必須為正，故 %s 不合（此時 %s）。" % (_m("x-%d" % (2 * c)), _m("x=%d" % (2 * c - w)), _m("x-%d=%d<0" % (2 * c, -w))),
        "原正方形邊長為 %d 公分。" % L,
    ]
    return stem, "number", str(L), {"cut_side": c, "volume": V, "unknown_label": "x"}, steps, diagram


def _m01(rng):
    a = rng.randint(1, 14)
    b = rng.randint(a + 1, 15)
    s = a + b
    P, A = 4 * s, a * a + b * b
    stem = ("兩個大小不同的正方形，邊長都是正數。兩個正方形的周長總和為 %s 公分，面積總和為 %s 平方公分。"
            "求這兩個正方形的邊長。") % (_m(str(P)), _m(str(A)))
    steps = [
        "設邊長為 %s、%s，則 %s，得 %s。" % (_m("a"), _m("b"), _m("4a+4b=%d" % P), _m("a+b=%d" % s)),
        "%s，所以 %s。" % (_m("a^2+b^2=%d" % A), _m("ab=\\frac{%d^2-%d}{2}=%d" % (s, A, a * b))),
        "a、b 為 %s 的兩根。" % _m("t^2-%dt+%d=0" % (s, a * b)),
        "因式分解 %s，得 %d、%d。" % (_m("(t-%d)(t-%d)=0" % (a, b)), a, b),
        "兩者皆為正且相異，符合題意。",
    ]
    return stem, "set", [a, b], {"total_perimeter": P, "total_area": A}, steps, None


def _m02(rng):
    n = rng.randint(8, 15)
    d = rng.randint(2, 5)
    x1 = rng.randint(1, 6)
    x2 = rng.randint(x1 + 1, x1 + 8)
    y = d * (n + x1 + x2)
    T = n * y + d * x1 * x2
    if rng.random() < 0.5:
        stem = ("某果園原有 %s 棵柑橘樹，每棵每季平均收成 %s 顆。每多種 1 棵樹，因為過於擁擠，每棵樹每季平均少收成 %s 顆。"
                "若要使全園每季恰收成 %s 顆，且多種的棵數 %s 為正整數、每棵收成仍為正數，求所有可能的 %s。") % (
            _m(str(n)), _m(str(y)), _m(str(d)), _m(str(T)), _m("x"), _m("x"))
        unit = "棵"
    else:
        stem = ("某工坊原有 %s 台機器，每台每日生產 %s 個零件。每多開 1 台機器，因為材料分配不足，每台每日平均少生產 %s 個。"
                "若要使工坊每日恰生產 %s 個零件，且增開的台數 %s 為正整數、每台產量仍為正數，求所有可能的 %s。") % (
            _m(str(n)), _m(str(y)), _m(str(d)), _m(str(T)), _m("x"), _m("x"))
        unit = "台"
    steps = [
        "設增加 %s %s，則總數為 %s，每單位產量為 %s。" % ("x", unit, _m("n+x=%d+x" % n), _m("%d-%dx" % (y, d))),
        "列式：%s。" % _m("(%d+x)(%d-%dx)=%d" % (n, y, d, T)),
        "整理：%s，化簡 %s。" % (_m("%dx^2-%dx+%d=0" % (d, y - d * n, T - n * y)),
                                 _m("x^2-%dx+%d=0" % (x1 + x2, x1 * x2))),
        "因式分解 %s，得 %s 或 %s。" % (_m("(x-%d)(x-%d)=0" % (x1, x2)), _m("x=%d" % x1), _m("x=%d" % x2)),
        "檢驗：%s，%s，兩者每單位產量皆為正，且皆為正整數，均合。" % (
            _m("%d-%d\\cdot %d=%d" % (y, d, x1, y - d * x1)), _m("%d-%d\\cdot %d=%d" % (y, d, x2, y - d * x2))),
    ]
    return stem, "set", [x1, x2], {"initial_count": n, "initial_yield": y, "decrease_per_added": d,
                                     "target_total": T, "x_condition": "positive integer, yield positive"}, steps, None


def _k05(rng):
    k = rng.randint(2, 9)
    x = rng.randint(k + 1, k + 12)
    D = x * x - k * x
    stem = ("小宇要把一個正數平方，卻誤把它乘以 %s。他算出的錯誤答案比正確答案小 %s。求這個正數。") % (_m(str(k)), _m(str(D)))
    s = 2 * x - k
    steps = [
        "設此正數為 %s，正確結果 %s，錯誤結果 %s。" % (_m("x"), _m("x^2"), _m("%dx" % k)),
        "列式：%s，即 %s。" % (_m("x^2-%dx=%d" % (k, D)), _m("x^2-%dx-%d=0" % (k, D))),
        "判別式 %s，%s。" % (_m("%d^2+4\\cdot %d=%d" % (k, D, k * k + 4 * D)), _m("\\sqrt{%d}=%d" % (k * k + 4 * D, s))),
        "%s，得 %s 或 %s。" % (_m("x=\\frac{%d\\pm %d}{2}" % (k, s)), _m("x=%d" % x), _m("x=%d" % (k - x))),
        "此數為正，負值不合，答案為 %d。" % x,
    ]
    return stem, "number", str(x), {"multiplier": k, "correct_minus_mistaken": D}, steps, None


def _l01(rng):
    n = rng.randint(4, 20)
    sport = rng.choice(["桌球", "羽球", "籃球", "排球", "棋藝"])
    ans = n * (n - 1) // 2
    stem = "某%s聯賽有 %s 支隊伍參加，採單循環賽，也就是任兩隊恰好比賽一場。全部共需比賽幾場？" % (sport, _m(str(n)))
    steps = [
        "每支隊伍要和其他 %d 隊各比一場，合計 %d×%d 場。" % (n - 1, n, n - 1),
        "每場比賽被重複計算兩次（甲對乙、乙對甲），所以要除以 2。",
        "%s。" % _m("\\frac{%d\\times %d}{2}=%d" % (n, n - 1, ans)),
    ]
    return stem, "number", str(ans), {"teams": n, "format": "single round-robin"}, steps, None


def _l02(rng):
    sport = rng.choice(["桌球", "羽球", "籃球", "排球", "辯論"])
    stem = "某%s聯賽有 %s 支隊伍參加，採單循環賽，也就是任兩隊恰好比賽一場。請用 %s 表示全部的比賽場數。" % (sport, _m("n"), _m("n"))
    steps = [
        "每隊要和其他 %s 隊各比一場，共 %s 個「隊次」。" % (_m("n-1"), _m("n(n-1)")),
        "每場比賽被算了兩次，故場數為 %s。" % _m("\\frac{n(n-1)}{2}"),
    ]
    return stem, "expression", "n*(n-1)/2", {"teams": "n", "format": "single round-robin"}, steps, None


def _l03(rng):
    n = rng.randint(4, 25)
    M = n * (n - 1) // 2
    stem = ("某聯賽採單循環賽（任兩隊恰好比賽一場），全部共比賽 %s 場。求參賽的隊數（正整數）。") % _m(str(M))
    steps = [
        "設有 %s 隊，場數為 %s。" % (_m("n"), _m("\\frac{n(n-1)}{2}")),
        "列式：%s，即 %s。" % (_m("\\frac{n(n-1)}{2}=%d" % M), _m("n^2-n-%d=0" % (2 * M))),
        "因式分解：%s。" % _m("(n-%d)(n+%d)=0" % (n, n - 1)),
        "得 %s 或 %s，隊數必為正整數，故負值不合。" % (_m("n=%d" % n), _m("n=%d" % (1 - n))),
        "共有 %d 隊。" % n,
    ]
    return stem, "number", str(n), {"total_matches": M, "format": "single round-robin"}, steps, None


_BUILDERS = {
    "43_b01": _b01, "43_b02": _b02, "43_b03": _b03, "43_b04": _b04,
    "43_m01": _m01, "43_m02": _m02, "ch4_k05": _k05,
    "ch4_l01": _l01, "ch4_l02": _l02, "ch4_l03": _l03,
}


def generate(kind, seed):
    if kind not in _BUILDERS:
        raise ValueError("unknown kind: %s" % kind)
    rng = random.Random(kind + str(seed))
    stem, mode, answer, givens, steps, diagram = _BUILDERS[kind](rng)
    return {
        "kind": kind,
        "seed": seed,
        "stem": stem,
        "answer_mode": mode,
        "answer": answer,
        "givens": givens,
        "reference_steps": steps,
        "fields": None,
        "choices": None,
        "diagram": diagram,
    }