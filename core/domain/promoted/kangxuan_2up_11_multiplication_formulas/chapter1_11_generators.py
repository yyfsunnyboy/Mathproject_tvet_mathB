import random, math
from fractions import Fraction as F

TM = '\\times'


def M(s):
    return '\\(' + s + '\\)'


def fs(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def dstr(x):
    x = F(x)
    for k in range(0, 6):
        v = x * 10 ** k
        if v.denominator == 1:
            n = int(v)
            sg = '-' if n < 0 else ''
            s = str(abs(n))
            if k == 0:
                return sg + s
            s = s.rjust(k + 1, '0')
            return sg + s[:-k] + '.' + s[-k:]
    raise ValueError("not a short decimal")


def tok(x, st):
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    if st == 'd':
        return dstr(x)
    return "\\frac{%d}{%d}" % (x.numerator, x.denominator)


def sqt(x, st):
    x = F(x)
    if x.denominator == 1:
        return "%d^2" % x.numerator
    return "\\left(" + tok(x, st) + "\\right)^2"


def jn(terms):
    s = ''
    for i, (sg, t) in enumerate(terms):
        if sg < 0:
            s += '-' + t
        else:
            s += ('+' if i else '') + t
    return s


def mixl(x):
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    w, r = divmod(x.numerator, x.denominator)
    fr = "\\frac{%d}{%d}" % (r, x.denominator)
    return fr if w == 0 else str(w) + fr


def mixz(x):
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    w, r = divmod(x.numerator, x.denominator)
    return ("%d/%d" % (r, x.denominator)) if w == 0 else ("%d又%d/%d" % (w, r, x.denominator))


def out(stem, mode, ans, givens, steps, choices=None, diagram=None):
    return dict(stem=stem, answer_mode=mode, answer=ans, givens=givens,
                reference_steps=steps, fields=None, choices=choices, diagram=diagram)


def mcq(rng, opts, shuffle=True):
    opts = list(opts)
    if shuffle:
        rng.shuffle(opts)
    ch = [{'label': 'ABCD'[i], 'text': t} for i, (t, _) in enumerate(opts)]
    ans = [('ABCD'[i]) for i, (t, c) in enumerate(opts) if c][0]
    return ch, ans


# ---------------- polynomial helpers (m, n) ----------------
def P(d):
    return {k: F(v) for k, v in d.items() if v != 0}


def pkey(p):
    return str(sorted((k, fs(v)) for k, v in p.items() if v != 0))


def vtex(i, j):
    s = ''
    if i:
        s += 'm' + ('^2' if i == 2 else '')
    if j:
        s += 'n' + ('^2' if j == 2 else '')
    return s


def ptex(p):
    items = sorted(((k, v) for k, v in p.items() if v != 0), key=lambda kv: -kv[0][0])
    o = ''
    for idx, ((i, j), v) in enumerate(items):
        v = F(v)
        sg = '-' if v < 0 else ('+' if idx else '')
        c = abs(v)
        o += sg + ('' if c == 1 else fs(c)) + vtex(i, j)
    return o


def lin(a, b, s):
    return "%sm%s%sn" % ('' if a == 1 else a, '+' if s > 0 else '-', '' if b == 1 else b)


# ---------------- judgement assembler ----------------
def expn(a, b, st, s):
    a, b = F(a), F(b)
    ta, tb = tok(a, st), tok(b, st)
    cross = "2%s%s%s%s" % (TM, ta, TM, tb)
    true = (jn([(1, sqt(a, st)), (s, cross), (1, sqt(b, st))]), a * a + s * 2 * a * b + b * b)
    pool = [
        (jn([(1, sqt(a, st)), (1, sqt(b, st))]), a * a + b * b),
        (jn([(1, sqt(a, st)), (s, ta + TM + tb), (1, sqt(b, st))]), a * a + s * a * b + b * b),
        (jn([(1, sqt(a, st)), (-s, cross), (1, sqt(b, st))]), a * a - s * 2 * a * b + b * b),
        (jn([(1, sqt(a, st)), (s, cross), (-1, sqt(b, st))]), a * a + s * 2 * a * b - b * b),
        (jn([(1, sqt(a, st)), (s, cross), (1, tok(b, st))]), a * a + s * 2 * a * b + b),
    ]
    return true, pool


def judge(rng, lhs, true, pool, is_true, extra):
    keys = [true[1]] + [p[1] for p in pool]
    texts = [true[0]] + [p[0] for p in pool]
    if len(set(keys)) != len(keys) or len(set(texts)) != len(texts):
        return None
    if is_true:
        prop = true
        corr = rng.sample(pool, 3)
    else:
        prop = rng.choice(pool)
        corr = [true] + rng.sample([p for p in pool if p is not prop], 2)
    opts = [('原式正確', is_true)]
    for c in corr:
        opts.append(('應更正為 ' + M(lhs + '=' + c[0]), (not is_true) and (c is true)))
    choices, ans = mcq(rng, opts)
    stem = '小明把 ' + M(lhs) + ' 展開，寫成 ' + M(lhs + '=' + prop[0]) + '。這個算式正確嗎？請選出正確的判斷或更正。'
    g = dict(extra)
    g.update(lhs=lhs, proposed_rhs=prop[0], true_rhs=true[0], proposal_is_correct=is_true,
             options=[{'label': c['label'], 'text': c['text'], 'is_correct': c['label'] == ans} for c in choices])
    steps = ['依乘法公式正確展開：' + M(lhs + '=' + true[0]) + '。',
             '把小明寫的右式和正確結果逐項比較。',
             ('兩者相同，所以原式正確。' if is_true else '兩者不同，應更正為正確的展開式。')]
    return out(stem, 'single_choice', ans, g, steps, choices=choices)


def run_judge(rng, maker):
    is_true = rng.random() < 0.5
    for _ in range(2000):
        lhs, true, pool, g = maker(rng)
        r = judge(rng, lhs, true, pool, is_true, g)
        if r:
            return r
    raise RuntimeError('cannot build judgement item')


def mk_b04a(rng):
    a = rng.randint(10, 90)
    b = rng.randint(2, 9)
    t, p = expn(a, b, 'd', 1)
    return "(%d+%d)^2" % (a, b), t, p, dict(a=a, b=b, style='sum_of_squares')


def mk_b04b(rng):
    k = rng.randint(2, 9)
    q = rng.randint(2, 6)
    p = rng.choice([x for x in range(1, q) if math.gcd(x, q) == 1])
    t, pool = expn(k, F(p, q), 'f', 1)
    lhs = "\\left(%d\\frac{%d}{%d}\\right)^2" % (k, p, q)
    return lhs, t, pool, dict(integer_part=k, fraction="%d/%d" % (p, q))


def mk_b04c(rng):
    a = F(rng.randint(12, 99), 10)
    b = F(rng.randint(1, 9), 10)
    t, pool = expn(a, b, 'd', -1)
    return "(%s-%s)^2" % (dstr(a), dstr(b)), t, pool, dict(a=dstr(a), b=dstr(b))


def mk_b04d(rng):
    c = rng.choice([20, 30, 40, 50, 60, 70, 80, 90, 100])
    d = rng.randint(2, 9)
    lhs = "(%d+%d)%s(%d-%d)" % (c, d, TM, c, d)
    true = ("%d^2-%d^2" % (c, d), F(c * c - d * d))
    pool = [("%d^2+%d^2" % (c, d), F(c * c + d * d)),
            ("%d^2-2%s%d%s%d+%d^2" % (c, TM, c, TM, d, d), F((c - d) ** 2)),
            ("%d^2+2%s%d%s%d-%d^2" % (c, TM, c, TM, d, d), F(c * c + 2 * c * d - d * d)),
            ("%d^2-%d" % (c, d), F(c * c - d))]
    return lhs, true, pool, dict(center=c, offset=d)


def mk_sym(rng, s):
    a, b = rng.sample(range(2, 8), 2)
    a2, b2, ab = a * a, b * b, a * b
    true = P({(2, 0): a2, (1, 1): s * 2 * ab, (0, 2): b2})
    pool = [P({(2, 0): a2, (0, 2): b2}),
            P({(2, 0): a2, (1, 1): s * ab, (0, 2): b2}),
            P({(2, 0): a2, (1, 1): -s * 2 * ab, (0, 2): b2}),
            P({(2, 0): a2, (1, 1): s * 2 * ab, (0, 2): -b2}),
            P({(2, 0): a, (1, 1): s * 2 * ab, (0, 2): b})]
    lhs = "(%s)^2" % lin(a, b, s)
    return lhs, (ptex(true), pkey(true)), [(ptex(p), pkey(p)) for p in pool], dict(coef_m=a, coef_n=b, sign=s)


def mk_conj(rng):
    a, b = rng.sample(range(2, 8), 2)
    a2, b2, ab = a * a, b * b, a * b
    true = P({(2, 0): a2, (0, 2): -b2})
    pool = [P({(2, 0): a2, (0, 2): b2}),
            P({(2, 0): a2, (1, 1): 2 * ab, (0, 2): -b2}),
            P({(2, 0): a2, (1, 1): -2 * ab, (0, 2): b2}),
            P({(2, 0): a, (0, 2): -b}),
            P({(2, 0): a2, (0, 2): -b})]
    lhs = "(%s)(%s)" % (lin(a, b, 1), lin(a, b, -1))
    return lhs, (ptex(true), pkey(true)), [(ptex(p), pkey(p)) for p in pool], dict(coef_m=a, coef_n=b)


# ---------------- svg helpers ----------------
def r1(v):
    s = ('%.1f' % v).rstrip('0').rstrip('.')
    return s if s else '0'


def svg(body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 380" width="600" height="380">'
            '<rect x="0" y="0" width="600" height="380" fill="#ffffff"/>' + body + '</svg>')


def tx(x, y, s, anchor='start'):
    return ('<text x="%s" y="%s" font-size="20" font-family="sans-serif" text-anchor="%s" fill="#111111">%s</text>'
            % (r1(x), r1(y), anchor, s))


def rc(x, y, w, h, fill, stroke='#111111', sw=2, extra=''):
    return ('<rect x="%s" y="%s" width="%s" height="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>'
            % (r1(x), r1(y), r1(w), r1(h), fill, stroke, sw, extra))


def ln(x1, y1, x2, y2, stroke='#111111', sw=2, extra=''):
    return ('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s/>'
            % (r1(x1), r1(y1), r1(x2), r1(y2), stroke, sw, extra))


def dimline(ox, W, y):
    return ln(ox, y, ox + W, y) + ln(ox, y - 10, ox, y + 10) + ln(ox + W, y - 10, ox + W, y + 10)


def frame_svg(Sl, sl, ratio, unit, legend):
    ox, oy, W = 60, 40, 240
    iw = W * ratio
    ix = ox + (W - iw) / 2
    iy = oy + (W - iw) / 2
    cy = oy + W / 2
    b = rc(ox, oy, W, W, '#bfe0ff') + rc(ix, iy, iw, iw, '#ffffff')
    b += dimline(ox, W, 310)
    b += tx(ox + W / 2, 350, "外邊長 %s %s" % (Sl, unit), 'middle')
    b += ln(ix + iw, cy, 322, cy) + tx(328, cy + 7, "內邊長 %s %s" % (sl, unit))
    b += rc(330, 60, 24, 24, '#bfe0ff') + tx(362, 80, legend)
    return svg(b)


def tile_svg(L, t, p):
    ox, oy, W = 60, 40, 240
    tw = W * t / L
    pw = tw * p
    b = rc(ox, oy, W, W, '#ffffff') + rc(ox, oy, pw, pw, '#ffe9a8')
    for i in range(1, p):
        b += ln(ox + i * tw, oy, ox + i * tw, oy + pw, '#8a7a30', 1)
        b += ln(ox, oy + i * tw, ox + pw, oy + i * tw, '#8a7a30', 1)
    b += dimline(ox, W, 310)
    b += tx(ox + W / 2, 350, "紙板邊長 %d cm" % L, 'middle')
    b += rc(330, 60, 24, 24, '#ffe9a8') + tx(362, 80, "小方磚")
    b += tx(330, 120, "邊長 %d cm" % t)
    b += tx(330, 180, "黃色為所取")
    b += tx(330, 210, "正方形區域")
    b += tx(330, 270, "（示意圖）")
    return svg(b)


def lshape_svgs(L, x, t):
    ox, oy, W = 60, 40, 240
    xw = W * 0.4
    pts = [(ox + xw, oy), (ox + W, oy), (ox + W, oy + W), (ox, oy + W), (ox, oy + xw), (ox + xw, oy + xw)]
    poly = ('<polygon points="' + ' '.join("%s,%s" % (r1(a), r1(b)) for a, b in pts) +
            '" fill="#bfe0ff" stroke="#111111" stroke-width="2"/>')
    b = poly + rc(ox, oy, xw, xw, 'none', '#555555', 2, ' stroke-dasharray="6,4"')
    b += ln(ox + xw, oy + xw, ox + xw, oy + W, '#cc0000', 2, ' stroke-dasharray="6,4"')
    b += dimline(ox, W, 310)
    b += tx(ox + W / 2, 350, "紙板邊長 %d cm" % L, 'middle')
    b += tx(330, 100, "取走的正方形")
    b += tx(330, 130, "邊長 x cm (示意)")
    b += tx(330, 190, "紅色虛線為")
    b += tx(330, 220, "切割線")
    d1 = svg(b)
    wd = 240.0 * 0.6 / 1.4
    hx = 240.0 * 0.4 / 1.4
    b2 = rc(ox, oy + hx, wd, 240 - hx, '#bfe0ff') + rc(ox, oy, wd, hx, '#ffd7a8')
    b2 += tx(ox + wd / 2, 315, "寬 (%d - x) cm" % L, 'middle')
    b2 += tx(ox + wd + 16, oy + 127, "長 (%d + x) cm" % L)
    return [d1, svg(b2)]


# ---------------- numeric kinds ----------------
def k_b01a(rng):
    if rng.random() < 0.7:
        base = 10 * rng.randint(2, 9)
        r = rng.randint(1, 4)
    else:
        base = 100 * rng.randint(1, 3)
        r = rng.randint(1, 9)
    n = base + r
    ans = n * n
    stem = "利用乘法公式計算 " + M("%d^2" % n) + " 的值。（提示：%d=%d+%d）" % (n, base, r)
    steps = ["把 %d 看成 %d+%d。" % (n, base, r),
             "(%d+%d)^2 = %d^2 + 2×%d×%d + %d^2" % (base, r, base, base, r, r),
             "= %d + %d + %d = %d" % (base * base, 2 * base * r, r * r, ans)]
    return out(stem, 'number', fs(ans), dict(n=n, base=base, r=r, formula="(a+b)^2=a^2+2ab+b^2"), steps)


def k_b01b(rng):
    S = rng.choice([20, 30, 40, 50, 60, 80, 100, 200])
    while True:
        a = rng.randint(3, S - 3)
        b = S - a
        if a != b:
            break
    e = "%d^2+2%s%d%s%d+%d^2" % (a, TM, a, TM, b, b)
    ans = S * S
    stem = "計算 " + M(e) + " 的值。"
    steps = ["式子符合 a^2+2ab+b^2=(a+b)^2，其中 a=%d，b=%d。" % (a, b),
             "(%d+%d)^2 = %d^2 = %d" % (a, b, S, ans)]
    return out(stem, 'number', fs(ans), dict(a=a, b=b, total=S, expression=e), steps)


def k_b02a(rng):
    if rng.random() < 0.65:
        R = 10 * rng.randint(3, 10)
        r = rng.randint(1, 4)
    else:
        R = 100 * rng.randint(1, 3)
        r = rng.randint(1, 9)
    n = R - r
    ans = n * n
    stem = "利用乘法公式計算 " + M("%d^2" % n) + " 的值。（提示：%d=%d-%d）" % (n, R, r)
    steps = ["把 %d 看成 %d-%d。" % (n, R, r),
             "(%d-%d)^2 = %d^2 - 2×%d×%d + %d^2" % (R, r, R, R, r, r),
             "= %d - %d + %d = %d" % (R * R, 2 * R * r, r * r, ans)]
    return out(stem, 'number', fs(ans), dict(n=n, base=R, r=r, formula="(a-b)^2=a^2-2ab+b^2"), steps)


def k_b02b(rng):
    D = rng.choice([10, 20, 30, 40, 50, 100])
    b = rng.randint(3, 60)
    a = b + D
    e = "%d^2-2%s%d%s%d+%d^2" % (a, TM, a, TM, b, b)
    ans = D * D
    stem = "計算 " + M(e) + " 的值。"
    steps = ["式子符合 a^2-2ab+b^2=(a-b)^2，其中 a=%d，b=%d。" % (a, b),
             "(%d-%d)^2 = %d^2 = %d" % (a, b, D, ans)]
    return out(stem, 'number', fs(ans), dict(a=a, b=b, difference=D, expression=e), steps)


def k_b03a(rng):
    c = rng.choice([20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 200])
    d = rng.randint(1, 9)
    x, y = c + d, c - d
    if rng.random() < 0.5:
        x, y = y, x
    ans = c * c - d * d
    stem = "利用乘法公式計算 " + M("%d%s%d" % (x, TM, y)) + " 的值。"
    steps = ["%d 與 %d 都和 %d 相差 %d，所以 %d=%d+%d，%d=%d-%d。" % (x, y, c, d, c + d, c, d, c - d, c, d),
             "(%d+%d)(%d-%d) = %d^2 - %d^2 = %d - %d = %d" % (c, d, c, d, c, d, c * c, d * d, ans)]
    return out(stem, 'number', fs(ans), dict(factors=[x, y], center=c, offset=d), steps)


def k_b03b(rng):
    if rng.random() < 0.5:
        s = rng.choice([20, 30, 40, 50, 60, 80, 100, 200])
        e = rng.choice(list(range(2, min(s - 2, 40) + 1, 2)))
    else:
        e = rng.choice([10, 20, 30, 40, 50])
        s = rng.choice(list(range(e + 4, 121, 2)))
    a, b = (s + e) // 2, (s - e) // 2
    ans = s * e
    stem = "利用平方差公式計算 " + M("%d^2-%d^2" % (a, b)) + " 的值。"
    steps = ["a^2-b^2=(a+b)(a-b)，其中 a=%d，b=%d。" % (a, b),
             "(%d+%d)×(%d-%d) = %d×%d = %d" % (a, b, a, b, s, e, ans)]
    return out(stem, 'number', fs(ans), dict(a=a, b=b, sum=s, difference=e), steps)


def k_m01a(rng):
    c = rng.choice([20, 25, 30, 40, 50, 60, 70, 80, 90, 100])
    d = rng.randint(2, 9)
    stem = "已知 " + M("%d%s%d=%d^2-\\square" % (c + d, TM, c - d, c)) + "，求 " + M("\\square") + " 的值。"
    steps = ["%d×%d=(%d+%d)(%d-%d)=%d^2-%d^2。" % (c + d, c - d, c, d, c, d, c, d),
             "所以 □=%d^2=%d。" % (d, d * d)]
    return out(stem, 'number', fs(d * d), dict(factors=[c + d, c - d], center=c, unknown="□"), steps)


def k_m01b(rng):
    a = F(rng.randint(11, 59), 10)
    b = F(rng.randint(1, 9), 10)
    ans = 2 * a * b
    stem = "已知 " + M("(%s+%s)^2=(%s)^2+(%s)^2+\\square" % (dstr(a), dstr(b), dstr(a), dstr(b))) + "，求 " + M("\\square") + " 的值。"
    steps = ["(a+b)^2=a^2+2ab+b^2，所以 □=2ab。",
             "□ = 2×%s×%s = %s" % (dstr(a), dstr(b), dstr(ans))]
    return out(stem, 'number', fs(ans), dict(a=dstr(a), b=dstr(b), unknown="□"), steps)


def k_m01c(rng):
    R = rng.choice([10, 20, 30, 40, 50, 100])
    q = rng.randint(2, 8)
    p = rng.choice([x for x in range(1, q) if math.gcd(x, q) == 1])
    f = F(p, q)
    ans = -2 * R * f + f * f
    stem = ("已知 " + M("\\left(%d-\\frac{%d}{%d}\\right)^2=%d^2+\\square" % (R, p, q, R)) +
            "，求 " + M("\\square") + " 的值（可能是負數，請用分數表示）。")
    steps = ["(a-b)^2=a^2-2ab+b^2，所以 □=-2ab+b^2。",
             "□ = -2×%d×%s + (%s)^2 = %s + %s" % (R, fs(f), fs(f), fs(-2 * R * f), fs(f * f)),
             "= %s" % fs(ans)]
    return out(stem, 'number', fs(ans), dict(a=R, b=fs(f), unknown="□"), steps)


def _quot(rng, avoid=None):
    t = rng.randint(1, 4)
    while True:
        a = rng.randint(8, 60)
        b = rng.randint(2, 9)
        if a > b + 1 and (a, b) != avoid:
            break
    k = rng.choice([1, 2, 3, 4, 5, 6])
    if t == 1:
        N, D, v = "%d^2-%d^2" % (a, b), "%d-%d" % (a, b), a + b
    elif t == 2:
        N, D, v = "%d^2-%d^2" % (a, b), "%d+%d" % (a, b), a - b
    elif t == 3:
        N, D, v = "%d^2+2%s%d%s%d+%d^2" % (a, TM, a, TM, b, b), "%d+%d" % (a, b), a + b
    else:
        N, D, v = "%d^2-2%s%d%s%d+%d^2" % (a, TM, a, TM, b, b), "%d-%d" % (a, b), a - b
    den = D if k == 1 else "%d%s(%s)" % (k, TM, D)
    tex = "\\frac{%s}{%s}" % (N, den)
    val = F(v, k)
    step = "%s 的分子可化成 (%s)×(%s)，約分後得 %s" % (N, "兩因式", "兩因式", fs(val))
    info = dict(numerator=N, denominator=den, multiplier=k, a=a, b=b, type=t, value=fs(val))
    return tex, val, info, (a, b)


def k_m02(rng):
    while True:
        t1, v1, i1, ab1 = _quot(rng)
        t2, v2, i2, ab2 = _quot(rng, ab1)
        op = rng.choice([1, -1])
        ans = v1 + op * v2
        if ans != 0:
            break
    stem = "計算 " + M(t1 + ('+' if op > 0 else '-') + t2) + " 的值。"
    forms = {1: "a^2-b^2=(a+b)(a-b)", 2: "a^2-b^2=(a+b)(a-b)",
             3: "a^2+2ab+b^2=(a+b)^2", 4: "a^2-2ab+b^2=(a-b)^2"}
    steps = ["第一項：用 %s 約分，得 %s。" % (forms[i1['type']], fs(v1)),
             "第二項：用 %s 約分，得 %s。" % (forms[i2['type']], fs(v2)),
             "所以結果是 %s %s %s = %s。" % (fs(v1), '+' if op > 0 else '-', fs(v2), fs(ans))]
    return out(stem, 'number', fs(ans), dict(first=i1, second=i2, operation='+' if op > 0 else '-'), steps)


def k_u01(rng):
    k = rng.randint(2, 6)
    q = rng.randint(2, 6)
    p = rng.choice([x for x in range(1, q) if math.gcd(x, q) == 1])
    f = F(p, q)
    fr = "\\frac{%d}{%d}" % (p, q)
    lhs = "\\left(%d+%s\\right)^2" % (k, fr)
    ex = [("%d^2+2%s%d%s%s+\\left(%s\\right)^2" % (k, TM, k, TM, fr, fr), k * k + 2 * k * f + f * f, True),
          ("%d^2+\\left(%s\\right)^2" % (k, fr), k * k + f * f, False),
          ("%d^2+2%s%d%s%s+%s" % (k, TM, k, TM, fr, fr), k * k + 2 * k * f + f, False),
          ("%d^2-2%s%d%s%s+\\left(%s\\right)^2" % (k, TM, k, TM, fr, fr), k * k - 2 * k * f + f * f, False)]
    opts = [(M(lhs + '=' + t), c) for t, v, c in ex]
    choices, ans = mcq(rng, opts)
    stem = "要計算 " + M("\\left(%d\\frac{%d}{%d}\\right)^2" % (k, p, q)) + "，也就是 " + M(lhs) + "。下列哪一個展開算法完全正確？"
    steps = ["(a+b)^2=a^2+2ab+b^2，其中 a=%d，b=%d/%d。" % (k, p, q),
             "交叉項是 2×%d×%d/%d，最後一項要把分子分母都平方，是 (%d/%d)^2。" % (k, p, q, p, q),
             "正確值為 %s。" % fs(ex[0][1])]
    g = dict(integer_part=k, fraction="%d/%d" % (p, q),
             options=[dict(label=c['label'], text=c['text'], value=fs(ex[[M(lhs + '=' + t) for t, v, cc in ex].index(c['text'])][1])) for c in choices])
    return out(stem, 'single_choice', ans, g, steps, choices=choices)


def k_u02(rng):
    while True:
        a=rng.randint(45,170);b=rng.randint(11,a-8);d=a-b;v=a*a-b*b
        pool=[n for n in range(12,180) if v%n!=0 and n!=d]
        if d>=12 and len(pool)>=3:break
    cand=[d]+rng.sample(pool,3);rng.shuffle(cand)
    choices,ans=mcq(rng,[(str(n),v%n==0) for n in cand],shuffle=False)
    return out("計算 "+M(f"{a}^2-{b}^2")+" 的值，此數是下列哪個整數的倍數？",'single_choice',ans,dict(a=a,b=b,candidates=cand),[f"平方差公式：({a}+{b})×({a}−{b})={a+b}×{d}。",f"因此是 {d} 的倍數；其餘選項不能整除。"],choices=choices)


def k_k01a(rng):
    R = rng.choice([200, 500, 1000, 2000])
    b = rng.randint(2, 9)
    A = R + b if rng.random() < 0.5 else R - b
    ans = A * A - b * b
    stem = "利用平方差公式計算 " + M("%d^2-%d" % (A, b * b)) + " 的值。（提示：%d 是完全平方數）" % (b * b)
    steps = ["%d=%d^2，所以式子是 %d^2-%d^2。" % (b * b, b, A, b),
             "(%d+%d)×(%d-%d) = %d×%d" % (A, b, A, b, A + b, A - b),
             "= %d" % ans]
    return out(stem, 'number', fs(ans), dict(large=A, small_square=b * b, root=b), steps)


def k_k01b(rng):
    R = rng.choice([10, 20, 30, 50, 100])
    q = rng.randint(2, 6)
    p = rng.choice([x for x in range(1, q) if math.gcd(x, q) == 1])
    f = F(p, q)
    Mv = R - f
    ans = Mv * Mv
    stem = ("利用 " + M("(a-b)^2=a^2-2ab+b^2") + " 計算 " +
            M("\\left(%d\\frac{%d}{%d}\\right)^2" % (R - 1, q - p, q)) + " 的值。")
    steps = ["%d又%d/%d = %d - %d/%d。" % (R - 1, q - p, q, R, p, q),
             "(%d-%s)^2 = %d^2 - 2×%d×%s + (%s)^2" % (R, fs(f), R, R, fs(f), fs(f)),
             "= %d - %s + %s = %s" % (R * R, fs(2 * R * f), fs(f * f), fs(ans))]
    return out(stem, 'number', fs(ans), dict(mixed="%d %d/%d" % (R - 1, q - p, q), round=R, subtract=fs(f)), steps)


def k_k01c(rng):
    R = rng.choice([100, 200, 300, 500, 1000])
    b = rng.randint(1, 9)
    if rng.random() < 0.5:
        e = "%d^2+2%s%d%s%d+%d^2" % (R, TM, R, TM, b, b)
    else:
        e = "%d^2+2%s%d%s%d+%d^2" % (b, TM, b, TM, R, R)
    ans = (R + b) ** 2
    stem = "計算 " + M(e) + " 的值。"
    steps = ["式子是 a^2+2ab+b^2，其中 a、b 為 %d 與 %d。" % (R, b),
             "(%d+%d)^2 = %d^2 = %d" % (R, b, R + b, ans)]
    return out(stem, 'number', fs(ans), dict(round=R, small=b, expression=e), steps)


def k_b05(rng):
    while True:
        S = rng.randint(12, 40)
        s = rng.randint(4, S - 4)
        if 0.3 <= s / S <= 0.75:
            break
    o, i, r, u = rng.choice([("正方形花園", "正方形水池", "步道", "公尺"),
                              ("正方形地墊", "中間的正方形圖案", "外圍邊框", "公分"),
                              ("正方形相框", "中間的正方形照片", "木框", "公分")])
    ans = S * S - s * s
    stem = "如圖，%s邊長 %d %s，正中央的%s邊長 %d %s，其餘陰影部分是%s。請利用平方差公式，求%s的面積（平方%s）。" % (o, S, u, i, s, u, r, r, u)
    steps = ["%s面積 = 大正方形面積 - 小正方形面積 = %d^2 - %d^2。" % (r, S, s),
             "= (%d+%d)×(%d-%d) = %d×%d = %d。" % (S, s, S, s, S + s, S - s, ans)]
    g = dict(outer_side=S, inner_side=s, unit=u, layout="inner square centered in outer square", formula="S^2-s^2")
    d = [frame_svg(str(S), str(s), s / S, u, "陰影：" + r)]
    return out(stem, 'number', fs(ans), g, steps, diagram=d)


def k_k02(rng):
    while True:
        d1 = rng.choice([2, 3, 4, 5, 6])
        d2 = rng.choice([2, 3, 4, 5])
        S = F(rng.randint(4 * d1, 12 * d1), d1)
        s = F(rng.randint(d2, 8 * d2), d2)
        if S.denominator == 1 and s.denominator == 1:
            continue
        if 0.3 <= s / S <= 0.75:
            break
    ans = S * S - s * s
    stem = ("如圖，大正方形的邊長為 " + M(mixl(S)) + " cm，中間小正方形的邊長為 " + M(mixl(s)) +
            " cm。求陰影部分（兩個正方形的面積差）是多少平方公分？")
    steps = ["面積差 = (%s)^2 - (%s)^2 = (%s+%s)×(%s-%s)。" % (fs(S), fs(s), fs(S), fs(s), fs(S), fs(s)),
             "= %s × %s = %s。" % (fs(S + s), fs(S - s), fs(ans))]
    g = dict(outer_side=fs(S), inner_side=fs(s), unit="cm", layout="inner square centered in outer square")
    d = [frame_svg(mixz(S), mixz(s), float(s / S), "cm", "陰影：面積差")]
    return out(stem, 'number', fs(ans), g, steps, diagram=d)


def k_k03(rng):
    a = rng.choice([20, 30, 40, 50, 60, 100])
    b = F(rng.randint(1, 9)) if rng.random() < 0.6 else F(rng.randint(1, 9), 10)
    t = 2 * a - b
    stem = "已知 " + M("(%d-%s)^2=%d^2-%s%s\\square" % (a, tok(b, 'd'), a, tok(b, 'd'), TM)) + "，求 " + M("\\square") + " 的值。"
    steps = ["(a-b)^2=a^2-2ab+b^2=a^2-b(2a-b)。",
             "所以 □=2a-b=2×%d-%s=%s。" % (a, tok(b, 'd'), fs(t))]
    return out(stem, 'number', fs(t), dict(a=a, b=tok(b, 'd'), unknown="□"), steps)


def k_e01(rng):
    while True:
        cs = rng.sample([20, 30, 40, 50, 60, 70, 80, 90, 100], 2)
        items = [(rng.randint(2, 6), c, rng.randint(1, 9)) for c in (cs[0], cs[0], cs[1], cs[1])]
        vals = [k * (c * c - d * d) for k, c, d in items]
        if len(set(vals)) == 4 and len(set(items)) == 4:
            break
    best = vals.index(max(vals))
    opts = [(M("%d%s(%d+%d)%s(%d-%d)" % (k, TM, c, d, TM, c, d)), i == best) for i, (k, c, d) in enumerate(items)]
    order = list(range(4))
    rng.shuffle(order)
    opts = [opts[i] for i in order]
    choices, ans = mcq(rng, opts, shuffle=False)
    stem = "下列四個算式中，哪一個的值最大？"
    steps = ["每個算式都是 k×(c+d)(c-d)=k×(c^2-d^2)。"] + \
            ["%d×(%d^2-%d^2)=%d" % (k, c, d, v) for (k, c, d), v in zip(items, vals)] + \
            ["最大的是 %d。" % max(vals)]
    g = dict(options=[dict(label=choices[j]['label'], multiplier=items[order[j]][0], center=items[order[j]][1],
                           offset=items[order[j]][2], value=vals[order[j]]) for j in range(4)])
    return out(stem, 'single_choice', ans, g, steps, choices=choices)


def k_l01(rng):
    mmin = rng.randint(2, 5)
    mmax = mmin + rng.randint(1, 5)
    t = rng.choice([2, 3, 4, 5])
    N = (mmin - 1) ** 2 + rng.randint(1, 2 * mmin - 1)
    L = mmax * t + rng.randint(0, t - 1)
    ms = [m for m in range(1, L // t + 1) if m * m >= N]
    assert ms[0] == mmin and ms[-1] == mmax
    ans = [m * m for m in ms]
    stem = ("美勞課要在一張邊長 %d cm 的正方形紙板上，取出一塊正方形區域，貼滿邊長 %d cm 的正方形小方磚。"
            "區域的邊長必須是 %d cm 的整數倍，不能超出紙板，而且整塊區域要剛好貼滿、不可剪裁小方磚。"
            "如果至少要用 %d 片小方磚，所有可能的小方磚片數有哪些？（請列出全部答案）") % (L, t, t, N)
    steps = ["區域邊長是 %d 的 m 倍，需 m×%d ≤ %d，所以 m ≤ %d。" % (t, t, L, L // t),
             "片數是 m^2，且至少 %d 片，所以 m^2 ≥ %d，m ≥ %d。" % (N, N, mmin),
             "m 可取 %d 到 %d，片數為 %s。" % (mmin, mmax, "、".join(str(a) for a in ans))]
    g = dict(outer_side=L, tile_side=t, min_tiles=N, unit="cm", m_min=mmin, m_max=mmax,
             constraints="side=m*tile_side, side<=outer_side, m^2>=min_tiles")
    return out(stem, 'set', ans, g, steps, diagram=[tile_svg(L, t, mmin)])


def k_l02(rng):
    t = rng.choice([2, 3, 4, 5])
    mmin = rng.randint(2, 6)
    N = (mmin - 1) ** 2 + rng.randint(1, 2 * mmin - 1)
    extra = rng.randint(2, 8)
    L = t * (mmin + extra) + rng.randint(0, t - 1)
    x = mmin * t
    assert x < L
    ans = L * L - x * x
    stem = ("一張邊長 %d cm 的正方形紙板，要從一角剪下一塊正方形，貼滿邊長 %d cm 的小方磚。"
            "這塊正方形的邊長必須是 %d cm 的整數倍，不能超出紙板，且至少要貼 %d 片小方磚。"
            "剩下的 L 形紙板可以剪成兩個長方形，再拼成寬為（紙板邊長－正方形邊長）、長為（紙板邊長＋正方形邊長）的長方形。"
            "在符合條件的正方形中，要讓剩下的面積最大，剩下的面積是多少平方公分？") % (L, t, t, N)
    steps = ["正方形邊長為 %d 的 m 倍，m^2 ≥ %d，所以 m ≥ %d；又邊長要小於 %d，才能留下紙板。" % (t, N, mmin, L),
             "剩下面積 = %d^2 - 邊長^2，邊長越小面積越大，所以取 m=%d，邊長 %d cm。" % (L, mmin, x),
             "剩下面積 = (%d+%d)×(%d-%d) = %d×%d = %d。" % (L, x, L, x, L + x, L - x, ans)]
    g = dict(outer_side=L, tile_side=t, min_tiles=N, unit="cm", best_square_side=x,
             rectangle_width=L - x, rectangle_length=L + x,
             constraints="side=m*tile_side, side<outer_side, m^2>=min_tiles, maximize outer^2-side^2")
    return out(stem, 'number', fs(ans), g, steps, diagram=lshape_svgs(L, x, t))


KINDS = {
    '11_b01a': k_b01a, '11_b01b': k_b01b, '11_b02a': k_b02a, '11_b02b': k_b02b,
    '11_b03a': k_b03a, '11_b03b': k_b03b,
    '11_b04a': lambda rng: run_judge(rng, mk_b04a),
    '11_b04b': lambda rng: run_judge(rng, mk_b04b),
    '11_b04c': lambda rng: run_judge(rng, mk_b04c),
    '11_b04d': lambda rng: run_judge(rng, mk_b04d),
    '11_b04e': lambda rng: run_judge(rng, lambda r: mk_sym(r, 1)),
    '11_b04f': lambda rng: run_judge(rng, lambda r: mk_sym(r, -1)),
    '11_b04g': lambda rng: run_judge(rng, mk_conj),
    '11_b05': k_b05,
    '11_m01a': k_m01a, '11_m01b': k_m01b, '11_m01c': k_m01c, '11_m02': k_m02,
    'ch1_u01': k_u01, 'ch1_u02': k_u02,
    'ch1_k01a': k_k01a, 'ch1_k01b': k_k01b, 'ch1_k01c': k_k01c,
    'ch1_k02': k_k02, 'ch1_k03': k_k03,
    'ch1_e01': k_e01,
    'ch1_l01': k_l01, 'ch1_l02': k_l02,
}

ALL_KINDS = list(KINDS.keys())


def generate(kind, seed):
    if kind not in KINDS:
        raise ValueError("unknown kind: %s" % kind)
    rng = random.Random(kind + str(seed))
    r = KINDS[kind](rng)
    return dict(kind=kind, seed=seed, stem=r['stem'], answer_mode=r['answer_mode'], answer=r['answer'],
                givens=r['givens'], reference_steps=r['reference_steps'], fields=r.get('fields'),
                choices=r.get('choices'), diagram=r.get('diagram'))