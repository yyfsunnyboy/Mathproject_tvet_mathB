import random
import math
from fractions import Fraction as Fr

# ---------------------------------------------------------------- basics
def fs(q):
    q = Fr(q)
    return str(q.numerator) if q.denominator == 1 else "%d/%d" % (q.numerator, q.denominator)

def nz(q):
    q = Fr(q)
    if q.denominator == 1:
        return str(q.numerator)
    t = q.denominator
    for p in (2, 5):
        while t % p == 0:
            t //= p
    if t != 1:
        return fs(q)
    k = 1
    while (10 ** k) % q.denominator:
        k += 1
    v = int(abs(q) * 10 ** k)
    s = str(v).rjust(k + 1, "0")
    return ("-" if q < 0 else "") + s[:-k] + "." + s[-k:]

def pt(x, y):
    return "(%s, %s)" % (nz(x), nz(y))

def par(q):
    return "(%s)" % nz(q) if Fr(q) < 0 else nz(q)

def lin_expr(a, b):
    a, b = Fr(a), Fr(b)
    s = ""
    if a != 0:
        if a == 1:
            s = "x"
        elif a == -1:
            s = "-x"
        elif a.denominator == 1:
            s = "%s*x" % fs(a)
        else:
            s = "(%s)*x" % fs(a)
    if b != 0 or not s:
        if s:
            s += ("+" if b > 0 else "-") + fs(abs(b))
        else:
            s = fs(b)
    return s

def dco(a):
    a = Fr(a)
    if a == 1:
        return ""
    if a == -1:
        return "-"
    return fs(a) if a.denominator == 1 else "(%s)" % fs(a)

def disp_lin(a, b, lhs="y", const_first=False):
    a, b = Fr(a), Fr(b)
    if const_first and a != 0 and b != 0:
        return "%s = %s%s%sx" % (lhs, fs(b), " + " if a > 0 else " - ", dco(abs(a)))
    s = ""
    if a != 0:
        s = dco(a) + "x"
    if b != 0 or not s:
        s = (s + (" + " if b > 0 else " - ") + fs(abs(b))) if s else fs(b)
    return "%s = %s" % (lhs, s)

BUILD, SOLVE, MODE = {}, {}, {}

def build(kind, mode):
    def d(f):
        BUILD[kind] = f
        MODE[kind] = mode
        return f
    return d

def solve(*kinds):
    def d(f):
        for k in kinds:
            SOLVE[k] = f
        return f
    return d

YN = [{"key": "A", "label": "正確"}, {"key": "B", "label": "錯誤"}]

# ---------------------------------------------------------------- SVG helpers
FONT = 'font-family="Noto Sans TC, Microsoft JhengHei, PingFang TC, sans-serif"'
HALO = 'stroke="#ffffff" stroke-width="5" paint-order="stroke"'

def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def txt(x, y, s, size=20, anchor="start", fill="#111111", halo=False, extra=""):
    return '<text x="%.1f" y="%.1f" font-size="%d" text-anchor="%s" fill="%s" %s %s %s>%s</text>' % (
        x, y, size, anchor, fill, FONT, HALO if halo else "", extra, esc(s))

def nice_step(span, maxticks):
    for s in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000):
        if span / s <= maxticks:
            return s
    return 5000

def dg(svg, alt, w, h):
    return {"format": "svg", "svg": svg, "width": w, "height": h, "alt": alt}

def graph_svg(xr, yr, xs, ys, xlab, ylab, curves, points, caption):
    W, H = 960, 820
    L, R, TP, BT = 130, 910, 40, 630
    x0, x1 = float(xr[0]), float(xr[1])
    y0, y1 = float(yr[0]), float(yr[1])
    sx = (R - L) / (x1 - x0)
    sy = (BT - TP) / (y1 - y0)
    X = lambda v: L + (float(v) - x0) * sx
    Y = lambda v: BT - (float(v) - y0) * sy
    ax = X(0) if x0 <= 0 <= x1 else L
    ay = Y(0) if y0 <= 0 <= y1 else BT
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (W, H, W, H),
         '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>' % (W, H),
         ]
    k = math.ceil(x0 / xs)
    while k * xs <= x1 + 1e-9:
        px = X(k * xs)
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#d9d9d9" stroke-width="1"/>' % (px, TP, px, BT))
        k += 1
    k = math.ceil(y0 / ys)
    while k * ys <= y1 + 1e-9:
        py = Y(k * ys)
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#d9d9d9" stroke-width="1"/>' % (L, py, R, py))
        k += 1
    o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="#999999" stroke-width="1.5"/>' % (L, TP, R - L, BT - TP))
    o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#222222" stroke-width="2.5"/>' % (L, ay, R, ay))
    o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#222222" stroke-width="2.5"/>' % (ax, BT, ax, TP))
    o.append('<polygon points="%d,%.1f %d,%.1f %d,%.1f" fill="#222222"/>' % (R, ay, R - 14, ay - 7, R - 14, ay + 7))
    o.append('<polygon points="%.1f,%d %.1f,%d %.1f,%d" fill="#222222"/>' % (ax, TP, ax - 7, TP + 14, ax + 7, TP + 14))
    o.append(txt(R - 6, ay - 12, "x", 22, "end", halo=True))
    o.append(txt(ax + 12, TP + 24, "y", 22, "start", halo=True))
    k = math.ceil(x0 / xs)
    while k * xs <= x1 + 1e-9:
        v = k * xs
        px = X(v)
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#222222" stroke-width="2"/>' % (px, ay - 6, px, ay + 6))
        if v != 0 and ((x1-x0)/xs<=12 or k%2==0):
            o.append(txt(px, ay + 34, str(v), 28, "middle", halo=True))
        k += 1
    k = math.ceil(y0 / ys)
    while k * ys <= y1 + 1e-9:
        v = k * ys
        py = Y(v)
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#222222" stroke-width="2"/>' % (ax - 6, py, ax + 6, py))
        if v != 0 and ((y1-y0)/ys<=12 or k%2==0):
            o.append(txt(ax - 12, py + 9, str(v), 28, "end", halo=True))
        k += 1
    if not any(Fr(p["x"]) == 0 and Fr(p["y"]) == 0 for p in points):
        o.append(txt(ax - 12, ay + 30, "O", 20, "end", halo=True))
    for c in curves:
        dash = ' stroke-dasharray="10 6"' if c.get("dash") else ""
        # Numerically clip each segment to the displayed grid; no SVG references.
        for (a,b),(d,e) in zip(c["pts"],c["pts"][1:]):
            x,y,u,v = X(a),Y(b),X(d),Y(e)
            dx,dy=u-x,v-y
            t0,t1=0.0,1.0
            for pp,qq in ((-dx,x-L),(dx,R-x),(-dy,y-TP),(dy,BT-y)):
                if abs(pp)<1e-10:
                    if qq<0:t0,t1=1,0;break
                elif pp<0:t0=max(t0,qq/pp)
                else:t1=min(t1,qq/pp)
            if t0<=t1:
                o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="4"%s/>' % (x+t0*dx,y+t0*dy,x+t1*dx,y+t1*dy,c["color"],dash))
    for p in points:
        px, py = X(p["x"]), Y(p["y"])
        o.append('<circle cx="%.1f" cy="%.1f" r="7" fill="%s" stroke="#ffffff" stroke-width="2"/>' % (px, py, p.get("color", "#c0392b")))
        if p.get("label"):
            o.append(txt(px + p.get("dx", 12), py + p.get("dy", -12), p["label"], 30, p.get("anchor", "start"), halo=True))
    o.append(txt((L + R) / 2, BT + 66, xlab, 30, "middle"))
    o.append('<text transform="translate(40,%.1f) rotate(-90)" font-size="30" text-anchor="middle" fill="#111111" %s>%s</text>' % ((TP + BT) / 2, FONT, esc(ylab)))
    lx, ly = L, BT + 112
    for c in curves:
        name = c.get("name")
        if not name:
            continue
        w = 90 + len(name) * 20
        if lx + w > R + 40:
            lx = L
            ly += 34
        o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="4"/>' % (lx, ly - 7, lx + 40, ly - 7, c["color"]))
        o.append(txt(lx + 50, ly, name, 30))
        lx += w
    o.append(txt(L, H - 14, caption, 26))
    o.append("</svg>")
    return "".join(o)

def flow_svg(labels):
    n=len(labels);W,H=720,250
    o=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">'%(W,H,W,H),
       '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>'%(W,H)]
    ps=[(20,16),(265,16),(510,16),(510,154),(265,154),(20,154)]
    for i,lab in enumerate(labels):
        bx,by=ps[i];end=i in (0,n-1)
        o.append('<rect x="%d" y="%d" width="190" height="80" rx="%d" fill="%s" stroke="#334155" stroke-width="3"/>'%(bx,by,22 if end else 8,"#e8f1ff" if end else "#fff7e0"))
        o.append(txt(bx+95,by+50,lab,29,"middle"))
        if i<n-1:
            nx,ny=ps[i+1]
            if ny>by:
                x=bx+95;ae=ny-4
                o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#334155" stroke-width="3"/>'%(x,by+80,x,ae-12))
                o.append('<polygon points="%d,%d %d,%d %d,%d" fill="#334155"/>'%(x,ae,x-7,ae-12,x+7,ae-12))
            else:
                direction=1 if nx>bx else -1;xs=bx+190 if direction==1 else bx;xe=nx-4 if direction==1 else nx+194;yy=by+40
                o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#334155" stroke-width="3"/>'%(xs,yy,xe-12*direction,yy))
                o.append('<polygon points="%d,%d %d,%d %d,%d" fill="#334155"/>'%(xe,yy,xe-12*direction,yy-7,xe-12*direction,yy+7))
    o.append("</svg>")
    return "".join(o)


def tri_svg(b, h, pf, mode, shade):
    W, H = 900, 600
    b, h = float(b), float(h)
    s = min(520 / b, 300 / h)
    bx, by = 260.0, 400.0
    cx, ay = bx + b * s, by - h * s
    px, mx = bx + pf * b * s, bx + b * s / 2
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (W, H, W, H),
         '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>' % (W, H)]
    if shade == "APC":
        poly = (bx if False else px, by), (cx, by), (bx, ay)
        o.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#fde9c8"/>' % (bx, ay, px, by, cx, by))
    else:
        o.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#fde9c8"/>' % (bx, ay, bx, by, px, by))
    o.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="none" stroke="#222222" stroke-width="3"/>' % (bx, ay, bx, by, cx, by))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c0392b" stroke-width="3" stroke-dasharray="8 6"/>' % (bx, ay, px, by))
    o.append('<path d="M %.1f %.1f L %.1f %.1f L %.1f %.1f" fill="none" stroke="#222222" stroke-width="2"/>' % (bx, by - 24, bx + 24, by - 24, bx + 24, by))
    o.append('<circle cx="%.1f" cy="%.1f" r="6" fill="#c0392b"/>' % (px, by))
    o.append(txt(bx, ay - 14, "A", 24, "middle", halo=True))
    o.append(txt(bx - 14, by + 34, "B", 24, "end", halo=True))
    o.append(txt(cx + 14, by + 34, "C", 24, "start", halo=True))
    o.append(txt(px, by + 34, "P", 24, "middle", halo=True))
    if mode == "pm":
        o.append('<circle cx="%.1f" cy="%.1f" r="6" fill="#1f6fd0"/>' % (mx, by))
        o.append(txt(mx, by + 34, "M", 24, "middle", halo=True))
    o.append(txt(bx - 16, (ay + by) / 2, "AB = %s 公分" % nz(Fr(h).limit_denominator(1000)), 22, "end"))
    a1, a2 = (bx, px) if mode == "bp" else (min(mx, px), max(mx, px))
    yy = by + 66
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#444444" stroke-width="2"/>' % (a1, yy, a2, yy))
    for v in (a1, a2):
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#444444" stroke-width="2"/>' % (v, yy - 8, v, yy + 8))
    o.append(txt((a1 + a2) / 2, yy + 32, ("BP = x 公分" if mode == "bp" else "PM = x 公分"), 22, "middle"))
    yy = by + 130
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#444444" stroke-width="2"/>' % (bx, yy, cx, yy))
    for v in (bx, cx):
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#444444" stroke-width="2"/>' % (v, yy - 8, v, yy + 8))
    o.append(txt((bx + cx) / 2, yy + 32, "BC = %s 公分" % nz(Fr(b).limit_denominator(1000)), 22, "middle"))
    o.append(txt(W - 30, 40, "陰影部分：△A%s" % ("PC" if shade == "APC" else "BP"), 22, "end"))
    o.append("</svg>")
    return "".join(o)

# ---------------------------------------------------------------- flow helpers
def tup(steps):
    return [(s["op"], Fr(s["n"])) for s in steps]

def flow_lin(steps):
    a, b = Fr(1), Fr(0)
    for op, n in tup(steps):
        if op == "add":
            b += n
        elif op == "sub":
            b -= n
        elif op == "mul":
            a *= n
            b *= n
        elif op == "div":
            a /= n
            b /= n
        else:
            raise ValueError("not linear")
    return a, b

def flow_eval(steps, x):
    v = Fr(x)
    for op, n in tup(steps):
        if op == "add":
            v += n
        elif op == "sub":
            v -= n
        elif op == "mul":
            v *= n
        elif op == "div":
            v /= n
        elif op == "square":
            v = v * v
        elif op == "recip":
            v = 1 / v
        else:
            raise ValueError("multi-valued")
    return v

def stext(s):
    op, n = s["op"], Fr(s["n"])
    if op in ("add", "sub", "mul", "div"):
        return {"add": "加上", "sub": "減去", "mul": "乘以", "div": "除以"}[op] + par(n)
    return {"square": "平方", "recip": "取倒數", "rootpm": "取平方根(±)"}[op]

def rand_step(r, allow=("add", "sub", "mul", "div")):
    op = r.choice(allow)
    if op in ("add", "sub"):
        n = r.randint(1, 9)
    elif op == "mul":
        n = r.choice([-5, -4, -3, -2, 2, 3, 4, 5])
    else:
        n = r.choice([-4, -2, 2, 3, 4, 5])
    return {"op": op, "n": str(n)}

def flow_text(steps):
    p = [stext(s) for s in steps]
    t = "輸入 x，先" + p[0]
    for q in p[1:-1]:
        t += "，再" + q
    return t + "，最後" + p[-1] + "，得到輸出 y。"

def flow_diagram(steps):
    labs = ["輸入 x"] + [stext(s) for s in steps] + ["輸出 y"]
    return dg(flow_svg(labs), "運算流程圖：" + " → ".join(labs), 1200, 200)

# ================================================================ 21_b01
@build("21_b01a", "yes_no")
def _(r):
    n = r.choice([4, 5, 6, 8, 10, 12])
    obj, u = r.choice([("一片樹葉的寬度", "公分"), ("一塊玻璃的厚度", "毫米"), ("一條魚線的長度", "公分"), ("一包茶葉的重量", "公克")])
    d = r.choice(["average", "total"])
    stem = "用同一種方法測量%s，固定測量 %d 次。設這 %d 次結果的平均為 x %s，總和為 y %s。\n敘述：%s。此敘述是否正確？" % (
        obj, n, n, u, u, "y 是 x 的函數" if d == "average" else "x 是 y 的函數")
    g = {"n": n, "fixed_count": True, "input": "average" if d == "average" else "total",
         "relation": "total = n * average", "unit": u}
    return {"stem": stem, "givens": g, "steps": ["總和 = 次數 × 平均，次數固定為 %d。" % n, "每個輸入恰有一個輸出。"]}

@solve("21_b01a")
def _(g):
    return "A" if g["fixed_count"] else "B"

@build("21_b01b", "yes_no")
def _(r):
    t = r.choice(["perimeter", "area", "side_from_perimeter"])
    if t == "perimeter":
        P = 2 * r.randint(7, 16)
        g = {"type": t, "perimeter": P, "domain": "0<x<%d" % (P // 2)}
        stem = "長方形的周長固定為 %d 公分，一邊長 x 公分，另一邊長 y 公分（x>0，y>0）。\n敘述：y 是 x 的函數。此敘述是否正確？" % P
    elif t == "area":
        A = r.choice([24, 36, 48, 60])
        g = {"type": t, "area": A, "domain": "x>0"}
        stem = "長方形的面積固定為 %d 平方公分，一邊長 x 公分，另一邊長 y 公分（x>0，y>0）。\n敘述：y 是 x 的函數。此敘述是否正確？" % A
    else:
        s1, s2 = r.sample([3, 4, 5, 6, 8, 9, 10], 2)
        A, P = s1 * s2, 2 * (s1 + s2)
        g = {"type": t, "area": A, "perimeter": P, "domain": "x>0"}
        stem = "長方形的面積固定為 %d 平方公分，一邊長 x 公分，周長 y 公分（x>0）。考慮 y = %d 的情形，若把 y 當輸入、x 當輸出。\n敘述：x 是 y 的函數。此敘述是否正確？" % (A, P)
    return {"stem": stem, "givens": g, "steps": ["判斷每個輸入是否恰有一個輸出。"]}

@solve("21_b01b")
def _(g):
    if g["type"] == "side_from_perimeter":
        h = Fr(g["perimeter"]) / 2
        return "B" if h * h - 4 * Fr(g["area"]) > 0 else "A"
    return "A"

@build("21_b01c", "yes_no")
def _(r):
    m = r.choice([3, 4])
    lens = [r.choice([18, 20, 24, 25, 28, 30]) for _ in range(m)]
    mode = r.choice(["ordinal_to_month", "dom_to_month", "ordinal_to_dom", "month_to_len"])
    N = sum(lens)
    head = "某星球的一年有 %d 個月，各月天數依序為 %s 天。一年中的天數可從第 1 天連續編號到第 %d 天（稱為年序日），也可用「第 i 月的第 k 日」表示。\n" % (m, "、".join(map(str, lens)), N)
    st = {"ordinal_to_month": "以年序日 x（1 到 %d 的整數）為輸入，所在月份 y 為輸出。\n敘述：y 是 x 的函數。" % N,
          "ordinal_to_dom": "以年序日 x（1 到 %d 的整數）為輸入，該天是當月第幾日 y 為輸出。\n敘述：y 是 x 的函數。" % N,
          "dom_to_month": "以「當月第幾日」x（x 為 1 到 %d 的整數，且該日在此曆法中出現）為輸入，所在月份 y 為輸出。\n敘述：y 是 x 的函數。" % max(lens),
          "month_to_len": "以月份 x（1 到 %d 的整數）為輸入，該月天數 y 為輸出。\n敘述：y 是 x 的函數。" % m}[mode]
    return {"stem": head + st + "此敘述是否正確？", "givens": {"month_lengths": lens, "mapping": mode},
            "steps": ["列出每個輸入對應的輸出，檢查是否有輸入對應兩個以上輸出。"]}

@solve("21_b01c")
def _(g):
    lens, mp = g["month_lengths"], g["mapping"]
    pairs = []
    n = 0
    for i, L in enumerate(lens, 1):
        if mp == "month_to_len":
            pairs.append((i, L))
        for k in range(1, L + 1):
            n += 1
            if mp == "ordinal_to_month":
                pairs.append((n, i))
            elif mp == "ordinal_to_dom":
                pairs.append((n, k))
            elif mp == "dom_to_month":
                pairs.append((k, i))
    d = {}
    for a, b in pairs:
        d.setdefault(a, set()).add(b)
    return "A" if all(len(v) == 1 for v in d.values()) else "B"

@build("21_b01d", "yes_no")
def _(r):
    item, u = r.choice([("原子筆", "支"), ("便當", "個"), ("筆記本", "本"), ("貼紙組", "組")])
    mode = r.choice(["qty_to_total", "total_to_qty"])
    two = r.random() < 0.5
    if two:
        m = r.choice([5, 10])
        a, b = r.choice([(2, 3), (3, 4), (2, 5), (3, 5), (4, 5)])
        prices = [m * a, m * b]
        ptxt = "週一每%s %d 元，週二每%s %d 元（每次購買只依其中一天的單價計價，但未說明是哪一天）" % (u, prices[0], u, prices[1])
    else:
        prices = [r.choice([12, 15, 18, 20, 25, 30])]
        ptxt = "每%s %d 元（單價固定）" % (u, prices[0])
    if mode == "qty_to_total":
        s = "購買數量 x %s（x 為 1 到 12 的整數），總價 y 元。\n敘述：y 是 x 的函數。" % u
    else:
        s = "購買數量 y %s（y 為 1 到 12 的整數），總價 x 元。\n敘述：y 是 x 的函數。" % u
    return {"stem": "%s的價格：%s。\n%s此敘述是否正確？" % (item, ptxt, s),
            "givens": {"prices": prices, "direction": mode, "quantity_domain": "1..12"},
            "steps": ["列出所有可能的 (數量, 總價) 配對，檢查每個輸入是否只對應一個輸出。"]}

@solve("21_b01d")
def _(g):
    d = {}
    for q in range(1, 13):
        for p in g["prices"]:
            a, b = (q, p * q) if g["direction"] == "qty_to_total" else (p * q, q)
            d.setdefault(a, set()).add(b)
    return "A" if all(len(v) == 1 for v in d.values()) else "B"

@build("21_b01e", "yes_no")
def _(r):
    h, a = r.choice([4, 5, 6, 8]), r.choice([6, 7, 9, 10])
    free = r.choice(["none", "none", "height", "other_base"])
    if free == "none":
        d = "梯形的高固定為 %d 公分，其中一底固定為 %d 公分，另一底長 x 公分（x>0），面積為 y 平方公分。" % (h, a)
        g = {"fixed_height": h, "fixed_base": a}
    elif free == "height":
        d = "梯形的其中一底固定為 %d 公分，另一底長 x 公分（x>0），高可以是任意正數（未固定），面積為 y 平方公分。" % a
        g = {"fixed_height": None, "fixed_base": a}
    else:
        d = "梯形的高固定為 %d 公分，其中一底長 x 公分（x>0），另一底可以是任意正數（未固定），面積為 y 平方公分。" % h
        g = {"fixed_height": h, "fixed_base": None}
    return {"stem": d + "\n敘述：y 是 x 的函數。此敘述是否正確？", "givens": g,
            "steps": ["面積 = (上底 + 下底) × 高 ÷ 2。", "除了 x 以外有未固定的量時，同一個 x 會有不同的 y。"]}

@solve("21_b01e")
def _(g):
    return "A" if g["fixed_height"] is not None and g["fixed_base"] is not None else "B"

# ================================================================ 21_b02/03/04
def rcoef(r):
    return Fr(r.choice([1, 2, 3, 4, 5, 7]) * r.choice([-1, 1]), r.choice([1, 1, 2, 3]))

@build("21_b02a", "number")
def _(r):
    a, b = rcoef(r), Fr(r.randint(-9, 9))
    x0 = -r.randint(1, 9)
    fn = r.choice("fgh")
    return {"stem": "已知函數 %s，求 %s(%d) 的值。" % (disp_lin(a, b, "%s(x)" % fn), fn, x0),
            "givens": {"func": fn, "a": fs(a), "b": fs(b), "x": str(x0)}, "steps": ["把 x 換成 %d 代入計算。" % x0]}

@solve("21_b02a")
def _(g):
    return fs(Fr(g["a"]) * Fr(g["x"]) + Fr(g["b"]))

@build("21_b02b", "number")
def _(r):
    a = rcoef(r)
    b = -(Fr(r.randint(1, 12)) if r.random() < 0.6 else Fr(r.randint(1, 9) * 2 - 1, 2))
    return {"stem": "函數 %s，當 x = 0 時，y 的值為何？" % disp_lin(a, b, "y", const_first=r.random() < 0.4),
            "givens": {"a": fs(a), "b": fs(b), "x": "0"}, "steps": ["x = 0 代入，y 等於常數項。"]}

@solve("21_b02b")
def _(g):
    return fs(Fr(g["a"]) * Fr(g["x"]) + Fr(g["b"]))

@build("21_b03", "number")
def _(r):
    a1 = r.choice([v for v in range(-6, 7) if v])
    a2 = Fr(r.choice([1, 2, 3, 5, 7]) * r.choice([-1, 1]), r.choice([2, 3, 4]))
    if a1+a2==0: a2=-a2
    xs = Fr(r.randint(-6, 6)) if r.random() < 0.6 else Fr(r.randint(-9, 9), r.choice([2, 3]))
    b1 = Fr(r.randint(-9, 9))
    b2 = -(a1 + a2) * xs - b1
    return {"stem": "已知 %s，%s。若 f(x) 與 g(x) 的值互為相反數，求 x 的值。" % (disp_lin(a1, b1, "f(x)"), disp_lin(a2, b2, "g(x)")),
            "givens": {"f": {"a": fs(a1), "b": fs(b1)}, "g": {"a": fs(a2), "b": fs(b2)}, "condition": "f(x) + g(x) = 0"},
            "steps": ["互為相反數：f(x) + g(x) = 0。", "整理成 (a1+a2)x + (b1+b2) = 0 後解 x。"]}

@solve("21_b03")
def _(g):
    s = Fr(g["f"]["a"]) + Fr(g["g"]["a"])
    t = Fr(g["f"]["b"]) + Fr(g["g"]["b"])
    return fs(-t / s)

@build("21_b04", "multi_field")
def _(r):
    a = r.choice([Fr(v) for v in (-4, -3, -2, 2, 3, 4)] + [Fr(1, 2), Fr(-1, 2), Fr(3, 2), Fr(-3, 2)])
    b = Fr(r.choice([v for v in range(-8, 9) if v]))
    pool = [v for v in range(-8, 9) if a.denominator == 1 or v % 2 == 0]
    x1, x2 = r.sample(pool, 2)
    p1, p2 = (x1, a * x1 + b), (x2, a * x2 + b)
    return {"stem": "一次函數 y = ax + b 的圖形通過 %s 與 %s。求 a、b 的值。" % (pt(*p1), pt(*p2)),
            "givens": {"points": [{"x": fs(p1[0]), "y": fs(p1[1])}, {"x": fs(p2[0]), "y": fs(p2[1])}]},
            "steps": ["a = (y2 - y1)/(x2 - x1)。", "再代入一點求 b。"],
            "fields": [{"key": "a", "label": "a 的值", "mode": "number"}, {"key": "b", "label": "b 的值", "mode": "number"}]}

@solve("21_b04")
def _(g):
    (x1, y1), (x2, y2) = [(Fr(p["x"]), Fr(p["y"])) for p in g["points"]]
    a = (y2 - y1) / (x2 - x1)
    return {"a": fs(a), "b": fs(y1 - a * x1)}

# ================================================================ 21_b05
@build("21_b05a", "expression")
def _(r):
    s1 = {"op": r.choice(["add", "sub"]), "n": str(r.randint(1, 9))}
    s2 = {"op": "mul", "n": str(r.choice([-5, -4, -3, -2, 2, 3, 4, 5]))}
    s3 = {"op": r.choice(["add", "sub"]), "n": str(r.randint(1, 12))}
    st = [s1, s2, s3]
    return {"stem": "如圖的運算流程：" + flow_text(st) + "\n請用 x 表示 y，只寫等號右邊的式子（乘號請寫 *）。",
            "givens": {"steps": st}, "steps": ["依序把每一步寫成式子。", "展開並化簡成 a*x+b。"], "diagram": flow_diagram(st)}

@solve("21_b05a")
def _(g):
    a, b = flow_lin(g["steps"])
    return lin_expr(a, b)

@build("21_b05b", "yes_no")
def _(r):
    kind = r.choice(["plain", "recip", "pm"])
    z = {"op": "square", "n": "0"}
    if kind == "pm":
        dom = "positive"
        st = [{"op": "mul", "n": str(r.choice([2, 3, 4, 5]))} if r.random() < 0.5 else {"op": "add", "n": str(r.randint(1, 9))},
              {"op": "rootpm", "n": "0"}, rand_step(r, ("add", "sub", "mul"))]
    elif kind == "recip":
        dom = "nonzero"
        st = [{"op": "recip", "n": "0"}, rand_step(r, ("add", "sub", "mul")), rand_step(r, ("add", "sub", "mul"))]
    else:
        dom = "all"
        st = [rand_step(r), z if r.random() < 0.5 else rand_step(r), rand_step(r)]
    dtxt = {"all": "x 可為任意數", "nonzero": "x 為不等於 0 的數", "positive": "x 為正數"}[dom]
    note = "（取平方根(±) 表示：正數有正、負兩個平方根，此步驟可輸出其中任一個。）\n" if kind == "pm" else ""
    return {"stem": "如圖的運算流程：" + flow_text(st) + "\n（%s。）\n%s敘述：y 是 x 的函數。此敘述是否正確？" % (dtxt, note),
            "givens": {"steps": st, "domain": dom}, "steps": ["檢查每個輸入是否只會得到一個輸出。"], "diagram": flow_diagram(st)}

@solve("21_b05b")
def _(g):
    return "B" if any(s["op"] == "rootpm" for s in g["steps"]) else "A"

@build("21_b05c", "number")
def _(r):
    st = [rand_step(r) for _ in range(r.choice([3, 4]))]
    if r.random() < 0.3:
        st[1] = {"op": "square", "n": "0"}
    x0 = -r.randint(1, 6)
    return {"stem": "如圖的運算流程：" + flow_text(st) + "\n若輸入 x = %d，輸出 y 為何？" % x0,
            "givens": {"steps": st, "x": str(x0)}, "steps": ["把 %d 依序代入每一步。" % x0], "diagram": flow_diagram(st)}

@solve("21_b05c")
def _(g):
    return fs(flow_eval(g["steps"], g["x"]))

@build("21_b05d", "number")
def _(r):
    st = [rand_step(r) for _ in range(r.choice([3, 4]))]
    x0 = r.randint(-8, 8)
    y = flow_eval(st, x0)
    return {"stem": "如圖的運算流程：" + flow_text(st) + "\n若輸出 y = %s，輸入 x 為何？" % nz(y),
            "givens": {"steps": st, "y": fs(y)}, "steps": ["由輸出倒著做每一步的反運算。"], "diagram": flow_diagram(st)}

@solve("21_b05d")
def _(g):
    a, b = flow_lin(g["steps"])
    return fs((Fr(g["y"]) - b) / a)

# ================================================================ 21_b06
def line_ok(a, b, c, ar, step):
    a, b, c, st = Fr(a), Fr(b), Fr(c), Fr(step)
    if b == 0:
        return False
    pts = []
    for x in range(ar["x_min"], ar["x_max"] + 1):
        y = (c - a * x) / b
        if ar["y_min"] <= y <= ar["y_max"] and (y / st).denominator == 1:
            pts.append((x, y))
    return len(pts) >= 2 and any(max(abs(p[0] - q[0]), abs(p[1] - q[1])) >= 2 for p in pts for q in pts)

@build("21_b06a", "line_draw")
def _(r):
    ms = [Fr(v) for v in (-3, -2, -1, 1, 2, 3)] + [Fr(1, 2), Fr(-1, 2), Fr(3, 2), Fr(-3, 2)]
    while True:
        R = r.choice([6, 8])
        m, n = r.choice(ms), Fr(r.choice([v for v in range(-4, 5) if v]))
        ar = {"x_min": -R, "x_max": R, "y_min": -R, "y_max": R}
        if line_ok(-m, 1, n, ar, 1):
            break
    return {"stem": "在坐標平面上畫出函數 %s 的圖形（x、y 軸範圍皆為 %d 到 %d）。" % (disp_lin(m, n), -R, R),
            "givens": {"equation": disp_lin(m, n), "slope": fs(m), "intercept": fs(n), "axis_range": ar, "y_step": "1"},
            "steps": ["找出直線上至少兩個格點並連線。"],
            "fields": [{"key": "line", "label": "畫出直線", "mode": "line_draw"}]}

@solve("21_b06a")
def _(g):
    m, n = Fr(g["slope"]), Fr(g["intercept"])
    return {"line": {"a": fs(-m), "b": "1", "c": fs(n), "axis_range": dict(g["axis_range"]), "y_step": g["y_step"]}}

@build("21_b06b", "line_draw")
def _(r):
    R = r.choice([6, 8])
    k = Fr(r.choice([v for v in range(-(2 * R - 2), 2 * R - 1) if v]), 2)
    if r.random() < 0.5 and k.denominator == 1:
        k = k + Fr(1, 2) if k < R - 1 else k - Fr(1, 2)
    ar = {"x_min": -R, "x_max": R, "y_min": -R, "y_max": R}
    return {"stem": "在坐標平面上畫出常數函數 y = %s 的圖形（x、y 軸範圍皆為 %d 到 %d）。" % (fs(k), -R, R),
            "givens": {"equation": "y = %s" % fs(k), "k": fs(k), "axis_range": ar},
            "steps": ["y 恆等於 %s，圖形是水平線。" % fs(k)],
            "fields": [{"key": "line", "label": "畫出直線", "mode": "line_draw"}]}

@solve("21_b06b")
def _(g):
    k = Fr(g["k"])
    return {"line": {"a": "0", "b": str(k.denominator), "c": str(k.numerator), "axis_range": dict(g["axis_range"]),
                     "y_step": "1/2" if k.denominator == 2 else "1"}}

# ================================================================ 21_b07
def _b07(r):
    p = r.choice([v for v in range(-7, 8) if v])
    q = r.choice([v for v in range(-7, 8) if v])
    a = Fr(-q, p)
    cur = [{"pts": [(-8, a * -8 + q), (8, a * 8 + q)], "color": "#1f6fd0", "name": "直線 L"}]
    pa = {"x": p, "y": 0, "label": "A(%d, 0)" % p, "anchor": "start" if p > 0 else "end", "dx": 10 if p > 0 else -10, "dy": -14}
    pb = {"x": 0, "y": q, "label": "B(0, %d)" % q, "anchor": "start", "dx": 14, "dy": -10 if q > 0 else 28}
    svg = graph_svg((-8, 8), (-8, 8), 1, 1, "x", "y", cur, [pa, pb], "格線間距：x 軸 1，y 軸 1")
    return p, q, dg(svg, "坐標平面上的直線 L，與兩軸各交於一點", 960, 820)

@build("21_b07a", "multi_field")
def _(r):
    p, q, d = _b07(r)
    return {"stem": "圖中直線 L 是函數 y = ax + b 的圖形，與 x 軸交於 A、與 y 軸交於 B（坐標見圖）。求 a、b 的值。",
            "givens": {"x_intercept": {"x": p, "y": 0}, "y_intercept": {"x": 0, "y": q}, "axis_range": [-8, 8], "grid_step": 1},
            "steps": ["b 為 y 截距。", "a = -(y 截距)/(x 截距)。"], "diagram": d,
            "fields": [{"key": "a", "label": "a 的值", "mode": "number"}, {"key": "b", "label": "b 的值", "mode": "number"}]}

@solve("21_b07a")
def _(g):
    p, q = Fr(g["x_intercept"]["x"]), Fr(g["y_intercept"]["y"])
    return {"a": fs(-q / p), "b": fs(q)}

@build("21_b07b", "number")
def _(r):
    p, q, d = _b07(r)
    x0 = r.choice([v for v in range(-7, 8) if v != p])
    return {"stem": "圖中直線 L 是某一次函數的圖形，與 x 軸交於 A、與 y 軸交於 B（坐標見圖）。當 x = %d 時，y 的值為何？" % x0,
            "givens": {"x_intercept": {"x": p, "y": 0}, "y_intercept": {"x": 0, "y": q}, "x": x0, "axis_range": [-8, 8], "grid_step": 1},
            "steps": ["先求斜率與截距，再代入 x。"], "diagram": d}

@solve("21_b07b")
def _(g):
    p, q = Fr(g["x_intercept"]["x"]), Fr(g["y_intercept"]["y"])
    return fs(-q / p * Fr(g["x"]) + q)

# ================================================================ 21_b08
def _b08(r, neg, fn, name):
    x1 = r.randint(-5, 5)
    k = r.choice([v for v in range(-5, 6) if v])
    pool = [v for v in (range(-5, 0) if neg else range(1, 6)) if v != x1]
    x0 = r.choice(pool)
    cur = [{"pts": [(-6, k), (6, k)], "color": "#1f6fd0", "name": "直線 L"}]
    pn = [{"x": x1, "y": k, "label": name, "dx": 10, "dy": -14}]
    svg = graph_svg((-6, 6), (-6, 6), 1, 1, "x", "y", cur, pn, "格線間距：x 軸 1，y 軸 1")
    return {"stem": "圖中水平直線 L 是函數 y = %s(x) 的圖形，點 %s 在 L 上（位置請由方格讀出）。求 %s(%d) 的值。" % (fn, name, fn, x0),
            "givens": {"function_type": "constant", "point": {"name": name, "x": x1, "y": k}, "x": x0, "axis_range": [-6, 6]},
            "steps": ["常數函數的 y 值處處相同，等於點 %s 的 y 坐標。" % name],
            "diagram": dg(svg, "水平直線與其上一點 %s" % name, 960, 820)}

@build("21_b08a", "number")
def _(r):
    return _b08(r, False, "f", "P")

@build("21_b08b", "number")
def _(r):
    return _b08(r, True, "g", "Q")

@solve("21_b08a", "21_b08b")
def _(g):
    assert Fr(g["x"]) != Fr(g["point"]["x"])
    return fs(Fr(g["point"]["y"]))

# ================================================================ 21_b09
PROP = [("銅線長度", "公尺", "銅線質量", "公克"), ("注水時間", "分鐘", "水槽水量", "公升"),
        ("掛上物體的質量", "公克", "彈簧伸長量", "公分"), ("油漆用量", "公升", "可塗刷面積", "平方公尺"),
        ("輸送帶移動距離", "公尺", "耗用時間", "秒"), ("布料長度", "公尺", "布料價格", "元")]
KS = [Fr(2), Fr(3), Fr(4), Fr(5), Fr(6), Fr(3, 2), Fr(5, 2), Fr(1, 2), Fr(2, 3), Fr(4, 3), Fr(7, 2)]

def _prop(r):
    xn, xu, yn, yu = r.choice(PROP)
    while True:
        k, x1 = r.choice(KS), r.choice([2, 3, 4, 5, 6, 8, 10])
        y1 = k * x1
        if y1.denominator == 1 and 2 <= y1 <= 40:
            break
    y1 = int(y1)
    xs, ys = nice_step(x1 * 1.6, 8), nice_step(y1 * 1.6, 8)
    xm, ym = (x1 // xs + 2) * xs, (y1 // ys + 2) * ys
    cur = [{"pts": [(0, 0), (xm, k * xm)], "color": "#1f6fd0", "name": "直線 L"}]
    pts = [{"x": 0, "y": 0, "label": "O(0, 0)", "dx": 10, "dy": -14},
           {"x": x1, "y": y1, "label": "P(%d, %d)" % (x1, y1), "dx": 14, "dy": 30}]
    svg = graph_svg((0, xm), (0, ym), xs, ys, "x：%s（%s）" % (xn, xu), "y：%s（%s）" % (yn, yu), cur, pts,
                    "格線間距：x 軸 %d %s，y 軸 %d %s" % (xs, xu, ys, yu))
    g = {"x_name": xn, "x_unit": xu, "y_name": yn, "y_unit": yu, "origin": {"x": 0, "y": 0}, "anchor": {"x": x1, "y": y1},
         "axes": {"x_max": xm, "y_max": ym, "x_step": xs, "y_step": ys}, "proportional": True}
    intro = "下圖是%s x（%s）與%s y（%s）的關係圖，圖形是通過原點 O 的直線，且通過點 P。" % (xn, xu, yn, yu)
    return intro, g, dg(svg, "通過原點與點 P 的直線圖", 960, 820), xm, ym, xu, yu, k

@build("21_b09a", "expression")
def _(r):
    i, g, d, xm, ym, xu, yu, k = _prop(r)
    return {"stem": i + "\n求 y 以 x 表示的式子（只寫等號右邊）。", "givens": g, "steps": ["比例常數 = y 坐標 ÷ x 坐標。"], "diagram": d}

@solve("21_b09a")
def _(g):
    return lin_expr(Fr(g["anchor"]["y"]) / Fr(g["anchor"]["x"]), 0)

@build("21_b09b", "number")
def _(r):
    i, g, d, xm, ym, xu, yu, k = _prop(r)
    x2 = r.choice([v for v in range(1, xm + 1) if v != g["anchor"]["x"]])
    g["query_x"] = x2
    return {"stem": i + "\n當 x = %d %s 時，y 是多少 %s？" % (x2, xu, yu), "givens": g, "steps": ["先求比例常數，再乘以 x。"], "diagram": d}

@solve("21_b09b")
def _(g):
    return fs(Fr(g["anchor"]["y"]) / Fr(g["anchor"]["x"]) * Fr(g["query_x"]))

@build("21_b09c", "number")
def _(r):
    i, g, d, xm, ym, xu, yu, k = _prop(r)
    y2 = r.choice([v for v in range(1, ym + 1) if v != g["anchor"]["y"]])
    g["query_y"] = y2
    return {"stem": i + "\n當 y = %d %s 時，x 是多少 %s？" % (y2, yu, xu), "givens": g, "steps": ["x = y ÷ 比例常數。"], "diagram": d}

@solve("21_b09c")
def _(g):
    return fs(Fr(g["query_y"]) / (Fr(g["anchor"]["y"]) / Fr(g["anchor"]["x"])))

# ================================================================ 21_b10
PLAN = [("使用時間", "小時", "租金", "元", "甲店", "乙店"), ("列印頁數", "頁", "費用", "元", "A 店", "B 店"),
        ("行駛距離", "公里", "車資", "元", "甲車行", "乙車行"), ("上課堂數", "堂", "學費", "元", "甲班", "乙班")]

def _two(r):
    xn, xu, yn, yu, n1, n2 = r.choice(PLAN)
    xi = r.randint(2, 7)
    lo = r.choice([3, 4, 5, 6, 8])
    d = r.choice([2, 3, 4, 5])
    bs = r.choice([10, 15, 20, 25, 30])
    steep, flat = (lo + d, bs), (lo, bs + d * xi)
    (a1, b1), (a2, b2) = (steep, flat) if r.random() < 0.5 else (flat, steep)
    xm = xi + 3
    val = max(a1 * xm + b1, a2 * xm + b2)
    ys = nice_step(val, 8)
    ym = (val // ys + 1) * ys
    return dict(xn=xn, xu=xu, yn=yn, yu=yu, n1=n1, n2=n2, a1=a1, b1=b1, a2=a2, b2=b2, xi=xi, xm=xm, ym=ym, ys=ys)

def _two_svg(c, anchors, eq2):
    cur = [{"pts": [(0, c["b1"]), (c["xm"], c["a1"] * c["xm"] + c["b1"])], "color": "#1f6fd0",
            "name": "%s：%s" % (c["n1"], disp_lin(c["a1"], c["b1"]))},
           {"pts": [(0, c["b2"]), (c["xm"], c["a2"] * c["xm"] + c["b2"])], "color": "#d35400",
            "name": "%s：%s" % (c["n2"], disp_lin(c["a2"], c["b2"]) if eq2 else "過 C、D 兩點")}]
    pts = []
    for i, (nm, x, y) in enumerate(anchors):
        pts.append({"x": x, "y": y, "label": "%s(%d, %d)" % (nm, x, y), "anchor": "start" if x<=c["xm"]/2 else "end",
                    "dx": 14 if x<=c["xm"]/2 else -14, "dy": -24 if y<c["ym"]*0.86 else 38, "color": "#d35400"})
    svg = graph_svg((0, c["xm"]), (0, c["ym"]), 1, c["ys"], "x：%s（%s）" % (c["xn"], c["xu"]), "y：%s（%s）" % (c["yn"], c["yu"]),
                    cur, pts, "格線間距：x 軸 1 %s，y 軸 %d %s" % (c["xu"], c["ys"], c["yu"]))
    return dg(svg, "兩條直線的比較圖", 960, 820)

@build("21_b10a", "expression")
def _(r):
    c = _two(r)
    u1 = r.randint(1, c["xi"] - 1)
    u2 = r.randint(c["xi"] + 1, c["xm"])
    an = [("C", u1, c["a2"] * u1 + c["b2"]), ("D", u2, c["a2"] * u2 + c["b2"])]
    g = {"x_name": c["xn"], "x_unit": c["xu"], "y_name": c["yn"], "y_unit": c["yu"],
         "plan1": {"name": c["n1"], "a": str(c["a1"]), "b": str(c["b1"])},
         "plan2": {"name": c["n2"], "anchors": [{"name": n, "x": x, "y": y} for n, x, y in an]}, "domain": "x>0"}
    return {"stem": "下圖比較兩種收費方式。設%s x（%s），%s y（%s）（x>0）。%s的收費為 %s，%s的圖形通過 C、D 兩點。\n求%s的 y 以 x 表示的式子（只寫等號右邊）。" % (
        c["xn"], c["xu"], c["yn"], c["yu"], c["n1"], disp_lin(c["a1"], c["b1"]), c["n2"], c["n2"]),
        "givens": g, "steps": ["由 C、D 求斜率，再代入一點求截距。"], "diagram": _two_svg(c, an, False)}

@solve("21_b10a")
def _(g):
    (p, q) = g["plan2"]["anchors"]
    x1, y1, x2, y2 = Fr(p["x"]), Fr(p["y"]), Fr(q["x"]), Fr(q["y"])
    a = (y2 - y1) / (x2 - x1)
    return lin_expr(a, y1 - a * x1)

@build("21_b10b", "number")
def _(r):
    c = _two(r)
    g = {"x_name": c["xn"], "x_unit": c["xu"], "y_name": c["yn"], "y_unit": c["yu"],
         "plan1": {"name": c["n1"], "a": str(c["a1"]), "b": str(c["b1"])},
         "plan2": {"name": c["n2"], "a": str(c["a2"]), "b": str(c["b2"])}, "domain": "x>0"}
    return {"stem": "下圖比較兩種收費方式。設%s x（%s），%s y（%s）。%s：%s；%s：%s。兩圖形在 x>0 時相交於一點，求交點的 x 坐標。" % (
        c["xn"], c["xu"], c["yn"], c["yu"], c["n1"], disp_lin(c["a1"], c["b1"]), c["n2"], disp_lin(c["a2"], c["b2"])),
        "givens": g, "steps": ["令兩式的 y 相等，解 x。"], "diagram": _two_svg(c, [], True)}

@solve("21_b10b")
def _(g):
    a1, b1, a2, b2 = Fr(g["plan1"]["a"]), Fr(g["plan1"]["b"]), Fr(g["plan2"]["a"]), Fr(g["plan2"]["b"])
    x = (b2 - b1) / (a1 - a2)
    assert x > 0
    return fs(x)

# ================================================================ m01
DEP = [("蓄水池", "公升", "排出", "分鐘"), ("油箱", "公升", "耗用", "小時"), ("蠟燭", "公分", "燃燒", "小時"),
       ("飼料桶", "公斤", "使用", "天"), ("果汁桶", "公升", "倒出", "分鐘")]
TANK = [("水塔", "公升", "小時"), ("油槽", "公升", "小時"), ("飲水桶", "公升", "分鐘")]

@build("21_m01a", "expression")
def _(r):
    obj, u, vb, tu = r.choice(DEP)
    rate = r.choice([Fr(2), Fr(3), Fr(4), Fr(5), Fr(6), Fr(8), Fr(3, 2), Fr(5, 2)])
    T = r.choice([4, 6, 8, 10, 12, 20])
    V = rate * T
    return {"stem": "%s原有 %s %s，每%s固定%s %s %s，直到用完。設經過 x %s後剩下 y %s（0≤x≤%d）。\n求 y 以 x 表示的式子（只寫等號右邊）。" % (
        obj, nz(V), u, tu, vb, nz(rate), u, tu, u, T),
        "givens": {"initial": fs(V), "rate": fs(rate), "domain": {"x_min": 0, "x_max": T}},
        "steps": ["剩餘量 = 原有量 - 速率 × 時間。"]}

@solve("21_m01a")
def _(g):
    return lin_expr(-Fr(g["rate"]), Fr(g["initial"]))

def seg_unique_inverse(V, segs):
    v = Fr(V)
    rg = []
    for s in segs:
        d, rt = Fr(s["dur"]), Fr(s["rate"])
        if d <= 0:
            continue
        if rt == 0:
            return False
        v2 = v + rt * d
        rg.append((min(v, v2), max(v, v2)))
        v = v2
    for i in range(len(rg)):
        for j in range(i + 1, len(rg)):
            lo, hi = max(rg[i][0], rg[j][0]), min(rg[i][1], rg[j][1])
            if hi > lo or (j > i + 1 and hi == lo):
                return False
    return True

@build("21_m01b", "yes_no")
def _(r):
    obj, u, tu = r.choice(TANK)
    rate, T1 = r.choice([4, 5, 6, 8, 10]), r.choice([2, 3, 4])
    var = r.choice(["fwd", "inv", "refill_fwd", "refill_inv"])
    V = rate * T1 + r.choice([10, 20, 30]) if var.startswith("refill") else rate * T1
    if var.startswith("refill"):
        s, T2 = r.choice([3, 5, 6]), r.choice([2, 3])
        segs = [{"dur": T1, "rate": -rate}, {"dur": T2, "rate": s}]
        body = "%s原有 %d %s，先每%s排出 %d %s，持續 %d %s，接著每%s注入 %d %s，持續 %d %s。設從開始經過 x %s（0≤x≤%d）後有 y %s。" % (
            obj, V, u, tu, rate, u, T1, tu, tu, s, u, T2, tu, tu, T1 + T2, u)
    else:
        segs = [{"dur": T1, "rate": -rate}]
        body = "%s原有 %d %s，每%s固定排出 %d %s，持續 %d %s。設經過 x %s（0≤x≤%d）後剩下 y %s。" % (
            obj, V, u, tu, rate, u, T1, tu, tu, T1, u)
    d = "fwd" if var.endswith("fwd") else "inv"
    sent = "y 是 x 的函數" if d == "fwd" else "把 y 當輸入、x 當輸出，x 是 y 的函數"
    return {"stem": "%s\n敘述：%s。此敘述是否正確？" % (body, sent),
            "givens": {"initial": V, "segments": segs, "direction": "time_to_amount" if d == "fwd" else "amount_to_time"},
            "steps": ["時間是輸入時，每個時間只有一個剩餘量。", "量是輸入時，檢查同一個量是否出現在不同時間。"]}

@solve("21_m01b")
def _(g):
    if g["direction"] == "time_to_amount":
        return "A"
    return "A" if seg_unique_inverse(g["initial"], g["segments"]) else "B"

@build("21_m01c", "number")
def _(r):
    obj, u, vb, tu = r.choice(DEP)
    V, rate = r.choice([30, 45, 50, 75, 90, 100, 120]), r.choice([4, 6, 8, 12, 15, 25])
    return {"stem": "%s原有 %d %s，每%s固定%s %d %s。經過多少%s後恰好用完？（可用分數表示）" % (obj, V, u, tu, vb, rate, u, tu),
            "givens": {"initial": V, "rate": rate}, "steps": ["時間 = 原有量 ÷ 速率。"]}

@solve("21_m01c")
def _(g):
    return fs(Fr(g["initial"]) / Fr(g["rate"]))

# ================================================================ m02
def _tri(r):
    return r.randint(6, 12), r.randint(4, 10)

@build("21_m02a", "expression")
def _(r):
    b, h = _tri(r)
    d = dg(tri_svg(b, h, 0.4, "bp", "APC"), "直角三角形 ABC，P 在 BC 上", 900, 600)
    return {"stem": "直角三角形 ABC 中，∠B = 90°，AB = %d 公分，BC = %d 公分。P 為 BC 上的動點（不含 B、C），BP = x 公分，△APC 的面積為 y 平方公分（0<x<%d）。\n求 y 以 x 表示的式子（只寫等號右邊）。" % (h, b, b),
            "givens": {"AB": h, "BC": b, "angle_B": 90, "BP": "x", "triangle": "APC", "domain": "0<x<%d" % b},
            "steps": ["PC = BC - x，高為 AB。", "面積 = PC × AB ÷ 2。"], "diagram": d}

@solve("21_m02a")
def _(g):
    h, b = Fr(g["AB"]), Fr(g["BC"])
    return lin_expr(-h / 2, h * b / 2)

@build("21_m02b", "yes_no")
def _(r):
    b, h = _tri(r)
    shape = r.choice(["APC", "ABP"])
    inp = r.choice(["BP", "PM"])
    if inp == "BP":
        d = dg(tri_svg(b, h, 0.4, "bp", shape), "直角三角形 ABC，P 在 BC 上", 900, 600)
        inpt = "BP = x 公分（0<x<%d）" % b
        ex = None
    else:
        d = dg(tri_svg(b, h, 0.72, "pm", shape), "直角三角形 ABC，M 為 BC 中點，P 在 BC 上", 900, 600)
        inpt = "P 到 BC 中點 M 的距離 PM = x 公分（P 可在 M 的左側或右側，0<x<%s）" % nz(Fr(b, 2))
        ex = fs(Fr(b, 4))
    return {"stem": "直角三角形 ABC 中，∠B = 90°，AB = %d 公分，BC = %d 公分。P 為 BC 上的動點（不含 B、C），%s，△%s 的面積為 y 平方公分。\n敘述：y 是 x 的函數。此敘述是否正確？" % (h, b, inpt, shape),
            "givens": {"AB": h, "BC": b, "triangle": shape, "input": inp, "example_x": ex}, "steps": ["檢查同一個 x 是否對應不同面積。"], "diagram": d}

@solve("21_m02b")
def _(g):
    b, h = Fr(g["BC"]), Fr(g["AB"])
    if g["input"] == "BP":
        return "A"
    x = Fr(g["example_x"])
    pos = [b / 2 - x, b / 2 + x]
    areas = set((h * (b - p) / 2) if g["triangle"] == "APC" else (h * p / 2) for p in pos)
    return "A" if len(areas) == 1 else "B"

@build("21_m02c", "number")
def _(r):
    b, h = _tri(r)
    x = Fr(r.randint(1, 2 * b - 1), 2)
    Y = Fr(h) * (b - x) / 2
    pf = 0.4 if abs(float(x) / b - 0.4) > 0.08 else 0.65
    d = dg(tri_svg(b, h, pf, "bp", "APC"), "直角三角形 ABC，P 在 BC 上", 900, 600)
    return {"stem": "直角三角形 ABC 中，∠B = 90°，AB = %d 公分，BC = %d 公分。P 在 BC 上（不含 B、C），BP = x 公分。若 △APC 的面積為 %s 平方公分，求 x。" % (h, b, nz(Y)),
            "givens": {"AB": h, "BC": b, "area": fs(Y), "triangle": "APC"}, "steps": ["Y = (BC - x) × AB ÷ 2，解 x。"], "diagram": d}

@solve("21_m02c")
def _(g):
    x = Fr(g["BC"]) - 2 * Fr(g["area"]) / Fr(g["AB"])
    assert 0 < x < Fr(g["BC"])
    return fs(x)

# ================================================================ ch2
@build("ch2_e01", "number")
def _(r):
    act, unit, fee = r.choice([("訂做紀念徽章", "個", "模具費"), ("印製宣傳海報", "張", "版面設計費"), ("訂購客製書籤", "張", "製版費")])
    p, F = r.randint(8, 25), r.choice(range(50, 301, 10))
    q1 = r.choice([5, 10, 15])
    q2 = q1 + r.choice([5, 10, 15])
    return {"stem": "某店%s的收費方式為：固定的%s加上每%s相同的單價乘以數量。訂 %d %s共付 %d 元，訂 %d %s共付 %d 元。%s是多少元？" % (
        act, fee, unit, q1, unit, F + p * q1, q2, unit, F + p * q2, fee),
        "givens": {"pairs": [{"q": q1, "total": F + p * q1}, {"q": q2, "total": F + p * q2}], "model": "total = fee + price * q"},
        "steps": ["兩筆資料相減求單價。", "再代入一筆求固定費用。"]}

@solve("ch2_e01")
def _(g):
    (a, b) = g["pairs"]
    p = Fr(b["total"] - a["total"]) / (b["q"] - a["q"])
    return fs(a["total"] - p * a["q"])

CH = [("蓄水槽", "水量", "公升"), ("貯油罐", "油量", "公升"), ("糖漿桶", "糖漿量", "公升"), ("輸液袋", "藥液量", "毫升")]

def _chart(r):
    obj, qn, u = r.choice(CH)
    t1, p, d = r.choice([1, 2, 3]), r.choice([1, 2]), r.choice([2, 3, 4])
    r1, r2 = r.choice([10, 20, 30, 40]), r.choice([20, 30, 40, 50])
    ve = r.choice([0, 0, 20, 40])
    V1 = ve + r2 * d
    V0 = V1 + r1 * t1
    t2, t3 = t1 + p, t1 + p + d
    sh, sm = r.choice([(6, 0), (7, 0), (8, 0), (8, 30), (9, 0), (13, 0), (14, 30)])
    ys = nice_step(V0, 8)
    ym, xm = (V0 // ys + 1) * ys, t3 + 2
    cur = [{"pts": [(0, V0), (t1, V1), (t2, V1), (t3, ve)], "color": "#1f6fd0", "name": "%s y" % qn}]
    pts = [{"x": 0, "y": V0, "label": "起點(0, %d)" % V0, "dx": 14, "dy": -12},
           {"x": t1, "y": V1},
           {"x": t2, "y": V1, "label": "A(%d, %d)" % (t2, V1), "anchor": "middle", "dx": 0, "dy": -18},
           {"x": t3, "y": ve, "label": "B(%d, %d)" % (t3, ve), "dx": 14, "dy": -14}]
    svg = graph_svg((0, xm), (0, ym), 1, ys, "x：經過時間（小時）", "y：%s（%s）" % (qn, u), cur, pts,
                    "格線間距：x 軸 1 小時，y 軸 %d %s" % (ys, u))
    g = {"object": obj, "start_clock": "%02d:%02d" % (sh, sm), "unit": u,
         "points": {"start": {"x": 0, "y": V0}, "C": {"x": t1, "y": V1}, "A": {"x": t2, "y": V1}, "B": {"x": t3, "y": ve}},
         "axes": {"x_max": xm, "y_max": ym, "x_step": 1, "y_step": ys}}
    return obj, qn, u, g, dg(svg, "剩餘量隨時間變化的折線圖", 960, 820), (sh, sm), (V0, V1, ve, t1, t2, t3)

@build("ch2_l01", "expression")
def _(r):
    obj, qn, u, g, d, (sh, sm), (V0, V1, ve, t1, t2, t3) = _chart(r)
    return {"stem": "%s從 %02d:%02d 開始使用。圖為%s y（%s）與經過時間 x（小時）的關係：先下降，再維持不變，最後再下降。最後一段的兩端為 A(%d, %d)、B(%d, %d)。\n求最後一段 y 以 x 表示的式子（只寫等號右邊），其中 %d≤x≤%d。" % (
        obj, sh, sm, qn, u, t2, V1, t3, ve, t2, t3),
        "givens": g, "steps": ["由 A、B 求斜率，再求截距。"], "diagram": d}

@solve("ch2_l01")
def _(g):
    A, B = g["points"]["A"], g["points"]["B"]
    s = Fr(B["y"] - A["y"]) / (B["x"] - A["x"])
    return lin_expr(s, A["y"] - s * A["x"])

@build("ch2_l02", "number")
def _(r):
    obj, qn, u, g, d, (sh, sm), (V0, V1, ve, t1, t2, t3) = _chart(r)
    while True:
        M = 60 * t2 + 15 * r.randint(1, 4 * (t3 - t2) - 1)
        tot = sh * 60 + sm + M
        if tot % 60 != 0 and 60 * t2 < M < 60 * t3:
            break
    g["query_clock"] = "%02d:%02d" % (tot // 60, tot % 60)
    return {"stem": "%s從 %02d:%02d 開始使用。%s由起點的 %d %s，在 %d 小時內均勻下降到 %d %s，接著維持 %d 小時不變，最後均勻下降，到開始後第 %d 小時剩 %d %s。圖中 A(%d, %d)、B(%d, %d) 為最後一段的兩端。\n求 %s 時，%s是多少 %s？" % (
        obj, sh, sm, qn, V0, u, t1, V1, u, t2 - t1, t3, ve, u, t2, V1, t3, ve, g["query_clock"], qn, u),
        "givens": g, "steps": ["先算經過時間（小時）。", "用最後一段的斜率與 A 點計算。"], "diagram": d}

@solve("ch2_l02")
def _(g):
    def mins(s):
        h, m = s.split(":")
        return int(h) * 60 + int(m)
    A, B = g["points"]["A"], g["points"]["B"]
    e = Fr(mins(g["query_clock"]) - mins(g["start_clock"]), 60)
    assert A["x"] < e < B["x"]
    s = Fr(B["y"] - A["y"]) / (B["x"] - A["x"])
    return fs(A["y"] + s * (e - A["x"]))

# ================================================================ API
KINDS = list(BUILD)

def generate(kind, seed):
    if kind not in BUILD:
        raise ValueError("unknown kind: %s" % kind)
    r = random.Random("%s|%s" % (kind, seed))
    it = BUILD[kind](r)
    mode = MODE[kind]
    ans = SOLVE[kind](it["givens"])
    if mode == "yes_no":
        am, ch, fields = "single_choice", [dict(c) for c in YN], None
    elif mode == "line_draw":
        am, ch, fields = "multi_field", None, it["fields"]
    elif mode == "multi_field":
        am, ch, fields = "multi_field", None, it["fields"]
    else:
        am, ch, fields = mode, None, None
    return {"kind": kind, "seed": seed, "stem": it["stem"], "answer_mode": am, "answer": ans,
            "givens": it["givens"], "reference_steps": it["steps"], "fields": fields, "choices": ch,
            "diagram": it.get("diagram"), "table_data": None}

def verify(item):
    return SOLVE[item["kind"]](item["givens"]) == item["answer"]