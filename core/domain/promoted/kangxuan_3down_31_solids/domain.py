from __future__ import annotations
# Sonnet abstract-contract part a
"""Candidate generators for Kangxuan 3-down, chapter 3, section 3-1 (part A).

Eleven deterministic operations (orders 3..13) following 3-1a.contract.json.
Standard library only.  Every figure is an original SVG drawn from real 3D
coordinates (or exact net geometry); hidden edges are dashed and requested
numeric answers are never printed in a figure.

Public API
    build(*, seed, domain_operation, constraints=None) -> dict
    validate(built) -> True (raises ValueError on any mismatch / tampering)
    adapt(built) -> payload dict
    generate(order, seed) -> payload dict
    instance(domain_operation_or_order, seed) -> raw instance (with geometry)

``constraints`` is accepted for interface compatibility; the output is a pure
function of (domain_operation, seed) so that validate() can rebuild it.
"""
import functools
import hashlib
import math
import random
from fractions import Fraction
_chunk_a_DOMAIN_KEY = 'junior_kangxuan_3down_31_solids'
_chunk_a_YES, _chunk_a_NO = ('是', '否')
_chunk_a__SK_REL = 'jh_數學3下_SpatialVerticalParallelAndSkewRelationships'
_chunk_a__SK_SOL = 'jh_數學3下_SolidFigures'
_chunk_a__PFX = 'junior_high_math_jh_3_down_3-1_'
_chunk_a_SPECS: dict = {}
for _o, _sk, _kind, _stage, _anchor, _modes in [(3, _chunk_a__SK_REL, 'in_class_practice', 'advanced', 'in_class_practice_003_003', ['yes_no']), (4, _chunk_a__SK_REL, 'in_class_practice', 'advanced', 'in_class_practice_004_004', ['yes_no']), (5, _chunk_a__SK_REL, 'in_class_practice', 'advanced', 'in_class_practice_005_005', ['yes_no']), (6, _chunk_a__SK_REL, 'in_class_practice', 'advanced', 'in_class_practice_006_006', ['A_B_C_D', 'A_B_C_D']), (7, _chunk_a__SK_SOL, 'in_class_practice', 'advanced', 'in_class_practice_007_007', ['number'] * 9 + ['expression'] * 3), (8, _chunk_a__SK_SOL, 'in_class_practice', 'advanced', 'in_class_practice_008_008', ['yes_no'] * 6), (9, _chunk_a__SK_SOL, 'textbook_example', 'basic', 'example_001_009', ['number', 'number']), (10, _chunk_a__SK_SOL, 'in_class_practice', 'advanced', 'in_class_practice_009_010', ['number', 'number']), (11, _chunk_a__SK_SOL, 'textbook_example', 'basic', 'example_002_011', ['expression', 'expression']), (12, _chunk_a__SK_SOL, 'in_class_practice', 'advanced', 'in_class_practice_010_012', ['expression', 'expression']), (13, _chunk_a__SK_SOL, 'in_class_practice', 'advanced', 'in_class_practice_011_013', ['yes_no'] * 4)]:
    _chunk_a_SPECS[f'junior_kx_3down_31_src{_o:02d}'] = {'order': _o, 'skill_id': _sk, 'source_kind': _kind, 'stage': _stage, 'source_anchor_id': _chunk_a__PFX + _anchor, 'modes': _modes}
_chunk_a_ORDER_TO_OP = {v['order']: k for k, v in _chunk_a_SPECS.items()}

def _chunk_a__sub(a, b):
    return tuple((x - y for x, y in zip(a, b)))

def _chunk_a__dot(a, b):
    return sum((x * y for x, y in zip(a, b)))

def _chunk_a__cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

def _chunk_a__mul(a, k):
    return tuple((x * k for x in a))

def _chunk_a__unit(v):
    n = math.sqrt(sum((float(x) ** 2 for x in v)))
    return tuple((float(x) / n for x in v))

def _chunk_a__face_normal(pts, face):
    p0, p1, p2 = (pts[n] for n in face[:3])
    return _chunk_a__cross(_chunk_a__sub(p1, p0), _chunk_a__sub(p2, p0))

def _chunk_a__planes_perpendicular(pts, f1, f2):
    return _chunk_a__dot(_chunk_a__face_normal(pts, f1), _chunk_a__face_normal(pts, f2)) == 0

def _chunk_a__line_plane_relation(p0, p1, q0, q1, q2):
    d = _chunk_a__sub(p1, p0)
    n = _chunk_a__cross(_chunk_a__sub(q1, q0), _chunk_a__sub(q2, q0))
    if _chunk_a__dot(n, d) != 0:
        return 'intersect'
    return 'contained' if _chunk_a__dot(n, _chunk_a__sub(p0, q0)) == 0 else 'parallel'

def _chunk_a__line_line_relation(a0, a1, b0, b1):
    d0, d1 = (_chunk_a__sub(a1, a0), _chunk_a__sub(b1, b0))
    c = _chunk_a__cross(d0, d1)
    if c == (0, 0, 0):
        return 'same' if _chunk_a__cross(_chunk_a__sub(b0, a0), d0) == (0, 0, 0) else 'parallel'
    return 'intersect' if _chunk_a__dot(_chunk_a__sub(b0, a0), c) == 0 else 'skew'

def _chunk_a__fmt_num(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f'{x.numerator}/{x.denominator}'

def _chunk_a__simplify_sqrt(n):
    k, m, f = (1, n, 2)
    while f * f <= m:
        while m % (f * f) == 0:
            m //= f * f
            k *= f
        f += 1
    return (k, m)

def _chunk_a__sqrt_expr(n):
    k, m = _chunk_a__simplify_sqrt(n)
    if m == 1:
        return str(k)
    return f'sqrt({m})' if k == 1 else f'{k}*sqrt({m})'

def _chunk_a__part(key, mode, **extra):
    p = {'key': key, 'mode': mode}
    if mode == 'number':
        p.update(checker='rational_checker', comparison='numeric_equivalence')
    elif mode == 'expression':
        p.update(checker='symbolic_expression_checker', comparison='mathematical_equivalence', accept_exact_pi=True, accept_radical=True)
    elif mode == 'yes_no':
        p.update(checker='text_short_checker', comparison='normalized_string', input_mode='select', choices=[_chunk_a_YES, _chunk_a_NO])
    elif mode in ('A_B_C', 'A_B_C_D'):
        p.update(checker='text_short_checker', comparison='normalized_string', input_mode='select', choices=list(mode.replace('_', '')))
    p.update(extra)
    return p
_chunk_a__FONT = 'Noto Sans TC, Microsoft JhengHei, Arial, sans-serif'
_chunk_a__C = _chunk_a__unit((0.35, -1.0, 0.45))
_chunk_a__R = _chunk_a__unit(_chunk_a__cross((0, 0, 1), _chunk_a__C))
_chunk_a__U = _chunk_a__cross(_chunk_a__C, _chunk_a__R)

def _chunk_a__proj(p):
    return (_chunk_a__dot(p, _chunk_a__R), -_chunk_a__dot(p, _chunk_a__U))

def _chunk_a__esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def _chunk_a__txt(x, y, s, size=16, anchor='middle', fill='#111827', weight='normal'):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{weight}" font-family="{_chunk_a__FONT}">{_chunk_a__esc(s)}</text>'

def _chunk_a__ln(x1, y1, x2, y2, color='#111827', w=2.2, dash=False):
    d = ' stroke-dasharray="6 5"' if dash else ''
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{d}/>'

def _chunk_a__poly(points, fill='none', stroke='#111827', w=2.0, opacity=1.0):
    pts = ' '.join((f'{x:.1f},{y:.1f}' for x, y in points))
    return f'<polygon points="{pts}" fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round"/>'

def _chunk_a__svg(W, H, body, title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{_chunk_a__esc(title)}"><rect width="{W}" height="{H}" fill="#ffffff"/>' + ''.join(body) + '</svg>'

def _chunk_a__solid_svg(pts, faces, *, vlabels=None, fills=(), segments=(), dims=(), texts3d=(), dots=(), legend=(), W=460, H=340, top_pad=0, visibility=True, title='立體圖形示意圖'):
    P = {k: tuple((float(c) for c in v)) for k, v in pts.items()}

    def pt3(x):
        return P[x] if isinstance(x, str) else tuple((float(c) for c in x))
    allv = list(P.values())
    ctr = tuple((sum((p[i] for p in allv)) / len(allv) for i in range(3)))
    edge_vis, edge_order = ({}, [])
    for f in faces:
        vs = [P[x] for x in f]
        cen = tuple((sum((v[i] for v in vs)) / len(vs) for i in range(3)))
        nrm = _chunk_a__cross(_chunk_a__sub(vs[1], vs[0]), _chunk_a__sub(vs[2], vs[0]))
        if _chunk_a__dot(nrm, _chunk_a__sub(cen, ctr)) < 0:
            nrm = tuple((-c for c in nrm))
        vis = True if not visibility else _chunk_a__dot(nrm, _chunk_a__C) > 1e-09
        for i, a in enumerate(f):
            b = f[(i + 1) % len(f)]
            key = (a, b) if a < b else (b, a)
            if key not in edge_vis:
                edge_vis[key] = False
                edge_order.append(key)
            if vis:
                edge_vis[key] = True
    anchors = [_chunk_a__proj(p) for p in allv]
    for s in segments:
        anchors += [_chunk_a__proj(pt3(s[0])), _chunk_a__proj(pt3(s[1]))]
    for t in texts3d:
        anchors.append(_chunk_a__proj(pt3(t[0])))
    for d in dots:
        anchors.append(_chunk_a__proj(pt3(d[0])))
    xs, ys = ([a[0] for a in anchors], [a[1] for a in anchors])
    m = 52
    k = min((W - 2 * m) / max(max(xs) - min(xs), 1e-06), (H - top_pad - 2 * m) / max(max(ys) - min(ys), 1e-06), 70.0)
    ox = W / 2 - k * (max(xs) + min(xs)) / 2
    oy = top_pad + (H - top_pad) / 2 - k * (max(ys) + min(ys)) / 2

    def S(p3):
        x, y = _chunk_a__proj(p3)
        return (ox + k * x, oy + k * y)
    scr = {n: S(p) for n, p in P.items()}
    sc = (sum((p[0] for p in scr.values())) / len(scr), sum((p[1] for p in scr.values())) / len(scr))

    def away(pos, dist):
        dx, dy = (pos[0] - sc[0], pos[1] - sc[1])
        n = math.hypot(dx, dy) or 1.0
        return (pos[0] + dx / n * dist, pos[1] + dy / n * dist)
    placed = []

    def place(pos, dist):
        x, y = away(pos, dist)
        for _ in range(10):
            if all((math.hypot(x - px, y - py) >= 18 for px, py in placed)):
                break
            x, y = away((x, y), 9)
        placed.append((x, y))
        return (x, y)
    body = []
    for fnames, color in fills:
        body.append(_chunk_a__poly([scr[n] for n in fnames], fill=color, stroke='none', opacity=0.45))
    for key in edge_order:
        if not edge_vis[key]:
            (x1, y1), (x2, y2) = (scr[key[0]], scr[key[1]])
            body.append(_chunk_a__ln(x1, y1, x2, y2, '#6b7280', 1.8, True))
    for key in edge_order:
        if edge_vis[key]:
            (x1, y1), (x2, y2) = (scr[key[0]], scr[key[1]])
            body.append(_chunk_a__ln(x1, y1, x2, y2, '#111827', 2.2, False))
    for s in segments:
        (x1, y1), (x2, y2) = (S(pt3(s[0])), S(pt3(s[1])))
        body.append(_chunk_a__ln(x1, y1, x2, y2, s[2], s[3], s[4]))
    for d in dots:
        x, y = S(pt3(d[0]))
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{d[1]}"/>')
    texts = []
    for t in texts3d:
        x, y = S(pt3(t[0]))
        x, y = (x + t[2][0], y + t[2][1])
        placed.append((x, y))
        texts.append(_chunk_a__txt(x, y, t[1], 16, t[4] if len(t) > 4 else 'middle', t[3], 'bold'))
    for a, b, text, color in dims:
        mid = ((S(pt3(a))[0] + S(pt3(b))[0]) / 2, (S(pt3(a))[1] + S(pt3(b))[1]) / 2)
        x, y = place(mid, 24)
        texts.append(_chunk_a__txt(x, y + 5, text, 15, 'middle', color, 'bold'))
    names = list(P) if vlabels is None else list(vlabels)
    for n in names:
        x, y = place(scr[n], 18)
        label = n if vlabels is None else vlabels[n]
        texts.append(_chunk_a__txt(x, y + 5, label, 17, 'middle', '#111827', 'bold'))
    body += texts
    for i, (color, text) in enumerate(legend):
        body.append(f'<rect x="12" y="{8 + 22 * i}" width="18" height="14" fill="{color}" fill-opacity="0.6" stroke="#374151" stroke-width="1"/>')
        body.append(_chunk_a__txt(38, 20 + 22 * i, text, 15, 'start'))
    return _chunk_a__svg(W, H, body, title)

def _chunk_a__prism_geometry(base_xy, names_b, names_t, height):
    pts = {}
    for nm, (x, y) in zip(names_b, base_xy):
        pts[nm] = (x, y, 0)
    for nm, (x, y) in zip(names_t, base_xy):
        pts[nm] = (x, y, height)
    n = len(base_xy)
    faces = [list(names_b), list(names_t)]
    for i in range(n):
        faces.append([names_b[i], names_b[(i + 1) % n], names_t[(i + 1) % n], names_t[i]])
    return (pts, faces)

def _chunk_a__pyramid_geometry(base_xy, names_b, apex, apex_xyz):
    pts = {nm: (x, y, 0) for nm, (x, y) in zip(names_b, base_xy)}
    pts[apex] = apex_xyz
    n = len(base_xy)
    faces = [list(names_b)] + [[names_b[i], names_b[(i + 1) % n], apex] for i in range(n)]
    return (pts, faces)

def _chunk_a__cuboid_geometry(l, w, h):
    pts = {'A': (0, 0, 0), 'B': (l, 0, 0), 'C': (l, w, 0), 'D': (0, w, 0), 'E': (0, 0, h), 'F': (l, 0, h), 'G': (l, w, h), 'H': (0, w, h)}
    faces = [list('ABCD'), list('EFGH'), list('ABFE'), list('BCGF'), list('CDHG'), list('DAEH')]
    return (pts, faces)
_chunk_a__TRI_BASES = [[(0, 0), (4, 0), (0, 3)], [(0, 0), (4, 0), (1, 3)], [(0, 0), (5, 0), (2, 3)], [(0, 0), (6, 0), (2, 4)], [(0, 0), (4, 0), (4, 3)]]

def _chunk_a__op03(rng):
    solid = rng.choice(['prism', 'pyramid'])
    if solid == 'prism':
        if rng.choice(['rect', 'tri']) == 'rect':
            l, w = (rng.randint(3, 6), rng.randint(2, 5))
            base = [(0, 0), (l, 0), (l, w), (0, w)]
            nb, nt = (list('ABCD'), list('EFGH'))
        else:
            base = list(rng.choice(_chunk_a__TRI_BASES))
            nb, nt = (list('ABC'), list('DEF'))
        height = rng.randint(3, 6)
        pts, faces = _chunk_a__prism_geometry(base, nb, nt, height)
        n = len(base)
        lat = 2 + rng.randrange(n)
        i1, i2 = (lat, 0) if rng.choice(['base', 'lat']) == 'base' else (lat, 2 + (lat - 1) % n)
        intro = f"如圖為一個直角柱（側稜與底面垂直），底面為 {''.join(nb)}，頂面為 {''.join(nt)}。"
    else:
        a, hh = (rng.choice([2, 3]), rng.randint(3, 6))
        base = [(0, 0), (2 * a, 0), (2 * a, 2 * a), (0, 2 * a)]
        pts, faces = _chunk_a__pyramid_geometry(base, list('ABCD'), 'P', (a, a, hh))
        lat = 1 + rng.randrange(4)
        i1, i2 = (lat, 0) if rng.choice(['base', 'lat']) == 'base' else (lat, 1 + lat % 4)
        intro = '如圖為一個正四角錐（頂點 P 在底面中心的正上方，側面是傾斜的三角形），底面為正方形 ABCD。'

    def nm(i):
        return ''.join(faces[i])

    def role(i):
        return '底面' if i == 0 else '側面'
    n1, n2 = (_chunk_a__face_normal(pts, faces[i1]), _chunk_a__face_normal(pts, faces[i2]))
    perp = _chunk_a__dot(n1, n2) == 0
    legend = [('#7aa7ff', f'{role(i1)} {nm(i1)}'), ('#ffb26b', f'{role(i2)} {nm(i2)}')]
    svg = _chunk_a__solid_svg(pts, faces, fills=[(faces[i1], '#7aa7ff'), (faces[i2], '#ffb26b')], legend=legend, top_pad=62)
    lines = [intro, f'(1) 平面 {nm(i1)}（{role(i1)}）與平面 {nm(i2)}（{role(i2)}）是否互相垂直？（請選：是／否）']
    sol = [f'平面 {nm(i1)} 的法向量 n1 = {n1}，平面 {nm(i2)} 的法向量 n2 = {n2}。', f'n1·n2 = {_chunk_a__dot(n1, n2)}，' + ('內積為 0，兩平面互相垂直。' if perp else '內積不為 0，兩平面不垂直。')]
    return {'lines': lines, 'parts': [_chunk_a__part('part_1', 'yes_no')], 'answer': {'part_1': _chunk_a_YES if perp else _chunk_a_NO}, 'solution': sol, 'svg': svg, 'params': {'solid': solid, 'pts': pts, 'faces': faces, 'pair': (i1, i2)}}

def _chunk_a__op04(rng):
    ln, lm = rng.choice([('L', 'M'), ('L', 'N'), ('M', 'N')])
    pl = rng.choice(['E', 'F', 'S'])
    inplane = rng.choice([True, False])
    a, b = rng.choice([(1, 0), (0, 1), (1, 1), (2, 1), (1, 2), (1, -1), (-1, 1), (2, -1)])
    c = 0 if inplane else rng.choice([2, 3])
    d = (a, b, c)
    perp = _chunk_a__dot((0, 0, 1), d) == 0
    ud = _chunk_a__unit(d)
    pts = {'p1': (-4, -3, 0), 'p2': (4, -3, 0), 'p3': (4, 3, 0), 'p4': (-4, 3, 0)}
    faces = [['p1', 'p2', 'p3', 'p4']]
    blue, red = ('#1d4ed8', '#dc2626')
    top = (0, 0, 4.4)
    segs = [((0, 0, 0), top, blue, 3.2, False), ((0, 0, -2.4), (0, 0, 0), blue, 3.2, True)]
    if inplane:
        mend = _chunk_a__mul(ud, 2.6)
        segs.append((_chunk_a__mul(ud, -2.6), mend, red, 3.2, False))
    else:
        mend = _chunk_a__mul(ud, 3.2)
        segs.append(((0, 0, 0), mend, red, 3.2, False))
        segs.append((_chunk_a__mul(ud, -1.6), (0, 0, 0), red, 3.2, True))
    texts = [(top, ln, (0, -10), blue), (mend, lm, (12, -8), red), ((0, 0, 0), 'P', (-16, 20), '#111827'), ((3, -3, 0), f'平面 {pl}', (0, 28), '#111827')]
    svg = _chunk_a__solid_svg(pts, faces, vlabels={}, segments=segs, texts3d=texts, dots=[((0, 0, 0), '#111827')], visibility=False, W=460, H=340)
    stmt = f'直線 {lm} 在平面 {pl} 上，且通過 P 點。' if inplane else f'直線 {lm} 通過 P 點，但不在平面 {pl} 上。'
    lines = [f'如圖，直線 {ln} 垂直平面 {pl} 於 P 點。', stmt, f'(1) 直線 {ln} 與直線 {lm} 是否互相垂直？（請選：是／否）']
    sol = [f'直線 {ln} 的方向向量為 (0, 0, 1)，直線 {lm} 的方向向量為 {d}。', '兩方向向量內積為 %d，' % _chunk_a__dot((0, 0, 1), d) + ('且兩直線相交於 P，故互相垂直。' if perp else '不為 0，故不垂直。')]
    return {'lines': lines, 'parts': [_chunk_a__part('part_1', 'yes_no')], 'answer': {'part_1': _chunk_a_YES if perp else _chunk_a_NO}, 'solution': sol, 'svg': svg, 'params': {'direction': d, 'in_plane': inplane, 'normal': (0, 0, 1)}}

def _chunk_a__op05(rng):
    l, w, h = rng.sample(range(2, 8), 3)
    pts, faces = _chunk_a__cuboid_geometry(l, w, h)
    edges = [('A', 'B'), ('B', 'C'), ('C', 'D'), ('D', 'A'), ('E', 'F'), ('F', 'G'), ('G', 'H'), ('H', 'E'), ('A', 'E'), ('B', 'F'), ('C', 'G'), ('D', 'H')]
    want = rng.choice(['parallel', 'parallel', 'contained', 'intersect'])

    def rel(e, f):
        return _chunk_a__line_plane_relation(pts[e[0]], pts[e[1]], pts[f[0]], pts[f[1]], pts[f[2]])
    pairs = [(e, f) for e in edges for f in faces if rel(e, f) == want]
    e, f = rng.choice(pairs)
    en = ''.join(e) if rng.random() < 0.5 else ''.join(e[::-1])
    r = rng.randrange(4)
    fr = f[r:] + f[:r]
    fn = ''.join(fr)
    relation = rel(e, fr)
    seg = (e[0], e[1], '#dc2626', 4.6, False)
    legend = [('#dc2626', f'直線 {en}'), ('#93c5fd', f'平面 {fn}')]
    svg = _chunk_a__solid_svg(pts, faces, fills=[(f, '#93c5fd')], segments=[seg], legend=legend, top_pad=62)
    lines = ['如圖為長方體 ABCD-EFGH，八個頂點皆已標示。', f'(1) 直線 {en} 與平面 {fn} 是否平行？（若直線落在平面上，不算平行。請選：是／否）']
    word = {'parallel': '直線與平面沒有交點且不在平面上，所以平行。', 'contained': '直線整條落在平面上，不算平行。', 'intersect': '直線與平面相交於一點，不平行。'}[relation]
    return {'lines': lines, 'parts': [_chunk_a__part('part_1', 'yes_no')], 'answer': {'part_1': _chunk_a_YES if relation == 'parallel' else _chunk_a_NO}, 'solution': [word], 'svg': svg, 'params': {'pts': pts, 'edge': e, 'face': fr, 'dims': (l, w, h), 'relation': relation}}

def _chunk_a__en(e):
    return 'V' + (e[0] if e[1] == 'V' else e[1]) if 'V' in e else e[0] + e[1]

def _chunk_a__op06(rng):
    a, hh = (rng.choice([2, 3]), rng.randint(3, 6))
    pts = {'P': (0, 0, 0), 'Q': (2 * a, 0, 0), 'R': (2 * a, 2 * a, 0), 'S': (0, 2 * a, 0), 'V': (a, a, hh)}
    base_e = [('P', 'Q'), ('Q', 'R'), ('R', 'S'), ('S', 'P')]
    alle = base_e + [(b, 'V') for b in 'PQRS']
    given = rng.choice(base_e)
    rel = {e: _chunk_a__line_line_relation(pts[given[0]], pts[given[1]], pts[e[0]], pts[e[1]]) for e in alle if e != given}
    par = [e for e, r in rel.items() if r == 'parallel']
    skw = [e for e, r in rel.items() if r == 'skew']
    c1, d1 = (rng.choice(par), rng.sample([e for e, r in rel.items() if r != 'parallel'], 3))
    c2, d2 = (rng.choice(skw), rng.sample([e for e, r in rel.items() if r != 'skew'], 3))
    o1, o2 = ([c1] + d1, [c2] + d2)
    rng.shuffle(o1)
    rng.shuffle(o2)
    L = 'ABCD'
    gname = _chunk_a__en(given)

    def opt_line(opts):
        return '\u3000'.join((f'({L[i]}) 直線 {_chunk_a__en(e)}' for i, e in enumerate(opts)))
    _, faces = _chunk_a__pyramid_geometry([(0, 0), (1, 0), (1, 1), (0, 1)], list('PQRS'), 'V', (0, 0, 1))
    svg = _chunk_a__solid_svg(pts, faces, segments=[(given[0], given[1], '#dc2626', 4.6, False)], legend=[('#dc2626', f'直線 {gname}')], top_pad=40)
    lines = ['如圖為正四角錐 V-PQRS，底面為正方形 PQRS，頂點為 V。（直線指通過兩點的整條直線）', f'(1) 下列哪一條直線與直線 {gname} 平行？', opt_line(o1), f'(2) 下列哪一條直線與直線 {gname} 歪斜？', opt_line(o2)]
    sol = [f'與 {gname} 平行的只有底面的對邊 {_chunk_a__en(c1)}。', f'與 {gname} 既不平行也不相交的歪斜直線有 ' + '、'.join((_chunk_a__en(e) for e in skw)) + '；選項中只有 ' + _chunk_a__en(c2) + '。']
    return {'lines': lines, 'parts': [_chunk_a__part('part_1', 'A_B_C_D'), _chunk_a__part('part_2', 'A_B_C_D')], 'answer': {'part_1': L[o1.index(c1)], 'part_2': L[o2.index(c2)]}, 'solution': sol, 'svg': svg, 'params': {'pts': pts, 'given': given, 'options': [o1, o2], 'apex_height': hh}}

def _chunk_a__op07(rng):
    ns = sorted(rng.sample([3, 4, 5, 6, 7, 8, 9, 10, 12], 3))
    ans, k = ({}, 1)
    for fn in (lambda n: 2 * n, lambda n: n + 2, lambda n: 3 * n):
        for n in ns:
            ans[f'part_{k}'] = str(fn(n))
            k += 1
    ans.update(part_10='2*n', part_11='n+2', part_12='3*n')
    nfig = next((x for x in (5, 6, 4, 7, 8, 3) if x not in ns))
    base = [(1.3 * math.cos(2 * math.pi * i / nfig), 1.3 * math.sin(2 * math.pi * i / nfig)) for i in range(nfig)]
    nb, nt = ([f'b{i}' for i in range(nfig)], [f't{i}' for i in range(nfig)])
    pts, faces = _chunk_a__prism_geometry(base, nb, nt, 2.4)
    svg = _chunk_a__solid_svg(pts, faces, vlabels={}, W=360, H=280, title='角柱示意圖')
    lines = ['下表是 n 角柱（底面為 n 邊形的直角柱）的頂點數 V、面數 F、邊數 E，括號中的編號是要填的格子。', f'｜底面形狀｜{ns[0]} 邊形｜{ns[1]} 邊形｜{ns[2]} 邊形｜n 邊形｜', f'｜頂點數 V｜(1)｜(2)｜(3)｜(10)｜', f'｜面數 F｜(4)｜(5)｜(6)｜(11)｜', f'｜邊數 E｜(7)｜(8)｜(9)｜(12)｜']
    for j, nm in enumerate(['頂點數 V', '面數 F', '邊數 E']):
        for i, n in enumerate(ns):
            lines.append(f'({3 * j + i + 1}) 底面為 {n} 邊形的角柱，{nm} = ？')
    lines += ['(10) n 角柱的頂點數 V = ？（以 n 表示）', '(11) n 角柱的面數 F = ？（以 n 表示）', '(12) n 角柱的邊數 E = ？（以 n 表示）']
    sol = ['n 角柱有上下兩個 n 邊形底面，頂點數 V = 2n。', '面數 = 2 個底面 + n 個側面，F = n + 2。', '邊數 = 上底 n + 下底 n + 側稜 n，E = 3n。（檢查：V - E + F = 2n - 3n + n + 2 = 2）']
    parts = [_chunk_a__part(f'part_{i}', 'number') for i in range(1, 10)]
    parts += [_chunk_a__part(f'part_{i}', 'expression', variables=['n']) for i in (10, 11, 12)]
    return {'lines': lines, 'parts': parts, 'answer': ans, 'solution': sol, 'svg': svg, 'params': {'ns': ns, 'figure_n': nfig}}

def _chunk_a__normalize(cells):
    mx, my = (min((x for x, _ in cells)), min((y for _, y in cells)))
    return tuple(sorted(((x - mx, y - my) for x, y in cells)))

def _chunk_a__transforms(cells):
    out, cur = ([], list(cells))
    for _ in range(4):
        cur = [(-y, x) for x, y in cur]
        out.append(_chunk_a__normalize(cur))
        out.append(_chunk_a__normalize([(-x, y) for x, y in cur]))
    return out

@functools.lru_cache(maxsize=None)
def _chunk_a__hexominoes():
    cur = {_chunk_a__normalize([(0, 0)])}
    for _ in range(5):
        nxt = set()
        for poly in cur:
            s = set(poly)
            for x, y in poly:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    c = (x + dx, y + dy)
                    if c not in s:
                        nxt.add(min(_chunk_a__transforms(list(s | {c}))))
        cur = nxt
    return sorted(cur)
_chunk_a__I3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
_chunk_a__ROLL = {(1, 0): ((0, 0, 1), (0, 1, 0), (-1, 0, 0)), (-1, 0): ((0, 0, -1), (0, 1, 0), (1, 0, 0)), (0, 1): ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0, -1): ((1, 0, 0), (0, 0, -1), (0, 1, 0))}

def _chunk_a__mm(A, B):
    return tuple((tuple((sum((A[i][k] * B[k][j] for k in range(3))) for j in range(3))) for i in range(3)))

def _chunk_a__mv(A, v):
    return tuple((sum((A[i][k] * v[k] for k in range(3))) for i in range(3)))

def _chunk_a__tr(A):
    return tuple((tuple((A[j][i] for j in range(3))) for i in range(3)))

def _chunk_a_cube_net_valid(cells):
    """Roll a cube over the net with rotation matrices; valid iff the six cells
    touch the cube with six different face normals and every adjacency agrees."""
    cells = set(cells)
    if len(cells) != 6:
        return False
    start = min(cells)
    orient, queue = ({start: _chunk_a__I3}, [start])
    while queue:
        u = queue.pop(0)
        for d, M in _chunk_a__ROLL.items():
            v = (u[0] + d[0], u[1] + d[1])
            if v in cells:
                R = _chunk_a__mm(M, orient[u])
                if v in orient:
                    if orient[v] != R:
                        return False
                else:
                    orient[v] = R
                    queue.append(v)
    if len(orient) != 6:
        return False
    return len({_chunk_a__mv(_chunk_a__tr(R), (0, 0, -1)) for R in orient.values()}) == 6
_chunk_a__HEX_H = 1.7
_chunk_a__AP = math.sqrt(3) / 2

def _chunk_a__hexagon(cx, cy, start_deg):
    return [(cx + math.cos(math.radians(start_deg + 60 * m)), cy + math.sin(math.radians(start_deg + 60 * m))) for m in range(6)]

def _chunk_a_hex_net_spec_valid(spec):
    if spec['rects'] != 6 or len(spec['hexes']) != 2:
        return False
    return sorted((h['end'] for h in spec['hexes'])) == ['bottom', 'top']

def _chunk_a_hex_net_polys(spec):
    h, polys = (_chunk_a__HEX_H, [])
    if spec['layout'] == 'strip':
        nr = spec['rects']
        for i in range(nr):
            polys.append(('R', [(i, 0), (i + 1, 0), (i + 1, h), (i, h)]))
        for hx in spec['hexes']:
            e, i = (hx['end'], hx['rect'])
            if e == 'top':
                polys.append(('H', _chunk_a__hexagon(i + 0.5, h + _chunk_a__AP, 0)))
            elif e == 'bottom':
                polys.append(('H', _chunk_a__hexagon(i + 0.5, -_chunk_a__AP, 0)))
            elif i == 0:
                polys.append(('H', _chunk_a__hexagon(-_chunk_a__AP, h / 2, 30)))
            else:
                polys.append(('H', _chunk_a__hexagon(nr + _chunk_a__AP, h / 2, 30)))
    else:
        center = _chunk_a__hexagon(0, 0, 30)
        polys.append(('H', center))
        for k in range(6):
            u = (math.cos(math.radians(60 * k)), math.sin(math.radians(60 * k)))
            p1, p2 = (center[(k - 1) % 6], center[k])
            polys.append(('R', [p1, p2, (p2[0] + h * u[0], p2[1] + h * u[1]), (p1[0] + h * u[0], p1[1] + h * u[1])]))
        j = next((x['rect'] for x in spec['hexes'] if x['end'] == 'bottom'))
        dd = 2 * _chunk_a__AP + h
        polys.append(('H', _chunk_a__hexagon(dd * math.cos(math.radians(60 * j)), dd * math.sin(math.radians(60 * j)), 60 * j + 210)))
    return polys

def _chunk_a__hex_spec(rng, kind):
    if kind == 'valid_strip':
        return {'layout': 'strip', 'rects': 6, 'hexes': [{'end': 'top', 'rect': rng.randrange(6)}, {'end': 'bottom', 'rect': rng.randrange(6)}]}
    if kind == 'valid_radial':
        return {'layout': 'radial', 'rects': 6, 'hexes': [{'end': 'top', 'rect': 'all'}, {'end': 'bottom', 'rect': rng.randrange(6)}]}
    if kind == 'same_end':
        end, i = (rng.choice(['top', 'bottom']), rng.randrange(3))
        return {'layout': 'strip', 'rects': 6, 'hexes': [{'end': end, 'rect': i}, {'end': end, 'rect': i + 3}]}
    if kind == 'side':
        return {'layout': 'strip', 'rects': 6, 'hexes': [{'end': rng.choice(['top', 'bottom']), 'rect': rng.randrange(3)}, {'end': 'side', 'rect': 5}]}
    return {'layout': 'strip', 'rects': 5, 'hexes': [{'end': 'top', 'rect': rng.randrange(5)}, {'end': 'bottom', 'rect': rng.randrange(5)}]}

def _chunk_a__fit_group(shapes, px, py, pw, ph, k):
    pts = [p for _, poly in shapes for p in poly]
    bx = (min((p[0] for p in pts)) + max((p[0] for p in pts))) / 2
    by = (min((p[1] for p in pts)) + max((p[1] for p in pts))) / 2
    return [(t, [(px + pw / 2 + k * (x - bx), py + ph / 2 - k * (y - by)) for x, y in poly]) for t, poly in shapes]

def _chunk_a__op08(rng):
    allh = _chunk_a__hexominoes()
    good = [p for p in allh if _chunk_a_cube_net_valid(p)]
    bad = [p for p in allh if not _chunk_a_cube_net_valid(p)]
    nv = rng.choice([1, 2])
    cubes = [rng.choice(good) for _ in range(nv)]
    while len(set(cubes)) < nv:
        cubes = [rng.choice(good) for _ in range(nv)]
    others = rng.sample(bad, 3 - nv)
    cubes = [_chunk_a__transforms(list(c))[rng.randrange(8)] for c in cubes + others]
    rng.shuffle(cubes)
    while True:
        nvh = rng.choice([1, 2])
        kinds = [rng.choice(['valid_strip', 'valid_radial']) for _ in range(nvh)] + [rng.choice(['same_end', 'side', 'missing']) for _ in range(3 - nvh)]
        rng.shuffle(kinds)
        specs = [_chunk_a__hex_spec(rng, kd) for kd in kinds]
        if len({repr(s) for s in specs}) == 3:
            break
    hexpolys = [_chunk_a_hex_net_polys(s) for s in specs]
    PW, PH1, PH2 = (380, 118, 145)
    body = [_chunk_a__txt(10, 24, '第一組：能否摺成正方體？', 17, 'start', '#111827', 'bold')]
    for i, cells in enumerate(cubes):
        px, py = (0, 34 + PH1 * i)
        body.append(f'<rect x="{px + 3}" y="{py}" width="{PW - 6}" height="{PH1}" fill="none" stroke="#9ca3af"/>')
        body.append(_chunk_a__txt(px + 16, py + 24, 'ABC'[i], 22, 'middle', '#b91c1c', 'bold'))
        shapes = [('S', [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]) for x, y in cells]
        for _, poly in _chunk_a__fit_group(shapes, px, py + 14, PW, PH1 - 14, 22):
            body.append(_chunk_a__poly(poly, '#dbeafe', '#1f2937', 2.0))
    y2 = 34 + 3 * PH1 + 50
    body.append(_chunk_a__txt(10, y2 - 28, '第二組：能否摺成正六角柱？', 17, 'start', '#111827', 'bold'))
    body.append(_chunk_a__txt(10, y2 - 8, '（六邊形邊長等於長方形短邊）', 16, 'start', '#111827', 'bold'))
    for i, polys in enumerate(hexpolys):
        px, py = (0, y2 + PH2 * i)
        body.append(f'<rect x="{px + 3}" y="{py}" width="{PW - 6}" height="{PH2}" fill="none" stroke="#9ca3af"/>')
        body.append(_chunk_a__txt(px + 16, py + 24, 'ABC'[i], 22, 'middle', '#b91c1c', 'bold'))
        for t, poly in _chunk_a__fit_group(polys, px, py + 10, PW, PH2 - 10, 21):
            body.append(_chunk_a__poly(poly, '#fde68a' if t == 'H' else '#bfdbfe', '#1f2937', 2.0))
    svg = _chunk_a__svg(380, y2 + 3 * PH2 + 8, body, '展開圖選擇題')
    cv = [_chunk_a_cube_net_valid(c) for c in cubes]
    hv = [_chunk_a_hex_net_spec_valid(s) for s in specs]
    ans = {f'part_{i + 1}': _chunk_a_YES if v else _chunk_a_NO for i, v in enumerate(cv + hv)}
    lines = ['下列各圖都是平面展開圖，請判斷能否摺成指定的立體圖形。（正六角柱有 2 個正六邊形底面與 6 個全等長方形側面）', '第一組：A、B、C 能否摺成正方體？']
    for i in range(3):
        lines.append(f"({i + 1}) 圖 {'ABC'[i]} 能摺成正方體嗎？（請選：是／否）")
    lines.append('第二組：A、B、C 能否摺成正六角柱？')
    for i in range(3):
        lines.append(f"({i + 4}) 圖 {'ABC'[i]} 能摺成正六角柱嗎？（請選：是／否）")
    sol = ['正方體：把方格網依序滾過每一格，檢查六格接觸的面法向量是否互不相同；重複者不能摺成。', '正六角柱：兩個六邊形必須分別接在側面長條的兩個相對端，且 6 個長方形與 2 個六邊形都要齊全、邊長相合。']
    return {'lines': lines, 'parts': [_chunk_a__part(f'part_{i}', 'yes_no') for i in range(1, 7)], 'answer': ans, 'solution': sol, 'svg': svg, 'params': {'cube_cells': cubes, 'cube_valid': cv, 'hex_specs': specs, 'hex_polys': hexpolys, 'hex_valid': hv, 'rect_height': _chunk_a__HEX_H}}

def _chunk_a__op09(rng):
    d, hp, s = rng.choice([(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10), (5, 12, 13)])
    while True:
        b, hh = (rng.randint(d + 2, d + 6), rng.randint(3, 9))
        if len({b, s, hp, hh}) == 4:
            break
    base = [(0, 0), (b, 0), (b + d, hp), (d, hp)]
    pts, faces = _chunk_a__prism_geometry(base, list('ABCD'), list('EFGH'), hh)
    m = 0.5
    z = hh
    segs = [((d, hp, z), (d, 0, z), '#15803d', 3.0, False), ((d + m, 0, z), (d + m, m, z), '#15803d', 1.8, False), ((d + m, m, z), (d, m, z), '#15803d', 1.8, False)]
    dims = [('A', 'B', f'底 {b}', '#1d4ed8'), ('E', 'H', f'斜邊 {s}', '#7c3aed'), ('B', 'F', f'柱高 {hh}', '#b45309')]
    texts = [((d, hp / 2, z), f'高 {hp}', (14, 4), '#15803d', 'start')]
    svg = _chunk_a__solid_svg(pts, faces, segments=segs, dims=dims, texts3d=texts)
    vol, area = (b * hp * hh, 2 * b * hp + 2 * (b + s) * hh)
    lines = ['如圖為一個直立的柱體，底面是平行四邊形。底邊長 %d cm、斜邊長 %d cm，' % (b, s) + '底邊上的高（與底邊垂直）為 %d cm，柱高為 %d cm。' % (hp, hh), '(1) 此柱體的體積為多少 cm³？', '(2) 此柱體的表面積為多少 cm²？']
    sol = [f'底面積 = 底 × 高 = {b} × {hp} = {b * hp}（cm²）；體積 = {b * hp} × {hh} = {vol}（cm³）。', f'側面積 = 底面周長 × 柱高 = 2 × ({b} + {s}) × {hh} = {2 * (b + s) * hh}；表面積 = 2 × {b * hp} + {2 * (b + s) * hh} = {area}（cm²）。']
    return {'lines': lines, 'parts': [_chunk_a__part('part_1', 'number', unit='cm³'), _chunk_a__part('part_2', 'number', unit='cm²')], 'answer': {'part_1': str(vol), 'part_2': str(area)}, 'solution': sol, 'svg': svg, 'params': {'base': b, 'side': s, 'altitude': hp, 'height': hh, 'offset': d}}

def _chunk_a__op10(rng):
    (a, b, c), k = rng.choice([((3, 4, 5), 1), ((3, 4, 5), 2), ((3, 4, 5), 3), ((5, 12, 13), 1), ((8, 15, 17), 1)])
    m, ht = (a * k, b * k) if rng.random() < 0.5 else (b * k, a * k)
    s = c * k
    while True:
        L = rng.randint(4, 14)
        if L not in (2 * m, s):
            break
    pts = {'A': (0, 0, 0), 'B': (2 * m, 0, 0), 'C': (m, 0, ht), 'D': (0, L, 0), 'E': (2 * m, L, 0), 'F': (m, L, ht)}
    faces = [list('ABC'), list('DEF'), list('ABED'), list('ACFD'), list('BCFE')]
    dims = [('A', 'B', f'底 {2 * m}', '#1d4ed8'), ('A', 'C', f'腰 {s}', '#7c3aed'), ('C', 'F', f'長 {L}', '#b45309')]
    svg = _chunk_a__solid_svg(pts, faces, dims=dims)
    vol, area = (m * ht * L, 2 * m * ht + (2 * m + 2 * s) * L)
    lines = [f'如圖為一個直三角柱，底面 ABC 是等腰三角形（AC = BC），AB = {2 * m} cm，AC = BC = {s} cm，柱長為 {L} cm。', '(1) 此柱體的體積為多少 cm³？', '(2) 此柱體的表面積為多少 cm²？']
    sol = [f'AB 上的高 = √({s}² - {m}²) = {ht}（cm），底面積 = {2 * m} × {ht} ÷ 2 = {m * ht}（cm²），體積 = {m * ht} × {L} = {vol}（cm³）。', f'表面積 = 2 × {m * ht} + ({2 * m} + {s} + {s}) × {L} = {area}（cm²）。']
    return {'lines': lines, 'parts': [_chunk_a__part('part_1', 'number', unit='cm³'), _chunk_a__part('part_2', 'number', unit='cm²')], 'answer': {'part_1': str(vol), 'part_2': str(area)}, 'solution': sol, 'svg': svg, 'params': {'half_base': m, 'tri_height': ht, 'side': s, 'length': L}}

def _chunk_a__diag_figure(l, w, h, dims):
    pts, faces = _chunk_a__cuboid_geometry(l, w, h)
    segs = [('A', 'C', '#dc2626', 3.4, True), ('A', 'G', '#2563eb', 3.4, False)]
    return _chunk_a__solid_svg(pts, faces, segments=segs, dims=dims, legend=[('#dc2626', '底面對角線 AC'), ('#2563eb', '空間對角線 AG')], top_pad=62)

def _chunk_a__op11(rng):
    while True:
        l, w, h = rng.sample(range(2, 10), 3)
        fd = l * l + w * w
        if math.isqrt(fd) ** 2 != fd or math.isqrt(fd) != h:
            break
    sd = fd + h * h
    dims = [('A', 'B', f'長 {l}', '#1d4ed8'), ('B', 'C', f'寬 {w}', '#7c3aed'), ('B', 'F', f'高 {h}', '#b45309')]
    svg = _chunk_a__diag_figure(l, w, h, dims)
    lines = [f'如圖為長方體 ABCD-EFGH，長 AB = {l} cm，寬 BC = {w} cm，高 BF = {h} cm。（答案請用最簡根號表示）', '(1) 底面對角線 AC 的長度為多少 cm？', '(2) 空間對角線 AG 的長度為多少 cm？']
    sol = [f'AC = √({l}² + {w}²) = √{fd} = {_chunk_a__sqrt_expr(fd)}（cm）。', f'AG = √(AC² + CG²) = √({fd} + {h}²) = √{sd} = {_chunk_a__sqrt_expr(sd)}（cm）。']
    return {'lines': lines, 'parts': [_chunk_a__part('part_1', 'expression', unit='cm'), _chunk_a__part('part_2', 'expression', unit='cm')], 'answer': {'part_1': _chunk_a__sqrt_expr(fd), 'part_2': _chunk_a__sqrt_expr(sd)}, 'solution': sol, 'svg': svg, 'params': {'dims': (l, w, h), 'face_sq': fd, 'space_sq': sd}}

def _chunk_a__op12(rng):
    a = rng.randint(2, 12)
    svg = _chunk_a__diag_figure(a, a, a, [('A', 'B', f'邊長 {a}', '#1d4ed8')])
    lines = [f'如圖為邊長 {a} cm 的正方體 ABCD-EFGH。（答案請用最簡根號表示）', '(1) 一個面的對角線 AC 的長度為多少 cm？', '(2) 正方體的體對角線 AG 的長度為多少 cm？']
    sol = [f'AC = √({a}² + {a}²) = {_chunk_a__sqrt_expr(2 * a * a)}（cm）。', f'AG = √(3 × {a}²) = {_chunk_a__sqrt_expr(3 * a * a)}（cm）。']
    return {'lines': lines, 'parts': [_chunk_a__part('part_1', 'expression', unit='cm'), _chunk_a__part('part_2', 'expression', unit='cm')], 'answer': {'part_1': _chunk_a__sqrt_expr(2 * a * a), 'part_2': _chunk_a__sqrt_expr(3 * a * a)}, 'solution': sol, 'svg': svg, 'params': {'edge': a}}

def _chunk_a__op13(rng):
    r = rng.choice([2, 3, 4])
    pi = math.pi
    kinds = [rng.choice(['ok_land', 'ok_port']), 'wrong_edge', 'wrong_len', rng.choice(['para_ok', 'para_wrong'])]
    rng.shuffle(kinds)
    hs = rng.sample([4, 6, 7, 8, 9], 4)
    panels = []
    for kind, hv in zip(kinds, hs):
        circ = 2 * r * pi
        if kind == 'ok_land':
            W = circ
            poly = [(0, 0), (W, 0), (W, hv), (0, hv)]
            circles = [(W / 2, -r), (W / 2, hv + r)]
            attached, shape = ((0, 2 * r), 'rect')
            cap = f'橫邊 {2 * r}π cm\u3000直邊 {hv} cm'
        elif kind == 'ok_port':
            poly = [(0, 0), (hv, 0), (hv, circ), (0, circ)]
            circles = [(-r, circ / 2), (hv + r, circ / 2)]
            attached, shape = ((0, 2 * r), 'rect')
            cap = f'橫邊 {hv} cm\u3000直邊 {2 * r}π cm'
        elif kind == 'wrong_edge':
            W = circ
            poly = [(0, 0), (W, 0), (W, hv), (0, hv)]
            circles = [(-r, hv / 2), (W + r, hv / 2)]
            attached, shape = ((hv, 0), 'rect')
            cap = f'橫邊 {2 * r}π cm\u3000直邊 {hv} cm'
        elif kind == 'wrong_len':
            cc = rng.choice([3 * r] + ([r] if r == 4 else []))
            W = cc * pi
            poly = [(0, 0), (W, 0), (W, hv), (0, hv)]
            circles = [(W / 2, -r), (W / 2, hv + r)]
            attached, shape = ((0, cc), 'rect')
            cap = f'橫邊 {cc}π cm\u3000直邊 {hv} cm'
        else:
            q = rng.choice([1, 2])
            u, v, s = (3 * q, 4 * q, 5 * q)
            cc = 2 * r if kind == 'para_ok' else 3 * r
            W = cc * pi
            poly = [(0, v), (W, v), (W + u, 0), (u, 0)]
            circles = [(u + W / 2, -r), (W / 2, v + r)]
            attached, shape = ((0, cc), 'parallelogram')
            cap = f'底邊 {cc}π cm\u3000斜邊 {s} cm'
        valid = shape in ('rect', 'parallelogram') and attached == (0, 2 * r)
        panels.append({'kind': kind, 'shape': shape, 'poly': poly, 'circles': circles, 'r': r, 'attached': attached, 'caption': cap, 'valid': valid})
    PWD, PHT = (360, 174)
    body = [_chunk_a__txt(190, 23, f'每個圓的半徑 r = {r} cm', 17, 'middle', '#111827', 'bold')]
    for i, p in enumerate(panels):
        px, py = (10, 40 + PHT * i)
        body.append(f'<rect x="{px}" y="{py}" width="{PWD}" height="{PHT - 8}" fill="none" stroke="#9ca3af"/>')
        body.append(_chunk_a__txt(px + 18, py + 28, 'ABCD'[i], 22, 'middle', '#b91c1c', 'bold'))
        allx = [x for x, _ in p['poly']] + [c[0] + s for c in p['circles'] for s in (-r, r)]
        ally = [y for _, y in p['poly']] + [c[1] + s for c in p['circles'] for s in (-r, r)]
        cx0, cy0 = ((min(allx) + max(allx)) / 2, (min(ally) + max(ally)) / 2)
        mx, my = (px + PWD / 2, py + 77)
        k = min(10.0, 270 / max(1.0, max(allx) - min(allx)), 120 / max(1.0, max(ally) - min(ally)))

        def T(x, y):
            return (mx + k * (x - cx0), my + k * (y - cy0))
        body.append(_chunk_a__poly([T(x, y) for x, y in p['poly']], '#bfdbfe', '#1f2937', 2.2))
        for cx, cy in p['circles']:
            ccx, ccy = T(cx, cy)
            body.append(f'<circle cx="{ccx:.1f}" cy="{ccy:.1f}" r="{k * r:.1f}" fill="#fde68a" fill-opacity="0.8" stroke="#1f2937" stroke-width="2.2"/>')
        body.append(_chunk_a__txt(px + PWD / 2, py + 156, p['caption'], 17, 'middle', '#111827', 'normal'))
    svg = _chunk_a__svg(380, 40 + 4 * PHT, body, '圓柱展開圖選擇題')
    ans = {f'part_{i + 1}': _chunk_a_NO if p['valid'] else _chunk_a_YES for i, p in enumerate(panels)}
    lines = [f'下列四圖中，每個圓的半徑為 {r} cm。依圖中標示的長度，判斷哪些不是圓柱的展開圖。', '請選是／否：回答「是」表示該圖不是圓柱的展開圖；回答「否」表示是展開圖。']
    for i in range(4):
        lines.append(f"({i + 1}) 圖 {'ABCD'[i]} 不是圓柱的展開圖？")
    sol = [f'圓周長 = 2π × {r} = {2 * r}π（cm）。', '側面為長方形或平行四邊形且兩個相對接邊長等於底圓周長，才是有效的圓柱展開圖。']
    return {'lines': lines, 'parts': [_chunk_a__part(f'part_{i}', 'yes_no') for i in range(1, 5)], 'answer': ans, 'solution': sol, 'svg': svg, 'params': {'radius': r, 'panels': panels}}
_chunk_a__OPS = {'junior_kx_3down_31_src03': _chunk_a__op03, 'junior_kx_3down_31_src04': _chunk_a__op04, 'junior_kx_3down_31_src05': _chunk_a__op05, 'junior_kx_3down_31_src06': _chunk_a__op06, 'junior_kx_3down_31_src07': _chunk_a__op07, 'junior_kx_3down_31_src08': _chunk_a__op08, 'junior_kx_3down_31_src09': _chunk_a__op09, 'junior_kx_3down_31_src10': _chunk_a__op10, 'junior_kx_3down_31_src11': _chunk_a__op11, 'junior_kx_3down_31_src12': _chunk_a__op12, 'junior_kx_3down_31_src13': _chunk_a__op13}

def _chunk_a__resolve(op):
    if isinstance(op, int) and (not isinstance(op, bool)):
        if op not in _chunk_a_ORDER_TO_OP:
            raise ValueError(f'unknown order: {op}')
        return _chunk_a_ORDER_TO_OP[op]
    if op not in _chunk_a_SPECS:
        raise ValueError(f'unknown domain_operation: {op!r}')
    return op

def _chunk_a_instance(domain_operation, seed):
    """Raw deterministic instance (question lines, parts, answer, svg, geometry params)."""
    op = _chunk_a__resolve(domain_operation)
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError('seed must be an int')
    return _chunk_a__OPS[op](random.Random(f'{_chunk_a_DOMAIN_KEY}|{op}|{seed}'))

def _chunk_a_build(*, seed, domain_operation, constraints=None):
    op = _chunk_a__resolve(domain_operation)
    inst = _chunk_a_instance(op, seed)
    return {'domain_operation': op, 'answer': dict(inst['answer']), 'givens': {'seed': seed, 'source_anchor_id': _chunk_a_SPECS[op]['source_anchor_id']}, 'generation_fingerprint': hashlib.sha256((op + '|' + str(seed)).encode()).hexdigest()}

def _chunk_a_validate(built):
    if not isinstance(built, dict) or set(built) != {'domain_operation', 'answer', 'givens', 'generation_fingerprint'}:
        raise ValueError('malformed built object')
    g = built['givens']
    if not isinstance(g, dict) or set(g) != {'seed', 'source_anchor_id'}:
        raise ValueError('malformed givens')
    if built['domain_operation'] not in _chunk_a_SPECS:
        raise ValueError('unknown domain_operation')
    if _chunk_a_build(seed=g['seed'], domain_operation=built['domain_operation']) != built:
        raise ValueError('built object does not match deterministic rebuild (tampered)')
    return True

def _chunk_a_adapt(built):
    _chunk_a_validate(built)
    op, seed = (built['domain_operation'], built['givens']['seed'])
    spec, inst = (_chunk_a_SPECS[op], _chunk_a_instance(op, seed))
    text = '\n'.join(inst['lines'])
    ans = dict(inst['answer'])
    keys = sorted(ans, key=lambda k: int(k.split('_')[1]))
    return {'question_text': text, 'question': text, 'correct_answer': ', '.join((ans[k] for k in keys)), 'answer': ans, 'answer_type': 'multi_part', 'presentation_mode': 'multiple_inputs', 'component_id': spec['source_anchor_id'], 'problem_type_id': op, 'source_kind': spec['source_kind'], 'stage': spec['stage'], 'skill_id': spec['skill_id'], 'variation_available': True, 'handwriting_allowed': True, 'answer_contract': {'answer_type': 'multi_part', 'checker': 'multi_part_answer_checker', 'parts': inst['parts']}, 'reference_solution': list(inst['solution']), 'svg': inst['svg'], 'figure_svg': inst['svg'], 'order': spec['order'], 'seed': seed, 'domain_key': _chunk_a_DOMAIN_KEY}

def _chunk_a_generate(order, seed):
    op = _chunk_a__resolve(order)
    return _chunk_a_adapt(_chunk_a_build(seed=seed, domain_operation=op))

# Sonnet abstract-contract part b
"""Candidate generators for junior_kangxuan_3down_31_solids (part B, orders 14-24).

Standard library only.  Public API:
    build(*, seed, domain_operation, constraints=None) -> dict
    validate(item) -> bool        (rebuilds and rejects any tampering)
    adapt(item) -> payload dict   (raises ValueError on invalid items)
    generate(order, seed) -> payload dict

`constraints` is accepted for harness compatibility; generation is fully
determined by (domain_operation, seed), so constraints cannot change output.
All figures are original SVG drawn from real geometry (3D projection with
face-normal based hidden-edge detection for polyhedra).
"""
import hashlib
import math
import random
_chunk_b_DOMAIN_KEY = 'junior_kangxuan_3down_31_solids'
_chunk_b_SKILL_ID = 'jh_數學3下_SolidFigures'
_chunk_b__A = 'junior_high_math_jh_3_down_3-1_'
_chunk_b_OPS = {'junior_kx_3down_31_src14': dict(order=14, anchor=_chunk_b__A + 'example_003_014', kind='textbook_example', stage='basic'), 'junior_kx_3down_31_src15': dict(order=15, anchor=_chunk_b__A + 'in_class_practice_012_015', kind='in_class_practice', stage='advanced'), 'junior_kx_3down_31_src16': dict(order=16, anchor=_chunk_b__A + 'example_004_016', kind='textbook_example', stage='basic'), 'junior_kx_3down_31_src17': dict(order=17, anchor=_chunk_b__A + 'in_class_practice_013_017', kind='in_class_practice', stage='advanced'), 'junior_kx_3down_31_src18': dict(order=18, anchor=_chunk_b__A + 'in_class_practice_014_018', kind='in_class_practice', stage='advanced'), 'junior_kx_3down_31_src19': dict(order=19, anchor=_chunk_b__A + 'in_class_practice_015_019', kind='thinking', stage='advanced'), 'junior_kx_3down_31_src20': dict(order=20, anchor=_chunk_b__A + 'example_005_020', kind='textbook_example', stage='basic'), 'junior_kx_3down_31_src21': dict(order=21, anchor=_chunk_b__A + 'in_class_practice_016_021', kind='in_class_practice', stage='advanced'), 'junior_kx_3down_31_src22': dict(order=22, anchor=_chunk_b__A + 'example_006_022', kind='textbook_example', stage='basic'), 'junior_kx_3down_31_src23': dict(order=23, anchor=_chunk_b__A + 'in_class_practice_017_023', kind='in_class_practice', stage='advanced'), 'junior_kx_3down_31_src24': dict(order=24, anchor=_chunk_b__A + 'example_007_024', kind='textbook_example', stage='basic')}
_chunk_b_ORDER_TO_OP = {v['order']: k for k, v in _chunk_b_OPS.items()}
_chunk_b_MODES = {'junior_kx_3down_31_src14': ['expression'] * 2, 'junior_kx_3down_31_src15': ['expression'] * 2, 'junior_kx_3down_31_src16': ['expression'] * 2, 'junior_kx_3down_31_src17': ['expression'] * 2, 'junior_kx_3down_31_src18': ['number'] * 9 + ['expression'] * 3, 'junior_kx_3down_31_src19': ['yes_no'], 'junior_kx_3down_31_src20': ['number'], 'junior_kx_3down_31_src21': ['expression'], 'junior_kx_3down_31_src22': ['number'], 'junior_kx_3down_31_src23': ['number'], 'junior_kx_3down_31_src24': ['expression']}
_chunk_b_YES_NO_CHOICES = ['是', '否']

def _chunk_b__pi(k):
    return 'pi' if k == 1 else '%d*pi' % k

def _chunk_b__dpi(k):
    return 'π' if k == 1 else '%dπ' % k

def _chunk_b__num(fr):
    return str(fr)

def _chunk_b__f(x):
    return '%.2f' % x

def _chunk_b__rng(op, seed):
    return random.Random('%s|%d' % (op, seed))
_chunk_b_FONT = 18
_chunk_b_INK = '#1f2933'
_chunk_b_DIM = '#b03a2e'
_chunk_b_FILL_A = '#e3eefb'
_chunk_b_FILL_B = '#fdf1d8'
_chunk_b_FILL_C = '#e6f4ea'

class _chunk_b__Svg:

    def __init__(self, w, h, label):
        self.w, self.h, self.label = (w, h, label)
        self.parts = []

    def add(self, s):
        self.parts.append(s)

    def line(self, x1, y1, x2, y2, dash=False, sw=2.2, color=_chunk_b_INK, role=''):
        d = ' stroke-dasharray="7 5"' if dash else ''
        r = ' data-role="%s"' % role if role else ''
        self.add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s%s/>' % (_chunk_b__f(x1), _chunk_b__f(y1), _chunk_b__f(x2), _chunk_b__f(y2), color, sw, d, r))

    def dim(self, x1, y1, x2, y2):
        self.add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="2" marker-start="url(#arr)" marker-end="url(#arr)" data-role="dim"/>' % (_chunk_b__f(x1), _chunk_b__f(y1), _chunk_b__f(x2), _chunk_b__f(y2), _chunk_b_DIM))

    def path(self, d, fill='none', stroke=_chunk_b_INK, sw=2.2, dash=False, extra=''):
        da = ' stroke-dasharray="7 5"' if dash else ''
        self.add('<path d="%s" fill="%s" stroke="%s" stroke-width="%s"%s %s/>' % (d, fill, stroke, sw, da, extra))

    def poly(self, pts, fill=_chunk_b_FILL_A, stroke=_chunk_b_INK, sw=2.2, extra=''):
        s = ' '.join(('%s,%s' % (_chunk_b__f(x), _chunk_b__f(y)) for x, y in pts))
        self.add('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round" %s/>' % (s, fill, stroke, sw, extra))

    def text(self, x, y, t, anchor='middle', size=_chunk_b_FONT, color=_chunk_b_INK):
        self.add('<text x="%s" y="%s" text-anchor="%s" font-size="%d" fill="%s" stroke="#ffffff" stroke-width="5" paint-order="stroke" stroke-linejoin="round" font-family="Noto Sans TC, Microsoft JhengHei, sans-serif">%s</text>' % (_chunk_b__f(x), _chunk_b__f(y), anchor, size, color, t))

    def render(self):
        head = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">' % (self.w, self.h, self.w, self.h, self.label)
        defs = '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker></defs>' % _chunk_b_DIM
        bg = '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>' % (self.w, self.h)
        return head + defs + bg + ''.join(self.parts) + '</svg>'

class _chunk_b__Fit:
    """uniform fit of y-up points into an SVG box."""

    def __init__(self, pts, W, H, left, right, top, bottom):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        bw = max(xs) - min(xs) or 1.0
        bh = max(ys) - min(ys) or 1.0
        aw, ah = (W - left - right, H - top - bottom)
        self.k = min(aw / bw, ah / bh)
        self.ox = left + (aw - bw * self.k) / 2 - min(xs) * self.k
        self.oy = top + (ah - bh * self.k) / 2 + max(ys) * self.k

    def __call__(self, p):
        return (self.ox + p[0] * self.k, self.oy - p[1] * self.k)

def _chunk_b__away(a, b, center, d):
    """point at midpoint of a-b pushed perpendicular, away from center, by d."""
    mx, my = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    dx, dy = (b[0] - a[0], b[1] - a[1])
    n = math.hypot(dx, dy) or 1.0
    nx, ny = (-dy / n, dx / n)
    if (mx - center[0]) * nx + (my - center[1]) * ny < 0:
        nx, ny = (-nx, -ny)
    return (mx + nx * d, my + ny * d)
_chunk_b_AZ = math.radians(22)
_chunk_b_PHI = math.radians(26)
_chunk_b_CAM = (0.0, -math.cos(_chunk_b_PHI), math.sin(_chunk_b_PHI))

def _chunk_b__sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])

def _chunk_b__dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

def _chunk_b__rot(p, az):
    c, s = (math.cos(az), math.sin(az))
    return (c * p[0] - s * p[1], s * p[0] + c * p[1], p[2])

def _chunk_b__screen(p, az=_chunk_b_AZ):
    x, y, z = _chunk_b__rot(p, az)
    return (x, z * math.cos(_chunk_b_PHI) + y * math.sin(_chunk_b_PHI))

def _chunk_b_face_info(verts, faces, az=_chunk_b_AZ):
    """outward unit normals and front/back flag of every face (convex solids)."""
    n_v = len(verts)
    cen = tuple((sum((v[i] for v in verts)) / n_v for i in range(3)))
    out = []
    for f in faces:
        pts = [verts[i] for i in f]
        n = [0.0, 0.0, 0.0]
        for k in range(len(pts)):
            p, q = (pts[k], pts[(k + 1) % len(pts)])
            n[0] += (p[1] - q[1]) * (p[2] + q[2])
            n[1] += (p[2] - q[2]) * (p[0] + q[0])
            n[2] += (p[0] - q[0]) * (p[1] + q[1])
        fc = tuple((sum((p[i] for p in pts)) / len(pts) for i in range(3)))
        if _chunk_b__dot(n, _chunk_b__sub(fc, cen)) < 0:
            n = [-c for c in n]
        ln = math.sqrt(_chunk_b__dot(n, n))
        n = tuple((c / ln for c in n))
        out.append({'normal': n, 'visible': _chunk_b__dot(_chunk_b__rot(n, az), _chunk_b_CAM) > 1e-09})
    return out

def _chunk_b_edge_visibility(verts, faces, az=_chunk_b_AZ):
    """{(i,j): True if the edge touches at least one front-facing face}."""
    info = _chunk_b_face_info(verts, faces, az)
    edges = {}
    for f, inf in zip(faces, info):
        for k in range(len(f)):
            key = tuple(sorted((f[k], f[(k + 1) % len(f)])))
            edges.setdefault(key, []).append(inf['visible'])
    return {k: any(v) for k, v in edges.items()}

def _chunk_b_pyramid_geometry(n, hz=1.15):
    verts = [(math.cos(-math.pi / 2 - math.pi / n + 2 * math.pi * i / n), math.sin(-math.pi / 2 - math.pi / n + 2 * math.pi * i / n), 0.0) for i in range(n)]
    verts.append((0.0, 0.0, hz))
    faces = [list(range(n))] + [[i, (i + 1) % n, n] for i in range(n)]
    return (verts, faces)

def _chunk_b_square_pyramid_geometry(a, l):
    hv = math.sqrt(l * l - (a / 2.0) ** 2)
    verts = [(-a / 2.0, -a / 2.0, 0.0), (a / 2.0, -a / 2.0, 0.0), (a / 2.0, a / 2.0, 0.0), (-a / 2.0, a / 2.0, 0.0), (0.0, 0.0, hv)]
    faces = [[0, 1, 2, 3], [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]
    return (verts, faces)

def _chunk_b_tetra_geometry(a):
    R = a / math.sqrt(3)
    verts = [(R * math.cos(math.radians(t)), R * math.sin(math.radians(t)), 0.0) for t in (270, 30, 150)]
    verts.append((0.0, 0.0, a * math.sqrt(2.0 / 3.0)))
    faces = [[0, 1, 2], [0, 1, 3], [1, 2, 3], [2, 0, 3]]
    return (verts, faces)

def _chunk_b__draw_polyhedron(S, verts, faces, fit):
    info = _chunk_b_face_info(verts, faces)
    for f, inf in zip(faces, info):
        if inf['visible']:
            S.poly([fit(_chunk_b__screen(verts[i])) for i in f], fill=_chunk_b_FILL_A, stroke='none', sw=0)
    vis = _chunk_b_edge_visibility(verts, faces)
    for (i, j), v in sorted(vis.items()):
        p, q = (fit(_chunk_b__screen(verts[i])), fit(_chunk_b__screen(verts[j])))
        S.line(p[0], p[1], q[0], q[1], dash=not v, role='edge' if v else 'hidden-edge')

def _chunk_b__fig_cylinder(r, h):
    W, H = (440, 380)
    S = _chunk_b__Svg(W, H, '直圓柱：底面半徑 %d 公分，高 %d 公分' % (r, h))
    u = min(190.0 / (2 * r), 230.0 / h)
    rx = r * u
    ry = max(0.3 * rx, 10)
    cx = 150 + 0.0
    ytop = 70 + ry + 10
    ybot = ytop + h * u
    S.path('M %s %s L %s %s A %s %s 0 0 0 %s %s L %s %s' % (_chunk_b__f(cx - rx), _chunk_b__f(ytop), _chunk_b__f(cx - rx), _chunk_b__f(ybot), _chunk_b__f(rx), _chunk_b__f(ry), _chunk_b__f(cx + rx), _chunk_b__f(ybot), _chunk_b__f(cx + rx), _chunk_b__f(ytop)), fill=_chunk_b_FILL_A)
    S.path('M %s %s A %s %s 0 0 1 %s %s' % (_chunk_b__f(cx - rx), _chunk_b__f(ybot), _chunk_b__f(rx), _chunk_b__f(ry), _chunk_b__f(cx + rx), _chunk_b__f(ybot)), dash=True, extra='data-role="hidden-edge"')
    S.add('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#f4f8fd" stroke="%s" stroke-width="2.2"/>' % (_chunk_b__f(cx), _chunk_b__f(ytop), _chunk_b__f(rx), _chunk_b__f(ry), _chunk_b_INK))
    S.line(cx, ytop, cx + rx, ytop, dash=True, color=_chunk_b_DIM)
    S.line(cx + rx / 2, ytop, cx + rx / 2, ytop - ry - 8, sw=1.2)
    S.text(cx + rx / 2, ytop - ry - 14, 'r = %d 公分' % r)
    xr = cx + rx + 40
    S.line(cx + rx, ytop, xr + 6, ytop, sw=1.2, color='#7b8794')
    S.line(cx + rx, ybot, xr + 6, ybot, sw=1.2, color='#7b8794')
    S.dim(xr, ytop, xr, ybot)
    S.text(xr + 12, (ytop + ybot) / 2 + 6, '高 %d 公分' % h, anchor='start')
    return S.render()

def _chunk_b__fig_cylinder_net(c, h):
    W, H = (620, 460)
    S = _chunk_b__Svg(W, H, '圓柱展開圖：長方形長為底面圓周 %dπ 公分，寬為高 %d 公分，上下各接一個底面圓' % (c, h))
    u = min((W - 70 - 140) / (math.pi * c), (H - 60) / (h + 2.0 * c))
    rw, rh, rr = (math.pi * c * u, h * u, c * u / 2.0)
    x0 = 70.0
    y0 = (H - (rh + 2 * c * u)) / 2.0 + c * u
    cx = x0 + rw / 2
    S.poly([(x0, y0), (x0 + rw, y0), (x0 + rw, y0 + rh), (x0, y0 + rh)], fill=_chunk_b_FILL_B, extra='data-role="net-rect"')
    S.add('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="2.2" data-role="net-circle"/>' % (_chunk_b__f(cx), _chunk_b__f(y0 - rr), _chunk_b__f(rr), _chunk_b_FILL_A, _chunk_b_INK))
    S.add('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="2.2" data-role="net-circle"/>' % (_chunk_b__f(cx), _chunk_b__f(y0 + rh + rr), _chunk_b__f(rr), _chunk_b_FILL_A, _chunk_b_INK))
    ya = y0 + 22
    S.dim(x0, ya, x0 + rw, ya)
    S.text(cx, ya + 24, '圓周 %dπ 公分' % c)
    xr = x0 + rw + 30
    S.dim(xr, y0, xr, y0 + rh)
    S.text(xr + 12, y0 + rh / 2 + 6, '高 %d 公分' % h, anchor='start')
    return S.render()

def _chunk_b__fig_container_section(R, r, H, h):
    W, Hh = (660, 470)
    S = _chunk_b__Svg(W, Hh, '上方開口厚底圓柱容器的剖面圖，標示外直徑、內直徑、外高與內深')
    u = min(310.0 / (2.0 * R), (Hh - 190) / H)
    t = (R - r) * u
    x0 = 190.0
    x1 = x0 + 2 * R * u
    ytop = 90.0
    S.path('M %s %s L %s %s L %s %s L %s %s L %s %s L %s %s L %s %s L %s %s Z' % (_chunk_b__f(x0), _chunk_b__f(ytop), _chunk_b__f(x0 + t), _chunk_b__f(ytop), _chunk_b__f(x0 + t), _chunk_b__f(ytop + h * u), _chunk_b__f(x1 - t), _chunk_b__f(ytop + h * u), _chunk_b__f(x1 - t), _chunk_b__f(ytop), _chunk_b__f(x1), _chunk_b__f(ytop), _chunk_b__f(x1), _chunk_b__f(ytop + H * u), _chunk_b__f(x0), _chunk_b__f(ytop + H * u)), fill='#d9e2ec', extra='data-role="section"')
    xm = (x0 + x1) / 2
    S.line(xm, ytop - 12, xm, ytop + H * u + 12, dash=True, sw=1.2, color='#7b8794')
    yb = ytop + H * u
    S.line(x0, yb, x0, yb + 36, sw=1.2, color='#7b8794')
    S.line(x1, yb, x1, yb + 36, sw=1.2, color='#7b8794')
    S.dim(x0, yb + 30, x1, yb + 30)
    S.text(xm, yb + 58, '外直徑 %d 公分' % (2 * R))
    S.line(x0 + t, ytop, x0 + t, ytop - 30, sw=1.2, color='#7b8794')
    S.line(x1 - t, ytop, x1 - t, ytop - 30, sw=1.2, color='#7b8794')
    S.dim(x0 + t, ytop - 24, x1 - t, ytop - 24)
    S.text(xm, ytop - 36, '內直徑 %d 公分' % (2 * r))
    xr = x1 + 36
    S.line(x1, ytop, xr + 6, ytop, sw=1.2, color='#7b8794')
    S.line(x1, yb, xr + 6, yb, sw=1.2, color='#7b8794')
    S.dim(xr, ytop, xr, yb)
    S.text(xr + 12, (ytop + yb) / 2 + 6, '外高 %d 公分' % H, anchor='start')
    xl = x0 - 40
    S.line(x0 + t, ytop + h * u, xl - 6, ytop + h * u, sw=1.2, color='#7b8794')
    S.line(x0, ytop, xl - 6, ytop, sw=1.2, color='#7b8794')
    S.dim(xl, ytop, xl, ytop + h * u)
    S.text(xl - 10, ytop + h * u / 2 + 6, '內深 %d 公分' % h, anchor='end')
    return S.render()

def _chunk_b__fig_joined_cylinders(rL, hL, rU, hU):
    W, H = (640, 480)
    S = _chunk_b__Svg(W, H, '兩個同軸黏合的直圓柱側視圖，標示各自的半徑與高')
    u = min(150.0 / max(rL, rU), (H - 80) / (hL + hU))
    cx = 340.0
    ybot = H - 40.0
    ymid = ybot - hL * u
    ytop = ymid - hU * u
    S.poly([(cx - rL * u, ymid), (cx + rL * u, ymid), (cx + rL * u, ybot), (cx - rL * u, ybot)], fill=_chunk_b_FILL_A)
    S.poly([(cx - rU * u, ytop), (cx + rU * u, ytop), (cx + rU * u, ymid), (cx - rU * u, ymid)], fill=_chunk_b_FILL_B)
    S.line(cx, ytop - 12, cx, ybot + 12, dash=True, sw=1.2, color='#7b8794')
    yl = (ymid + ybot) / 2
    yu = (ytop + ymid) / 2
    S.dim(cx, yl, cx + rL * u, yl)
    S.text(cx + rL * u + 10, yl + 6, '下層半徑 %d 公分' % rL, anchor='start')
    S.dim(cx, yu, cx + rU * u, yu)
    S.text(cx + rU * u + 10, yu + 6, '上層半徑 %d 公分' % rU, anchor='start')
    xl = cx - max(rL, rU) * u - 46
    S.line(xl - 6, ybot, cx - rL * u, ybot, sw=1.2, color='#7b8794')
    S.line(xl - 6, ymid, cx - rL * u, ymid, sw=1.2, color='#7b8794')
    S.line(xl - 6, ytop, cx - rU * u, ytop, sw=1.2, color='#7b8794')
    S.dim(xl, ymid, xl, ybot)
    S.text(xl - 10, yl + 6, '下層高 %d 公分' % hL, anchor='end')
    S.dim(xl, ytop, xl, ymid)
    S.text(xl - 10, yu + 6, '上層高 %d 公分' % hU, anchor='end')
    return S.render()

def _chunk_b__fig_pyramid(n):
    W, H = (420, 340)
    S = _chunk_b__Svg(W, H, '底面為 %d 邊形的角錐' % n)
    verts, faces = _chunk_b_pyramid_geometry(n)
    fit = _chunk_b__Fit([_chunk_b__screen(v) for v in verts], W, H, 40, 40, 50, 30)
    _chunk_b__draw_polyhedron(S, verts, faces, fit)
    S.text(W / 2, 28, '示意圖：底面為 %d 邊形' % n)
    return S.render()

def _chunk_b__fig_square_pyramid(a, l):
    W, H = (460, 380)
    S = _chunk_b__Svg(W, H, '正四角錐：底邊長 %d 公分，側面斜高 %d 公分' % (a, l))
    verts, faces = _chunk_b_square_pyramid_geometry(a, l)
    pts2 = [_chunk_b__screen(v) for v in verts]
    fit = _chunk_b__Fit(pts2, W, H, 70, 70, 40, 60)
    _chunk_b__draw_polyhedron(S, verts, faces, fit)
    info = _chunk_b_face_info(verts, faces)
    best, bd = (None, -9)
    for idx in range(1, 5):
        if info[idx]['visible']:
            d = _chunk_b__dot(_chunk_b__rot(info[idx]['normal'], _chunk_b_AZ), _chunk_b_CAM)
            if d > bd:
                best, bd = (idx, d)
    f = faces[best]
    P, Q, apex = (verts[f[0]], verts[f[1]], verts[4])
    M = tuple(((P[i] + Q[i]) / 2 for i in range(3)))
    s = fit(_chunk_b__screen(M))
    t = fit(_chunk_b__screen(apex))
    S.line(s[0], s[1], t[0], t[1], sw=2.6, color=_chunk_b_DIM, role='slant')
    e = tuple(((Q[i] - P[i]) / a for i in range(3)))
    uu = tuple(((apex[i] - M[i]) / l for i in range(3)))
    dl = 0.12 * a
    c1 = tuple((M[i] + dl * e[i] for i in range(3)))
    c2 = tuple((M[i] + dl * e[i] + dl * uu[i] for i in range(3)))
    c3 = tuple((M[i] + dl * uu[i] for i in range(3)))
    S.add('<polyline points="%s" fill="none" stroke="%s" stroke-width="1.8" data-role="right-angle"/>' % (' '.join(('%s,%s' % tuple((_chunk_b__f(c) for c in fit(_chunk_b__screen(c_)))) for c_ in (c1, c2, c3))), _chunk_b_DIM))
    cen2 = fit((sum((p[0] for p in pts2)) / 5, sum((p[1] for p in pts2)) / 5))
    lx, ly = _chunk_b__away(s, t, cen2, 0)
    S.text((s[0] + t[0]) / 2 - 12, (s[1] + t[1]) / 2 + 6, 'l = %d 公分' % l, anchor='end')
    pa, pb = (fit(_chunk_b__screen(P)), fit(_chunk_b__screen(Q)))
    ax, ay = _chunk_b__away(pa, pb, cen2, 26)
    S.text(ax, ay + 6, '底邊 a = %d 公分' % a)
    return S.render()

def _chunk_b__fig_tetra(a):
    W, H = (420, 360)
    S = _chunk_b__Svg(W, H, '正四面體，稜長 %d 公分' % a)
    verts, faces = _chunk_b_tetra_geometry(a)
    pts2 = [_chunk_b__screen(v) for v in verts]
    fit = _chunk_b__Fit(pts2, W, H, 60, 60, 40, 60)
    _chunk_b__draw_polyhedron(S, verts, faces, fit)
    vis = _chunk_b_edge_visibility(verts, faces)
    best, by = (None, 1000000000.0)
    for (i, j), v in vis.items():
        if v:
            my = (pts2[i][1] + pts2[j][1]) / 2
            if my < by:
                best, by = ((i, j), my)
    pa, pb = (fit(pts2[best[0]]), fit(pts2[best[1]]))
    cen2 = fit((sum((p[0] for p in pts2)) / 4, sum((p[1] for p in pts2)) / 4))
    ax, ay = _chunk_b__away(pa, pb, cen2, 24)
    S.text(ax, ay + 6, '稜長 %d 公分' % a)
    return S.render()

def _chunk_b__fig_cone(r, l):
    W, H = (440, 400)
    S = _chunk_b__Svg(W, H, '直圓錐：底面半徑 %d 公分，母線長 %d 公分' % (r, l))
    hv = math.sqrt(l * l - r * r)
    u = min(150.0 / r, 270.0 / (hv + 0.5 * r))
    rx = r * u
    ry = 0.25 * rx
    d = hv * u
    cx, ytop = (170.0, 45.0)
    cy = ytop + d
    xt = rx * math.sqrt(max(0.0, 1 - (ry / d) ** 2))
    yt = cy - ry * ry / d
    S.path('M %s %s L %s %s A %s %s 0 1 0 %s %s Z' % (_chunk_b__f(cx), _chunk_b__f(ytop), _chunk_b__f(cx - xt), _chunk_b__f(yt), _chunk_b__f(rx), _chunk_b__f(ry), _chunk_b__f(cx + xt), _chunk_b__f(yt)), fill=_chunk_b_FILL_A)
    S.path('M %s %s A %s %s 0 0 1 %s %s' % (_chunk_b__f(cx - xt), _chunk_b__f(yt), _chunk_b__f(rx), _chunk_b__f(ry), _chunk_b__f(cx + xt), _chunk_b__f(yt)), dash=True, extra='data-role="hidden-edge"')
    S.line(cx, cy, cx + rx, cy, dash=True, color=_chunk_b_DIM)
    S.text(cx + rx + 10, cy + 6, 'r = %d 公分' % r, anchor='start')
    S.line(cx, ytop, cx + xt, yt, sw=2.6, color=_chunk_b_DIM, role='slant')
    S.text(cx + xt / 2 + 14, (ytop + yt) / 2 - 4, 'l = %d 公分' % l, anchor='start')
    return S.render()

def _chunk_b__fig_cone_net(l, r, theta, show):
    """show='22': labels l, r, θ=?   show='23': labels r, θ, l=?."""
    W, Hh = (640, 420)
    th = math.radians(theta)
    xmin = min(0.0, l * math.cos(th / 2))
    xext = l + 2 * r - xmin
    u = min((W - 110 - 150) / xext, (Hh - 80) / (2.0 * l))
    ox = 110 - xmin * u
    oy = Hh / 2.0
    R = l * u
    p1 = (ox + R * math.cos(th / 2), oy - R * math.sin(th / 2))
    p2 = (ox + R * math.cos(th / 2), oy + R * math.sin(th / 2))
    large = 1 if theta > 180 else 0
    S = _chunk_b__Svg(W, Hh, '圓錐展開圖：扇形與相切的底面圓')
    S.path('M %s %s L %s %s A %s %s 0 %d 1 %s %s Z' % (_chunk_b__f(ox), _chunk_b__f(oy), _chunk_b__f(p1[0]), _chunk_b__f(p1[1]), _chunk_b__f(R), _chunk_b__f(R), large, _chunk_b__f(p2[0]), _chunk_b__f(p2[1])), fill=_chunk_b_FILL_B, extra='data-role="sector"')
    ccx, ccr = (ox + (l + r) * u, r * u)
    S.add('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="2.2" data-role="base-circle"/>' % (_chunk_b__f(ccx), _chunk_b__f(oy), _chunk_b__f(ccr), _chunk_b_FILL_A, _chunk_b_INK))
    S.line(ccx, oy, ccx + ccr, oy, dash=True, color=_chunk_b_DIM)
    S.text(ccx + ccr + 8, oy + 6, 'r = %d 公分' % r, anchor='start')
    rho = min(0.3 * R, 46.0)
    a1 = (ox + rho * math.cos(th / 2), oy - rho * math.sin(th / 2))
    a2 = (ox + rho * math.cos(th / 2), oy + rho * math.sin(th / 2))
    S.path('M %s %s A %s %s 0 %d 1 %s %s' % (_chunk_b__f(a1[0]), _chunk_b__f(a1[1]), _chunk_b__f(rho), _chunk_b__f(rho), large, _chunk_b__f(a2[0]), _chunk_b__f(a2[1])), stroke=_chunk_b_DIM, sw=2)
    if show == '22':
        S.text(ox + rho + 16, oy + 6, 'θ = ?', anchor='start')
        lab = 'l = %d 公分' % l
    else:
        S.text(ox + rho + 16, oy + 6, 'θ = %d°' % theta, anchor='start')
        lab = 'l = ?'
    mx, my = ((ox + p2[0]) / 2, (oy + p2[1]) / 2)
    nx, ny = (-math.sin(th / 2), math.cos(th / 2))
    S.text(mx + nx * 20, my + ny * 20 + 6, lab)
    return S.render()
_chunk_b_NET_VARIANTS = ['valid', 'missing', 'valid', 'extra', 'valid', 'gap', 'shifted']
_chunk_b__NET_RATIOS = [1.1, 1.2, 1.3, 1.4]

def _chunk_b_net_pieces(seed):
    """returns (variant, [(kind, polygon)]) for the proposed pentagonal pyramid net."""
    rng = _chunk_b__rng('net19', seed)
    variant = _chunk_b_NET_VARIANTS[seed % len(_chunk_b_NET_VARIANTS)]
    ratio = _chunk_b__NET_RATIOS[rng.randrange(len(_chunk_b__NET_RATIOS))]
    k = rng.randrange(5)
    s = 1.0
    R = s / (2 * math.sin(math.pi / 5))
    verts = [(R * math.cos(-math.pi / 2 - math.pi / 5 + 2 * math.pi * j / 5), R * math.sin(-math.pi / 2 - math.pi / 5 + 2 * math.pi * j / 5)) for j in range(5)]
    l = ratio * s
    ht = math.sqrt(l * l - (s / 2) ** 2)
    tris = []
    for j in range(5):
        P, Q = (verts[j], verts[(j + 1) % 5])
        M = ((P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2)
        nn = math.hypot(*M)
        nx, ny = (M[0] / nn, M[1] / nn)
        tris.append([P, Q, (M[0] + nx * ht, M[1] + ny * ht)])
    pieces = [('pentagon', verts)]
    if variant == 'missing':
        tris.pop(k)
    elif variant == 'gap':
        P, Q = (verts[k], verts[(k + 1) % 5])
        M = ((P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2)
        nn = math.hypot(*M)
        sh = (M[0] / nn * 0.3 * s, M[1] / nn * 0.3 * s)
        tris[k] = [(x + sh[0], y + sh[1]) for x, y in tris[k]]
    elif variant == 'shifted':
        P, Q = (verts[k], verts[(k + 1) % 5])
        sh = ((Q[0] - P[0]) * 0.4, (Q[1] - P[1]) * 0.4)
        tris[k] = [(x + sh[0], y + sh[1]) for x, y in tris[k]]
    elif variant == 'extra':
        P, A, Qk = (tris[k][0], tris[k][2], tris[k][1])
        dx, dy = ((A[0] - P[0]) / l, (A[1] - P[1]) / l)
        side = dx * (Qk[1] - P[1]) - dy * (Qk[0] - P[0])
        beta = math.acos(s / (2 * l))
        ang = -beta if side > 0 else beta
        ex = dx * math.cos(ang) - dy * math.sin(ang)
        ey = dx * math.sin(ang) + dy * math.cos(ang)
        tris.append([P, A, (P[0] + s * ex, P[1] + s * ey)])
    pieces += [('triangle', t) for t in tris]
    return (variant, pieces)

def _chunk_b__fig_net(seed):
    variant, pieces = _chunk_b_net_pieces(seed)
    W, H = (560, 440)
    S = _chunk_b__Svg(W, H, '正五角錐的展開圖（待判斷）')
    allp = [p for _, poly in pieces for p in poly]
    fit = _chunk_b__Fit(allp, W, H, 50, 50, 40, 40)
    for kind, poly in pieces:
        S.poly([fit(p) for p in poly], fill=_chunk_b_FILL_B if kind == 'pentagon' else _chunk_b_FILL_A, extra='data-piece="%s"' % kind)
    return S.render()

def _chunk_b__op14(rng, seed):
    r = rng.randint(2, 12)
    h = rng.choice([x for x in range(2, 21) if x != r])
    return dict(answers=[_chunk_b__pi(r * r * h), _chunk_b__pi(2 * r * (r + h))], intro='一個直圓柱的底面半徑為 %d 公分，高為 %d 公分（如圖）。請以 π 表示答案。' % (r, h), lines=['(1) 此圓柱的體積是多少立方公分？', '(2) 此圓柱的表面積（含上、下兩個底面）是多少平方公分？'], ref=['體積 = π × 半徑² × 高 = π × %d² × %d = %s 立方公分' % (r, h, _chunk_b__dpi(r * r * h)), '表面積 = 兩個底面 + 側面 = 2 × π × %d² + 2π × %d × %d = %s + %s = %s 平方公分' % (r, r, h, _chunk_b__dpi(2 * r * r), _chunk_b__dpi(2 * r * h), _chunk_b__dpi(2 * r * (r + h)))], svg=_chunk_b__fig_cylinder(r, h))

def _chunk_b__op15(rng, seed):
    r = rng.randint(2, 9)
    h = rng.randint(r + 1, 15)
    c = 2 * r
    return dict(answers=[_chunk_b__pi(r * r * h), _chunk_b__pi(2 * r * (r + h))], intro='下圖是某直圓柱的展開圖：側面展開成長方形，長（即底面圓周）為 %dπ 公分，寬（即圓柱的高）為 %d 公分，上、下各接一個底面圓。請先由圓周求出底面半徑，再以 π 表示答案。' % (c, h), lines=['(1) 此圓柱的體積是多少立方公分？', '(2) 此圓柱的表面積是多少平方公分？'], ref=['圓周 2πr = %dπ，所以底面半徑 r = %d 公分' % (c, r), '體積 = π × %d² × %d = %s 立方公分' % (r, h, _chunk_b__dpi(r * r * h)), '表面積 = 2 × π × %d² + %dπ × %d = %s + %s = %s 平方公分' % (r, c, h, _chunk_b__dpi(2 * r * r), _chunk_b__dpi(c * h), _chunk_b__dpi(2 * r * (r + h)))], svg=_chunk_b__fig_cylinder_net(c, h))

def _chunk_b__op16(rng, seed):
    R = rng.randint(4, 12)
    r = R - rng.randint(1, 2)
    H = rng.randint(8, 20)
    h = H - rng.randint(1, 3)
    vol = R * R * H - r * r * h
    area = 2 * R * H + 2 * R * R + 2 * r * h
    return dict(answers=[_chunk_b__pi(vol), _chunk_b__pi(area)], intro='一個上方開口的圓柱形容器，容器壁與底部都有厚度。外直徑為 %d 公分、內直徑為 %d 公分，外高為 %d 公分、內深為 %d 公分（如圖剖面）。請以 π 表示答案。' % (2 * R, 2 * r, H, h), lines=['(1) 製作此容器所用材料的體積是多少立方公分？', '(2) 此容器露在空氣中的總面積是多少平方公分？（外側面、外底面、內側面、內底面與上緣環形面都要算，不要重複計算）'], ref=['外半徑 %d 公分、內半徑 %d 公分' % (R, r), '材料體積 = 外圓柱體積 − 內空洞體積 = π × %d² × %d − π × %d² × %d = %s 立方公分' % (R, H, r, h, _chunk_b__dpi(vol)), '外側面 %s、外底面 %s、內側面 %s、內底面 %s、上緣環形面 π(%d² − %d²) = %s' % (_chunk_b__dpi(2 * R * H), _chunk_b__dpi(R * R), _chunk_b__dpi(2 * r * h), _chunk_b__dpi(r * r), R, r, _chunk_b__dpi(R * R - r * r)), '總面積 = %s 平方公分' % _chunk_b__dpi(area)], svg=_chunk_b__fig_container_section(R, r, H, h))

def _chunk_b__op17(rng, seed):
    rL, rU = rng.sample(range(2, 10), 2)
    hL, hU = (rng.randint(2, 10), rng.randint(2, 10))
    m = min(rL, rU)
    vol = rL * rL * hL + rU * rU * hU
    area = 2 * rL * (rL + hL) + 2 * rU * (rU + hU) - 2 * m * m
    return dict(answers=[_chunk_b__pi(vol), _chunk_b__pi(area)], intro='兩個直圓柱同軸黏合（如圖）：下層圓柱的底面半徑為 %d 公分、高為 %d 公分；上層圓柱的底面半徑為 %d 公分、高為 %d 公分。兩者只在接觸面相黏，體積不重疊。請以 π 表示答案。' % (rL, hL, rU, hU), lines=['(1) 合併後立體的體積是多少立方公分？', '(2) 合併後立體露在外面的表面積是多少平方公分？'], ref=['體積 = π × %d² × %d + π × %d² × %d = %s 立方公分' % (rL, hL, rU, hU, _chunk_b__dpi(vol)), '兩個圓柱各自表面積為 %s 與 %s' % (_chunk_b__dpi(2 * rL * (rL + hL)), _chunk_b__dpi(2 * rU * (rU + hU))), '接觸的圓面積為 π × %d² = %s，兩個圓柱各要扣掉一次，共扣 %s' % (m, _chunk_b__dpi(m * m), _chunk_b__dpi(2 * m * m)), '露在外面的表面積 = %s 平方公分' % _chunk_b__dpi(area)], svg=_chunk_b__fig_joined_cylinders(rL, hL, rU, hU))

def _chunk_b__op18(rng, seed):
    ns = sorted(rng.sample(range(3, 11), 3))
    if rng.random() < 0.5:
        ns.reverse()
    answers, lines, ref = ([], [], [])
    idx = 1
    for n in ns:
        for sym, word, val in (('V', '頂點數', n + 1), ('F', '面數', n + 1), ('E', '邊數', 2 * n)):
            answers.append(str(val))
            lines.append('(%d) 底面為 %d 邊形的角錐，%s %s = ？' % (idx, n, word, sym))
            idx += 1
        ref.append('底面為 %d 邊形：頂點 = %d + 1 = %d，面 = %d + 1 = %d，邊 = %d × 2 = %d' % (n, n, n + 1, n, n + 1, n, 2 * n))
    answers += ['n+1', 'n+1', '2*n']
    lines += ['(10) 底面為 n 邊形的角錐，頂點數 V = ？（以 n 表示）', '(11) 底面為 n 邊形的角錐，面數 F = ？（以 n 表示）', '(12) 底面為 n 邊形的角錐，邊數 E = ？（以 n 表示）']
    ref.append('一般情形：底面 n 個頂點加 1 個頂點，V = n + 1；n 個側面加 1 個底面，F = n + 1；底面 n 條邊加 n 條側稜，E = 2n')
    return dict(answers=answers, intro='角錐的「面」包含底面，「邊」指所有稜。請回答下列各題（圖為底面是 %d 邊形的角錐示意圖）。' % ns[1], lines=lines, ref=ref, svg=_chunk_b__fig_pyramid(ns[1]))

def _chunk_b__op19(rng, seed):
    variant, pieces = _chunk_b_net_pieces(seed)
    ok = variant == 'valid'
    why = {'valid': '一個正五邊形的每一邊各接一個全等三角形，共五個側面，可以摺成正五角錐。', 'missing': '有一邊沒有接側面，只有四個三角形，摺起來會有缺口。', 'extra': '側面三角形多了一個（共六個），摺起來會重疊，不是五角錐。', 'gap': '有一個三角形沒有和五邊形的邊接在一起，無法連成同一張展開圖。', 'shifted': '有一個三角形的底邊沒有和五邊形的邊完全對齊，摺起來會錯位。'}[variant]
    return dict(answers=['是' if ok else '否'], intro='下圖是一個正五邊形與若干個全等的等腰三角形組成的圖形。請判斷：將它沿邊摺起來，能否恰好圍成一個正五角錐（沒有缺口、沒有重疊）？', lines=['(1) 能否圍成正五角錐？選項：「是」或「否」'], ref=[why], svg=_chunk_b__fig_net(seed))

def _chunk_b__op20(rng, seed):
    a = rng.choice([4, 6, 8, 10, 12, 14])
    l = a // 2 + rng.randint(1, 8)
    area = a * a + 2 * a * l
    return dict(answers=[str(area)], intro='正四角錐的底面是邊長 %d 公分的正方形，四個側面是全等的等腰三角形，每個側面的斜高為 %d 公分（斜高是側面三角形底邊上的高，不是錐的鉛直高；如圖）。' % (a, l), lines=['(1) 此正四角錐的全表面積是多少平方公分？'], ref=['底面積 = %d × %d = %d' % (a, a, a * a), '每個側面積 = %d × %d ÷ 2 = %s，四個側面共 %d' % (a, l, _chunk_b__num_half(a * l), 2 * a * l), '全表面積 = %d + %d = %d 平方公分' % (a * a, 2 * a * l, area)], svg=_chunk_b__fig_square_pyramid(a, l))

def _chunk_b__num_half(x):
    return str(x // 2) if x % 2 == 0 else '%d/2' % x

def _chunk_b__op21(rng, seed):
    a = rng.randint(2, 16)
    return dict(answers=['%d*sqrt(3)' % (a * a)], intro='正四面體的四個面都是全等的正三角形，稜長為 %d 公分（如圖）。請以根號表示答案。' % a, lines=['(1) 此正四面體的表面積是多少平方公分？'], ref=['每個正三角形面積 = (√3/4) × %d² = (%d√3)/4' % (a, a * a), '表面積 = 4 × (%d√3)/4 = %d√3 平方公分' % (a * a, a * a)], svg=_chunk_b__fig_tetra(a))

def _chunk_b__op22(rng, seed):
    l = rng.randint(4, 15)
    r = rng.randint(2, l - 1)
    from fractions import Fraction
    ang = Fraction(360 * r, l)
    return dict(answers=[_chunk_b__num(ang)], intro='一個圓錐的母線長為 %d 公分，底面半徑為 %d 公分。把側面沿母線剪開展平，得到一個扇形（如圖，底面圓與扇形的弧相切）。' % (l, r), lines=['(1) 此扇形的圓心角是多少度？'], ref=['扇形弧長 = 底面圓周長，即 2π × %d = (θ/360) × 2π × %d' % (r, l), 'θ = 360 × %d ÷ %d = %s 度' % (r, l, _chunk_b__num(ang))], svg=_chunk_b__fig_cone_net(l, r, float(ang), '22'))
_chunk_b__THETAS = [40, 45, 60, 72, 90, 120, 135, 144, 150, 180, 200, 216, 240, 270, 288, 300]

def _chunk_b__op23(rng, seed):
    from fractions import Fraction
    theta = rng.choice(_chunk_b__THETAS)
    r = rng.randint(2, 9)
    l = Fraction(360 * r, theta)
    return dict(answers=[_chunk_b__num(l)], intro='一個圓錐的底面半徑為 %d 公分，側面展開後的扇形圓心角為 %d 度（如圖，底面圓與扇形的弧相切）。' % (r, theta), lines=['(1) 此圓錐的母線長是多少公分？'], ref=['底面圓周長 = 扇形弧長，2π × %d = (%d/360) × 2π × l' % (r, theta), 'l = 360 × %d ÷ %d = %s 公分' % (r, theta, _chunk_b__num(l))], svg=_chunk_b__fig_cone_net(float(l), r, theta, '23'))

def _chunk_b__op24(rng, seed):
    r = rng.randint(2, 9)
    l = r + rng.randint(1, 8)
    return dict(answers=[_chunk_b__pi(r * (l + r))], intro='一個直圓錐的底面半徑為 %d 公分，母線長（斜高）為 %d 公分（如圖，母線不是錐的鉛直高）。請以 π 表示答案。' % (r, l), lines=['(1) 此圓錐的全表面積是多少平方公分？'], ref=['側面積 = π × 半徑 × 母線 = π × %d × %d = %s' % (r, l, _chunk_b__dpi(r * l)), '底面積 = π × %d² = %s' % (r, _chunk_b__dpi(r * r)), '全表面積 = %s + %s = %s 平方公分' % (_chunk_b__dpi(r * l), _chunk_b__dpi(r * r), _chunk_b__dpi(r * (l + r)))], svg=_chunk_b__fig_cone(r, l))
_chunk_b__OP_FUNCS = {'junior_kx_3down_31_src14': _chunk_b__op14, 'junior_kx_3down_31_src15': _chunk_b__op15, 'junior_kx_3down_31_src16': _chunk_b__op16, 'junior_kx_3down_31_src17': _chunk_b__op17, 'junior_kx_3down_31_src18': _chunk_b__op18, 'junior_kx_3down_31_src19': _chunk_b__op19, 'junior_kx_3down_31_src20': _chunk_b__op20, 'junior_kx_3down_31_src21': _chunk_b__op21, 'junior_kx_3down_31_src22': _chunk_b__op22, 'junior_kx_3down_31_src23': _chunk_b__op23, 'junior_kx_3down_31_src24': _chunk_b__op24}

def _chunk_b__check_seed(seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError('seed must be an int')

def _chunk_b__core(op, seed):
    if op not in _chunk_b_OPS:
        raise ValueError('unknown domain_operation: %r' % (op,))
    _chunk_b__check_seed(seed)
    return _chunk_b__OP_FUNCS[op](_chunk_b__rng(op, seed), seed)

def _chunk_b_build(*, seed, domain_operation, constraints=None):
    core = _chunk_b__core(domain_operation, seed)
    return {'domain_operation': domain_operation, 'answer': {'part_%d' % (i + 1): v for i, v in enumerate(core['answers'])}, 'givens': {'seed': seed, 'source_anchor_id': _chunk_b_OPS[domain_operation]['anchor']}, 'generation_fingerprint': hashlib.sha256((domain_operation + '|' + str(seed)).encode()).hexdigest()}

def _chunk_b_validate(item, constraints=None):
    try:
        op = item['domain_operation']
        seed = item['givens']['seed']
        if op not in _chunk_b_OPS or isinstance(seed, bool) or (not isinstance(seed, int)):
            return False
        return item == _chunk_b_build(seed=seed, domain_operation=op)
    except Exception:
        return False

def _chunk_b__part_contract(key, mode):
    if mode == 'number':
        return {'key': key, 'mode': 'number', 'checker': 'rational_checker', 'comparison': 'numeric_equivalence'}
    if mode == 'expression':
        return {'key': key, 'mode': 'expression', 'checker': 'symbolic_expression_checker', 'comparison': 'mathematical_equivalence', 'accept': ['pi', 'radical', 'variable_n']}
    return {'key': key, 'mode': 'yes_no', 'checker': 'text_short_checker', 'comparison': 'normalized_string', 'input': 'select', 'choices': list(_chunk_b_YES_NO_CHOICES)}

def _chunk_b_adapt(item):
    if not _chunk_b_validate(item):
        raise ValueError('invalid or tampered item')
    op = item['domain_operation']
    seed = item['givens']['seed']
    meta = _chunk_b_OPS[op]
    core = _chunk_b__core(op, seed)
    n = len(core['answers'])
    text = '\n'.join([core['intro']] + core['lines'])
    answer = dict(item['answer'])
    return {'question_text': text, 'question': text, 'correct_answer': '；'.join(('part_%d=%s' % (i + 1, v) for i, v in enumerate(core['answers']))), 'answer': answer, 'answer_type': 'multi_part', 'presentation_mode': 'multiple_inputs', 'component_id': meta['anchor'], 'problem_type_id': op, 'source_kind': meta['kind'], 'stage': meta['stage'], 'skill_id': _chunk_b_SKILL_ID, 'domain_key': _chunk_b_DOMAIN_KEY, 'variation_available': True, 'handwriting_allowed': True, 'answer_contract': {'answer_type': 'multi_part', 'checker': 'multi_part_answer_checker', 'parts': [_chunk_b__part_contract('part_%d' % (i + 1), m) for i, m in enumerate(_chunk_b_MODES[op][:n])]}, 'reference_solution': list(core['ref']), 'svg': core.get('svg')}

def _chunk_b_generate(order, seed):
    op = _chunk_b_ORDER_TO_OP[int(order)]
    return _chunk_b_adapt(_chunk_b_build(seed=seed, domain_operation=op))

# Sonnet abstract-contract part c
"""Deterministic generators for the 3-1c contract (junior_kangxuan_3down_31_solids).

Operations 25-35 (junior_kx_3down_31_src25 .. src35).  Standard library only,
no I/O, no network.  Public API:

    build(*, seed, domain_operation, constraints=None) -> dict
    validate(item) -> True (raises ValueError if the item is not an exact rebuild)
    adapt(item) -> payload dict (multi_part / multiple_inputs)
    generate(order, seed) -> payload dict

`constraints` is accepted for interface compatibility; it must be None or a
dict and is currently not used to override any parameter.

Answer conventions
    number      -> "12" or "p/q"
    expression  -> "36*pi", "81*pi/4", "3*sqrt(5)"  (pi / sqrt written in ASCII)
    yes_no      -> "是" / "否"
    A_B_C       -> "A" / "B" / "C"
"""
import hashlib
import math
import random
from fractions import Fraction
from xml.sax.saxutils import escape
_chunk_c_DOMAIN_KEY = 'junior_kangxuan_3down_31_solids'
_chunk_c_YES, _chunk_c_NO = ('是', '否')
_chunk_c__YN_LINE = '選項：是／否'
_chunk_c__SOLID = 'jh_數學3下_SolidFigures'
_chunk_c__SPATIAL = 'jh_數學3下_SpatialVerticalParallelAndSkewRelationships'
_chunk_c__ANCHOR = 'junior_high_math_jh_3_down_3-1_'
_chunk_c__ROWS = ((25, _chunk_c__SOLID, 'in_class_practice_018_025', 'in_class_practice', 'advanced', None, ('expression',)), (26, _chunk_c__SPATIAL, 'in_class_practice_019_026', 'concept_check', 'basic', None, ('yes_no',)), (27, _chunk_c__SPATIAL, 'in_class_practice_020_027', 'concept_check', 'basic', None, ('yes_no',)), (28, _chunk_c__SOLID, 'in_class_practice_021_028', 'concept_check', 'basic', None, ('yes_no',)), (29, _chunk_c__SOLID, 'in_class_practice_022_029', 'concept_check', 'basic', None, ('yes_no',)), (30, _chunk_c__SPATIAL, 'exercise_001_030', 'section_assessment', 'assessment', 1, ('yes_no',) * 8), (31, _chunk_c__SOLID, 'exercise_002_031', 'section_assessment', 'assessment', 2, ('number',)), (32, _chunk_c__SOLID, 'exercise_003_032', 'section_assessment', 'assessment', 3, ('expression',) * 2), (33, _chunk_c__SOLID, 'exercise_004_033', 'section_assessment', 'assessment', 4, ('number',) * 2), (34, _chunk_c__SOLID, 'exercise_005_034', 'section_assessment', 'assessment', 5, ('expression',)), (35, _chunk_c__SOLID, 'exercise_006_035', 'challenge', 'assessment', 6, ('yes_no',) * 3 + ('A_B_C',) * 3))
_chunk_c_OPERATIONS = tuple(({'order': o, 'operation': 'junior_kx_3down_31_src%d' % o, 'skill_id': skill, 'source_anchor_id': _chunk_c__ANCHOR + suffix, 'source_kind': kind, 'stage': stage, 'assessment_position': pos, 'modes': modes} for o, skill, suffix, kind, stage, pos, modes in _chunk_c__ROWS))
_chunk_c__SPEC_BY_OP = {s['operation']: s for s in _chunk_c_OPERATIONS}
_chunk_c__SPEC_BY_ORDER = {s['order']: s for s in _chunk_c_OPERATIONS}

def _chunk_c__frac_str(q):
    q = Fraction(q)
    return str(q.numerator) if q.denominator == 1 else '%d/%d' % (q.numerator, q.denominator)

def _chunk_c__pi_ans(q):
    q = Fraction(q)
    core = 'pi' if q.numerator == 1 else '%d*pi' % q.numerator
    return core if q.denominator == 1 else '%s/%d' % (core, q.denominator)

def _chunk_c__pi_txt(q):
    q = Fraction(q)
    core = 'π' if q.numerator == 1 else '%dπ' % q.numerator
    return core if q.denominator == 1 else '%s/%d' % (core, q.denominator)

def _chunk_c__sqrt_parts(n):
    s, m, f = (1, n, 2)
    while f * f <= m:
        while m % (f * f) == 0:
            m //= f * f
            s *= f
        f += 1
    return (s, m)

def _chunk_c__rad_ans(n):
    s, m = _chunk_c__sqrt_parts(n)
    if m == 1:
        return str(s)
    return 'sqrt(%d)' % m if s == 1 else '%d*sqrt(%d)' % (s, m)

def _chunk_c__rad_txt(n):
    s, m = _chunk_c__sqrt_parts(n)
    if m == 1:
        return str(s)
    return '√%d' % m if s == 1 else '%d√%d' % (s, m)

def _chunk_c__compose(stem, lines):
    return stem + '\n' + '\n'.join(('(%d) %s' % (i, t) for i, t in enumerate(lines, 1)))

class _chunk_c__Svg(object):

    def __init__(self, w, h, title):
        self.w, self.h, self.title = (int(w), int(h), title)
        self.items = []

    def line(self, p, q, dashed=False, color='#1f2937', width=2.5):
        d = ' stroke-dasharray="7 5"' if dashed else ''
        self.items.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"%s stroke-linecap="round"/>' % (p[0], p[1], q[0], q[1], color, width, d))

    def polygon(self, pts, fill='none', stroke='#1f2937', width=2.5, dashed=False, opacity=1.0):
        d = ' stroke-dasharray="7 5"' if dashed else ''
        self.items.append('<polygon points="%s" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="%s"%s stroke-linejoin="round"/>' % (' '.join(('%.1f,%.1f' % (x, y) for x, y in pts)), fill, opacity, stroke, width, d))

    def path(self, d, dashed=False, color='#1f2937', width=2.5, fill='none', opacity=1.0):
        dash = ' stroke-dasharray="7 5"' if dashed else ''
        self.items.append('<path d="%s" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="%s"%s stroke-linejoin="round"/>' % (d, fill, opacity, color, width, dash))

    def circle(self, c, r, fill='none', stroke='#1f2937', width=2.5, opacity=1.0):
        self.items.append('<circle cx="%.1f" cy="%.1f" r="%.2f" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="%s"/>' % (c[0], c[1], r, fill, opacity, stroke, width))

    def rect(self, x, y, w, h, fill='none', stroke='#1f2937', width=2.5):
        self.items.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="%s"/>' % (x, y, w, h, fill, stroke, width))

    def text(self, x, y, s, size=18, anchor='middle', color='#111827', weight='normal'):
        self.items.append('<text x="%.1f" y="%.1f" font-size="%d" text-anchor="%s" dominant-baseline="central" font-family="sans-serif" font-weight="%s" fill="%s" stroke="#ffffff" stroke-width="4" stroke-linejoin="round" paint-order="stroke">%s</text>' % (x, y, size, anchor, weight, color, escape(str(s))))

    def render(self):
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s"><rect x="0" y="0" width="%d" height="%d" fill="#ffffff" stroke="none"/>%s</svg>' % (self.w, self.h, self.w, self.h, escape(self.title), self.w, self.h, ''.join(self.items))

def _chunk_c__away(pt, center, dist):
    dx, dy = (pt[0] - center[0], pt[1] - center[1])
    n = math.hypot(dx, dy) or 1.0
    return (pt[0] + dx / n * dist, pt[1] + dy / n * dist)
_chunk_c__COORD = {'A': (0, 0, 0), 'B': (1, 0, 0), 'C': (1, 1, 0), 'D': (0, 1, 0), 'E': (0, 0, 1), 'F': (1, 0, 1), 'G': (1, 1, 1), 'H': (0, 1, 1)}
_chunk_c__EDGES = (('A', 'B'), ('B', 'C'), ('C', 'D'), ('D', 'A'), ('E', 'F'), ('F', 'G'), ('G', 'H'), ('H', 'E'), ('A', 'E'), ('B', 'F'), ('C', 'G'), ('D', 'H'))
_chunk_c__HIDDEN = {('C', 'D'), ('D', 'A'), ('D', 'H')}
_chunk_c__FACES = {'bottom': 'ABCD', 'top': 'EFGH', 'front': 'ABFE', 'back': 'DCGH', 'left': 'ADHE', 'right': 'BCGF'}
_chunk_c__OPPOSITE = {'bottom': 'top', 'top': 'bottom', 'front': 'back', 'back': 'front', 'left': 'right', 'right': 'left'}
_chunk_c__LABEL_OFF = {'A': (-16, 16), 'B': (16, 16), 'C': (18, 8), 'D': (12, 20), 'E': (-16, -12), 'F': (18, 6), 'G': (14, -14), 'H': (-14, -14)}
_chunk_c__CUBOID_STEM = '（A、B、C、D 在底面，E、F、G、H 分別在 A、B、C、D 的正上方）'

def _chunk_c__edge_axis(e):
    a, b = (_chunk_c__COORD[e[0]], _chunk_c__COORD[e[1]])
    return [i for i in range(3) if a[i] != b[i]][0]

def _chunk_c__relation(e1, e2):
    if e1 == e2:
        return 'same'
    if _chunk_c__edge_axis(e1) == _chunk_c__edge_axis(e2):
        return 'parallel'
    if set(e1) & set(e2):
        return 'intersect'
    return 'skew'

def _chunk_c__vname(rng, s):
    k = rng.randrange(len(s))
    s = s[k:] + s[:k]
    if rng.random() < 0.5:
        s = s[0] + s[:0:-1]
    return s

def _chunk_c__ename(rng, e):
    return e[0] + e[1] if rng.random() < 0.5 else e[1] + e[0]

def _chunk_c__proj(pt, dims, origin):
    x, y, z = pt
    sx, sy, sz = dims
    return (origin[0] + x * sx + y * sy * 0.6, origin[1] - z * sz - y * sy * 0.35)

def _chunk_c__cuboid_frame(sx, sy, sz):
    w = int(math.ceil(70 + sx + 0.6 * sy + 90))
    h = int(math.ceil(60 + sz + 0.35 * sy + 70))
    origin = (70.0, 60.0 + sz + 0.35 * sy)
    pts = dict(((n, _chunk_c__proj(c, (sx, sy, sz), origin)) for n, c in _chunk_c__COORD.items()))
    return (w, h, pts, origin)

def _chunk_c__draw_cuboid(svg, pts, highlight=None, fills=None):
    for face, color in fills or []:
        svg.polygon([pts[v] for v in _chunk_c__FACES[face]], fill=color, stroke='none', opacity=0.3)
    for e in _chunk_c__EDGES:
        svg.line(pts[e[0]], pts[e[1]], dashed=e in _chunk_c__HIDDEN)
    for e, color in (highlight or {}).items():
        svg.line(pts[e[0]], pts[e[1]], dashed=e in _chunk_c__HIDDEN, color=color, width=5)
    for v, (dx, dy) in _chunk_c__LABEL_OFF.items():
        svg.text(pts[v][0] + dx, pts[v][1] + dy, v, size=20, weight='bold')

def _chunk_c__svg_cone(r, l):
    cx, cy, rx, ry = (200, 230, 110, 40)
    s = _chunk_c__Svg(400, 290, '圓錐示意圖')
    apex = (cx, 40)
    s.path('M %d %d A %d %d 0 0 1 %d %d' % (cx - rx, cy, rx, ry, cx + rx, cy), dashed=True)
    s.path('M %d %d A %d %d 0 0 0 %d %d' % (cx - rx, cy, rx, ry, cx + rx, cy))
    s.line(apex, (cx - rx, cy))
    s.line(apex, (cx + rx, cy))
    s.line((cx, cy), (cx + rx, cy), dashed=True, color='#c2410c', width=3)
    s.circle((cx, cy), 3.5, fill='#c2410c', stroke='#c2410c', width=1)
    s.text(cx + rx / 2.0, cy + 19, 'r=%d' % r, size=18, color='#c2410c')
    mid = ((apex[0] + cx + rx) / 2.0, (apex[1] + cy) / 2.0)
    s.text(mid[0] + 24, mid[1] - 14, 'l=%d' % l, size=18, color='#1d4ed8')
    return s.render()

def _chunk_c__svg_cyl_net(hpx, rlabel, hlabel, wlabel):
    width, x0 = (260.0, 80.0)
    rp = width / (2 * math.pi)
    rect_top = 24 + 2 * rp
    rect_bot = rect_top + hpx
    top_c = (x0 + width / 2, 24 + rp)
    bot_c = (x0 + width / 2, rect_bot + rp)
    s = _chunk_c__Svg(380, int(math.ceil(rect_bot + 2 * rp + 24)), '圓柱展開圖')
    s.rect(x0, rect_top, width, hpx, fill='#f1f5f9')
    s.circle(top_c, rp, fill='#e0f2fe')
    s.circle(bot_c, rp, fill='#e0f2fe')
    if rlabel:
        s.line(top_c, (top_c[0] + rp, top_c[1]), color='#c2410c', width=3)
        s.text(top_c[0] + rp / 2.0, top_c[1] - 14, rlabel, size=17, color='#c2410c')
    s.line((x0 - 14, rect_top), (x0 - 14, rect_bot), color='#1d4ed8', width=2)
    s.line((x0 - 20, rect_top), (x0 - 8, rect_top), color='#1d4ed8', width=2)
    s.line((x0 - 20, rect_bot), (x0 - 8, rect_bot), color='#1d4ed8', width=2)
    s.text(x0 - 22, (rect_top + rect_bot) / 2.0, hlabel, size=18, anchor='end', color='#1d4ed8')
    s.text(x0 + width / 2, (rect_top + rect_bot) / 2.0, wlabel, size=17)
    return s.render()

def _chunk_c__svg_pyramid(n):
    cx, cy, rx, ry = (200.0, 210.0, 120.0, 40.0)
    apex = (cx, 40.0)
    s = _chunk_c__Svg(400, 280, '角錐示意圖')
    base = []
    for k in range(n):
        th = math.pi / 2 + 2 * math.pi * k / n
        base.append((cx + rx * math.cos(th), cy + ry * math.sin(th), math.sin(th)))
    for k in range(n):
        a, b = (base[k], base[(k + 1) % n])
        hidden = (a[1] + b[1]) / 2.0 < cy - 1e-06
        s.line(a[:2], b[:2], dashed=hidden)
    for k in range(n):
        s.line(apex, base[k][:2], dashed=base[k][2] < -1e-06)
    s.text(apex[0], apex[1] - 16, 'P', size=20, weight='bold')
    for k in range(n):
        lx, ly = _chunk_c__away(base[k][:2], (cx, cy), 20)
        s.text(lx, ly, chr(65 + k), size=20, weight='bold')
    return s.render()

def _chunk_c__svg_cone_net(l, r):
    R = 150.0
    unit = R / l
    rp = r * unit
    theta = 360.0 * r / l
    S = (190.0, 80.0)
    a1, a2 = (math.radians(90 - theta / 2), math.radians(90 + theta / 2))
    P1 = (S[0] + R * math.cos(a1), S[1] + R * math.sin(a1))
    P2 = (S[0] + R * math.cos(a2), S[1] + R * math.sin(a2))
    large = 1 if theta > 180 else 0
    C = (S[0], S[1] + R + rp)
    s = _chunk_c__Svg(380, int(math.ceil(S[1] + R + 2 * rp + 26)), '圓錐展開圖')
    s.path('M %.3f %.3f L %.3f %.3f A %.3f %.3f 0 %d 1 %.3f %.3f Z' % (S[0], S[1], P1[0], P1[1], R, R, large, P2[0], P2[1]), fill='#fef3c7')
    s.circle(C, rp, fill='#e0f2fe')
    s.line(C, (C[0] + rp, C[1]), color='#c2410c', width=3)
    s.text(C[0] + rp + 10, C[1], 'r=%d' % r, size=18, anchor='start', color='#c2410c')
    mid = ((S[0] + P1[0]) / 2.0, (S[1] + P1[1]) / 2.0)
    ang = a1 - math.pi / 2
    s.text(mid[0] + 24 * math.cos(ang), mid[1] + 24 * math.sin(ang), 'l=%d' % l, size=18, color='#1d4ed8')
    return s.render()

def _chunk_c__svg_quad(a, b, c, d, hyp):
    sc = 240.0 / hyp
    X = {'A': (0.0, 0.0), 'C': (float(hyp), 0.0), 'B': (a * a / float(hyp), a * b / float(hyp)), 'D': (c * c / float(hyp), -c * d / float(hyp))}
    ytop, ybot = (X['B'][1], X['D'][1])
    s = _chunk_c__Svg(360, int(math.ceil(80 + sc * (ytop - ybot))), '直四角柱底面')
    P = dict(((k, (60 + sc * x, 40 + sc * (ytop - y))) for k, (x, y) in X.items()))
    cen = (sum((p[0] for p in P.values())) / 4.0, sum((p[1] for p in P.values())) / 4.0)
    s.polygon([P['A'], P['B'], P['C'], P['D']], fill='#f1f5f9')
    s.line(P['A'], P['C'], dashed=True, color='#64748b', width=2)
    for v, (n1, n2) in (('B', ('A', 'C')), ('D', ('A', 'C'))):
        u = (P[n1][0] - P[v][0], P[n1][1] - P[v][1])
        w = (P[n2][0] - P[v][0], P[n2][1] - P[v][1])
        lu, lw = (math.hypot(*u), math.hypot(*w))
        u = (u[0] / lu * 13, u[1] / lu * 13)
        w = (w[0] / lw * 13, w[1] / lw * 13)
        s.polygon([(P[v][0] + u[0], P[v][1] + u[1]), (P[v][0] + u[0] + w[0], P[v][1] + u[1] + w[1]), (P[v][0] + w[0], P[v][1] + w[1])], stroke='#c2410c', width=2)
    for v in 'ABCD':
        x, y = _chunk_c__away(P[v], cen, 20)
        s.text(x, y, v, size=20, weight='bold')
    for (u, v), val in ((('A', 'B'), a), (('B', 'C'), b), (('C', 'D'), d), (('D', 'A'), c)):
        m = ((P[u][0] + P[v][0]) / 2.0, (P[u][1] + P[v][1]) / 2.0)
        x, y = _chunk_c__away(m, cen, 17)
        s.text(x, y, str(val), size=17, color='#1d4ed8')
    return s.render()

def _chunk_c__tri_apex(left, base, right):
    x = (left * left - right * right + base * base) / (2.0 * base)
    return (x, math.sqrt(max(left * left - x * x, 0.0)))

def _chunk_c__svg_nets(nets):
    strip, x0 = (300.0, 60.0)
    layouts, total = ([], 10.0)
    for net in nets:
        w = net['widths']
        unit = strip / sum(w)
        tris = []
        for t in net['triangles']:
            ax, th = _chunk_c__tri_apex(t['left'], t['base'], t['right'])
            tris.append((t, ax * unit, th * unit))
        top = max([th for t, ax, th in tris if t['side'] == 'top'] or [0.0])
        bot = max([th for t, ax, th in tris if t['side'] == 'bottom'] or [0.0])
        hpx = net['h'] * unit
        ph = 34 + top + hpx + bot + 20
        layouts.append((unit, hpx, tris, top, ph))
        total += ph
    s = _chunk_c__Svg(420, int(math.ceil(total)), '三個三角柱展開圖提案')
    y = 10.0
    for net, (unit, hpx, tris, top, ph) in zip(nets, layouts):
        w = net['widths']
        s.text(24, y + 16, '圖' + net['label'], size=20, anchor='start', weight='bold')
        rt = y + 34 + top
        rb = rt + hpx
        xs = [x0]
        for wi in w:
            xs.append(xs[-1] + wi * unit)
        for i in range(3):
            s.rect(xs[i], rt, xs[i + 1] - xs[i], hpx, fill='#f8fafc')
            s.text((xs[i] + xs[i + 1]) / 2.0, (rt + rb) / 2.0, str(w[i]), size=17, color='#1d4ed8')
        s.text(x0 - 8, (rt + rb) / 2.0, 'h=%d' % net['h'], size=16, anchor='end', color='#c2410c')
        for t, axp, thp in tris:
            i = t['index']
            bl, br = ((xs[i], rt if t['side'] == 'top' else rb), (xs[i + 1], rt if t['side'] == 'top' else rb))
            ap = (xs[i] + axp, rt - thp) if t['side'] == 'top' else (xs[i] + axp, rb + thp)
            s.polygon([bl, br, ap], fill='#fef3c7')
            cen = ((bl[0] + br[0] + ap[0]) / 3.0, (bl[1] + br[1] + ap[1]) / 3.0)
            for (p, q), val in (((bl, ap), t['left']), ((ap, br), t['right'])):
                m = ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)
                tx, ty = _chunk_c__away(m, cen, 15)
                s.text(tx, ty, str(val), size=16, color='#1d4ed8')
        y += ph
    return s.render()

def _chunk_c__b25(rng):
    r = rng.randint(3, 9)
    l = r + rng.randint(2, 8)
    coef = r * (l + r)
    stem = '圓錐的底面半徑為 %d 公分，母線長為 %d 公分（如圖）。' % (r, l)
    line = '求此圓錐的全表面積（含底面，單位：平方公分），以 π 的倍數精確表示。請以 pi 代表圓周率輸入，例如 12π 請輸入 12*pi。'
    sol = ['側面積 = π × r × l = π × %d × %d = %dπ' % (r, l, r * l), '底面積 = π × r² = π × %d² = %dπ' % (r, r * r), '全表面積 = %dπ + %dπ = %dπ（平方公分）' % (r * l, r * r, coef)]
    return dict(answers=[_chunk_c__pi_ans(coef)], question=_chunk_c__compose(stem, [line]), svg=_chunk_c__svg_cone(r, l), solution=sol, model={'r': r, 'l': l, 'coefficient': coef})

def _chunk_c__b26(rng):
    keys = list(_chunk_c__FACES)
    f1 = rng.choice(keys)
    if rng.random() < 0.5:
        f2 = _chunk_c__OPPOSITE[f1]
    else:
        f2 = rng.choice([k for k in keys if k not in (f1, _chunk_c__OPPOSITE[f1])])
    n1, n2 = (_chunk_c__vname(rng, _chunk_c__FACES[f1]), _chunk_c__vname(rng, _chunk_c__FACES[f2]))
    if rng.random() < 0.5:
        f1, f2, n1, n2 = (f2, f1, n2, n1)
    parallel = f2 == _chunk_c__OPPOSITE[f1]
    shared = ''.join(sorted(set(_chunk_c__FACES[f1]) & set(_chunk_c__FACES[f2])))
    stem = '正立方體 ABCD-EFGH 如圖%s。圖中橘色與藍色的面，是下列敘述所提到的兩個平面。' % _chunk_c__CUBOID_STEM
    line = '判斷：平面 %s 與平面 %s 互相平行。 %s' % (n1, n2, _chunk_c__YN_LINE)
    if parallel:
        sol = ['平面 %s 與平面 %s 是正立方體相對的兩個面，沒有共同的頂點，互相平行。' % (n1, n2), '答案：是']
    else:
        sol = ['平面 %s 與平面 %s 共用頂點 %s、%s（共用一條稜 %s），兩平面相交於這條稜，不平行（互相垂直）。' % (n1, n2, shared[0], shared[1], shared), '答案：否']
    w, h, pts, _o = _chunk_c__cuboid_frame(130, 130, 130)
    s = _chunk_c__Svg(w, h, '正立方體示意圖')
    _chunk_c__draw_cuboid(s, pts, fills=[(f1, '#fb923c'), (f2, '#38bdf8')])
    return dict(answers=[_chunk_c_YES if parallel else _chunk_c_NO], question=_chunk_c__compose(stem, [line]), svg=s.render(), solution=sol, model={'face1': n1, 'face2': n2, 'relation': 'opposite' if parallel else 'adjacent'})

def _chunk_c__rel_text(rel, e1, e2):
    if rel == 'parallel':
        return '方向相同且是不同的兩條稜，互相平行'
    if rel == 'intersect':
        return '共用頂點 %s，兩線相交（互相垂直），不是歪斜線' % ''.join(sorted(set(e1) & set(e2)))
    return '既不平行也不相交，是歪斜線'

def _chunk_c__b27(rng):
    sx, sy, sz = (rng.randint(130, 190), rng.randint(110, 150), rng.randint(100, 150))
    if rng.random() < 0.5:
        target = 'parallel'
    else:
        target = rng.choice(['intersect', 'skew'])
    pairs = [(a, b) for a in _chunk_c__EDGES for b in _chunk_c__EDGES if a < b and _chunk_c__relation(a, b) == target]
    e1, e2 = rng.choice(pairs)
    n1, n2 = (_chunk_c__ename(rng, e1), _chunk_c__ename(rng, e2))
    stem = '長方體 ABCD-EFGH 如圖%s。圖中紅色與藍色粗線是下列敘述所提到的兩條稜。' % _chunk_c__CUBOID_STEM
    line = '判斷：直線 %s 與直線 %s 互相平行。 %s' % (n1, n2, _chunk_c__YN_LINE)
    sol = ['直線 %s 與直線 %s：%s。' % (n1, n2, _chunk_c__rel_text(target, e1, e2)), '答案：%s' % (_chunk_c_YES if target == 'parallel' else _chunk_c_NO)]
    w, h, pts, _o = _chunk_c__cuboid_frame(sx, sy, sz)
    s = _chunk_c__Svg(w, h, '長方體示意圖')
    _chunk_c__draw_cuboid(s, pts, highlight={e1: '#dc2626', e2: '#2563eb'})
    return dict(answers=[_chunk_c_YES if target == 'parallel' else _chunk_c_NO], question=_chunk_c__compose(stem, [line]), svg=s.render(), solution=sol, model={'edge1': n1, 'edge2': n2, 'relation': target})

def _chunk_c__b28(rng):
    r, h = (rng.randint(2, 5), rng.randint(4, 8))
    c = r * r * h
    variant = rng.choice(['correct', 'missing_pi', 'numeric_error'])
    if variant == 'correct':
        claim, has_pi = (c, True)
    elif variant == 'missing_pi':
        claim, has_pi = (c, False)
    else:
        claim, has_pi = (c + rng.choice([-1, 1]) * rng.choice([r, h, r * h]), True)
    claim_txt = '%dπ' % claim if has_pi else '%d' % claim
    stem = '圓柱的展開圖如圖：底面圓的半徑為 %d 公分，側面長方形的高為 %d 公分（長方形的寬等於底面圓的周長）。' % (r, h)
    line = '判斷：此圓柱的體積為 %s 立方公分。 %s' % (claim_txt, _chunk_c__YN_LINE)
    truth = variant == 'correct'
    sol = ['體積 = 底面積 × 高 = π × %d² × %d = %dπ（立方公分）' % (r, h, c), '敘述中的體積為 %s，%s。' % (claim_txt, '與正確值相同' if truth else '與正確值 %dπ 不同' % c), '答案：%s' % (_chunk_c_YES if truth else _chunk_c_NO)]
    unit = 260.0 / (2 * math.pi * r)
    svg = _chunk_c__svg_cyl_net(h * unit, 'r=%d' % r, 'h=%d' % h, '寬＝底圓周長')
    return dict(answers=[_chunk_c_YES if truth else _chunk_c_NO], question=_chunk_c__compose(stem, [line]), svg=svg, solution=sol, model={'r': r, 'h': h, 'variant': variant, 'claim_coefficient': claim, 'claim_has_pi': has_pi})
_chunk_c__PYR_STATEMENTS = (('V_eq_F', '頂點數等於面數', lambda v, f, e, n: v == f), ('V_eq_F_plus_1', '頂點數比面數多 1', lambda v, f, e, n: v == f + 1), ('E_eq_2V', '邊數是頂點數的 2 倍', lambda v, f, e, n: e == 2 * v), ('E_eq_2F_minus_2', '邊數等於面數的 2 倍減 2', lambda v, f, e, n: e == 2 * f - 2), ('Euler', '頂點數加面數，比邊數多 2', lambda v, f, e, n: v + f == e + 2), ('E_eq_V_plus_F', '邊數等於頂點數加面數', lambda v, f, e, n: e == v + f))

def _chunk_c__b29(rng):
    n = rng.randint(3, 8)
    sid, text, fn = rng.choice(_chunk_c__PYR_STATEMENTS)[0:3]
    v, f, e = (n + 1, n + 1, 2 * n)
    truth = bool(fn(v, f, e, n))
    stem = '一個角錐的底面是 %d 邊形（如圖，P 為頂點）。' % n
    line = '判斷：此角錐的%s。 %s' % (text, _chunk_c__YN_LINE)
    sol = ['底面 %d 個頂點加上頂點 P，頂點數 = %d；面數 = %d 個側面 + 1 個底面 = %d；邊數 = %d 條底邊 + %d 條側稜 = %d。' % (n, v, n, f, n, n, e), '代入敘述「%s」：%s。' % (text, '成立' if truth else '不成立'), '答案：%s' % (_chunk_c_YES if truth else _chunk_c_NO)]
    return dict(answers=[_chunk_c_YES if truth else _chunk_c_NO], question=_chunk_c__compose(stem, [line]), svg=_chunk_c__svg_pyramid(n), solution=sol, model={'n': n, 'statement_id': sid, 'vertices': v, 'faces': f, 'edges': e})

def _chunk_c__b30(rng):
    sx, sy, sz = (rng.randint(130, 190), rng.randint(110, 150), rng.randint(100, 150))
    ref = rng.choice(_chunk_c__EDGES)
    others = [e for e in _chunk_c__EDGES if e != ref]
    par = [e for e in others if _chunk_c__relation(ref, e) == 'parallel']
    non_par = [e for e in others if _chunk_c__relation(ref, e) != 'parallel']
    k = rng.randint(1, 3)
    qp = rng.sample(par, k) + rng.sample(non_par, 4 - k)
    rng.shuffle(qp)
    skw = [e for e in others if _chunk_c__relation(ref, e) == 'skew']
    non_skw = [e for e in others if _chunk_c__relation(ref, e) != 'skew']
    m = rng.randint(1, 3)
    qs = rng.sample(skw, m) + rng.sample(non_skw, 4 - m)
    rng.shuffle(qs)
    refname = _chunk_c__ename(rng, ref)
    pn = [_chunk_c__ename(rng, e) for e in qp]
    sn = [_chunk_c__ename(rng, e) for e in qs]
    stem = '長方體 ABCD-EFGH 如圖%s。圖中紅色粗線為基準直線 %s，請逐題判斷。' % (_chunk_c__CUBOID_STEM, refname)
    lines, answers, sol = ([], [], [])
    for name, e in zip(pn, qp):
        ok = _chunk_c__relation(ref, e) == 'parallel'
        lines.append('直線 %s 與直線 %s 平行。 %s' % (name, refname, _chunk_c__YN_LINE))
        answers.append(_chunk_c_YES if ok else _chunk_c_NO)
        sol.append('直線 %s 與 %s：%s → %s' % (name, refname, _chunk_c__rel_text(_chunk_c__relation(ref, e), ref, e), _chunk_c_YES if ok else _chunk_c_NO))
    for name, e in zip(sn, qs):
        ok = _chunk_c__relation(ref, e) == 'skew'
        lines.append('直線 %s 與直線 %s 為歪斜線。 %s' % (name, refname, _chunk_c__YN_LINE))
        answers.append(_chunk_c_YES if ok else _chunk_c_NO)
        sol.append('直線 %s 與 %s：%s → %s' % (name, refname, _chunk_c__rel_text(_chunk_c__relation(ref, e), ref, e), _chunk_c_YES if ok else _chunk_c_NO))
    w, h, pts, _o = _chunk_c__cuboid_frame(sx, sy, sz)
    s = _chunk_c__Svg(w, h, '長方體示意圖')
    _chunk_c__draw_cuboid(s, pts, highlight={ref: '#dc2626'})
    return dict(answers=answers, question=_chunk_c__compose(stem, lines), svg=s.render(), solution=sol, model={'ref': refname, 'parallel_edges': pn, 'skew_edges': sn})
_chunk_c__HYP_PAIRS = {25: ((7, 24), (15, 20)), 50: ((14, 48), (30, 40)), 65: ((16, 63), (25, 60), (33, 56), (39, 52)), 75: ((21, 72), (45, 60)), 85: ((13, 84), (36, 77)), 100: ((28, 96), (60, 80))}

def _chunk_c__b31(rng):
    hyp = rng.choice(sorted(_chunk_c__HYP_PAIRS))
    p1, p2 = rng.sample(list(_chunk_c__HYP_PAIRS[hyp]), 2)
    a, b = p1 if rng.random() < 0.5 else (p1[1], p1[0])
    c, d = p2 if rng.random() < 0.5 else (p2[1], p2[0])
    H = rng.randint(3, 12)
    area = Fraction(a * b + c * d, 2)
    vol = area * H
    stem = '直四角柱的底面為四邊形 ABCD，其中 ∠B = ∠D = 90°，AB = %d，BC = %d，CD = %d，DA = %d（單位：公分），柱高為 %d 公分（如圖）。' % (a, b, d, c, H)
    line = '求此直四角柱的體積（單位：立方公分）。請輸入數字；若不是整數，請輸入分數，例如 7/2。'
    sol = ['連接對角線 AC。AC² = %d² + %d² = %d，所以 AC = %d；另一側 AC² = %d² + %d² = %d，也得 AC = %d。' % (a, b, a * a + b * b, hyp, c, d, c * c + d * d, hyp), '底面積 = △ABC + △ACD = %d×%d÷2 + %d×%d÷2 = %s（平方公分）' % (a, b, c, d, _chunk_c__frac_str(area)), '體積 = 底面積 × 柱高 = %s × %d = %s（立方公分）' % (_chunk_c__frac_str(area), H, _chunk_c__frac_str(vol))]
    return dict(answers=[_chunk_c__frac_str(vol)], question=_chunk_c__compose(stem, [line]), svg=_chunk_c__svg_quad(a, b, c, d, hyp), solution=sol, model={'AB': a, 'BC': b, 'CD': d, 'DA': c, 'height': H, 'hypotenuse': hyp})

def _chunk_c__b32(rng):
    k = rng.choice([3, 5, 7, 9])
    h = rng.randint(3, 8)
    v = Fraction(k * k * h, 4)
    sa = Fraction(k * k, 2) + k * h
    stem = '圓柱的展開圖如圖：側面長方形的寬為 %dπ 公分、高為 %d 公分，上、下底面是兩個全等的圓。' % (k, h)
    lines = ['求此圓柱的體積（單位：立方公分），以 π 的倍數精確表示。請以 pi 代表圓周率輸入，分數用 / 表示，例如 9*pi/2。', '求此圓柱的表面積（含上、下兩底面，單位：平方公分），以 π 的倍數精確表示。輸入格式同上。']
    sol = ['底面圓周長 = 側面寬 = %dπ，所以 2πr = %dπ，半徑 r = %s 公分。' % (k, k, _chunk_c__frac_str(Fraction(k, 2))), '體積 = π × r² × 高 = π × (%s)² × %d = %s 立方公分' % (_chunk_c__frac_str(Fraction(k, 2)), h, _chunk_c__pi_txt(v)), '表面積 = 側面積 + 2 × 底面積 = %dπ × %d + 2 × π × (%s)² = %s 平方公分' % (k, h, _chunk_c__frac_str(Fraction(k, 2)), _chunk_c__pi_txt(sa))]
    unit = 260.0 / (k * math.pi)
    svg = _chunk_c__svg_cyl_net(h * unit, None, 'h=%d' % h, '寬＝%dπ' % k)
    return dict(answers=[_chunk_c__pi_ans(v), _chunk_c__pi_ans(sa)], question=_chunk_c__compose(stem, lines), svg=svg, solution=sol, model={'k': k, 'h': h, 'volume_coefficient': _chunk_c__frac_str(v), 'surface_coefficient': _chunk_c__frac_str(sa)})
_chunk_c__RATIO_PAIRS = [(l0, r0) for l0 in range(2, 9) for r0 in range(1, l0) if math.gcd(l0, r0) == 1 and 5 * r0 <= 3 * l0]

def _chunk_c__b33(rng):
    l0, r0 = rng.choice(_chunk_c__RATIO_PAIRS)
    g = rng.choice([2, 3])
    if l0 == g * r0:
        g = 5 - g
    l, r = (g * l0, g * r0)
    stem = '圓錐的展開圖如圖：側面展開為扇形，扇形半徑為 l = %d 公分，底面圓半徑為 r = %d 公分。' % (l, r)
    stem += '設扇形面積與底面圓面積的比等於 a : b（a、b 為互質的正整數）。'
    lines = ['求 a。請輸入整數。', '求 b。請輸入整數。']
    sol = ['扇形弧長 = 底面圓周長 = 2π × %d，所以扇形面積 = (1/2) × 弧長 × 半徑 = (1/2) × 2π × %d × %d = %dπ。' % (r, r, l, l * r), '底面圓面積 = π × %d² = %dπ。' % (r, r * r), '面積比 = %d : %d = l : r，化簡為 %d : %d，所以 a = %d，b = %d。' % (l * r, r * r, l0, r0, l0, r0)]
    return dict(answers=[str(l0), str(r0)], question=_chunk_c__compose(stem, lines), svg=_chunk_c__svg_cone_net(l, r), solution=sol, model={'l': l, 'r': r, 'ratio': [l0, r0]})

def _chunk_c__b34(rng):
    while True:
        L, W, H = (rng.randint(4, 12), rng.randint(4, 12), rng.randint(3, 9))
        N = L * L + W * W + 4 * H * H
        if _chunk_c__sqrt_parts(N)[1] != 1:
            break
    verts = sorted(rng.sample('ABCD', 2))
    stem = '長方體 ABCD-EFGH 的底面 ABCD 長 %d 公分、寬 %d 公分，高 %d 公分（如圖，AB 為長、BC 為寬）。O 為上底面 EFGH 的中心（兩條對角線的交點）。' % (L, W, H)
    line = '求 O%s + O%s 的長（單位：公分），以最簡根式精確表示。請以 sqrt(...) 輸入根號，例如 3*sqrt(5)。' % tuple(verts)
    sol = ['O 到底面任一頂點的水平距離為底面對角線的一半，所以 O%s = √((%d/2)² + (%d/2)² + %d²) = √(%d/4) = (1/2)×%s。' % (verts[0], L, W, H, N, '√%d' % N), 'O%s 同理也是 (1/2)×√%d。' % (verts[1], N), 'O%s + O%s = 2 × (1/2) × √%d = %s（公分）' % (verts[0], verts[1], N, _chunk_c__rad_txt(N))]
    sx, sy, sz = (80 + L * 9, 90 + W * 5, 70 + H * 10)
    w, h, pts, origin = _chunk_c__cuboid_frame(sx, sy, sz)
    s = _chunk_c__Svg(w, h, '長方體示意圖')
    _chunk_c__draw_cuboid(s, pts)
    O = _chunk_c__proj((0.5, 0.5, 1.0), (sx, sy, sz), origin)
    for v in verts:
        s.line(O, pts[v], dashed=True, color='#c2410c', width=3)
    s.circle(O, 4, fill='#c2410c', stroke='#c2410c', width=1)
    s.text(O[0] + 12, O[1] - 14, 'O', size=20, weight='bold', color='#c2410c')
    s.text((pts['A'][0] + pts['B'][0]) / 2.0, pts['A'][1] + 34, str(L), size=18, color='#1d4ed8')
    mid = ((pts['B'][0] + pts['C'][0]) / 2.0, (pts['B'][1] + pts['C'][1]) / 2.0)
    s.text(mid[0] + 22, mid[1] + 16, str(W), size=18, color='#1d4ed8')
    s.text(pts['B'][0] + 20, pts['B'][1] - 0.6 * sz, str(H), size=18, color='#1d4ed8')
    return dict(answers=[_chunk_c__rad_ans(N)], question=_chunk_c__compose(stem, [line]), svg=s.render(), solution=sol, model={'L': L, 'W': W, 'H': H, 'vertices': verts, 'radicand': N})
_chunk_c__TRIPLES = ((3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17))
_chunk_c__KINDS = ('valid', 'mismatch', 'same_side')
_chunk_c__REASONS = {'valid': '上、下底面各一個三角形，且三角形的邊長都與相鄰側面長方形的寬吻合，可以摺成三角柱', 'mismatch': '三角形接在上、下底各一端，但它的邊長與相鄰側面長方形的寬沒有對上，摺起來無法密合', 'same_side': '兩個三角形都接在同一端，另一端沒有底面，無法摺成三角柱'}

def _chunk_c__make_net(rng, label, kind):
    w = list(rng.choice(_chunk_c__TRIPLES))
    rng.shuffle(w)
    unit = 300.0 / sum(w)
    hh = max(2, int(round(rng.uniform(55, 95) / unit)))

    def tri(side, i, swap=False):
        left, right = (w[(i - 1) % 3], w[(i + 1) % 3])
        if swap:
            left, right = (right, left)
        return {'side': side, 'index': i, 'left': left, 'base': w[i], 'right': right}
    if kind == 'valid':
        i, j = (rng.randrange(3), rng.randrange(3))
        tris = [tri('top', i), tri('bottom', j)]
    elif kind == 'mismatch':
        i, j = (rng.randrange(3), rng.randrange(3))
        which = rng.choice([0, 1, 2])
        tris = [tri('top', i, swap=which in (0, 2)), tri('bottom', j, swap=which in (1, 2))]
    else:
        side = rng.choice(['top', 'bottom'])
        i, j = rng.sample(range(3), 2)
        tris = [tri(side, i), tri(side, j)]
    return {'label': label, 'widths': w, 'h': hh, 'triangles': tris, 'kind': kind}

def _chunk_c__b35(rng):
    kinds = [rng.choice(_chunk_c__KINDS) for _ in range(3)]
    while len(set(kinds)) == 1:
        kinds = [rng.choice(_chunk_c__KINDS) for _ in range(3)]
    labels = ['甲', '乙', '丙']
    nets = [_chunk_c__make_net(rng, lab, kd) for lab, kd in zip(labels, kinds)]
    order = list(_chunk_c__KINDS)
    rng.shuffle(order)
    options = [{'letter': 'ABC'[i], 'kind': order[i], 'text': _chunk_c__REASONS[order[i]]} for i in range(3)]
    letter = dict(((o['kind'], o['letter']) for o in options))
    opt_line = '；'.join(('(%s) %s' % (o['letter'], o['text']) for o in options))
    stem = '下圖是三個「三角柱展開圖」的提案：每個展開圖都有三個側面長方形排成一列（最右邊會與最左邊接合成筒狀），並各有兩個三角形底面；圖中數字的單位為公分，h 為側面長方形的高。'
    lines = ['圖%s 能否摺成三角柱？ %s' % (n['label'], _chunk_c__YN_LINE) for n in nets]
    lines += ['圖%s 的判斷理由應選哪一項？ 選項：%s' % (n['label'], opt_line) for n in nets]
    answers = [_chunk_c_YES if n['kind'] == 'valid' else _chunk_c_NO for n in nets] + [letter[n['kind']] for n in nets]
    sol = ['圖%s：%s（%s）' % (n['label'], _chunk_c_YES if n['kind'] == 'valid' else _chunk_c_NO, _chunk_c__REASONS[n['kind']]) for n in nets]
    sol.append('檢查方法：側面三個長方形的寬依序為三角形的三邊，圍成一圈時，接在某長方形上的三角形，其左、右兩邊必須分別等於左、右相鄰（首尾相接）長方形的寬，且上、下底各恰有一個。')
    return dict(answers=answers, question=_chunk_c__compose(stem, lines), svg=_chunk_c__svg_nets(nets), solution=sol, model={'nets': nets, 'options': options})
_chunk_c__BUILDERS = {25: _chunk_c__b25, 26: _chunk_c__b26, 27: _chunk_c__b27, 28: _chunk_c__b28, 29: _chunk_c__b29, 30: _chunk_c__b30, 31: _chunk_c__b31, 32: _chunk_c__b32, 33: _chunk_c__b33, 34: _chunk_c__b34, 35: _chunk_c__b35}

def _chunk_c_build(*, seed, domain_operation, constraints=None):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError('seed must be an int')
    spec = _chunk_c__SPEC_BY_OP.get(domain_operation)
    if spec is None:
        raise ValueError('unknown domain_operation: %r' % (domain_operation,))
    if constraints is not None and (not isinstance(constraints, dict)):
        raise TypeError('constraints must be None or a dict')
    rng = random.Random('%s|%s|%d' % (_chunk_c_DOMAIN_KEY, domain_operation, seed))
    data = _chunk_c__BUILDERS[spec['order']](rng)
    if len(data['answers']) != len(spec['modes']):
        raise AssertionError('answer count does not match contract fields')
    return {'domain_operation': domain_operation, 'answer': dict((('part_%d' % (i + 1), v) for i, v in enumerate(data['answers']))), 'givens': {'seed': seed, 'source_anchor_id': spec['source_anchor_id']}, 'generation_fingerprint': hashlib.sha256((domain_operation + '|' + str(seed)).encode()).hexdigest(), 'question_text': data['question'], 'svg': data['svg'], 'reference_solution': list(data['solution']), 'model': data['model']}

def _chunk_c_validate(item):
    """Rebuild from (domain_operation, givens.seed); any difference is tampering."""
    if not isinstance(item, dict):
        raise ValueError('item must be a dict')
    try:
        op, seed = (item['domain_operation'], item['givens']['seed'])
    except (KeyError, TypeError):
        raise ValueError('malformed item')
    try:
        rebuilt = _chunk_c_build(seed=seed, domain_operation=op)
    except (TypeError, ValueError):
        raise ValueError('item cannot be rebuilt')
    if item != rebuilt:
        raise ValueError('item does not match its deterministic rebuild (tampered)')
    return True

def _chunk_c__part_contract(key, mode):
    if mode == 'number':
        return {'key': key, 'mode': 'number', 'checker': 'rational_checker', 'comparison': 'numeric_equivalence'}
    if mode == 'expression':
        return {'key': key, 'mode': 'expression', 'checker': 'symbolic_expression_checker', 'comparison': 'mathematical_equivalence', 'accept_exact_pi': True, 'accept_radical': True, 'variables': ['n']}
    choices = [_chunk_c_YES, _chunk_c_NO] if mode == 'yes_no' else ['A', 'B', 'C']
    return {'key': key, 'mode': mode, 'checker': 'text_short_checker', 'comparison': 'normalized_string', 'input_mode': 'select', 'choices': choices}

def _chunk_c_adapt(item):
    _chunk_c_validate(item)
    spec = _chunk_c__SPEC_BY_OP[item['domain_operation']]
    answer = dict(item['answer'])
    parts = [_chunk_c__part_contract('part_%d' % (i + 1), m) for i, m in enumerate(spec['modes'])]
    return {'question_text': item['question_text'], 'question': item['question_text'], 'correct_answer': dict(answer), 'answer': answer, 'answer_type': 'multi_part', 'presentation_mode': 'multiple_inputs', 'component_id': spec['source_anchor_id'], 'problem_type_id': spec['operation'], 'source_kind': spec['source_kind'], 'stage': spec['stage'], 'skill_id': spec['skill_id'], 'assessment_position': spec['assessment_position'], 'variation_available': True, 'handwriting_allowed': True, 'answer_contract': {'answer_type': 'multi_part', 'checker': 'multi_part_answer_checker', 'parts': parts}, 'reference_solution': list(item['reference_solution']), 'svg': item['svg']}

def _chunk_c_generate(order, seed):
    spec = _chunk_c__SPEC_BY_ORDER.get(order)
    if spec is None:
        raise ValueError('unknown order: %r' % (order,))
    return _chunk_c_adapt(_chunk_c_build(seed=seed, domain_operation=spec['operation']))
DOMAIN_KEY='junior_high.kangxuan_3down_31_solids'
SCOPE=('junior_high', '數學3下', '3 生活中的立體圖形', '3-1 空間中的線、平面與形體')
FORMAL={'junior_kx_3down_31_src03': {'order': 3, 'operation': 'junior_kx_3down_31_src03', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_003_003', 'skill_id': 'jh_數學3下_SpatialVerticalParallelAndSkewRelationships', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_31_src04': {'order': 4, 'operation': 'junior_kx_3down_31_src04', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_004_004', 'skill_id': 'jh_數學3下_SpatialVerticalParallelAndSkewRelationships', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_31_src05': {'order': 5, 'operation': 'junior_kx_3down_31_src05', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_005_005', 'skill_id': 'jh_數學3下_SpatialVerticalParallelAndSkewRelationships', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_31_src06': {'order': 6, 'operation': 'junior_kx_3down_31_src06', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_006_006', 'skill_id': 'jh_數學3下_SpatialVerticalParallelAndSkewRelationships', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C_D', 'A_B_C_D']}, 'junior_kx_3down_31_src07': {'order': 7, 'operation': 'junior_kx_3down_31_src07', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_007_007', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'number', 'number', 'number', 'number', 'expression', 'expression', 'expression']}, 'junior_kx_3down_31_src08': {'order': 8, 'operation': 'junior_kx_3down_31_src08', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_008_008', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no']}, 'junior_kx_3down_31_src09': {'order': 9, 'operation': 'junior_kx_3down_31_src09', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_example_001_009', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_31_src10': {'order': 10, 'operation': 'junior_kx_3down_31_src10', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_009_010', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_31_src11': {'order': 11, 'operation': 'junior_kx_3down_31_src11', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_example_002_011', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression', 'expression']}, 'junior_kx_3down_31_src12': {'order': 12, 'operation': 'junior_kx_3down_31_src12', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_010_012', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression', 'expression']}, 'junior_kx_3down_31_src13': {'order': 13, 'operation': 'junior_kx_3down_31_src13', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_011_013', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no', 'yes_no', 'yes_no', 'yes_no']}, 'junior_kx_3down_31_src14': {'order': 14, 'operation': 'junior_kx_3down_31_src14', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_example_003_014', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression', 'expression']}, 'junior_kx_3down_31_src15': {'order': 15, 'operation': 'junior_kx_3down_31_src15', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_012_015', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression', 'expression']}, 'junior_kx_3down_31_src16': {'order': 16, 'operation': 'junior_kx_3down_31_src16', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_example_004_016', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression', 'expression']}, 'junior_kx_3down_31_src17': {'order': 17, 'operation': 'junior_kx_3down_31_src17', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_013_017', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression', 'expression']}, 'junior_kx_3down_31_src18': {'order': 18, 'operation': 'junior_kx_3down_31_src18', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_014_018', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'number', 'number', 'number', 'number', 'expression', 'expression', 'expression']}, 'junior_kx_3down_31_src19': {'order': 19, 'operation': 'junior_kx_3down_31_src19', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_015_019', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_31_src20': {'order': 20, 'operation': 'junior_kx_3down_31_src20', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_example_005_020', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, 'junior_kx_3down_31_src21': {'order': 21, 'operation': 'junior_kx_3down_31_src21', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_016_021', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression']}, 'junior_kx_3down_31_src22': {'order': 22, 'operation': 'junior_kx_3down_31_src22', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_example_006_022', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, 'junior_kx_3down_31_src23': {'order': 23, 'operation': 'junior_kx_3down_31_src23', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_017_023', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, 'junior_kx_3down_31_src24': {'order': 24, 'operation': 'junior_kx_3down_31_src24', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_example_007_024', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression']}, 'junior_kx_3down_31_src25': {'order': 25, 'operation': 'junior_kx_3down_31_src25', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_018_025', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression']}, 'junior_kx_3down_31_src26': {'order': 26, 'operation': 'junior_kx_3down_31_src26', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_019_026', 'skill_id': 'jh_數學3下_SpatialVerticalParallelAndSkewRelationships', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_31_src27': {'order': 27, 'operation': 'junior_kx_3down_31_src27', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_020_027', 'skill_id': 'jh_數學3下_SpatialVerticalParallelAndSkewRelationships', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_31_src28': {'order': 28, 'operation': 'junior_kx_3down_31_src28', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_021_028', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_31_src29': {'order': 29, 'operation': 'junior_kx_3down_31_src29', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_in_class_practice_022_029', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_31_src30': {'order': 30, 'operation': 'junior_kx_3down_31_src30', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_exercise_001_030', 'skill_id': 'jh_數學3下_SpatialVerticalParallelAndSkewRelationships', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ['yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no']}, 'junior_kx_3down_31_src31': {'order': 31, 'operation': 'junior_kx_3down_31_src31', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_exercise_002_031', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ['number']}, 'junior_kx_3down_31_src32': {'order': 32, 'operation': 'junior_kx_3down_31_src32', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_exercise_003_032', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ['expression', 'expression']}, 'junior_kx_3down_31_src33': {'order': 33, 'operation': 'junior_kx_3down_31_src33', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_exercise_004_033', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_31_src34': {'order': 34, 'operation': 'junior_kx_3down_31_src34', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_exercise_005_034', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ['expression']}, 'junior_kx_3down_31_src35': {'order': 35, 'operation': 'junior_kx_3down_31_src35', 'source_anchor_id': 'junior_high_math_jh_3_down_3-1_exercise_006_035', 'skill_id': 'jh_數學3下_SolidFigures', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ['yes_no', 'yes_no', 'yes_no', 'A_B_C', 'A_B_C', 'A_B_C']}}

def _raw_generate(order,seed):
    if 3<=order<=13:return _chunk_a_generate(order,seed)
    if 14<=order<=24:return _chunk_b_generate(order,seed)
    if 25<=order<=35:return _chunk_c_generate(order,seed)
    raise ValueError("unknown order")

def _safe_solid_svg(raw):
    # Lower recognized local dimension arrows to explicit SVG polygons. The existing
    # platform validator stays strict: no defs/markers/url references reach it.
    from xml.etree import ElementTree as ET
    from math import hypot
    ns="{http://www.w3.org/2000/svg}"; root=ET.fromstring(raw)
    ET.register_namespace("",ns[1:-1])
    if root.tag!=ns+"svg":raise ValueError("invalid SVG root")
    markers={}
    for parent in list(root.iter()):
        for node in list(parent):
            if node.tag!=ns+"defs":continue
            for marker in node:
                if marker.tag!=ns+"marker" or not marker.get("id") or any(e.tag!=ns+"path" for e in marker):raise ValueError("unapproved definitions")
                if len(marker)!=1:raise ValueError("unapproved marker")
                if marker[0].get("d")!="M0,0 L10,5 L0,10 z" or marker.get("orient")!="auto-start-reverse":raise ValueError("unapproved marker geometry")
                markers[marker.get("id")]=marker[0].get("fill","#333")
            parent.remove(node)
    for parent in list(root.iter()):
        for node in list(parent):
            attrs=[(a,node.get(a)) for a in ("marker-start","marker-end") if node.get(a)]
            if not attrs:continue
            if node.tag!=ns+"line":raise ValueError("only line dimension markers")
            x1,y1,x2,y2=[float(node.get(k)) for k in ("x1","y1","x2","y2")]
            dx,dy=x2-x1,y2-y1;mag=hypot(dx,dy)
            if not mag:raise ValueError("zero-length dimension")
            dx,dy=dx/mag,dy/mag
            for a,v in attrs:
                if not v.startswith("url(#") or not v.endswith(")") or v[5:-1] not in markers:raise ValueError("unknown marker")
                color=markers[v[5:-1]]; node.attrib.pop(a)
                x,y,ux,uy=(x1,y1,-dx,-dy) if a=="marker-start" else (x2,y2,dx,dy)
                size=7.0
                pts=[(x,y),(x-size*ux+3.5*uy,y-size*uy-3.5*ux),(x-size*ux-3.5*uy,y-size*uy+3.5*ux)]
                ET.SubElement(parent,ns+"polygon",{"points":" ".join(f"{i:.2f},{j:.2f}" for i,j in pts),"fill":color})
    return ET.tostring(root,encoding="unicode")
# Host integration: metadata derived from exact abstract contract, no raw source.
import json as _host_json
import re as _host_re
import base64 as _host_b64
import hashlib as _host_sha
import random as _host_random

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
    raw=_raw_generate(order,seed)
    if (raw["component_id"],raw["skill_id"],raw["problem_type_id"])!=(anchor(order),skill_for(order),row["operation"]):raise ValueError("source_binding_mismatch")
    stem=_host_tex(raw["question_text"])
    raw_parts=raw["answer_contract"]["parts"]
    if len(raw_parts)!=len(row["modes"]):raise ValueError("part_count_mismatch")
    parts=[]
    labels={int(m.group(1)):m.group(2).strip() for m in _host_re.finditer(r"(?m)^\s*[（(](\d+)[)）]\s*([^\n]+)",stem)}
    for idx,(part,mode) in enumerate(zip(raw_parts,row["modes"]),1):
        key="part_"+str(idx)
        if part.get("key")!=key:raise ValueError("part_key_mismatch")
        label=_host_tex(part.get("label") or part.get("prompt") or labels.get(idx) or "作答")
        part=dict(part,key=key,label=label,mode=mode)
        part.pop("correct_answer",None);part.pop("expected_answer",None)
        if mode in ("A_B_C","A_B_C_D","yes_no"):
            part["choices"]={"A_B_C":["A","B","C"],"A_B_C_D":["A","B","C","D"],"yes_no":["是","否"]}[mode]
            part.update(input_type="select",checker="text_short_checker",equivalence_type="normalized_string")
        elif mode=="expression":
            part.update(input_type="text",checker="expression_equivalence_checker",equivalence_type="expression_equivalence")
        else:
            part.update(input_type="number",checker="rational_checker",equivalence_type="numeric_equivalence")
        parts.append(part)
    answer=dict(raw["answer"])
    if set(answer)!={p["key"] for p in parts}:raise ValueError("answer_keys")
    sol=raw.get("reference_solution") or []
    if isinstance(sol,str):sol=[sol]
    payload=dict(question=stem,question_text=stem,domain_key=DOMAIN_KEY,source_kind=row["stage"],stage=row["stage"],assessment_position=row["assessment_position"],source_order=order,grading=row["grading"],reference_visibility="after_grade",input_mapping={p["key"]:p["label"] for p in parts},visual_spec=None,correct_answer=answer,answer=answer,component_id=anchor(order),problem_type_id=row["operation"],skill_id=skill_for(order),answer_type="multi_part",presentation_mode="multiple_inputs",variation_available=True,handwriting_allowed=True,answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",grading=row["grading"],presentation_mode="multiple_inputs",parts=parts),reference_solution=[_host_tex(t) if isinstance(t,str) else t for t in sol])
    fig=[]
    for item in raw.get("figures") or []:
        if not isinstance(item,dict):raise ValueError("unsupported figure")
        svg=item.get("svg")
        if not svg:
            uri=item.get("image_base64")
            if uri and uri.startswith("data:image/svg+xml;base64,"):svg=_host_b64.b64decode(uri.split(",",1)[1],validate=True).decode("utf8")
        if svg:
            # Retain the actual labels of separately generated figure choices/groups.
            # The combined image must show A/B/C or first/second group, not just repeat unlabeled diagrams.
            heading=item.get("title") or item.get("label") or ""
            if heading and (len(raw.get("figures") or [])>1 or item.get("label")):
                from xml.sax.saxutils import escape
                from xml.etree import ElementTree as ET
                r=ET.fromstring(svg); x,y,w,h=map(float,r.attrib["viewBox"].split())
                heading_svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} 40" width="{w:g}" height="40"><text x="{w/2:g}" y="28" text-anchor="middle" font-size="16" font-weight="bold">{escape(str(heading))}</text></svg>'
                fig.append({"svg":heading_svg})
            fig.append({"svg":svg})
    if not fig:fig=[{"svg":v} for v in raw.get("svgs") or [] if v]
    if not fig and isinstance(raw.get("svg"),str) and raw["svg"].lstrip().startswith("<svg"):fig=[{"svg":raw["svg"]}]
    if not fig:
        visual=raw.get("visual") or {}
        uri=visual.get("image_base64") or visual.get("data_url") or raw.get("image_base64")
        if uri and uri.startswith("data:image/svg+xml;base64,"):fig=[{"svg":_host_b64.b64decode(uri.split(",",1)[1],validate=True).decode("utf8")}]
    if order in (7,18):
        from xml.sax.saxutils import escape
        # Source count table, with blank cell positions and no answer values.
        ns=[]
        for m in _host_re.finditer(r"底面為 (\d+) 邊形",stem):
            n=int(m.group(1))
            if n not in ns:ns.append(n)
        if len(ns)!=3:raise ValueError("count table data")
        if order==7:
            cell_rows=[["底面",*[str(n)+" 邊形" for n in ns],"n 邊形"],["頂點數","(1)","(2)","(3)","(10)"],["面數","(4)","(5)","(6)","(11)"],["邊數","(7)","(8)","(9)","(12)"]]
            stem="\n".join(x for x in stem.splitlines() if not x.startswith("｜"))
            payload["question_text"]=payload["question"]=stem
        else:
            cell_rows=[["底面",*[str(n)+" 邊形" for n in ns],"n 邊形"],["頂點數","(1)","(4)","(7)","(10)"],["面數","(2)","(5)","(8)","(11)"],["邊數","(3)","(6)","(9)","(12)"]]
        widths=[84,74,74,74,74]; y=0; cells=[]
        for i,row in enumerate(cell_rows):
            x=0
            for j,label in enumerate(row):
                width=widths[j]
                cells.append(f'<rect x="{x}" y="{y}" width="{width}" height="38" fill="{("#e2e8f0" if i==0 or j==0 else "#fff")}" stroke="#64748b"/>')
                cells.append(f'<text x="{x+width/2}" y="{y+25}" text-anchor="middle" font-size="15">{escape(label)}</text>')
                x+=width
            y+=38
        table_svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 152" width="380" height="152">'+"".join(cells)+'</svg>'
        fig.insert(0,{"svg":table_svg})
    if fig:
        from core.junior_generated_visual import data_url
        payload["image_base64"]=data_url([{"svg":_safe_solid_svg(f["svg"])} for f in fig])
        payload["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True,"alt":"本題原創示意圖","choice_panels":order in (7,8,13,18,35) or any(p["mode"] in ("A_B_C","A_B_C_D") for p in parts)}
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
