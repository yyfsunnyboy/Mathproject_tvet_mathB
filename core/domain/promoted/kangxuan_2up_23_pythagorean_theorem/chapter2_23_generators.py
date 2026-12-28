import random
import math
from fractions import Fraction
from decimal import Decimal, localcontext, ROUND_HALF_UP


# ---------- exact radical helpers ----------
def sqf(n):
    k, r, d = 1, n, 2
    while d * d <= r:
        while r % (d * d) == 0:
            r //= d * d
            k *= d
        d += 1
    return k, r


def fs(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def rad(c, n):
    k, r = sqf(n)
    return Fraction(c) * k, r


def rs(c, r):
    c = Fraction(c)
    if r == 1:
        return fs(c)
    s = ("" if c.numerator == 1 else "%d*" % c.numerator) + "sqrt(%d)" % r
    if c.denominator != 1:
        s += "/%d" % c.denominator
    return s


def rt(c, r):
    c = Fraction(c)
    if r == 1:
        return fs(c)
    s = ("" if c.numerator == 1 else str(c.numerator)) + "√%d" % r
    if c.denominator != 1:
        s += "/%d" % c.denominator
    return s


def sa(n):
    return rs(*rad(1, n))


def st(n):
    return rt(*rad(1, n))


def diff_expr(n1, n2, text=False):
    k1, r1 = sqf(n1)
    k2, r2 = sqf(n2)
    f = rt if text else rs
    sep = "－" if text else "-"
    if r1 == 1 and r2 == 1:
        return str(k1 - k2)
    if r1 == r2:
        return f(k1 - k2, r1)
    return f(k1, r1) + sep + f(k2, r2)


def pi_str(f):
    f = Fraction(f)
    if f.denominator == 1:
        return "%d*pi" % f.numerator
    return "%d/%d*pi" % (f.numerator, f.denominator)


def pi_txt(f):
    f = Fraction(f)
    if f.denominator == 1:
        return "%dπ" % f.numerator
    return "%dπ/%d" % (f.numerator, f.denominator)


def dec(f):
    f = Fraction(f)
    return format(Decimal(f.numerator) / Decimal(f.denominator), 'f')


# ---------- vector / svg helpers ----------
def add(p, q): return (p[0] + q[0], p[1] + q[1])
def sub(p, q): return (p[0] - q[0], p[1] - q[1])
def mul(p, k): return (p[0] * k, p[1] * k)
def dot(p, q): return p[0] * q[0] + p[1] * q[1]
def mid(p, q): return ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)


def unit(p):
    d = math.hypot(p[0], p[1])
    return (p[0] / d, p[1] / d)


def cen(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def n1(x):
    return "%.1f" % x


def tx(x, y, s, anchor='middle', size=22, fill='#111', bold=False):
    w = " font-weight='bold'" if bold else ""
    return ("<text x='%s' y='%s' font-size='%d' text-anchor='%s' fill='%s' font-family='sans-serif'%s>%s</text>"
            % (n1(x), n1(y + size * 0.35), size, anchor, fill, w, esc(s)))


def ln(p, q, stroke='#222', w=3, dash=None):
    d = " stroke-dasharray='%s'" % dash if dash else ""
    return ("<line x1='%s' y1='%s' x2='%s' y2='%s' stroke='%s' stroke-width='%s'%s stroke-linecap='round'/>"
            % (n1(p[0]), n1(p[1]), n1(q[0]), n1(q[1]), stroke, w, d))


def pg(pts, fill='none', stroke='#222', w=3, closed=True):
    tag = 'polygon' if closed else 'polyline'
    s = ' '.join("%s,%s" % (n1(x), n1(y)) for x, y in pts)
    return ("<%s points='%s' fill='%s' stroke='%s' stroke-width='%s' stroke-linejoin='round'/>"
            % (tag, s, fill, stroke, w))


def circ(c, r, fill, stroke='none'):
    return "<circle cx='%s' cy='%s' r='%s' fill='%s' stroke='%s'/>" % (n1(c[0]), n1(c[1]), r, fill, stroke)


def doc(w, h, items):
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 %d %d' width='%d' height='%d'>"
            "<rect x='0' y='0' width='%d' height='%d' fill='white'/>" % (w, h, w, h, w, h)
            + ''.join(items) + "</svg>")


def fit(pts, size=300, pad=50, top=0):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0 = min(xs)
    y1 = max(ys)
    w = max(xs) - x0
    h = y1 - min(ys)
    s = size / max(w, h)

    def tf(p):
        return (pad + (p[0] - x0) * s, pad + top + (y1 - p[1]) * s)
    return tf, int(math.ceil(w * s + 2 * pad)), int(math.ceil(h * s + 2 * pad + top)), s


def side_lab(P, Q, ref, off=24):
    m = mid(P, Q)
    d = unit(sub(Q, P))
    n = (-d[1], d[0])
    if dot(sub(m, ref), n) < 0:
        n = (-n[0], -n[1])
    return (m[0] + n[0] * off, m[1] + n[1] * off)


def vert_lab(V, ref, off=24):
    d = unit(sub(V, ref))
    return (V[0] + d[0] * off, V[1] + d[1] * off)


def rmark(V, P, Q, sz=14):
    u = unit(sub(P, V))
    v = unit(sub(Q, V))
    a = (V[0] + u[0] * sz, V[1] + u[1] * sz)
    c = (V[0] + v[0] * sz, V[1] + v[1] * sz)
    b = (a[0] + v[0] * sz, a[1] + v[1] * sz)
    return pg([a, b, c], 'none', '#222', 2, False)


def sqpts(P, Q, ref):
    v = sub(Q, P)
    n = (-v[1], v[0])
    m = mid(P, Q)
    if dot(sub(m, ref), n) < 0:
        n = (-n[0], -n[1])
    return [P, Q, add(Q, n), add(P, n)]


def rd(p):
    return [round(p[0], 6), round(p[1], 6)]


def pack(stem, mode, answer, givens, steps, fields=None, choices=None, diagram=None):
    return dict(stem=stem, answer_mode=mode, answer=answer, givens=givens,
                reference_steps=steps, fields=fields, choices=choices, diagram=diagram)


def cons(l1, l2, r):
    return l1 + l2 == r or l1 + r == l2 or l2 + r == l1


# ---------- 23_b01 ----------
def b01(rng):
    pairs=rng.sample([(a,b) for a in range(3,10) for b in range(a+1,12)],4)
    labels='ABCD';opts=[];svgs=[];values=[]
    for i,(a,b) in enumerate(pairs):
        C,B,A=(0,0),(-a,0),(0,b)
        areas=[a*a,b*b,a*a+b*b]
        unknown=rng.randrange(3)
        values.append((areas[unknown],unknown))
        g=cen([A,B,C]); squares=[sqpts(C,B,g),sqpts(C,A,g),sqpts(B,A,g)]
        tf,W,H,_=fit([C,B,A]+squares[0]+squares[1]+squares[2],300,30,44)
        items=[tx(14,24,labels[i],'start',26,'#111',True)]
        for j,sq in enumerate(squares):
            ps=[tf(p) for p in sq]; cc=cen(ps)
            items.extend([pg(ps,'#fff3c4'),tx(cc[0],cc[1],labels[i] if j==unknown else str(areas[j]))])
        items.extend([pg([tf(C),tf(B),tf(A)],'#fff'),rmark(tf(C),tf(B),tf(A),14)])
        svgs.append(doc(W,H,items))
        opts.append({'label':labels[i],'legs':[a,b],'missing_index':unknown,'known_areas':[None if j==unknown else v for j,v in enumerate(areas)]})
    unique=[i for i,(v,_) in enumerate(values) if sum(w==v for w,_ in values)==1]
    if not unique:return b01(rng)
    ci=rng.choice(unique); target=values[ci][0]
    stem="四個直角三角形的三邊外各作一個正方形，圖中數字為面積。A、B、C、D 所代表的面積，哪一個等於 %d 平方公分？"%target
    steps=["依畢氏定理，斜邊上正方形面積等於兩股上正方形面積的和。"]+["%s 的面積為 %d。"%(labels[i],v) for i,(v,_) in enumerate(values)]
    return pack(stem,'single_choice',labels[ci],{'target_area':target,'options':opts},steps,None,[{'label':l,'text':l} for l in labels],svgs)

# ---------- 23_b02 ----------
def b02(rng):
    a,b=rng.sample(range(3,10),2); c=math.sqrt(a*a+b*b)
    corners=[(0,0),(c,0),(c,c),(0,c)]
    def rot(p):
        return (c-p[1],p[0])
    H0=(a*a/c,a*b/c); inner=[H0]
    for _ in range(3):inner.append(rot(inner[-1]))
    tf,W,H,_=fit(corners,300,55)
    tris=[[corners[i],corners[(i+1)%4],inner[i]] for i in range(4)]
    items=[pg([tf(v) for v in corners],'#fff3c4')]
    for tri in tris:items.append(pg([tf(v) for v in tri],'#bbdefb'))
    items.append(pg([tf(v) for v in inner],'#c8e6c9'))
    t=tris[0];centr=cen([tf(v) for v in t]);items.append(rmark(tf(t[2]),tf(t[0]),tf(t[1]),13))
    for v,n in ((t[0],a),(t[1],b)):
        q=side_lab(tf(v),tf(t[2]),centr,22);items.append(tx(q[0],q[1],str(n)))
    stem="如圖，四個全等的直角三角形與中央小正方形拼成大正方形。直角三角形兩股長分別為 %d、%d 公分，求大正方形面積（平方公分）。"%(a,b)
    steps=["大正方形每一邊是直角三角形的斜邊。","依畢氏定理，大正方形面積為 %d²+%d²=%d。"%(a,b,a*a+b*b)]
    return pack(stem,'number',str(a*a+b*b),{'leg_a':a,'leg_b':b,'outer_is_hypotenuse':True,'big_square':corners,'inner_square':inner,'triangles':tris},steps,None,None,[doc(W,H,items)])

# ---------- 23_b03a ----------
def b03a(rng):
    p, q, r = [rng.randint(3, 8) for _ in range(3)]
    L = math.hypot(p, q)
    B, C, A = (0, 0), (q, 0), (0, p)
    D = (q + r * p / L, r * q / L)
    tf, W, H, s = fit([A, B, C, D], 300, 52)
    a, b, c, d = [tf(t) for t in (A, B, C, D)]
    g = cen([a, b, c, d])
    items = [pg([a, b, c], '#bbdefb'), pg([a, c, d], '#c8e6c9'), pg([a, b, c, d], 'none'), ln(a, c)]
    items.append(rmark(b, a, c, 14))
    items.append(rmark(c, a, d, 14))
    for P1, Q1, t in ((a, b, p), (b, c, q), (c, d, r)):
        lb = side_lab(P1, Q1, g, 26)
        items.append(tx(lb[0], lb[1], str(t)))
    lb = side_lab(a, d, g, 26)
    items.append(tx(lb[0], lb[1], "y", 'middle', 22, '#c62828', True))
    lb = side_lab(a, c, d, 22)
    items.append(tx(lb[0], lb[1], "x", 'middle', 22, '#c62828', True))
    for V, t in ((a, 'A'), (b, 'B'), (c, 'C'), (d, 'D')):
        vl = vert_lab(V, g, 24)
        items.append(tx(vl[0], vl[1], t, 'middle', 22, '#1a237e', True))
    n1_, n2_ = p * p + q * q, p * p + q * q + r * r
    stem = "如圖，四邊形 ABCD 中，∠B＝90°，∠ACD＝90°，AB＝%d，BC＝%d，CD＝%d（單位：公分）。設 AC＝x，AD＝y，求 x 與 y。" % (p, q, r)
    steps = ["△ABC 中 ∠B＝90°，x²＝AB²＋BC²＝%d²＋%d²＝%d，所以 x＝%s。" % (p, q, n1_, st(n1_)),
             "△ACD 中 ∠ACD＝90°，y²＝AC²＋CD²＝%d＋%d＝%d，所以 y＝%s。" % (n1_, r * r, n2_, st(n2_))]
    fields = [{'key': 'x', 'label': 'x（AC）的長度', 'mode': 'expression'},
              {'key': 'y', 'label': 'y（AD）的長度', 'mode': 'expression'}]
    givens = {'AB': p, 'BC': q, 'CD': r, 'unit': '公分', 'right_angles': ['B (ABC)', 'C (ACD)'],
              'shared_side': 'AC',
              'coordinates': {'A': rd(A), 'B': rd(B), 'C': rd(C), 'D': rd(D)}}
    return pack(stem, 'multi_field', {'x': sa(n1_), 'y': sa(n2_)}, givens, steps, fields, None, [doc(W, H, items)])


# ---------- 23_b03b ----------
def b03b(rng):
    while True:
        p, q, r = rng.randint(3, 8), rng.randint(3, 8), rng.randint(2, 8)
        if r * r < p * p + q * q:
            break
    L = math.hypot(p, q)
    A, B, D = (0, 0), (p, 0), (0, q)
    u = (-p / L, q / L)
    nn = (q / L, p / L)
    s2 = p * p + q * q - r * r
    sl = math.sqrt(s2)
    t = s2 / L
    h = sl * r / L
    C = (B[0] + u[0] * t + nn[0] * h, B[1] + u[1] * t + nn[1] * h)
    tf, W, H, s = fit([A, B, C, D], 300, 52)
    a, b, c, d = [tf(z) for z in (A, B, C, D)]
    g = cen([a, b, c, d])
    items = [pg([a, b, d], '#bbdefb'), pg([b, c, d], '#c8e6c9'), pg([a, b, c, d], 'none'), ln(b, d)]
    items.append(rmark(a, b, d, 14))
    items.append(rmark(c, b, d, 14))
    for P1, Q1, tv in ((a, b, p), (a, d, q), (c, d, r)):
        lb = side_lab(P1, Q1, g, 26)
        items.append(tx(lb[0], lb[1], str(tv)))
    lb = side_lab(b, c, g, 26)
    items.append(tx(lb[0], lb[1], "y", 'middle', 22, '#c62828', True))
    lb = side_lab(b, d, c, 22)
    items.append(tx(lb[0], lb[1], "x", 'middle', 22, '#c62828', True))
    for V, tt in ((a, 'A'), (b, 'B'), (c, 'C'), (d, 'D')):
        vl = vert_lab(V, g, 24)
        items.append(tx(vl[0], vl[1], tt, 'middle', 22, '#1a237e', True))
    n1_ = p * p + q * q
    stem = "如圖，四邊形 ABCD 中，∠A＝90°，∠C＝90°，AB＝%d，AD＝%d，CD＝%d（單位：公分）。設 BD＝x，BC＝y，求 x 與 y。" % (p, q, r)
    steps = ["△ABD 中 ∠A＝90°，x²＝AB²＋AD²＝%d²＋%d²＝%d，所以 x＝BD＝%s。" % (p, q, n1_, st(n1_)),
             "BD 也是 △BCD 的斜邊（∠C＝90°），所以 y²＝BD²－CD²＝%d－%d＝%d。" % (n1_, r * r, s2),
             "y＝BC＝%s。" % st(s2)]
    fields = [{'key': 'x', 'label': 'x（BD）的長度', 'mode': 'expression'},
              {'key': 'y', 'label': 'y（BC）的長度', 'mode': 'expression'}]
    givens = {'AB': p, 'AD': q, 'CD': r, 'unit': '公分', 'right_angles': ['A (BAD)', 'C (BCD)'],
              'shared_side': 'BD',
              'coordinates': {'A': rd(A), 'B': rd(B), 'C': rd(C), 'D': rd(D)}}
    return pack(stem, 'multi_field', {'x': sa(n1_), 'y': sa(s2)}, givens, steps, fields, None, [doc(W, H, items)])


# ---------- 23_b04 ----------
def b04(rng):
    a,b=rng.sample(range(3,13),2); n=a*a+b*b;c=math.sqrt(n)
    A,B,C=(0,0),(c,0),(a*a/c,a*b/c); H0=(C[0],0)
    tf,W,H,_=fit([A,B,C,H0],320,55)
    items=[pg([tf(v) for v in (A,B,C)],'#e3f2fd'),ln(tf(C),tf(H0),'#b71c1c',3),rmark(tf(C),tf(A),tf(B),14)]
    for label,pt in [('A',A),('B',B),('C',C),('H',H0)]:
        q=tf(pt);items.append(tx(q[0],q[1]-13 if label=='C' else q[1]+23,label))
    for v,k in ((A,a),(B,b)):
        q=side_lab(tf(v),tf(C),cen([tf(A),tf(B),tf(C)]),18);items.append(tx(q[0],q[1],str(k)))
    ans=rs(Fraction(a*b,n),n)
    stem="直角三角形 ABC 的直角在 C，兩股 AC=%d、BC=%d 公分。把斜邊 AB 平放地面，如圖，求 C 點到地面的距離 CH（公分）。"%(a,b)
    steps=["斜邊 AB=√(%d²+%d²)。"%(a,b),"三角形面積可用兩股或斜邊與高計算，因此 CH=AC×BC÷AB。"]
    return pack(stem,'expression',ans,{'AC':a,'BC':b,'right_angle_at':'C','coordinates':{'A':A,'B':B,'C':C,'H':H0}},steps,None,None,[doc(W,H,items)])

# ---------- 23_b05 ----------
def b05(rng):
    a = rng.randint(3, 14)
    B, C = (60, 290), (340, 290)
    A = (200, 290 - 140 * math.sqrt(3))
    M = (200, 290)
    items = [pg([A, B, C], '#e3f2fd'), ln(A, M, '#c62828', 3, '8,6'), rmark(M, C, A, 16)]
    for P1, Q1 in ((B, A), (A, C), (B, C)):
        m = mid(P1, Q1)
        d = unit(sub(Q1, P1))
        n = (-d[1], d[0])
        items.append(ln((m[0] - n[0] * 9, m[1] - n[1] * 9), (m[0] + n[0] * 9, m[1] + n[1] * 9), '#222', 3))
    items.append(tx(200, 322, str(a)))
    items.append(tx(214, 168, "h", 'start', 22, '#c62828', True))
    items.append(tx(268, 246, "S", 'middle', 22, '#c62828', True))
    items.append(tx(200, 24, "A", 'middle', 22, '#1a237e', True))
    items.append(tx(40, 312, "B", 'middle', 22, '#1a237e', True))
    items.append(tx(360, 312, "C", 'middle', 22, '#1a237e', True))
    h_ans = rs(Fraction(a, 2), 3)
    s_ans = rs(Fraction(a * a, 4), 3)
    stem = "如圖，正三角形 ABC 的邊長為 %d 公分，h 為 BC 邊上的高，S 為三角形面積。請以最簡根式求 h（公分）與 S（平方公分）。" % a
    steps = ["正三角形的高會平分底邊，所以直角三角形的一股是 %s、斜邊是 %d。" % (fs(Fraction(a, 2)), a),
             "h²＝%d²－(%s)²＝%s，h＝%s。" % (a, fs(Fraction(a, 2)), fs(Fraction(3 * a * a, 4)), rt(Fraction(a, 2), 3)),
             "S＝(1/2)×%d×h＝%s。" % (a, rt(Fraction(a * a, 4), 3))]
    fields = [{'key': 'height', 'label': '高 h', 'mode': 'simplest_radical'},
              {'key': 'area', 'label': '面積 S', 'mode': 'simplest_radical'}]
    givens = {'side': a, 'unit': '公分', 'equilateral': True,
              'coordinates_px': {'A': rd(A), 'B': list(B), 'C': list(C), 'M': list(M)}}
    return pack(stem, 'multi_field', {'height': h_ans, 'area': s_ans}, givens, steps, fields, None, [doc(400, 350, items)])


# ---------- 23_b06 ----------
def b06(rng):
    while True:
        L = rng.randint(16, 40)
        d = rng.randint(L + 3, L + 16)
        w2 = d * d - L * L
        if 0 < w2 < L * L:
            break
    stem = "某長方形螢幕的對角線長 %d 公分，長邊 %d 公分。求短邊的長度（公分）。" % (d, L)
    steps = ["長方形的長邊、短邊與對角線形成直角三角形，對角線是斜邊。",
             "短邊²＝%d²－%d²＝%d。" % (d, L, w2), "短邊＝%s 公分。" % st(w2)]
    return pack(stem, 'expression', sa(w2), {'diagonal': d, 'long_side': L, 'unit': '公分'}, steps)


# ---------- 23_b07 ----------
def b07(rng):
    while True:
        l = rng.randint(8, 15)
        d1 = rng.randint(3, l - 4)
        m = rng.randint(1, 3)
        d2 = d1 + m
        if d2 <= l - 1:
            break
    n1_, n2_ = l * l - d1 * d1, l * l - d2 * d2
    h1, h2 = math.sqrt(n1_), math.sqrt(n2_)
    E = (d2 + 3.5, 0)
    tf, W, H, s = fit([(0, 0), (0, h1), E], 300, 55)
    o = tf((0, 0))
    items = [ln(o, tf(E), '#555', 4), ln(o, tf((0, h1)), '#555', 6),
             ln(tf((0, h2)), tf((0, h1)), '#ef6c00', 10),
             ln(tf((d1, 0)), tf((0, h1)), '#1565c0', 4), ln(tf((d2, 0)), tf((0, h2)), '#c62828', 4)]
    p = tf((d1 / 2.0, 0))
    items.append(tx(p[0], p[1] + 28, str(d1)))
    p = tf((d1 + m / 2.0, 0))
    items.append(tx(p[0], p[1] + 28, str(m)))
    q = tf((0, (h1 + h2) / 2.0))
    items.append(tx(q[0] - 26, q[1], "?", 'middle', 24, '#ef6c00', True))
    lb = side_lab(tf((d2, 0)), tf((0, h2)), tf((0, h2 / 2.0)), 26)
    items.append(tx(lb[0], lb[1], "梯長 %d" % l, 'start'))
    stem = "一支長 %d 公尺的梯子斜靠在垂直的牆上，梯腳離牆 %d 公尺。梯腳再向外移 %d 公尺（梯長不變，仍靠著牆），梯子頂端沿牆向下滑了多少公尺？" % (l, d1, m)
    steps = ["原本梯子頂端高度：√(%d²－%d²)＝√%d＝%s。" % (l, d1, n1_, st(n1_)),
             "梯腳離牆 %d 公尺時，高度：√(%d²－%d²)＝√%d＝%s。" % (d2, l, d2, n2_, st(n2_)),
             "下滑距離＝%s。" % diff_expr(n1_, n2_, True)]
    givens = {'ladder_length': l, 'initial_foot_distance': d1, 'foot_move_out': m, 'unit': '公尺',
              'wall_ground_right_angle': True}
    return pack(stem, 'expression', diff_expr(n1_, n2_), givens, steps, None, None, [doc(W, H, items)])


# ---------- 23_b08 ----------
def b08(rng):
    while True:
        x1, x2, y1, y2 = [rng.randint(0, 12) for _ in range(4)]
        dx, dy = abs(x2 - x1), abs(y2 - y1)
        if dx >= 2 and dy >= 2:
            break
    n = dx * dx + dy * dy
    stem = "以學校為原點，向東為 x 軸、向北為 y 軸（單位：公尺）。小明在 A(%d, %d)，小華在 B(%d, %d)，求兩人的直線距離。" % (x1, y1, x2, y2)
    steps = ["東西方向相差 %d 公尺，南北方向相差 %d 公尺。" % (dx, dy),
             "距離²＝%d²＋%d²＝%d。" % (dx, dy, n), "距離＝%s 公尺。" % st(n)]
    return pack(stem, 'expression', sa(n), {'A': [x1, y1], 'B': [x2, y2], 'unit': '公尺'}, steps)


# ---------- 23_m01 ----------
def semi(P, Q, ref, n=48):
    M = mid(P, Q)
    r = math.hypot(*sub(Q, P)) / 2.0
    u = unit(sub(P, M))
    v = (-u[1], u[0])
    if dot(sub(M, ref), v) < 0:
        v = (-v[0], -v[1])
    pts = []
    for i in range(n + 1):
        t = math.pi * i / n
        pts.append((M[0] + r * (math.cos(t) * u[0] + math.sin(t) * v[0]),
                    M[1] + r * (math.cos(t) * u[1] + math.sin(t) * v[1])))
    return pts, M, v, r


def m01(rng):
    a, b = rng.sample([6, 8, 10, 12], 2)
    C, B, A = (0, 0), (a, 0), (0, b)
    g = cen([A, B, C])
    sb, Mb, vb, rb = semi(C, B, g)
    sa_, Ma, va, ra = semi(C, A, g)
    sh, Mh, vh, rh = semi(B, A, C)
    tf, W, H, s = fit([C, B, A] + sb + sa_ + sh, 330, 45)
    kb, ka, kh = Fraction(a * a, 8), Fraction(b * b, 8), Fraction(a * a + b * b, 8)
    items = [pg([tf(p) for p in sb], '#bbdefb'), pg([tf(p) for p in sa_], '#c8e6c9'),
             pg([tf(p) for p in sh], '#ffe0b2'), pg([tf(C), tf(B), tf(A)], '#ffffff'),
             rmark(tf(C), tf(B), tf(A), 14)]
    for M_, v_, r_, txt in ((Mb, vb, rb, pi_txt(kb)), (Ma, va, ra, pi_txt(ka)), (Mh, vh, rh, "?")):
        p = tf((M_[0] + v_[0] * r_ * 0.45, M_[1] + v_[1] * r_ * 0.45))
        items.append(tx(p[0], p[1], txt))
    gp = cen([tf(C), tf(B), tf(A)])
    for V, tt in ((tf(A), 'A'), (tf(B), 'B'), (tf(C), 'C')):
        vl = vert_lab(V, gp, 24)
        items.append(tx(vl[0], vl[1], tt, 'middle', 22, '#1a237e', True))
    stem = ("直角三角形 ABC 中，∠C＝90°。分別以 AC、BC、AB 為直徑，在三角形外側各作一個半圓。以 AC 為直徑的半圓面積是 %s，"
            "以 BC 為直徑的半圓面積是 %s（單位：平方公分）。求以 AB 為直徑的半圓面積。" % (pi_txt(ka), pi_txt(kb)))
    steps = ["直徑為 d 的半圓面積＝(1/2)π(d/2)²＝πd²/8，與 d² 成正比。",
             "AC²＋BC²＝AB²，所以三個半圓面積也有同樣關係：AB 上的半圓面積＝AC 上的＋BC 上的。",
             "面積＝%s＋%s＝%s。" % (pi_txt(ka), pi_txt(kb), pi_txt(kh))]
    givens = {'area_on_AC': pi_str(ka), 'area_on_BC': pi_str(kb), 'unit': '平方公分', 'right_angle_at': 'C',
              'semicircles_outward': True, 'coordinates': {'C': rd(C), 'B': rd(B), 'A': rd(A)}}
    return pack(stem, 'expression', pi_str(kh), givens, steps, None, None, [doc(W, H, items)])


# ---------- 23_m02 ----------
def m02(rng):
    while True:
        v1, v2 = rng.randint(2, 9), rng.randint(2, 9)
        t1, t2 = rng.randint(2, 8), rng.randint(2, 8)
        if v1 != v2 and t1 != t2:
            break
    d1, d2 = v1 * t1, v2 * t2
    n = d1 * d1 + d2 * d2
    dirs = rng.choice([('東', '北'), ('東', '南'), ('西', '北'), ('西', '南')])
    stem = ("甲、乙兩人同時從同一地點出發。甲向%s以每秒 %d 公尺的速度走了 %d 秒後停下；乙向%s以每秒 %d 公尺的速度走了 %d 秒後停下。兩人最後相距多少公尺？"
            % (dirs[0], v1, t1, dirs[1], v2, t2))
    steps = ["甲走了 %d×%d＝%d 公尺，乙走了 %d×%d＝%d 公尺。" % (v1, t1, d1, v2, t2, d2),
             "兩人的行進方向互相垂直，距離²＝%d²＋%d²＝%d。" % (d1, d2, n), "距離＝%s 公尺。" % st(n)]
    givens = {'speed_1': v1, 'time_1': t1, 'dir_1': dirs[0], 'speed_2': v2, 'time_2': t2, 'dir_2': dirs[1],
              'speed_unit': '公尺/秒', 'time_unit': '秒'}
    return pack(stem, 'expression', sa(n), givens, steps)


# ---------- ch2_c08 ----------
def c08(rng):
    typ = rng.choice(['general', 'triple', 'true1', 'true2'])
    giv = {'type': typ}
    steps = []
    if typ == 'general':
        stmt = "任何三角形的最長邊的平方，一定等於另外兩邊的平方和。"
        truth = False
        steps = ["畢氏定理只適用於直角三角形。", "反例：三邊 4、5、6 的三角形，4²＋5²＝41，但 6²＝36，不相等。", "所以這個敘述錯誤。"]
    elif typ == 'triple':
        a, b, c = rng.choice([(3, 4, 5), (5, 12, 13), (6, 8, 10), (8, 15, 17),
                              (4, 5, 6), (5, 6, 7), (6, 7, 8), (7, 9, 10), (5, 7, 9)])
        stmt = "某三角形的三邊長為 %d、%d、%d（%d 為最長邊），則 %d²＋%d²＝%d² 成立。" % (a, b, c, c, a, b, c)
        truth = a * a + b * b == c * c
        giv.update({'sides': [a, b, c]})
        steps = ["%d²＋%d²＝%d，%d²＝%d。" % (a, b, a * a + b * b, c, c * c),
                 "兩者%s，所以這個敘述%s。" % ("相等" if truth else "不相等", "正確" if truth else "錯誤")]
    elif typ == 'true1':
        stmt = "畢氏定理只適用於直角三角形，不能直接用在任意三角形上。"
        truth = True
        steps = ["畢氏定理的前提是三角形有一個直角。", "非直角三角形的三邊不滿足 a²＋b²＝c²，所以這個敘述正確。"]
    else:
        stmt = "如果三角形不是直角三角形，那麼兩條較短邊的平方和不會等於最長邊的平方。"
        truth = True
        steps = ["若兩短邊平方和等於最長邊平方，由畢氏定理的逆定理，這個三角形就是直角三角形。",
                 "所以非直角三角形不會有這個等式，敘述正確。"]
    stem = "判斷下列敘述是否正確：" + stmt
    giv['statement'] = stmt
    giv['truth'] = truth
    choices = [{'label': 'A', 'text': '正確'}, {'label': 'B', 'text': '錯誤'}]
    return pack(stem, 'single_choice', 'A' if truth else 'B', giv, steps, None, choices)


# ---------- ch2_u04 ----------
def u04(rng):
    while True:
        a = rng.randint(2, 9)
        b = rng.randint(a + 1, 13)
        if b * b - a * a > 0:
            break
    X, Y = a * a + b * b, b * b - a * a
    texts = ["第三邊長只可能是 %s" % st(X),
             "第三邊長只可能是 %s" % st(Y),
             "第三邊長可能是 %s，也可能是 %s" % (st(X), st(Y)),
             "第三邊長可能是 %s，也可能是 %d" % (st(X), a + b)]
    vals = [[sa(X)], [sa(Y)], [sa(X), sa(Y)], [sa(X), str(a + b)]]
    order = [0, 1, 2, 3]
    rng.shuffle(order)
    L4 = 'ABCD'
    choices, opts, ans = [], [], None
    for i, o in enumerate(order):
        choices.append({'label': L4[i], 'text': texts[o]})
        opts.append({'label': L4[i], 'possible_third_sides': vals[o]})
        if o == 2:
            ans = L4[i]
    stem = "一個直角三角形有兩邊長分別為 %d 與 %d（單位相同）。第三邊長有哪些可能？" % (a, b)
    steps = ["若 %d 與 %d 都是股，第三邊是斜邊：√(%d²＋%d²)＝%s。" % (a, b, a, b, st(X)),
             "若 %d 是斜邊、%d 是股，第三邊是另一股：√(%d²－%d²)＝%s。" % (b, a, b, a, st(Y)),
             "兩種情形都可能，所以第三邊可能是 %s 或 %s。" % (st(X), st(Y))]
    return pack(stem, 'single_choice', ans, {'given_sides': [a, b], 'options': opts}, steps, None, choices)


# ---------- ch2_u05 ----------
def u05(rng):
    W, H = rng.choice([(7, 5), (8, 5), (8, 6), (9, 6)])
    S, T = (0, 0), (W, H)
    with localcontext() as ctx:
        ctx.prec = 50
        while True:
            routes = []
            ok = True
            for _ in range(4):
                k = rng.choice([1, 2, 2, 3])
                wp = [(rng.randint(0, W), rng.randint(0, H)) for _ in range(k)]
                pts = [S] + wp + [T]
                if len(set(pts)) != len(pts):
                    ok = False
                    break
                routes.append(pts)
            if not ok:
                continue
            tot = []
            for pts in routes:
                t = Decimal(0)
                for p, q in zip(pts, pts[1:]):
                    t += Decimal((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2).sqrt()
                tot.append(t)
            srt = sorted(tot)
            if all(srt[i + 1] - srt[i] > Decimal('0.12') for i in range(3)):
                break
        approx = [t.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP) for t in tot]
        totd = [str(t.quantize(Decimal('0.000001'), rounding=ROUND_HALF_UP)) for t in tot]

    def total_expr(pts, text):
        ints, rr = 0, {}
        for p, q in zip(pts, pts[1:]):
            k, r = sqf((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2)
            if r == 1:
                ints += k
            else:
                rr[r] = rr.get(r, 0) + k
        parts = [str(ints)] if ints else []
        for r in sorted(rr):
            parts.append(rt(rr[r], r) if text else rs(rr[r], r))
        return ("＋" if text else "+").join(parts)

    cell = 36
    colors = ['#1565c0', '#c62828', '#2e7d32', '#6a1b9a']
    L4 = 'ABCD'
    svgs, opts, steps = [], [], []
    top = 72
    Wp, Hp = 40 + W * cell + 40, top + H * cell + 40

    def px(p):
        return (40 + p[0] * cell, top + (H - p[1]) * cell)

    for i, pts in enumerate(routes):
        items = [ln((14, 28), (54, 28), colors[i], 6), tx(64, 28, "路線 %s" % L4[i], 'start', 24, '#111', True)]
        for x in range(W + 1):
            items.append(ln(px((x, 0)), px((x, H)), '#cfd8dc', 1))
        for y in range(H + 1):
            items.append(ln(px((0, y)), px((W, y)), '#cfd8dc', 1))
        items.append(pg([px(p) for p in pts], 'none', colors[i], 5, False))
        for p in pts[1:-1]:
            items.append(circ(px(p), 5, colors[i]))
        items.append(circ(px(S), 8, '#111'))
        items.append(circ(px(T), 8, '#111'))
        sp, tp = px(S), px(T)
        items.append(tx(sp[0] - 18, sp[1] + 22, "M", 'middle', 22, '#111', True))
        items.append(tx(tp[0] + 18, tp[1] - 22, "N", 'middle', 22, '#111', True))
        svgs.append(doc(Wp, Hp, items))
        segs = []
        for p, q in zip(pts, pts[1:]):
            n = (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
            segs.append({'from': list(p), 'to': list(q), 'dx': q[0] - p[0], 'dy': q[1] - p[1],
                         'length_exact': sa(n)})
        opts.append({'label': L4[i], 'waypoints': [list(p) for p in pts], 'segments': segs,
                     'total_exact': total_expr(pts, False), 'total_decimal': totd[i]})
        seglen = "、".join(st((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) for p, q in zip(pts, pts[1:]))
        steps.append("路線 %s：各段長 %s，總長＝%s ≈ %s。" % (L4[i], seglen, total_expr(pts, True), approx[i]))
    best = min(range(4), key=lambda i: tot[i])
    steps.append("比較四條路線的總長，最短的是路線 %s。" % L4[best])
    stem = "方格紙每一小格的邊長是 1 單位。下面四張圖都是從 M 到 N 的折線路線，折點都在格子點上。哪一條路線最短？"
    choices = [{'label': L4[i], 'text': "路線 %s" % L4[i]} for i in range(4)]
    givens = {'grid': {'width': W, 'height': H, 'unit': 1}, 'M': list(S), 'N': list(T), 'routes': opts}
    return pack(stem, 'single_choice', L4[best], givens, steps, None, choices, svgs)


# ---------- ch2_k05 ----------
def k05(rng):
    a, b, c = rng.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (12, 16, 20)])
    if rng.random() < 0.5:
        a, b = b, a
    C, B, A = (0, 0), (a, 0), (0, b)
    g = cen([A, B, C])

    def eqap(P, Q, ref):
        v = sub(Q, P)
        n = unit((-v[1], v[0]))
        m = mid(P, Q)
        if dot(sub(m, ref), n) < 0:
            n = (-n[0], -n[1])
        return add(m, mul(n, math.sqrt(3) / 2.0 * math.hypot(*v)))

    e1, e2 = eqap(C, B, g), eqap(C, A, g)
    sq = sqpts(B, A, C)
    e3 = eqap(B, A, C)
    tf, W, H, s = fit([C, B, A, e1, e2, e3] + sq, 300, 40)
    shade = '#90caf9'
    spx = [tf(p) for p in sq]
    items = [pg(spx, shade), pg([tf(B), tf(A), tf(e3)], '#ffffff'),
             pg([tf(C), tf(B), tf(A)], '#ffffff'),
             pg([tf(C), tf(B), tf(e1)], shade), pg([tf(C), tf(A), tf(e2)], shade),
             rmark(tf(C), tf(B), tf(A), 14)]
    lb = side_lab(tf(B), tf(A), cen(spx), 22)
    items.append(tx(lb[0], lb[1], str(c)))
    stem = ("如圖，直角三角形的斜邊長為 %d 公分。在兩股外側各作一個正三角形，在斜邊外側作一個正方形，"
            "並在正方形內以斜邊為底邊再作一個正三角形。淡藍色區域包括兩個股上的正三角形，以及正方形扣掉內部正三角形後剩下的部分。"
            "求淡藍色區域的總面積（平方公分）。" % c)
    steps = ["設兩股為 a、b，斜邊為 c。邊長為 x 的正三角形面積是 (√3/4)x²。",
             "兩個股上的正三角形面積和＝(√3/4)(a²＋b²)＝(√3/4)c²（畢氏定理）。",
             "正方形內的正三角形面積也是 (√3/4)c²，所以正方形扣掉它後的面積是 c²－(√3/4)c²。",
             "淡藍色總面積＝(√3/4)c²＋c²－(√3/4)c²＝c²＝%d²＝%d。" % (c, c * c)]
    givens = {'hypotenuse': c, 'unit': '公分',
              'vertices': {'C': list(C), 'B': list(B), 'A': list(A)},
              'leg_triangle_apexes': {'on_CB': rd(e1), 'on_CA': rd(e2)},
              'square_on_hypotenuse': [rd(p) for p in sq], 'inner_triangle_apex': rd(e3),
              'right_angle_at': 'C', 'shaded': ['leg triangle on CB', 'leg triangle on CA', 'square minus inner triangle']}
    return pack(stem, 'number', str(c * c), givens, steps, None, None, [doc(W, H, items)])


# ---------- ch2_l01 ----------
def l01(rng):
    v=rng.choice(['0.5','1.5','2.5','0.75','3.2','12','4.8','0.36','6.4'])
    ans=Fraction(Decimal(v))*1000
    stem="一個容器容量為 %s 公升，已知 1 公升等於 1000 立方公分，求這個容器容量是多少立方公分？"%v
    steps=["1 公升=1000 立方公分。","%s×1000=%s。"%(v,fs(ans))]
    return pack(stem,'number',fs(ans),{'liters':v,'conversion':'1 L = 1000 cm^3'},steps)

def l02(rng):
    while True:
        A = rng.randint(5, 90)
        if math.isqrt(A) ** 2 == A and rng.random() < 0.7:
            continue
        break
    h = rng.randint(3, 15)
    V = A * h
    stem = "一個底面是正方形的直立柱體，體積是 %d 立方公分，高是 %d 公分。求底面正方形的邊長（公分）。" % (V, h)
    steps = ["底面積＝體積÷高＝%d÷%d＝%d 平方公分。" % (V, h, A), "正方形邊長²＝%d，邊長＝%s 公分。" % (A, st(A))]
    return pack(stem, 'expression', sa(A), {'volume_cm3': V, 'height_cm': h, 'base': 'square'}, steps)


# ---------- ch2_l03 ----------
def l03(rng):
    s = rng.randint(20, 50)
    h = rng.randint(15, 60)
    V = s * s * h
    w = (Decimal(rng.randint(30, 250)) / 10).quantize(Decimal('0.1'))
    yes = rng.random() < 0.5
    Msum = 2 * s + h + rng.choice([0, 1, 2, 5, 8])
    Lmax = max(s, h) + rng.choice([0, 1, 3, 6])
    Wmax = w + rng.choice([Decimal('0'), Decimal('0.5'), Decimal('1'), Decimal('2')])
    if not yes:
        f = rng.choice(['sum', 'side', 'weight'])
        if f == 'sum':
            Msum = 2 * s + h - rng.randint(1, 6)
        elif f == 'side':
            Lmax = max(s, h) - rng.randint(1, 4)
        else:
            Wmax = w - rng.choice([Decimal('0.1'), Decimal('0.5'), Decimal('1')])
    c1, c2, c3 = (2 * s + h <= Msum), (max(s, h) <= Lmax), (w <= Wmax)
    truth = c1 and c2 and c3
    stem = ("某快遞公司規定：包裹「長＋寬＋高」不得超過 %d 公分，任何一邊都不得超過 %d 公分，重量不得超過 %s 公斤。"
            "小華的箱子體積是 %d 立方公分，高是 %d 公分，底面是正方形，實測重量 %s 公斤。"
            "「這個箱子同時符合以上三項規定」這個說法正確嗎？" % (Msum, Lmax, Wmax, V, h, w))
    steps = ["底面積＝%d÷%d＝%d，底面邊長＝%d 公分。" % (V, h, s * s, s),
             "長＋寬＋高＝%d＋%d＋%d＝%d 公分，限制 %d 公分：%s。" % (s, s, h, 2 * s + h, Msum, "符合" if c1 else "不符合"),
             "最長邊＝%d 公分，限制 %d 公分：%s。" % (max(s, h), Lmax, "符合" if c2 else "不符合"),
             "重量 %s 公斤，限制 %s 公斤：%s。" % (w, Wmax, "符合" if c3 else "不符合"),
             "所以這個說法%s。" % ("正確" if truth else "錯誤")]
    giv = {'volume_cm3': V, 'height_cm': h, 'base': 'square', 'weight_kg': str(w),
           'max_sum_of_dimensions_cm': Msum, 'max_single_side_cm': Lmax, 'max_weight_kg': str(Wmax)}
    choices = [{'label': 'A', 'text': '正確'}, {'label': 'B', 'text': '錯誤'}]
    return pack(stem, 'single_choice', 'A' if truth else 'B', giv, steps, None, choices)


BUILDERS = {
    '23_b01': b01, '23_b02': b02, '23_b03a': b03a, '23_b03b': b03b, '23_b04': b04,
    '23_b05': b05, '23_b06': b06, '23_b07': b07, '23_b08': b08, '23_m01': m01,
    '23_m02': m02, 'ch2_c08': c08, 'ch2_u04': u04, 'ch2_u05': u05, 'ch2_k05': k05,
    'ch2_l01': l01, 'ch2_l02': l02, 'ch2_l03': l03,
}


def generate(kind, seed):
    if kind not in BUILDERS:
        raise ValueError("unknown kind: %s" % kind)
    rng = random.Random(kind + str(seed))
    d = BUILDERS[kind](rng)
    return dict(kind=kind, seed=seed, stem=d['stem'], answer_mode=d['answer_mode'],
                answer=d['answer'], givens=d['givens'], reference_steps=d['reference_steps'],
                fields=d['fields'], choices=d['choices'], diagram=d['diagram'])