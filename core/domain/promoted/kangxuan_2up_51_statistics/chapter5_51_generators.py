import random, math
from fractions import Fraction
from itertools import accumulate

CTX = [
    dict(scene="社區健走活動", attr="完成時間", unit="分鐘", cnt="人", starts=[20, 30, 40], widths=[5, 10]),
    dict(scene="八年級仰臥起坐測驗", attr="一分鐘完成個數", unit="下", cnt="人", starts=[10, 20, 30], widths=[5, 10]),
    dict(scene="植物園幼苗生長紀錄", attr="株高", unit="公分", cnt="株", starts=[10, 20, 30], widths=[5, 10]),
    dict(scene="社區資源回收調查", attr="每戶每週回收量", unit="公斤", cnt="戶", starts=[2, 5, 10], widths=[2, 5]),
]
SUG = dict(scene="手搖飲店飲料", attr="含糖量", unit="公克", cnt="杯", starts=[0, 10, 20], widths=[5, 10])
SUGNAMES = ["第1級", "第2級", "第3級", "第4級", "第5級"]
P = (20, 25, 50)


def _comp(rng, total, n, lo=1, uniq=False):
    while True:
        extra = total - lo * n
        cuts = sorted(rng.randint(0, extra) for _ in range(n - 1))
        edges = [0] + cuts + [extra]
        parts = [edges[i + 1] - edges[i] + lo for i in range(n)]
        if not uniq or parts.count(max(parts)) == 1:
            return parts


def _scale(top):
    for s in (1, 2, 5, 10, 20, 25, 50):
        if top // s + 1 <= 15:
            return (top // s + 1) * s, s
    return 100, 10


def _line(labels, series, ymax, step, title, xl, yl):
    return dict(kind='line', labels=[str(x) for x in labels],
                series=[dict(name=n, values=[int(x) for x in v]) for n, v in series],
                ymax=ymax, step=step, title=title, xlabel=xl, ylabel=yl)


def _res(kind, seed, stem, mode, ans, givens, steps, **kw):
    d = dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=ans, givens=givens,
             reference_steps=steps, fields=None, choices=None, diagram=None,
             chart_data=None, table_data=None)
    d.update(kw)
    return d


def _setup(rng, uniq=False, totals=(20, 25, 30, 40, 50), lo=lambda N: 1, ctx=None):
    c = ctx or rng.choice(CTX)
    st = rng.choice(c['starts'])
    w = rng.choice(c['widths'])
    N = rng.choice(totals)
    f = _comp(rng, N, 5, lo(N), uniq)
    b = [st + w * i for i in range(6)]
    return c, b, f, N


def _cumchart(c, b, series, N):
    ymax, step = _scale(N)
    return _line(b, series, ymax, step, f"{c['attr']}累積次數折線圖",
                 f"{c['attr']}（{c['unit']}）", f"累積{c['cnt']}數")


def _pctchart(c, b, cumpct):
    return _line(b, [('累積相對次數（%）', cumpct)], 100, 10, f"{c['attr']}累積相對次數折線圖",
                 f"{c['attr']}（{c['unit']}）", "累積相對次數（%）")


def _cumpct(f, N):
    return [0] + [s * 100 // N for s in accumulate(f)]


def _iv(b, i):
    return f"{b[i]}~{b[i + 1]}"


# ---------------- 51_b01 ----------------
def k_b01a(rng, kind, seed):
    c, b, f, N = _setup(rng)
    cum = [0] + list(accumulate(f))
    stem = f"圖為「{c['scene']}」的{c['attr']}累積次數折線圖（單位：{c['unit']}，橫軸為組界）。全部共有多少{c['cnt']}？"
    return _res(kind, seed, stem, 'number', str(N), dict(bounds=b, freqs=f, cum=cum, total=N),
                ["折線最右端的點代表所有資料都已累積。", f"讀出最右端的累積次數為 {N}。", f"答案：{N}。"],
                chart_data=_cumchart(c, b, [('累積次數', cum)], N))


def k_b01b(rng, kind, seed):
    c, b, f, N = _setup(rng)
    cum = [0] + list(accumulate(f))
    i = rng.randint(0, 4)
    stem = f"圖為「{c['scene']}」的{c['attr']}累積次數折線圖（單位：{c['unit']}）。{c['attr']}小於 {b[i]} {c['unit']}的有多少{c['cnt']}？"
    return _res(kind, seed, stem, 'number', str(cum[i]),
                dict(bounds=b, freqs=f, cum=cum, total=N, asked_boundary=b[i]),
                [f"在橫軸 {b[i]} 的位置往上找到折線上的點。", f"該點的縱軸值就是累積次數 {cum[i]}。"],
                chart_data=_cumchart(c, b, [('累積次數', cum)], N))


def k_b01c(rng, kind, seed):
    c, b, f, N = _setup(rng, uniq=True)
    cum = [0] + list(accumulate(f))
    g = f.index(max(f))
    stem = (f"圖為「{c['scene']}」的{c['attr']}累積次數折線圖（單位：{c['unit']}，各組含下限不含上限）。"
            f"哪一組的{c['cnt']}數最多（只有一組最多）？請填該組的下限，並填該組的{c['cnt']}數。")
    fields = [dict(key='lower', label=f"次數最多組別的下限（{c['unit']}）", mode='number'),
              dict(key='count', label=f"該組{c['cnt']}數", mode='number')]
    return _res(kind, seed, stem, 'multi_field', dict(lower=str(b[g]), count=str(f[g])),
                dict(bounds=b, freqs=f, cum=cum, total=N, answer_group=g),
                ["每組次數 = 右端累積次數 − 左端累積次數。", "找出相鄰兩點上升最多的一段。", f"該組為 {_iv(b, g)}，下限 {b[g]}，次數 {f[g]}。"],
                fields=fields, chart_data=_cumchart(c, b, [('累積次數', cum)], N))


# ---------------- 51_b02 ----------------
def k_b02a(rng, kind, seed):
    c, b, f, N = _setup(rng, totals=P)
    pct = [x * 100 // N for x in f]
    cp = _cumpct(f, N)[1:]
    rows, blanks, fields, ans = [], [], [], {}
    for i in range(5):
        rows.append([_iv(b, i), str(f[i]), '', ''])
        k1, k2 = f"r{2 * i + 1}", f"r{2 * i + 2}"
        blanks += [dict(key=k1, row=i, col=2), dict(key=k2, row=i, col=3)]
        fields += [dict(key=k1, label=f"第{i + 1}組相對次數（%）", mode='number'),
                   dict(key=k2, label=f"第{i + 1}組累積相對次數（%）", mode='number')]
        ans[k1] = str(pct[i])
        ans[k2] = str(cp[i])
    td = dict(headers=[f"{c['attr']}（{c['unit']}）", "次數", "相對次數（%）", "累積相對次數（%）"], rows=rows, blank_cells=blanks)
    stem = f"「{c['scene']}」共調查 {N} {c['cnt']}，整理成下表（各組含下限不含上限）。請填入相對次數與累積相對次數（以百分比整數作答）。"
    return _res(kind, seed, stem, 'multi_field', ans,
                dict(total=N, bounds=b, freqs=f, rel_pct=pct, cum_rel_pct=cp, hidden_fields=list(ans.keys())),
                ["相對次數(%) = 次數 ÷ 總數 × 100。", "累積相對次數為相對次數由上往下逐列相加。", "最後一列累積相對次數應為 100。"],
                fields=fields, table_data=td)


def _draw(rng, kind, seed, cum):
    c, b, f, N = _setup(rng, totals=P)
    pct = [x * 100 // N for x in f]
    td = dict(headers=[f"{c['attr']}（{c['unit']}）", f"次數（{c['cnt']}）"],
              rows=[[_iv(b, i), str(f[i])] for i in range(5)])
    if cum:
        cp = _cumpct(f, N)
        labels = [str(x) for x in b]
        ans = cp
        top = 100
        stem = (f"「{c['scene']}」共 {N} {c['cnt']}，次數分配如下表（各組含下限不含上限）。"
                f"請畫出累積相對次數多邊形：橫軸取 6 個組界（含 {b[0]} 與 {b[5]}），縱軸為累積相對次數（%）。")
        steps = ["先算各組相對次數 = 次數 ÷ 總數 × 100。", f"組界 {b[0]} 的累積相對次數為 0。", "各組界依序累加，最後一個組界為 100。"]
    else:
        labels = [f"{(b[i] + b[i + 1]) / 2:g}" for i in range(5)]
        ans = pct
        top = max(pct)
        stem = (f"「{c['scene']}」共 {N} {c['cnt']}，次數分配如下表（各組含下限不含上限）。"
                f"請畫出相對次數多邊形：橫軸取 5 個組中點，縱軸為相對次數（%）（不必加兩端的點）。")
        steps = ["各組中點 = (下限 + 上限) ÷ 2。", "相對次數(%) = 次數 ÷ 總數 × 100。", "依序描出 5 個點並連線。"]
    ymax = min(100, (top // 10 + 1) * 10) if not cum else 100
    ts = 5 if ymax <= 50 else 10
    chart = dict(kind='polygon', labels=labels, ymax=ymax, ylabel="累積相對次數（%）" if cum else "相對次數（%）",
                 xlabel=f"{c['attr']}（{c['unit']}）", tick_step=ts)
    fields = [dict(key='graph', label="累積相對次數多邊形" if cum else "相對次數多邊形", mode='chart_draw', chart=chart)]
    return _res(kind, seed, stem, 'multi_field', dict(graph=ans),
                dict(total=N, bounds=b, freqs=f, rel_pct=pct, cum_rel_pct=_cumpct(f, N), x_labels=labels,
                     ymax=ymax, tick_step=ts, expected_points=ans),
                steps, fields=fields, table_data=td)


def k_b02b(rng, kind, seed):
    return _draw(rng, kind, seed, False)


def k_b02c(rng, kind, seed):
    return _draw(rng, kind, seed, True)


# ---------------- 51_b03 ----------------
def _bars(rng):
    N = rng.choice(P)
    k0 = rng.randint(2, 5)
    cnt = _comp(rng, N, 5, 1, False)
    pct = [x * 100 // N for x in cnt]
    ks = list(range(k0, k0 + 5))
    ymax, step = _scale(max(pct))
    chart = dict(kind='bar', labels=[str(k) for k in ks], series=[dict(name='相對次數（%）', values=pct)],
                 ymax=ymax, step=step, title="各回命中球數的相對次數", xlabel="每回命中球數（共投 10 球）", ylabel="相對次數（%）")
    return N, ks, cnt, pct, chart


def k_b03a(rng, kind, seed):
    N, ks, cnt, pct, chart = _bars(rng)
    i = rng.randint(0, 4)
    stem = f"小宇每回投籃 10 球，共練習 {N} 回。圖為各回命中球數的相對次數（%）長條圖。命中率恰為 {ks[i] * 10}% 的有幾回？"
    return _res(kind, seed, stem, 'number', str(cnt[i]),
                dict(sessions=N, shots=10, made=ks, counts=cnt, rel_pct=pct, asked_made=ks[i]),
                [f"命中率 {ks[i] * 10}% 表示命中 {ks[i]} 球。", f"讀出該長條為 {pct[i]}%。", f"{N} × {pct[i]}% = {cnt[i]}。"],
                chart_data=chart)


def k_b03b(rng, kind, seed):
    N, ks, cnt, pct, chart = _bars(rng)
    t = rng.randint(1, 4)
    ans = sum(cnt[t:])
    stem = f"小宇每回投籃 10 球，共練習 {N} 回。圖為各回命中球數的相對次數（%）長條圖。命中率達 {ks[t] * 10}%（含）以上的有幾回？"
    return _res(kind, seed, stem, 'number', str(ans),
                dict(sessions=N, shots=10, made=ks, counts=cnt, rel_pct=pct, threshold_made=ks[t]),
                [f"命中 {ks[t]} 球（含）以上的長條都要算。", f"相對次數合計 {sum(pct[t:])}%。", f"{N} × {sum(pct[t:])}% = {ans}。"],
                chart_data=chart)


# ---------------- 51_b04 ----------------
def k_b04a(rng, kind, seed):
    c, b, f, N = _setup(rng, totals=P)
    cp = _cumpct(f, N)
    g = rng.randint(0, 4)
    pg = cp[g + 1] - cp[g]
    stem = (f"圖為「{c['scene']}」{c['attr']}（{c['unit']}）的累積相對次數折線圖。"
            f"已知 {_iv(b, g)} 這一組有 {f[g]} {c['cnt']}。請問全部共有幾{c['cnt']}？")
    return _res(kind, seed, stem, 'number', str(N),
                dict(total=N, bounds=b, freqs=f, cum_rel_pct=cp, known_group=g, known_count=f[g], group_pct=pg),
                [f"該組的累積相對次數由 {cp[g]}% 增加到 {cp[g + 1]}%，相對次數為 {pg}%。", f"總數 = {f[g]} ÷ {pg}% = {N}。"],
                chart_data=_pctchart(c, b, cp))


def k_b04b(rng, kind, seed):
    c, b, f, N = _setup(rng, totals=P)
    cp = _cumpct(f, N)
    g = rng.randint(0, 4)
    idx = rng.choice([i for i in range(1, 5) if i not in (g, g + 1)] or [g + 1])
    ans = cp[idx] * N // 100
    pg = cp[g + 1] - cp[g]
    stem = (f"圖為「{c['scene']}」{c['attr']}（{c['unit']}）的累積相對次數折線圖。"
            f"已知 {_iv(b, g)} 這一組有 {f[g]} {c['cnt']}。{c['attr']}小於 {b[idx]} {c['unit']}的有幾{c['cnt']}？")
    return _res(kind, seed, stem, 'number', str(ans),
                dict(total=N, bounds=b, freqs=f, cum_rel_pct=cp, known_group=g, known_count=f[g], asked_boundary=b[idx]),
                [f"已知組的相對次數為 {pg}%，總數 = {f[g]} ÷ {pg}% = {N}。", f"{b[idx]} 處累積相對次數為 {cp[idx]}%。", f"{N} × {cp[idx]}% = {ans}。"],
                chart_data=_pctchart(c, b, cp))


# ---------------- 51_b05 ----------------
def k_b05a(rng, kind, seed):
    c = rng.choice(CTX[:2])
    st, w = rng.choice(c['starts']), rng.choice(c['widths'])
    b = [st + w * i for i in range(6)]
    N = rng.choice((25, 30, 36, 40))
    while True:
        fa, fb = _comp(rng, N, 5), _comp(rng, N, 5)
        A, B = [0] + list(accumulate(fa)), [0] + list(accumulate(fb))
        if all(abs(A[i] - B[i]) >= 2 for i in range(1, 5)):
            break
    i = rng.randint(1, 4)
    ans = abs(A[i] - B[i])
    stem = (f"甲、乙兩班各 {N} 人，圖為兩班{c['attr']}（{c['unit']}）的累積次數折線圖。"
            f"{c['attr']}小於 {b[i]} {c['unit']}的人數，兩班相差幾人？")
    return _res(kind, seed, stem, 'number', str(ans),
                dict(bounds=b, class_size=N, freqs_A=fa, freqs_B=fb, cum_A=A, cum_B=B, asked_boundary=b[i]),
                [f"在 {b[i]} 處，甲班讀得 {A[i]}，乙班讀得 {B[i]}。", f"相差 |{A[i]} − {B[i]}| = {ans}。"],
                chart_data=_cumchart(c, b, [('甲班', A), ('乙班', B)], N))


def k_b05b(rng, kind, seed):
    c = rng.choice(CTX[:2])
    st, w = rng.choice(c['starts']), rng.choice(c['widths'])
    b = [st + w * i for i in range(6)]
    while True:
        khi = rng.randint(2, 4)
        klo = rng.randint(1, khi - 1)
        nh = rng.randint(18, 28)
        nl = nh + rng.randint(3, 10)
        fh = _comp(rng, nh, khi + 1) + [0] * (4 - khi)
        fl = _comp(rng, nl, klo + 1) + [0] * (4 - klo)
        H, L = [0] + list(accumulate(fh)), [0] + list(accumulate(fl))
        if all(abs(H[i] - L[i]) >= 2 for i in range(1, 5)):
            break
    hi = rng.choice(['甲班', '乙班'])
    if hi == '甲班':
        A, B, fa, fb, na, nb = H, L, fh, fl, nh, nl
    else:
        A, B, fa, fb, na, nb = L, H, fl, fh, nl, nh
    stem = (f"甲、乙兩班人數不同，圖為兩班{c['attr']}（{c['unit']}，各組含下限不含上限）的累積次數折線圖。"
            f"兩班中{c['attr']}最大的那一{c['cnt']}，在哪一班？")
    choices = [dict(label='A', text='甲班'), dict(label='B', text='乙班'),
               dict(label='C', text='兩班一樣'), dict(label='D', text='無法判斷')]
    return _res(kind, seed, stem, 'single_choice', 'A' if hi == '甲班' else 'B',
                dict(bounds=b, size_A=na, size_B=nb, freqs_A=fa, freqs_B=fb, cum_A=A, cum_B=B,
                     last_group_A=max(i for i in range(5) if fa[i] > 0), last_group_B=max(i for i in range(5) if fb[i] > 0),
                     answer_class=hi),
                ["折線到達最終人數後變成水平，表示之後的組別沒有資料。", "比較兩班折線最後一次上升所在的組別。", f"{hi}的最後一組組界較大，因此最大值在{hi}。"],
                choices=choices, chart_data=_cumchart(c, b, [('甲班', A), ('乙班', B)], max(na, nb)))


# ---------------- m01 ----------------
def k_m01(rng, kind, seed):
    c, b, f, N = _setup(rng, totals=P)
    cum = list(accumulate(f))
    cp = _cumpct(f, N)[1:]
    i = rng.randint(0, 3)
    j = rng.randint(0, 4)
    keep = {i, j, j - 1}
    rows = []
    for r in range(5):
        cc = str(cum[r]) if r == i else '★'
        pp = str(cp[r]) if (r in keep or rng.random() < 0.5) else '★'
        rows.append([_iv(b, r), '★', cc, pp])
    td = dict(headers=[f"{c['attr']}（{c['unit']}）", "次數", "累積次數", "累積相對次數（%）"], rows=rows)
    stem = f"下表為「{c['scene']}」的次數分配表（★表示未標示的數值）。第 {j + 1} 組（{_iv(b, j)}）有幾{c['cnt']}？"
    prev = cp[j - 1] if j > 0 else 0
    return _res(kind, seed, stem, 'number', str(f[j]),
                dict(total=N, bounds=b, freqs=f, cum=cum, cum_rel_pct=cp, known_row=i, target_group=j),
                [f"由第 {i + 1} 列：總數 = {cum[i]} ÷ {cp[i]}% = {N}。", f"第 {j + 1} 組相對次數 = {cp[j]}% − {prev}% = {cp[j] - prev}%。", f"{N} × {cp[j] - prev}% = {f[j]}。"],
                table_data=td)


# ---------------- m02 (SVG) ----------------
def _wrap(W, H, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>{body}</svg>')


def _t(x, y, s, anc='middle', size=20):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anc}" fill="#111111">{s}</text>'


def _pie(freqs, names, show, title):
    cx, cy, r = 225, 282, 170
    cols = ['#cfe3f7', '#f7d9c4', '#d5ecd0', '#f3e3a8', '#e3d0ee']
    tot = sum(freqs)
    a = -math.pi / 2
    body = _t(360, 40, title, 'middle', 22)
    for i, f in enumerate(freqs):
        e = a + 2 * math.pi * f / tot
        x1, y1 = cx + r * math.cos(a), cy + r * math.sin(a)
        x2, y2 = cx + r * math.cos(e), cy + r * math.sin(e)
        large = 1 if e - a > math.pi else 0
        body += (f'<path d="M{cx} {cy} L{x1:.1f} {y1:.1f} A{r} {r} 0 {large} 1 {x2:.1f} {y2:.1f} Z" '
                 f'fill="{cols[i % 5]}" stroke="#333333" stroke-width="2"/>')
        # Fixed legend: every interval gets its own row, only supplied percentages printed.
        ly = 132 + i * 64
        body += f'<rect x="447" y="{ly-21}" width="24" height="24" fill="{cols[i]}" stroke="#333"/>'
        body += _t(485, ly, names[i], 'start', 23)
        if i in show:
            body += _t(642, ly, f"{show[i]}%", 'end', 23)
        a = e
    return _wrap(720, 490, body)


def _cumsvg(b, cum, ymaxv, labels, hollow, c, title):
    L, R, T, B = 110, 670, 90, 420
    n = len(b)
    xs = [L + (R - L) * i / (n - 1) for i in range(n)]
    ys = [B - (B - T) * v / ymaxv for v in cum]
    body = _t(360, 36, title, 'middle', 22)
    body += _t(L, T - 24, f"累積{c['cnt']}數", 'middle')
    body += f'<line x1="{L}" y1="{T}" x2="{L}" y2="{B}" stroke="#222222" stroke-width="2"/>'
    body += f'<line x1="{L}" y1="{B}" x2="{R}" y2="{B}" stroke="#222222" stroke-width="2"/>'
    body += _t(L - 10, B + 6, "0", 'end')
    for i in range(n):
        body += f'<line x1="{xs[i]:.1f}" y1="{B}" x2="{xs[i]:.1f}" y2="{B + 8}" stroke="#222222" stroke-width="2"/>'
        body += _t(xs[i], B + 34, str(b[i]))
    body += _t((L + R) / 2, B + 76, f"{c['attr']}（{c['unit']}）")
    pts = " ".join(f"{xs[i]:.1f},{ys[i]:.1f}" for i in range(n))
    body += f'<polyline points="{pts}" fill="none" stroke="#1f6fb5" stroke-width="3"/>'
    for i in range(n):
        if i in hollow:
            body += f'<circle cx="{xs[i]:.1f}" cy="{ys[i]:.1f}" r="8" fill="#ffffff" stroke="#c0392b" stroke-width="3"/>'
        else:
            body += f'<circle cx="{xs[i]:.1f}" cy="{ys[i]:.1f}" r="5" fill="#1f6fb5"/>'
        if i in labels:
            body += _t(xs[i] - 14, ys[i] - 14, labels[i], 'end')
    return _wrap(720, 520, body)


def _m02_base(rng):
    c, b, f, N = _setup(rng, totals=P, lo=lambda N: -(-N // 10))
    pct = [x * 100 // N for x in f]
    cum = [0] + list(accumulate(f))
    names = [_iv(b, i) for i in range(5)]
    return c, b, f, N, pct, cum, names


def k_m02a(rng, kind, seed):
    c, b, f, N, pct, cum, names = _m02_base(rng)
    d = [_pie(f, names, {0: pct[0], 1: pct[1]}, f"各組相對次數（單位：{c['unit']}）"),
         _cumsvg(b, cum, N, {2: f"{cum[2]}{c['cnt']}"}, set(), c, "累積次數折線圖")]
    stem = (f"「{c['scene']}」的{c['attr']}（{c['unit']}）資料，圓形圖標出第 1 組占 {pct[0]}%、第 2 組占 {pct[1]}%（其餘未標）；"
            f"折線圖標出累積到 {b[2]} 時共 {cum[2]} {c['cnt']}。全部共有幾{c['cnt']}？")
    return _res(kind, seed, stem, 'number', str(N),
                dict(total=N, bounds=b, freqs=f, rel_pct=pct, cum=cum, shown_pie={0: pct[0], 1: pct[1]}, shown_cum={b[2]: cum[2]}),
                [f"前兩組合計 {pct[0]}% + {pct[1]}% = {pct[0] + pct[1]}%。", f"這兩組共 {cum[2]} {c['cnt']}。", f"總數 = {cum[2]} ÷ {pct[0] + pct[1]}% = {N}。"],
                diagram=d)


def k_m02b(rng, kind, seed):
    c, b, f, N, pct, cum, names = _m02_base(rng)
    d = [_pie(f, names, {0: pct[0], 3: pct[3]}, f"各組相對次數（單位：{c['unit']}）"),
         _cumsvg(b, cum, N, {4: f"{cum[4]}{c['cnt']}"}, set(), c, "累積次數折線圖")]
    ans = f[1] + f[2]
    stem = (f"「{c['scene']}」共 {N} {c['cnt']}，{c['attr']}（{c['unit']}）分 5 組。圓形圖標出第 1 組占 {pct[0]}%、第 4 組占 {pct[3]}%；"
            f"折線圖標出累積到 {b[4]} 時共 {cum[4]} {c['cnt']}。第 2、3 組合計有幾{c['cnt']}？")
    return _res(kind, seed, stem, 'number', str(ans),
                dict(total=N, bounds=b, freqs=f, rel_pct=pct, cum=cum, shown_pie={0: pct[0], 3: pct[3]}, shown_cum={b[4]: cum[4]}),
                [f"第 1 組 {N} × {pct[0]}% = {f[0]}，第 4 組 {N} × {pct[3]}% = {f[3]}。", f"累積到 {b[4]} 共 {cum[4]}，包含前四組。", f"第 2、3 組合計 = {cum[4]} − {f[0]} − {f[3]} = {ans}。"],
                diagram=d)


def k_m02c(rng, kind, seed):
    c, b, f, N, pct, cum, names = _m02_base(rng)
    d = [_pie(f, names, {3: pct[3], 4: pct[4]}, f"各組相對次數（單位：{c['unit']}）"),
         _cumsvg(b, cum, N, {3: "a"}, {3}, c, "累積次數折線圖")]
    stem = (f"「{c['scene']}」共 {N} {c['cnt']}，{c['attr']}（{c['unit']}）分 5 組。圓形圖標出第 4 組占 {pct[3]}%、第 5 組占 {pct[4]}%；"
            f"折線圖中累積到 {b[3]} 的{c['cnt']}數記為 a。求 a。")
    return _res(kind, seed, stem, 'number', str(cum[3]),
                dict(total=N, bounds=b, freqs=f, rel_pct=pct, cum=cum, shown_pie={3: pct[3], 4: pct[4]}, hidden_a_boundary=b[3]),
                [f"第 4、5 組合計占 {pct[3] + pct[4]}%，共 {N * (pct[3] + pct[4]) // 100} {c['cnt']}。", f"a 是前三組的累積數：a = {N} − {N * (pct[3] + pct[4]) // 100} = {cum[3]}。"],
                diagram=d)


# ---------------- ch5 ----------------
def k_e01(rng, kind, seed):
    m = rng.choice((4, 5, 10))
    w = rng.randint(8, 40)
    N = m * w
    k = rng.randint(2, m)
    p = 100 // m
    stem = (f"某競賽共 {N} 人參加，依名次由高到低平均分成 {m} 個等級（每級人數相同）：名次在前 {p}%（含）為第 1 級，"
            f"其後每 {p}% 為下一級，依此類推。小安原本是第 {k} 級中名次最後的人，若想進入第 1 級，至少要進步幾個名次？")
    return _res(kind, seed, stem, 'number', str((k - 1) * w),
                dict(total=N, levels=m, per_level=w, percent_per_level=p, old_level=k, old_rank=k * w, needed_rank=w),
                [f"每級有 {N} × {p}% = {w} 人。", f"原名次為 {k} × {w} = {k * w}，第 1 級最後一名為 {w}。", f"至少進步 {k * w} − {w} = {(k - 1) * w} 個名次。"])


def _sug(rng, uniq=False):
    c, b, f, N = _setup(rng, uniq=uniq, totals=P, ctx=SUG)
    cp = _cumpct(f, N)
    td = dict(headers=["類別", f"{c['attr']}（{c['unit']}）"], rows=[[SUGNAMES[i], _iv(b, i)] for i in range(5)])
    return c, b, f, N, cp, td


def k_l01(rng, kind, seed):
    c, b, f, N, cp, td = _sug(rng, True)
    g = f.index(max(f))
    pg = cp[g + 1] - cp[g]
    stem = (f"圖為某飲料店部分{c['cnt']}數的{c['attr']}累積相對次數折線圖（各組含下限不含上限），下表為各類別的範圍。"
            f"相對次數最大的類別（只有一個），其含糖量下限為多少{c['unit']}？相對次數是多少 %？")
    fields = [dict(key='lower', label=f"該類別下限（{c['unit']}）", mode='number'),
              dict(key='percent', label="該類別相對次數（%）", mode='number')]
    return _res(kind, seed, stem, 'multi_field', dict(lower=str(b[g]), percent=str(pg)),
                dict(total=N, bounds=b, freqs=f, cum_rel_pct=cp, categories=SUGNAMES, answer_group=g),
                ["各組相對次數 = 相鄰兩個累積相對次數的差。", f"最大的是「{SUGNAMES[g]}」：{cp[g + 1]}% − {cp[g]}% = {pg}%。", f"下限為 {b[g]}。"],
                fields=fields, chart_data=_pctchart(c, b, cp), table_data=td)


def k_l02(rng, kind, seed):
    c, b, f, N, cp, td = _sug(rng)
    pg = 100 - cp[4]
    stem = (f"某飲料店抽查 {N} {c['cnt']}飲料的{c['attr']}，累積相對次數折線圖如圖（各組含下限不含上限），類別範圍如下表。"
            f"含糖量最高的類別「{SUGNAMES[4]}」有幾{c['cnt']}？")
    return _res(kind, seed, stem, 'number', str(f[4]),
                dict(total=N, bounds=b, freqs=f, cum_rel_pct=cp, categories=SUGNAMES),
                [f"最高類別的相對次數 = 100% − {cp[4]}% = {pg}%。", f"{N} × {pg}% = {f[4]}。"],
                chart_data=_pctchart(c, b, cp), table_data=td)


def k_l03(rng, kind, seed):
    c, b, f, N, cp, td = _sug(rng)
    j = rng.randint(0, 3)
    w = b[1] - b[0]
    T = b[j] + rng.randint(1, w - 1)
    ans = N * (100 - cp[j + 1]) // 100
    stem = (f"某飲料店抽查 {N} {c['cnt']}飲料，{c['attr']}（{c['unit']}）的累積相對次數折線圖如圖（各組含下限不含上限）。"
            f"此題設定每{c['cnt']}含糖量不超過 {T} {c['unit']}。只計算整組都大於 {T} 的組別，至少有幾{c['cnt']}確定超過設定值？"
            f"（{_iv(b, j)} 這組內的分布未知，不可假設。）")
    return _res(kind, seed, stem, 'number', str(ans),
                dict(total=N, bounds=b, freqs=f, cum_rel_pct=cp, threshold=T, threshold_group=j, certain_from_boundary=b[j + 1]),
                [f"{T} 落在 {_iv(b, j)} 之內，這組不一定都超過。", f"整組都超過的是 {b[j + 1]} 以上，相對次數 100% − {cp[j + 1]}% = {100 - cp[j + 1]}%。", f"{N} × {100 - cp[j + 1]}% = {ans}。"],
                chart_data=_pctchart(c, b, cp))


K = {
    '51_b01a': k_b01a, '51_b01b': k_b01b, '51_b01c': k_b01c,
    '51_b02a': k_b02a, '51_b02b': k_b02b, '51_b02c': k_b02c,
    '51_b03a': k_b03a, '51_b03b': k_b03b,
    '51_b04a': k_b04a, '51_b04b': k_b04b,
    '51_b05a': k_b05a, '51_b05b': k_b05b,
    '51_m01': k_m01, '51_m02a': k_m02a, '51_m02b': k_m02b, '51_m02c': k_m02c,
    'ch5_e01': k_e01, 'ch5_l01': k_l01, 'ch5_l02': k_l02, 'ch5_l03': k_l03,
}


def generate(kind, seed):
    if kind not in K:
        raise KeyError(kind)
    rng = random.Random(kind + str(seed))
    return K[kind](rng, kind, seed)