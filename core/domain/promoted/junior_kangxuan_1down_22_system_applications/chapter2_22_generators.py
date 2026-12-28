import random
import zlib
from fractions import Fraction as F
from math import gcd

NZ4 = [-4, -3, -2, -1, 1, 2, 3, 4]


# ---------- helpers ----------
def fs(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def fpt(x, y):
    return f"({fs(x)}, {fs(y)})"


def term(c, v, first):
    c = F(c)
    if c == 0:
        return ''
    m = abs(c)
    body = ('' if m == 1 else fs(m)) + v
    if first:
        return ('-' if c < 0 else '') + body
    return (' - ' if c < 0 else ' + ') + body


def lin(a, b, c):
    t = term(a, 'x', True)
    t = (t + term(b, 'y', False)) if t else term(b, 'y', True)
    return f"{t} = {fs(c)}"


def aff(p, v, q):
    s = term(p, v, True)
    if q > 0:
        s += f" + {fs(q)}"
    elif q < 0:
        s += f" - {fs(-q)}"
    return s


def norm(a, b, c):
    g = gcd(gcd(abs(a), abs(b)), abs(c))
    a, b, c = a // g, b // g, c // g
    if a < 0 or (a == 0 and b < 0):
        a, b, c = -a, -b, -c
    return a, b, c


def lattice(a, b, c, R):
    return [(x, y) for x in range(-R, R + 1) for y in range(-R, R + 1) if a * x + b * y == c]


def ok_line(a, b, c, R):
    p = lattice(a, b, c, R)
    if len(p) < 2:
        return False
    return max(abs(p[-1][0] - p[0][0]), abs(p[-1][1] - p[0][1])) >= 3


def line_val(a, b, c, R):
    return {'a': a, 'b': b, 'c': c,
            'axis_range': {'x_min': -R, 'x_max': R, 'y_min': -R, 'y_max': R}}


def mk(kind, seed, stem, mode, answer, givens, steps, fields=None, choices=None,
       table_data=None, visual_spec=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer,
                givens=givens, reference_steps=steps, fields=fields, choices=choices,
                table_data=table_data, visual_spec=visual_spec)


def nf(key, label):
    return {'key': key, 'label': label, 'mode': 'numeric'}


def sc(kind, seed, stem, texts, ci, givens, steps):
    assert len(set(texts)) == len(texts)
    ch = [{'label': 'ABCD'[i], 'text': t} for i, t in enumerate(texts)]
    g = dict(givens)
    g['choices'] = ch
    return mk(kind, seed, stem, 'single_choice', 'ABCD'[ci], g, steps, choices=ch)


def shuffled_sc(kind, seed, r, stem, correct, wrong, givens, steps):
    texts = [correct] + list(wrong)
    r.shuffle(texts)
    return sc(kind, seed, stem, texts, texts.index(correct), givens, steps)


def yn(kind, seed, stmt, truth, givens, steps):
    ch = [{'label': 'A', 'text': '正確'}, {'label': 'B', 'text': '錯誤'}]
    g = dict(givens)
    g['statement'] = stmt
    g['truth'] = truth
    g['choices'] = ch
    return mk(kind, seed, f"判斷下列敘述是否正確：{stmt}", 'single_choice',
              'A' if truth else 'B', g, steps, choices=ch)


def gen_sys(r, x0, y0):
    while True:
        a1, b1, a2, b2 = [r.choice(NZ4) for _ in range(4)]
        if a1 * b2 - a2 * b1 == 0:
            continue
        return (a1, b1, a1 * x0 + b1 * y0), (a2, b2, a2 * x0 + b2 * y0)


def where(x, y):
    if x == 0 and y == 0:
        return 'origin'
    if x == 0:
        return 'y_axis'
    if y == 0:
        return 'x_axis'
    if x > 0:
        return 'Q1' if y > 0 else 'Q4'
    return 'Q2' if y > 0 else 'Q3'


def touch(p, q, u, v):
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def on(a, b, c):
        return min(a[0], b[0]) <= c[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= c[1] <= max(a[1], b[1])
    d1, d2, d3, d4 = cr(p, q, u), cr(p, q, v), cr(u, v, p), cr(u, v, q)
    if ((d1 > 0 > d2) or (d1 < 0 < d2)) and ((d3 > 0 > d4) or (d3 < 0 < d4)):
        return True
    return ((d1 == 0 and on(p, q, u)) or (d2 == 0 and on(p, q, v)) or
            (d3 == 0 and on(u, v, p)) or (d4 == 0 and on(u, v, q)))


def simple_quad(v):
    return not touch(v[0], v[1], v[2], v[3]) and not touch(v[1], v[2], v[3], v[0])


def shoelace(v):
    s = 0
    for i in range(len(v)):
        x1, y1 = v[i]
        x2, y2 = v[(i + 1) % len(v)]
        s += x1 * y2 - x2 * y1
    return abs(F(s)) / 2


# ---------- 22_b01 ----------
def draw_item(kind, seed, a, b, c, R, extra):
    pts = lattice(a, b, c, R)
    lv = line_val(a, b, c, R)
    stem = f"在坐標平面上畫出方程式 {lin(a, b, c)} 的圖形。"
    steps = [extra,
             f"取兩個格子點，例如 {fpt(*pts[0])} 與 {fpt(*pts[-1])}，代入方程式確認成立。",
             "在坐標平面上標出這兩點，並用直尺通過兩點畫出直線。"]
    g = {'a': a, 'b': b, 'c': c, 'axis_range': lv['axis_range'], 'equation': lin(a, b, c),
         'lattice_points': [list(pts[0]), list(pts[-1])]}
    return mk(kind, seed, stem, 'multi_field', {'line': lv}, g, steps,
              fields=[{'key': 'line', 'label': '畫出此直線', 'mode': 'line_draw'}])


def k_b01a(kind, seed, r):
    while True:
        p, q = r.choice(NZ4), r.choice(NZ4)
        a, b, c = norm(q, -p, 0)
        if ok_line(a, b, c, 6):
            break
    return draw_item(kind, seed, a, b, c, 6, "此直線的常數項為 0，原點 (0, 0) 在直線上。")


def k_b01b(kind, seed, r):
    while True:
        a, b = r.choice(NZ4), r.choice(NZ4)
        c = r.choice([v for v in range(-12, 13) if v != 0])
        a, b, c = norm(a, b, c)
        if c != 0 and ok_line(a, b, c, 6):
            break
    return draw_item(kind, seed, a, b, c, 6, "此直線不通過原點，先找出兩個滿足方程式的格子點。")


def k_b01c(kind, seed, r):
    k = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
    return draw_item(kind, seed, 0, 1, k, 6, f"y = {k} 表示每一點的 y 坐標都是 {k}，是水平線。")


def k_b01d(kind, seed, r):
    k = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
    return draw_item(kind, seed, 1, 0, k, 6, f"x = {k} 表示每一點的 x 坐標都是 {k}，是鉛直線。")


# ---------- 22_b02 ----------
def mc_points(kind, seed, r, horizontal):
    pool = [F(i, 2) for i in range(-10, 11)]
    while True:
        k = F(r.choice([v for v in range(-10, 11) if v != 0]), 2)
        nt = r.choice([3, 4])
        others = sorted(v for v in {-k, k + 1, k - 1, k + F(1, 2), k - F(1, 2), k + 2} if v != k)

        def pt(free, fixed):
            return (free, fixed) if horizontal else (fixed, free)
        pts = [pt(f, k) for f in r.sample(pool, nt)]
        dis = [pt(k, r.choice(others))]
        while len(dis) < 8 - nt:
            dis.append(pt(r.choice(pool), r.choice(others)))
        allp = pts + dis
        if len(set(allp)) == 8:
            break
    r.shuffle(allp)
    idx = 1 if horizontal else 0
    labels = 'ABCDEFGH'
    ch = [{'label': labels[i], 'text': f"{labels[i]}{fpt(*p)}"} for i, p in enumerate(allp)]
    ans = [labels[i] for i, p in enumerate(allp) if p[idx] == k]
    eq = f"y = {fs(k)}" if horizontal else f"x = {fs(k)}"
    stem = f"下列哪些點在直線 {eq} 上？（可複選，請選出所有正確的點）"
    kind_word = "y 坐標" if horizontal else "x 坐標"
    steps = [f"直線 {eq} 上每一點的{kind_word}都等於 {fs(k)}。",
             "逐一檢查各點對應的坐標。", f"符合的點：{'、'.join(ans)}。"]
    g = {'equation': eq, 'k': fs(k), 'orientation': 'horizontal' if horizontal else 'vertical',
         'points': {labels[i]: [fs(p[0]), fs(p[1])] for i, p in enumerate(allp)}, 'choices': ch}
    return mk(kind, seed, stem, 'multi_choice', ans, g, steps, choices=ch)


def k_b02a(kind, seed, r):
    return mc_points(kind, seed, r, True)


def k_b02b(kind, seed, r):
    return mc_points(kind, seed, r, False)


def k_b02c(kind, seed, r):
    while True:
        v = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
        h = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
        pts = [(v, h), (h, v), (-v, h), (v, -h)]
        if h != v and len(set(pts)) == 4:
            break
    correct = f"({v}, {h})"
    wrong = [fpt(*p) for p in pts[1:]]
    wrong = [f"({p[0]}, {p[1]})" for p in pts[1:]]
    stem = f"哪一個點同時在直線 x = {v} 與直線 y = {h} 上？"
    steps = [f"x = {v} 表示點的 x 坐標為 {v}。", f"y = {h} 表示點的 y 坐標為 {h}。",
             f"所以此點為 {correct}。"]
    return shuffled_sc(kind, seed, r, stem, correct, wrong,
                       {'vertical_line': f"x = {v}", 'horizontal_line': f"y = {h}",
                        'point': [v, h]}, steps)


# ---------- 22_b03 ----------
def k_b03(kind, seed, r):
    while True:
        a, b = r.choice(NZ4), r.choice(NZ4)
        c = r.choice([v for v in range(-12, 13) if v != 0])
        y1, x2 = r.choice(NZ4), r.choice(NZ4)
        m, n = F(c - b * y1, a), F(c - a * x2, b)
        if m != 0 and n != 0 and m.denominator <= 2 and n.denominator <= 2 and (m, y1) != (x2, n):
            break
    stem = (f"已知點 P(m, {y1}) 與點 Q({x2}, n) 都在直線 L：{lin(a, b, c)} 上，求 m、n 的值。")
    steps = [f"P 在 L 上，代入 x = m、y = {y1}：{a}m + {b}×({y1}) = {c}。",
             f"解得 m = {fs(m)}。",
             f"Q 在 L 上，代入 x = {x2}、y = n：{a}×({x2}) + {b}n = {c}。",
             f"解得 n = {fs(n)}。"]
    return mk(kind, seed, stem, 'multi_field', {'m': fs(m), 'n': fs(n)},
              {'line': [a, b, c], 'P_y': y1, 'Q_x': x2}, steps,
              fields=[nf('m', 'm 的值'), nf('n', 'n 的值')])


# ---------- 22_b04 ----------
def grid_setup(r):
    rows, cols = r.choice([3, 4]), r.choice([4, 5, 6])
    i0, j0 = r.randrange(rows), r.randrange(cols)
    while True:
        i1, j1 = r.randrange(rows), r.randrange(cols)
        if (i1, j1) != (i0, j0):
            break
    x0, y0 = r.randint(-3, 3), r.randint(-3, 3)

    def num(i, j):
        return i * cols + j + 1

    def xy(i, j):
        return (x0 + (j - j0), y0 - (i - i0))
    td = {'headers': ['列＼欄'] + [f'第{j + 1}欄' for j in range(cols)],
          'rows': [[f'第{i + 1}列'] + [str(num(i, j)) for j in range(cols)] for i in range(rows)]}
    return rows, cols, (i0, j0), (i1, j1), (x0, y0), num, xy, td


def grid_intro(s0, c0):
    return ("教室座位號碼如下表（表中最上方一列最靠近講台，號碼由左至右、由上而下編排）。"
            "相鄰座位的間距為 1 單位，以向右為 x 軸正向、向上為 y 軸正向建立坐標，"
            f"已知 {s0} 號座位的坐標為 {fpt(*c0)}。")


def k_b04a(kind, seed, r):
    rows, cols, p0, p1, c0, num, xy, td = grid_setup(r)
    s0, s1 = num(*p0), num(*p1)
    t = xy(*p1)
    stem = grid_intro(s0, c0) + f"求 {s1} 號座位的坐標。"
    steps = [f"{s0} 號在第 {p0[0] + 1} 列第 {p0[1] + 1} 欄，{s1} 號在第 {p1[0] + 1} 列第 {p1[1] + 1} 欄。",
             f"向右一欄 x 加 1，所以 x = {c0[0]} + ({p1[1] - p0[1]}) = {t[0]}。",
             f"向下一列 y 減 1，所以 y = {c0[1]} - ({p1[0] - p0[0]}) = {t[1]}。"]
    g = {'rows': rows, 'cols': cols, 'numbering': 'row-major from top-left',
         'calibration_seat': s0, 'calibration_coord': list(c0), 'target_seat': s1}
    return mk(kind, seed, stem, 'multi_field', {'x': fs(t[0]), 'y': fs(t[1])}, g, steps,
              fields=[nf('x', f'{s1} 號座位的 x 坐標'), nf('y', f'{s1} 號座位的 y 坐標')],
              table_data=td)


def k_b04b(kind, seed, r):
    rows, cols, p0, p1, c0, num, xy, td = grid_setup(r)
    s0, s1 = num(*p0), num(*p1)
    t = xy(*p1)
    if r.random() < 0.5:
        ans, what = f"y = {t[1]}", "整列"
        step = f"同一列的座位 y 坐標都相同，等於 {t[1]}。"
    else:
        ans, what = f"x = {t[0]}", "整欄"
        step = f"同一欄的座位 x 坐標都相同，等於 {t[0]}。"
    stem = grid_intro(s0, c0) + f"寫出 {s1} 號座位所在那一{what}座位所在直線的方程式。"
    steps = [f"先求 {s1} 號座位的坐標為 {fpt(*t)}。", step, f"所以方程式為 {ans}。"]
    g = {'rows': rows, 'cols': cols, 'calibration_seat': s0, 'calibration_coord': list(c0),
         'target_seat': s1, 'target_coord': list(t), 'span': what}
    return mk(kind, seed, stem, 'multi_field', {'eq': ans}, g, steps,
              fields=[{'key': 'eq', 'label': '方程式', 'mode': 'equation'}], table_data=td)


# ---------- 22_b05 ----------
def rect(r):
    while True:
        x0, y0 = r.randint(-4, 4), r.randint(-4, 4)
        w, h = r.randint(1, 6), r.randint(1, 6)
        if w != h:
            break
    sx, sy = r.choice([-1, 1]), r.choice([-1, 1])
    A = (x0, y0)
    B = (x0 + sx * w, y0)
    C = (x0 + sx * w, y0 + sy * h)
    D = (x0, y0 + sy * h)
    intro = (f"矩形 ABCD 的各邊分別平行於坐標軸，頂點依 A、B、C、D 的順序排列。"
             f"已知 A{fpt(*A)}，AB = {w} 且 B 在 A 的{'右' if sx > 0 else '左'}方，"
             f"AD = {h} 且 D 在 A 的{'上' if sy > 0 else '下'}方。")
    g = {'A': list(A), 'AB': w, 'AD': h, 'B_direction': 'right' if sx > 0 else 'left',
         'D_direction': 'up' if sy > 0 else 'down', 'B': list(B), 'C': list(C), 'D': list(D)}
    return A, B, C, D, sx, sy, w, h, intro, g


def k_b05a(kind, seed, r):
    A, B, C, D, sx, sy, w, h, intro, g = rect(r)
    stem = intro + "求 B、C、D 的坐標。"
    steps = ["AB 為水平邊，B 與 A 的 y 坐標相同，x 坐標改變 AB 的長度。",
             "AD 為鉛直邊，D 與 A 的 x 坐標相同，y 坐標改變 AD 的長度。",
             f"B{fpt(*B)}、D{fpt(*D)}，C 的 x 坐標同 B、y 坐標同 D，C{fpt(*C)}。"]
    ans = {'Bx': fs(B[0]), 'By': fs(B[1]), 'Cx': fs(C[0]), 'Cy': fs(C[1]),
           'Dx': fs(D[0]), 'Dy': fs(D[1])}
    fields = [nf('Bx', 'B 的 x 坐標'), nf('By', 'B 的 y 坐標'), nf('Cx', 'C 的 x 坐標'),
              nf('Cy', 'C 的 y 坐標'), nf('Dx', 'D 的 x 坐標'), nf('Dy', 'D 的 y 坐標')]
    return mk(kind, seed, stem, 'multi_field', ans, g, steps, fields=fields)


def k_b05b(kind, seed, r):
    A, B, C, D, sx, sy, w, h, intro, g = rect(r)
    side = r.choice(['AB', 'BC', 'CD', 'DA'])
    eqs = {'AB': f"y = {A[1]}", 'BC': f"x = {B[0]}", 'CD': f"y = {C[1]}", 'DA': f"x = {A[0]}"}
    ans = eqs[side]
    stem = intro + f"寫出 {side} 邊所在直線的方程式。"
    steps = [f"先求出 {side[0]}、{side[1]} 兩點的坐標。",
             "兩點的 x 坐標相同為鉛直線 x = k；y 坐標相同為水平線 y = k。", f"所以方程式為 {ans}。"]
    g = dict(g)
    g['side'] = side
    return mk(kind, seed, stem, 'multi_field', {'eq': ans}, g, steps,
              fields=[{'key': 'eq', 'label': f'{side} 所在直線的方程式', 'mode': 'equation'}])


def k_b05c(kind, seed, r):
    A, B, C, D, sx, sy, w, h, intro, g = rect(r)
    a = F(sy * h, sx * w)
    b = A[1] - a * A[0]
    stem = intro + "對角線 AC 所在直線的方程式為 y = ax + b，求 a、b 的值。"
    steps = [f"先求 C{fpt(*C)}。", f"斜率 a = ({C[1]} - {A[1]}) ÷ ({C[0]} - {A[0]}) = {fs(a)}。",
             f"代入 A：{A[1]} = {fs(a)}×({A[0]}) + b，得 b = {fs(b)}。"]
    return mk(kind, seed, stem, 'multi_field', {'a': fs(a), 'b': fs(b)}, g, steps,
              fields=[nf('a', 'a 的值'), nf('b', 'b 的值')])


# ---------- 22_b06 ----------
def system_item(kind, seed, l1, l2, x0, y0, R, disp1, disp2):
    stem = (f"在兩個坐標平面上分別畫出下列兩條直線，再求兩直線的交點。"
            f"L1：{disp1}；L2：{disp2}。")
    ans = {'line1': line_val(*l1, R), 'line2': line_val(*l2, R), 'x': fs(x0), 'y': fs(y0)}
    steps = ["各找兩個格子點，在各自的坐標平面上畫出 L1 與 L2。",
             "兩直線的交點同時滿足兩個方程式，解聯立方程式。",
             f"解得 x = {x0}、y = {y0}，交點為 {fpt(x0, y0)}。"]
    g = {'L1': list(l1), 'L2': list(l2), 'axis_range': line_val(*l1, R)['axis_range'],
         'intersection': [x0, y0],
         'lattice_L1': [list(p) for p in (lattice(*l1, R)[0], lattice(*l1, R)[-1])],
         'lattice_L2': [list(p) for p in (lattice(*l2, R)[0], lattice(*l2, R)[-1])]}
    fields = [{'key': 'line1', 'label': '畫出 L1', 'mode': 'line_draw'},
              {'key': 'line2', 'label': '畫出 L2', 'mode': 'line_draw'},
              nf('x', '交點的 x 坐標'), nf('y', '交點的 y 坐標')]
    return mk(kind, seed, stem, 'multi_field', ans, g, steps, fields=fields)


def k_b06a(kind, seed, r):
    while True:
        m = r.choice([-2, -1, 1, 2])
        x0 = r.choice([-3, -2, -1, 1, 2, 3])
        y0 = m * x0
        a, b = r.choice(NZ4), r.choice(NZ4)
        c = a * x0 + b * y0
        if c == 0 or m * b + a == 0:
            continue
        for R in (6, 8):
            if ok_line(m, -1, 0, R) and ok_line(a, b, c, R) and abs(x0) <= R and abs(y0) <= R:
                return system_item(kind, seed, (m, -1, 0), (a, b, c), x0, y0, R,
                                   "y = " + term(m, 'x', True), lin(a, b, c))


def k_b06b(kind, seed, r):
    while True:
        x0, y0 = r.randint(-4, 4), r.randint(-4, 4)
        l1, l2 = gen_sys(r, x0, y0)
        l1, l2 = norm(*l1), norm(*l2)
        if l1[0] * l2[1] - l2[0] * l1[1] == 0:
            continue
        for R in (6, 8):
            if ok_line(*l1, R) and ok_line(*l2, R):
                return system_item(kind, seed, l1, l2, x0, y0, R, lin(*l1), lin(*l2))


# ---------- 22_m01 ----------
def k_m01(kind, seed, r):
    while True:
        x1, y1 = r.randint(-4, 4), r.randint(-4, 4)
        dx, dy = r.choice(NZ4), r.choice(NZ4)
        x2, y2 = x1 + dx, y1 + dy
        s = F(dy, dx)
        p1, p2 = r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, 3, -1, -2])
        q1, q2 = r.randint(-5, 5), r.randint(-5, 5)
        den = p2 - s * p1
        if den == 0:
            continue
        m = (s * (q1 - x1) - (q2 - y1)) / den
        if m.denominator > 2:
            continue
        xc, yc = p1 * m + q1, p2 * m + q2
        assert (yc - y1) * dx == dy * (xc - x1)
        break
    cx, cy = aff(p1, 'm', q1), aff(p2, 'm', q2)
    stem = (f"已知 A{fpt(x1, y1)}、B{fpt(x2, y2)}、C({cx}, {cy}) 三點在同一條直線上，"
            "且此直線不是鉛直線，求 m 的值。")
    steps = [f"AB 的斜率 = ({y2} - {y1}) ÷ ({x2} - {x1}) = {fs(s)}。",
             f"AC 的斜率也要等於 {fs(s)}：({cy} - {y1}) ÷ ({cx} - {x1}) = {fs(s)}。",
             f"解方程式得 m = {fs(m)}。"]
    g = {'A': [x1, y1], 'B': [x2, y2], 'C_x': [p1, q1], 'C_y': [p2, q2], 'slope': fs(s)}
    return mk(kind, seed, stem, 'multi_field', {'value': fs(m)}, g, steps,
              fields=[nf('value', 'm 的值')])


# ---------- unknown-coefficient line pairs ----------
def two_unknown_lines(r):
    while True:
        x0 = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
        y0 = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
        a, b1, a2, b = [r.choice(NZ4) for _ in range(4)]
        c1, c2 = a * x0 + b1 * y0, a2 * x0 + b * y0
        if c1 == 0 or c2 == 0 or a * b - b1 * a2 == 0:
            continue
        return x0, y0, a, b1, a2, b, c1, c2


def unknown_texts(b1, a2, c1, c2):
    l1 = "ax" + term(b1, 'y', False) + f" = {c1}"
    l2 = term(a2, 'x', True) + " + by" + f" = {c2}"
    return l1, l2


def recover_steps(x0, y0, a, b, b1, a2, c1, c2):
    return [f"交點 {fpt(x0, y0)} 在 L1 上：a×({x0}) + ({b1})×({y0}) = {c1}，得 a = {a}。",
            f"交點也在 L2 上：({a2})×({x0}) + b×({y0}) = {c2}，得 b = {b}。"]


def k_m02(kind, seed, r):
    for _ in range(20000):
        x0, y0, a, b1, a2, b, c1, c2 = two_unknown_lines(r)
        X1, X2, Y1, Y2 = F(c1, a), F(c2, a2), F(c1, b1), F(c2, b)
        # The polygon must be bounded by the two actual lines and the axes.
        # Nested right triangles in one quadrant permit a grade-7 area calculation.
        if X1*X2<=0 or Y1*Y2<=0 or (abs(X1)-abs(X2))*(abs(Y1)-abs(Y2))<=0:
            continue
        for order in (0,):
            if order == 0:
                V = [(X1, F(0)), (X2, F(0)), (F(0), Y2), (F(0), Y1)]
                cdesc = ("C 為 L2 與 y 軸的交點，D 為 L1 與 y 軸的交點")
            else:
                V = [(X1, F(0)), (X2, F(0)), (F(0), Y1), (F(0), Y2)]
                cdesc = ("C 為 L1 與 y 軸的交點，D 為 L2 與 y 軸的交點")
            area = shoelace(V)
            if area > 0 and simple_quad(V):
                l1, l2 = unknown_texts(b1, a2, c1, c2)
                stem = (f"直線 L1：{l1}，L2：{l2}（a、b 為常數），兩直線的交點為 {fpt(x0, y0)}。"
                        f"設 A 為 L1 與 x 軸的交點，B 為 L2 與 x 軸的交點，{cdesc}。"
                        "求 a、b 的值，以及依 A、B、C、D 順序連接所成四邊形 ABCD 的面積（平方單位）。")
                steps = recover_steps(x0, y0, a, b, b1, a2, c1, c2) + [
                    f"A{fpt(*V[0])}、B{fpt(*V[1])}、C{fpt(*V[2])}、D{fpt(*V[3])}。",
                    f"兩個由坐標軸和直線形成的直角三角形面積相減，得 {fs(area)}。"]
                g = {'L1': {'a': 'a', 'b': b1, 'c': c1}, 'L2': {'a': a2, 'b': 'b', 'c': c2},
                     'intersection': [x0, y0], 'a': a, 'b': b,
                     'vertices_in_order': {'A': [fs(V[0][0]), fs(V[0][1])], 'B': [fs(V[1][0]), fs(V[1][1])],
                                           'C': [fs(V[2][0]), fs(V[2][1])], 'D': [fs(V[3][0]), fs(V[3][1])]},
                     'area': fs(area)}
                return mk(kind, seed, stem, 'multi_field',
                          {'a': fs(a), 'b': fs(b), 'area': fs(area)}, g, steps,
                          fields=[nf('a', 'a 的值'), nf('b', 'b 的值'), nf('area', '四邊形 ABCD 的面積')])
    raise RuntimeError("no valid m02 instance")


# ---------- yes/no ----------
def k_c04(kind, seed, r):
    items = [("方程式 x = 0 的圖形是 x 軸。", False),
             ("方程式 x = 0 的圖形是 y 軸。", True),
             ("方程式 y = 0 的圖形是 x 軸。", True),
             ("方程式 y = 0 的圖形是 y 軸。", False),
             ("x 軸上每一點的 y 坐標都是 0，所以 x 軸可用方程式 y = 0 表示。", True),
             ("y 軸上每一點的 x 坐標都是 0，所以 y 軸可用方程式 y = 0 表示。", False)]
    s, t = r.choice(items)
    steps = ["x 軸上的點 y 坐標皆為 0，所以 x 軸是 y = 0。",
             "y 軸上的點 x 坐標皆為 0，所以 y 軸是 x = 0。", "據此判斷敘述。"]
    return yn(kind, seed, s, t, {'x_axis': 'y = 0', 'y_axis': 'x = 0'}, steps)


def k_c05(kind, seed, r):
    k = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
    m = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
    items = [(f"直線 x = {k} 與 y 軸平行。", True),
             (f"直線 x = {k} 與 x 軸平行。", False),
             (f"直線 y = {k} 與 x 軸平行。", True),
             (f"直線 y = {k} 與 y 軸平行。", False),
             (f"直線 x = {k} 與直線 y = {m} 互相垂直。", True),
             (f"直線 x = {k} 與直線 y = {m} 互相平行。", False),
             (f"直線 y = {k} 垂直於 y 軸。", True),
             (f"直線 x = {k} 垂直於 y 軸。", False)]
    s, t = r.choice(items)
    steps = ["x = k 是鉛直線，與 y 軸平行、與 x 軸垂直。",
             "y = k 是水平線，與 x 軸平行、與 y 軸垂直。", "鉛直線與水平線互相垂直。"]
    return yn(kind, seed, s, t, {'k': k, 'm': m}, steps)


def k_c06(kind, seed, r):
    x0, y0 = r.randint(-4, 4), r.randint(-4, 4)
    l1, l2 = gen_sys(r, x0, y0)
    truth = r.random() < 0.5
    g1 = gcd(abs(l1[0]), abs(l1[1]))
    if truth:
        P = (x0, y0)
        s = (f"兩直線 L1：{lin(*l1)}、L2：{lin(*l2)} 的交點為 {fpt(*P)}，"
             "所以此交點的坐標是聯立方程式的解。")
    else:
        P = (x0 + l1[1] // g1, y0 - l1[0] // g1)
        s = (f"兩直線 L1：{lin(*l1)}、L2：{lin(*l2)} 的交點為 {fpt(*P)}，"
             "所以此交點的坐標是聯立方程式的解。")
    steps = ["兩直線的交點同時在兩條直線上，所以同時滿足兩個方程式。",
             "把敘述中的點代入兩個方程式檢查是否都成立。",
             f"兩直線實際的交點為 {fpt(x0, y0)}。"]
    return yn(kind, seed, s, truth,
              {'L1': list(l1), 'L2': list(l2), 'true_intersection': [x0, y0], 'claimed_point': list(P)},
              steps)


# ---------- A_B_C_D ----------
def k_u03(kind, seed, r):
    s = r.choice([-3, -2, -1, 1, 2, 3])
    t = r.randint(-5, 5)
    m, p = r.randint(-4, 4), r.randint(-4, 4)
    xB, xD = r.randint(-4, 4), r.randint(-4, 4)
    yA, yC = s * m + t, s * p + t
    n, q = s * xB + t, s * xD + t
    names = ['m', 'n', 'p', 'q']
    trues = [m, n, p, q]
    ci = r.randrange(4)
    texts = []
    for i in range(4):
        v = trues[i]
        if i == ci:
            texts.append(f"{names[i]} = {v}")
        else:
            cands = [c for c in (-v, v + 1, v - 1, 2 * v, v + 2) if c != v]
            texts.append(f"{names[i]} = {r.choice(cands)}")
    line = "y = " + aff(s, 'x', t)
    stem = (f"已知 A({'m'}, {yA})、B({xB}, n)、C(p, {yC})、D({xD}, q) 四點都在直線 {line} 上，"
            "下列哪一個敘述正確？")
    steps = [f"A：{yA} = {s}m + ({t})，得 m = {m}。", f"B：n = {s}×({xB}) + ({t}) = {n}。",
             f"C：{yC} = {s}p + ({t})，得 p = {p}。", f"D：q = {s}×({xD}) + ({t}) = {q}。",
             "對照選項，只有一個敘述與計算結果相符。"]
    g = {'line': line, 'slope': s, 'intercept': t, 'A': ['m', yA], 'B': [xB, 'n'],
         'C': ['p', yC], 'D': [xD, 'q'], 'true_values': {'m': m, 'n': n, 'p': p, 'q': q}}
    return sc(kind, seed, stem, texts, ci, g, steps)


def k_u04(kind, seed, r):
    a, b = r.randint(1, 5), r.randint(1, 5)
    k = r.randint(1, 9)
    forms = [f"{a}x = {b}y", f"{a}x + {k} = {b}y + {k}", f"{b}y - {a}x = 0"]
    correct = r.choice(forms)
    c1 = r.randint(1, 9)
    m = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
    c2 = r.choice([-9, -8, -7, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7, 8, 9])
    a2, b2 = r.randint(1, 5), r.randint(1, 5)
    c3 = r.randint(1, 9)
    wrong = [f"{a}x + {b}y = {c1}", "y = " + aff(m, 'x', c2), f"{a2}x - {b2}y + {c3} = 0"]
    stem = "下列哪一個方程式的圖形通過原點？"
    steps = ["把 x = 0、y = 0 代入各方程式。", "只有等號兩邊都成立的方程式，圖形才通過原點。",
             f"{correct} 整理後常數項為 0，通過原點；其餘選項代入後不成立。"]
    return shuffled_sc(kind, seed, r, stem, correct, wrong, {'correct_equation': correct}, steps)


def k_u05(kind, seed, r):
    nz = [-5, -4, -3, -2, -1, 1, 2, 3, 4, 5]
    x0, y0 = r.choice(nz), r.choice(nz)
    a, b = r.choice(NZ4), r.choice(NZ4)
    c = a * x0 + b * y0
    horiz = r.random() < 0.5
    first = f"y = {y0}" if horiz else f"x = {x0}"
    q = where(x0, y0)
    names = {'Q1': 0, 'Q2': 1, 'Q3': 2, 'Q4': 3}
    texts = ['第一象限', '第二象限', '第三象限', '第四象限']
    stem = f"直線 {first} 與直線 {lin(a, b, c)} 的交點在第幾象限？"
    if horiz:
        steps = [f"代入 y = {y0}：{a}x + {b}×({y0}) = {c}，得 x = {x0}。"]
    else:
        steps = [f"代入 x = {x0}：{a}×({x0}) + {b}y = {c}，得 y = {y0}。"]
    steps.append(f"交點為 {fpt(x0, y0)}，位於{texts[names[q]]}。")
    return sc(kind, seed, stem, texts, names[q],
              {'line1': first, 'line2': [a, b, c], 'intersection': [x0, y0]}, steps)


# ---------- k kinds ----------
QCH = [{'label': '第一象限', 'value': 'Q1'}, {'label': '第二象限', 'value': 'Q2'},
       {'label': '第三象限', 'value': 'Q3'}, {'label': '第四象限', 'value': 'Q4'},
       {'label': '在 x 軸上', 'value': 'x_axis'}, {'label': '在 y 軸上', 'value': 'y_axis'},
       {'label': '原點', 'value': 'origin'}]


def k_k03(kind, seed, r):
    while True:
        x0, y0 = r.randint(-4, 4), r.randint(-4, 4)
        if (x0, y0) != (0, 0):
            break
    l1, l2 = gen_sys(r, x0, y0)
    w = where(x0, y0)
    stem = (f"求直線 L1：{lin(*l1)} 與 L2：{lin(*l2)} 的交點坐標 (x, y)，並選出交點的位置。")
    steps = ["解兩直線的聯立方程式。", f"得 x = {x0}、y = {y0}，交點為 {fpt(x0, y0)}。",
             "x、y 皆不為 0 時看正負決定象限；若有一個為 0，點在坐標軸上，不屬於任何象限。"]
    fields = [nf('x', '交點的 x 坐標'), nf('y', '交點的 y 坐標'),
              {'key': 'where', 'label': '交點的位置', 'mode': 'select', 'choices': QCH}]
    return mk(kind, seed, stem, 'multi_field', {'x': fs(x0), 'y': fs(y0), 'where': w},
              {'L1': list(l1), 'L2': list(l2), 'intersection': [x0, y0]}, steps, fields=fields)


def k_k04(kind, seed, r):
    x0, y0, a, b1, a2, b, c1, c2 = two_unknown_lines(r)
    l1, l2 = unknown_texts(b1, a2, c1, c2)
    stem = (f"直線 L1：{l1} 與直線 L2：{l2} 的交點為 {fpt(x0, y0)}（a、b 為常數），求 a、b 的值。")
    steps = recover_steps(x0, y0, a, b, b1, a2, c1, c2)
    g = {'L1': {'a': 'a', 'b': b1, 'c': c1}, 'L2': {'a': a2, 'b': 'b', 'c': c2},
         'intersection': [x0, y0]}
    return mk(kind, seed, stem, 'multi_field', {'a': fs(a), 'b': fs(b)}, g, steps,
              fields=[nf('a', 'a 的值'), nf('b', 'b 的值')])


def k_k05(kind, seed, r):
    nz = [-5, -4, -3, -2, -1, 1, 2, 3, 4, 5]
    while True:
        x0, y0 = r.choice(nz), r.choice(nz)
        l1, l2 = gen_sys(r, x0, y0)
        useX = r.random() < 0.5
        if useX:
            i1, i2 = F(l1[2], l1[0]), F(l2[2], l2[0])
        else:
            i1, i2 = F(l1[2], l1[1]), F(l2[2], l2[1])
        if i1 != i2:
            break
    base = abs(i1 - i2)
    height = abs(y0) if useX else abs(x0)
    area = base * height / 2
    axis = 'x 軸' if useX else 'y 軸'
    pts = [(i1, F(0)), (i2, F(0)), (F(x0), F(y0))] if useX else [(F(0), i1), (F(0), i2), (F(x0), F(y0))]
    assert shoelace(pts) == area
    stem = (f"直線 L1：{lin(*l1)}、L2：{lin(*l2)} 與 {axis}圍成一個三角形，求此三角形的面積（平方單位）。")
    steps = [f"求兩直線與{axis}的交點：{fpt(*pts[0])}、{fpt(*pts[1])}。",
             f"解聯立方程式得兩直線交點 {fpt(x0, y0)}。",
             f"底 = {fs(base)}（在{axis}上），高 = {fs(height)}。", f"面積 = 1/2 × {fs(base)} × {fs(height)} = {fs(area)}。"]
    g = {'L1': list(l1), 'L2': list(l2), 'axis': 'x' if useX else 'y', 'intersection': [x0, y0],
         'triangle': [[fs(p[0]), fs(p[1])] for p in pts], 'base': fs(base), 'height': fs(height)}
    return mk(kind, seed, stem, 'multi_field', {'value': fs(area)}, g, steps,
              fields=[nf('value', '三角形面積')])


KINDS = {
    '22_b01a': k_b01a, '22_b01b': k_b01b, '22_b01c': k_b01c, '22_b01d': k_b01d,
    '22_b02a': k_b02a, '22_b02b': k_b02b, '22_b02c': k_b02c,
    '22_b03': k_b03, '22_b04a': k_b04a, '22_b04b': k_b04b,
    '22_b05a': k_b05a, '22_b05b': k_b05b, '22_b05c': k_b05c,
    '22_b06a': k_b06a, '22_b06b': k_b06b,
    '22_m01': k_m01, '22_m02': k_m02,
    'ch2_c04': k_c04, 'ch2_c05': k_c05, 'ch2_c06': k_c06,
    'ch2_u03': k_u03, 'ch2_u04': k_u04, 'ch2_u05': k_u05,
    'ch2_k03': k_k03, 'ch2_k04': k_k04, 'ch2_k05': k_k05,
}


def generate(kind, seed):
    if kind not in KINDS:
        raise ValueError(f"unknown kind: {kind}")
    r = random.Random(zlib.crc32(kind.encode('utf-8')) * 1000003 + int(seed))
    return KINDS[kind](kind, seed, r)
