"""numberline_grader.py — 一元一次不等式「數線作答」本機筆跡判分器

只用 Python 標準函式庫 + Pillow（不需 numpy、不連網、不存任何資料）。

使用方式（最短）：

    from numberline_grader import NumberLineSpec, grade
    spec = NumberLineSpec.for_viewport(390, 844, vmin=-5, vmax=5)   # 手機
    result = grade("x >= 3", spec=spec, strokes=[[(x, y), ...], ...])
    # 或 grade("x >= 3", spec=spec, image=student_png, template=blank_png)
    print(result.correct, result.score, [f.message for f in result.feedback])

輸入契約（給前端 / App 的約定）：
  * 座標一律用「數線畫布」的像素（CSS px × spec.scale），原點在左上角。
  * 圖片模式：image 是學生作答後的畫布截圖；template 是同尺寸的空白數線
    （可用 render_template(spec) 產生）。兩者相減後剩下的就是筆跡。
    若前端能單獨輸出「筆跡圖層」（白底或透明底），template 可省略。
  * 筆跡顏色必須和數線本身的顏色不同（例如數線黑、筆跡藍），
    否則畫在數線上的射線會被當成數線而消失。
  * 端點圓圈要畫在數線上（圓心在數線附近），射線可畫在數線上或數線上方
    （課本「先畫圈、往上折、再水平畫箭頭」的畫法也支援）。
"""
from __future__ import annotations

import math
import random
import re
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Iterable, Sequence

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

INF = float("inf")

__all__ = [
    "INF", "Interval", "parse_inequality", "NumberLineSpec", "GraderConfig",
    "Marker", "Piece", "Feedback", "GradeResult", "grade",
    "ink_mask_from_image", "ink_mask_from_strokes", "render_template",
    "plan_from_intervals", "simulate_strokes", "render_answer_image",
    "PHONE", "TABLET",
]

PHONE = (390, 844)
TABLET = (1024, 768)


# ---------------------------------------------------------------------------
# 1. 解集合（標準答案）
# ---------------------------------------------------------------------------

def _num(v) -> Fraction | float:
    if isinstance(v, float) and math.isinf(v):
        return v
    if isinstance(v, Fraction):
        return v
    if isinstance(v, int):
        return Fraction(v)
    return Fraction(str(v).replace("−", "-").replace(" ", ""))


def fmt_num(v) -> str:
    if v == INF:
        return "∞"
    if v == -INF:
        return "-∞"
    v = _num(v)
    if v.denominator == 1:
        return str(v.numerator)
    if v.denominator in (2, 4, 5, 8, 10, 20, 25):  # 有限小數用小數顯示
        return f"{float(v):g}"
    return f"{v.numerator}/{v.denominator}"


@dataclass(frozen=True)
class Interval:
    """一段解集合。lo 可為 -INF、hi 可為 INF；*_closed 表示是否包含端點。"""
    lo: Fraction | float
    hi: Fraction | float
    lo_closed: bool = False
    hi_closed: bool = False

    def __post_init__(self):
        object.__setattr__(self, "lo", _num(self.lo))
        object.__setattr__(self, "hi", _num(self.hi))
        if not self.lo < self.hi:
            raise ValueError(f"區間不合法：{self.lo} 必須小於 {self.hi}")
        if self.lo == -INF and self.lo_closed or self.hi == INF and self.hi_closed:
            raise ValueError("無限端不能是閉的")

    @property
    def finite_endpoints(self):
        out = []
        if self.lo != -INF:
            out.append((self.lo, self.lo_closed, "lo"))
        if self.hi != INF:
            out.append((self.hi, self.hi_closed, "hi"))
        return out

    def __str__(self):
        le = "≤" if self.lo_closed else "<"
        he = "≤" if self.hi_closed else "<"
        if self.lo == -INF and self.hi == INF:
            return "所有實數"
        if self.lo == -INF:
            return f"x {he} {fmt_num(self.hi)}"
        if self.hi == INF:
            return f"x {'≥' if self.lo_closed else '>'} {fmt_num(self.lo)}"
        return f"{fmt_num(self.lo)} {le} x {he} {fmt_num(self.hi)}"


_OP_NORMAL = [("<=", "≤"), ("=<", "≤"), ("≦", "≤"), (">=", "≥"), ("=>", "≥"), ("≧", "≥")]
_NUM_RE = r"[-−]?\s*\d+(?:\.\d+)?(?:\s*/\s*\d+)?"
_INEQ_RE = re.compile(
    rf"^\s*(?:(?P<a>{_NUM_RE})\s*(?P<op1>[<>≤≥])\s*)?(?P<var>[A-Za-z])"
    rf"\s*(?:(?P<op2>[<>≤≥])\s*(?P<b>{_NUM_RE}))?\s*$"
)


def parse_inequality(text: str) -> list[Interval]:
    """把 "x>=3"、"-2<x≤5/3"、"x < -1.5"、"3 > x" 轉成 [Interval]。"""
    s = text
    for a, b in _OP_NORMAL:
        s = s.replace(a, b)
    m = _INEQ_RE.match(s)
    if not m or (m.group("op1") is None and m.group("op2") is None):
        raise ValueError(f"看不懂的不等式：{text!r}")
    lo, hi, lo_c, hi_c = -INF, INF, False, False

    def set_lo(v, closed):
        nonlocal lo, lo_c
        if lo != -INF:
            raise ValueError(f"有兩個下界：{text!r}")
        lo, lo_c = v, closed

    def set_hi(v, closed):
        nonlocal hi, hi_c
        if hi != INF:
            raise ValueError(f"有兩個上界：{text!r}")
        hi, hi_c = v, closed

    if m.group("op1"):  # a op x
        a, op = _num(m.group("a")), m.group("op1")
        if op in "<≤":
            set_lo(a, op == "≤")
        else:
            set_hi(a, op == "≥")
    if m.group("op2"):  # x op b
        b, op = _num(m.group("b")), m.group("op2")
        if op in "<≤":
            set_hi(b, op == "≤")
        else:
            set_lo(b, op == "≥")
    return [Interval(lo, hi, lo_c, hi_c)]


# ---------------------------------------------------------------------------
# 2. 數線版面
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class NumberLineSpec:
    width: int
    height: int
    axis_y: float
    x0: float                 # vmin 所在像素
    x1: float                 # vmax 所在像素
    vmin: float = -5
    vmax: float = 5
    tick_step: float = 1
    pen_width: float = 4      # App 筆刷寬（像素）
    band_up: float = 80       # 數線上方多高以內的筆跡算作答
    r_min: float = 4          # 端點圓圈半徑下限
    r_max: float = 20         # 端點圓圈半徑上限
    scale: float = 1.0        # 裝置像素比（DPR）；tolerance 會跟著放大

    @classmethod
    def for_viewport(cls, vw: int, vh: int, vmin=-5, vmax=5, tick_step=1, dpr=1.0):
        """依視窗尺寸產生建議版面：手機 390×844、平板 1024×768 都適用。"""
        if vw < 600:   # 手機直式：畫布寬=螢幕寬
            w, h, margin, axis_y, band, rmax = vw, 170, 28, 110, 80, 20
        else:          # 平板
            w, h, margin, axis_y, band, rmax = vw, 240, 64, 150, 110, 26
        base = cls(w, h, axis_y, margin, w - margin, vmin, vmax, tick_step,
                   4, band, 4, rmax, 1.0)
        return base.scaled(dpr) if dpr != 1 else base

    def scaled(self, k: float) -> "NumberLineSpec":
        return NumberLineSpec(round(self.width * k), round(self.height * k), self.axis_y * k,
                              self.x0 * k, self.x1 * k, self.vmin, self.vmax, self.tick_step,
                              self.pen_width * k, self.band_up * k, self.r_min * k,
                              self.r_max * k, self.scale * k)

    @property
    def axis_len(self) -> float:
        return self.x1 - self.x0

    @property
    def px_per_unit(self) -> float:
        return self.axis_len / (self.vmax - self.vmin)

    def v2x(self, v) -> float:
        if v == -INF:
            return self.x0
        if v == INF:
            return self.x1
        return self.x0 + (float(v) - self.vmin) * self.px_per_unit

    def x2v(self, x: float) -> float:
        return self.vmin + (x - self.x0) / self.px_per_unit


@dataclass
class GraderConfig:
    pos_tol_units: float = 0.3     # 端點容許誤差（以 tick_step 為單位）
    pos_tol_min_px: float = 6      # CSS px，會乘上 spec.scale
    pos_tol_max_px: float = 18
    snap_step: float | None = None # 學生落點顯示/比對用的格點；預設 tick_step/2
    open_min_hole: float = 0.30    # 圈內「被包住的空白」佔預期內圈面積 ≥ 此值 → 空心
    closed_max_hole: float = 0.08  # 空白 ≤ 此值且內部墨水密度高 → 實心
    closed_min_density: float = 0.60
    open_max_density: float = 0.35 # 沒包住空白（圈沒畫封閉）但內部幾乎沒墨水 → 仍算空心
    edge_tol_frac: float = 0.07    # 射線末端距數線盡頭多少比例內算「畫到底」
    min_ray_frac: float = 0.25     # 沒畫到底但長度超過此比例 → 只給警告
    strict_edge: bool = False      # True：沒畫到底就算錯
    gap_tol_px: float = 8          # 筆跡斷開多少以內視為同一條
    min_run_px: float = 8          # 短於此長度的筆跡當雜訊
    attach_tol_px: float = 10      # 線頭距圓圈多近算接上
    min_resolvable_px: float = 10  # 正確端點與其他候選值的距離若小於此值 → 版面警告
    ink_threshold: int = 80        # 圖片模式：與底圖色差大於此值才算筆跡
    auto_distractors: bool = True  # 自動加入 -a、1/a 等常見錯誤值以便給回饋


# ---------------------------------------------------------------------------
# 3. 筆跡 → 二值遮罩
# ---------------------------------------------------------------------------

def _max_channel_diff(a: Image.Image, b: Image.Image) -> Image.Image:
    d = ImageChops.difference(a, b)
    r, g, bl = d.split()
    return ImageChops.lighter(ImageChops.lighter(r, g), bl)


def ink_mask_from_image(img: Image.Image, template: Image.Image | None = None,
                        threshold: int = 80, denoise: bool = True) -> Image.Image:
    """回傳 L 模式遮罩（255=筆跡）。"""
    if img.mode in ("RGBA", "LA", "P"):
        bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
        img = Image.alpha_composite(bg, img.convert("RGBA"))
    img = img.convert("RGB")
    if template is None:
        template = Image.new("RGB", img.size, (255, 255, 255))
    else:
        if template.size != img.size:
            raise ValueError(f"底圖尺寸 {template.size} 與作答圖 {img.size} 不同")
        template = template.convert("RGB")
    mask = _max_channel_diff(img, template).point(lambda v: 255 if v > threshold else 0)
    if denoise:
        mask = mask.filter(ImageFilter.MedianFilter(3))
    return mask


def ink_mask_from_strokes(strokes: Sequence[Sequence[tuple[float, float]]],
                          size: tuple[int, int], pen_width: float) -> Image.Image:
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    w = max(1, round(pen_width))
    rad = pen_width / 2
    for s in strokes:
        pts = [(float(x), float(y)) for x, y in s]
        if not pts:
            continue
        if len(pts) > 1:
            d.line(pts, fill=255, width=w, joint="curve")
        for x, y in (pts[0], pts[-1]) if len(pts) > 1 else pts:
            d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=255)
    return m


# ---------------------------------------------------------------------------
# 4. 偵測：端點圓圈、線段/射線
# ---------------------------------------------------------------------------

@dataclass
class Marker:
    cx: float
    cy: float
    R: float          # 外緣半徑（含筆寬）
    hole: float       # 被包住的空白 / 預期內圈面積
    density: float    # 圈內下半部的墨水密度 0~1
    kind: str         # 'open' | 'closed' | 'ambiguous'
    value: float      # 由像素換算的數值

    @property
    def closed(self):
        return self.kind == "closed"


@dataclass
class Piece:
    xa: float
    xb: float
    left: tuple       # ('marker', i) | ('inf',) | ('dangling',)
    right: tuple


def _runs(flags: list[bool], gap: int, min_len: int) -> list[tuple[int, int]]:
    runs, start, last = [], None, None
    for i, f in enumerate(flags):
        if f:
            if start is None:
                start = i
            elif i - last - 1 > gap:
                runs.append((start, last))
                start = i
            last = i
    if start is not None:
        runs.append((start, last))
    return [(a, b) for a, b in runs if b - a + 1 >= min_len]


def detect_markers(mask: Image.Image, spec: NumberLineSpec, cfg: GraderConfig) -> list[Marker]:
    """找畫在數線上的圓圈：圓圈一定會有一部分在數線「下方」，射線則不會。"""
    W, H = mask.size
    px = mask.load()
    pen = spec.pen_width
    ay = spec.axis_y
    y_start = int(math.ceil(ay + pen + 2 * spec.scale))
    y_end = min(H - 1, int(ay + spec.r_max + pen + 4 * spec.scale))
    below = [any(px[x, y] for y in range(y_start, y_end + 1)) for x in range(W)]
    out = []
    for a, b in _runs(below, gap=max(2, round(pen / 2)), min_len=3):
        width = b - a + 1
        if width > 2.6 * (spec.r_max + pen):      # 太長：是畫歪到數線下方的線，不是圓
            continue
        yb = max(y for x in range(a, b + 1) for y in range(y_start, y_end + 1) if px[x, y])
        R = max(yb - ay + 0.5, width / 2)
        if R - pen / 2 < spec.r_min * 0.6:
            continue
        if width < 0.9 * (yb - ay):   # 窄而深：箭頭尖或往下的一撇，不是圓
            continue
        cx = (a + b) / 2
        hole = _hole_ratio(mask, cx, ay, R, pen)
        density = _fill_ratio(px, W, H, cx, ay, R, pen, spec)
        if hole >= cfg.open_min_hole:
            kind = "open"
        elif hole <= cfg.closed_max_hole and density >= cfg.closed_min_density:
            kind = "closed"
        elif hole <= cfg.closed_max_hole and density <= cfg.open_max_density:
            kind = "open"
        else:
            kind = "ambiguous"
        out.append(Marker(cx, ay, R, hole, density, kind, spec.x2v(cx)))
    return out


def _hole_ratio(mask: Image.Image, cx, cy, R, pen) -> float:
    """空心圈的特徵：圈內有一塊被墨水包住、和外面不相通的空白。
    先把筆跡加粗 (MaxFilter) 補上小缺口，再從視窗邊緣灌水，灌不到的空白就是「洞」。"""
    pad = int(pen + 4)
    box = (int(cx - R - pad), int(cy - R - pad), int(cx + R + pad) + 1, int(cy + R + pad) + 1)
    ksz = max(3, int(round(pen)) | 1)
    win = mask.crop(box).filter(ImageFilter.MaxFilter(ksz))
    w, h = win.size
    p = win.load()
    seen = bytearray(w * h)
    stack = [(x, y) for x in range(w) for y in (0, h - 1)] + \
            [(x, y) for y in range(h) for x in (0, w - 1)]
    while stack:
        x, y = stack.pop()
        if x < 0 or y < 0 or x >= w or y >= h or seen[y * w + x] or p[x, y]:
            continue
        seen[y * w + x] = 1
        stack += ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
    ox, oy = cx - box[0], cy - box[1]
    hole = sum(1 for y in range(h) for x in range(w)
               if not p[x, y] and not seen[y * w + x] and (x - ox) ** 2 + (y - oy) ** 2 <= R * R)
    expect = math.pi * max(1.0, R - pen - ksz // 2) ** 2
    return hole / expect


def _fill_ratio(px, W, H, cx, cy, R, pen, spec) -> float:
    """量圓圈內部（避開數線那一條帶與圓周）有多少是墨水。只看下半圓，
    因為學生常從圓心往上或沿數線畫線，會污染上半部與中線。"""
    axis_excl = pen / 2 + 2 * spec.scale
    ri = R - 0.9 * pen
    samples = ink = 0
    if ri > axis_excl + 1:
        for y in range(int(cy + axis_excl) + 1, int(cy + ri) + 1):
            dy = y - cy
            half = math.sqrt(max(0.0, ri * ri - dy * dy))
            for x in range(int(cx - half), int(cx + half) + 1):
                if 0 <= x < W and 0 <= y < H:
                    samples += 1
                    ink += px[x, y] > 0
    if samples < 8:  # 圓太小：退而求其次，看半徑一半的整個圓盤
        rr = max(2.0, R * 0.5)
        samples = ink = 0
        for y in range(int(cy - rr), int(cy + rr) + 1):
            for x in range(int(cx - rr), int(cx + rr) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= rr * rr and 0 <= x < W and 0 <= y < H:
                    samples += 1
                    ink += px[x, y] > 0
    return ink / samples if samples else 0.0


def detect_pieces(mask: Image.Image, spec: NumberLineSpec, cfg: GraderConfig,
                  markers: list[Marker]) -> list[Piece]:
    W, H = mask.size
    px = mask.load()
    k = spec.scale
    pen = spec.pen_width
    y_lo = max(0, int(spec.axis_y - spec.band_up))
    y_hi = min(H - 1, int(spec.axis_y + pen + 2 * k))
    disks = [(m.cx, m.cy, (m.R + pen) ** 2) for m in markers]
    covered = []
    for x in range(W):
        hit = False
        near = [(cx, cy, r2) for cx, cy, r2 in disks if (x - cx) ** 2 <= r2]
        for y in range(y_lo, y_hi + 1):
            if px[x, y] and not any((x - cx) ** 2 + (y - cy) ** 2 <= r2 for cx, cy, r2 in near):
                hit = True
                break
        covered.append(hit)
    edge_tol = cfg.edge_tol_frac * spec.axis_len
    attach = cfg.attach_tol_px * k + pen
    pieces = []
    for a, b in _runs(covered, gap=round(cfg.gap_tol_px * k), min_len=round(cfg.min_run_px * k)):
        def end(xe, side):
            best, bd = None, None
            for i, m in enumerate(markers):
                d = abs(xe - m.cx)
                on_correct_side = (m.cx <= xe + attach) if side == "L" else (m.cx >= xe - attach)
                if d <= m.R + attach and on_correct_side and (bd is None or d < bd):
                    best, bd = i, d
            if best is not None:
                return ("marker", best)
            if side == "L" and xe <= spec.x0 + edge_tol or side == "R" and xe >= spec.x1 - edge_tol:
                return ("inf",)
            return ("dangling",)
        pieces.append(Piece(a, b, end(a, "L"), end(b, "R")))
    return pieces


# ---------------------------------------------------------------------------
# 5. 判分
# ---------------------------------------------------------------------------

MESSAGES = {
    "NO_INK": "沒有偵測到作答筆跡。",
    "ENDPOINT_POSITION": "端點位置不對：應該在 {exp}，你畫在約 {got}。",
    "ENDPOINT_SIGN_FLIP": "端點應該在 {exp}，你畫在 {got}：正負號弄反了，檢查移項或除以負數的步驟。",
    "ENDPOINT_RECIPROCAL": "端點應該在 {exp}，你畫在 {got}：分子分母好像顛倒了。",
    "ENDPOINT_CUSTOM": "端點應該在 {exp}，你畫在 {got}（{label}）。",
    "OPEN_SHOULD_BE_CLOSED": "{exp} 要畫實心點：有「等於」（≤、≥）時包含端點。",
    "CLOSED_SHOULD_BE_OPEN": "{exp} 要畫空心圈：只有 < 或 > 時不包含端點。",
    "CIRCLE_AMBIGUOUS": "{exp} 的圓圈看不出是空心還是實心，請畫清楚（空心只描外圈，實心要塗滿）。",
    "DIRECTION_REVERSED": "方向畫反了：{exp_set} 的解在 {exp} 的{side}邊。",
    "NEG_DIVISION_TIP": "提醒：兩邊同乘或同除以負數時，不等號方向要改變。",
    "OUTWARD_RAYS_FOR_SEGMENT": "{exp_set} 是 {a} 和 {b} 之間的一段，不是往兩邊的兩條射線。",
    "MISSING_MARKER": "{exp} 這個端點要畫圓圈（空心或實心），線不能直接停住或穿過去。",
    "MISSING_RAY": "只畫了端點，還要畫出往{side}的射線（畫到數線盡頭並加箭頭）。",
    "MISSING_SEGMENT": "只畫了端點，還要把 {a} 到 {b} 中間連起來。",
    "SHOULD_BE_RAY": "{exp_set} 的{side}邊沒有界線，要畫到數線盡頭，不要多畫端點。",
    "RAY_SHORT": "射線沒有畫到數線盡頭，建議畫到底並加上箭頭。",
    "RAY_NOT_TO_EDGE": "線停在約 {got} 就斷了，{exp_set} 要一路畫到數線盡頭。",
    "BOTH_SIDES": "端點兩邊都畫了線，但解只在其中一邊。",
    "EXTRA_MARK": "多畫了不屬於答案的記號（約在 {got}）。",
    "NOTHING_MATCHES": "看不出符合 {exp_set} 的作答，請重新畫。",
    "ENDPOINT_TOO_CLOSE": "版面警告：端點 {exp} 與 {other} 在畫面上只差 {gap:.0f} 像素，學生很難畫準，建議放大數線或改用點選。",
}


@dataclass
class Feedback:
    code: str
    message: str
    severity: str = "error"   # 'error' | 'warning' | 'info'


@dataclass
class GradeResult:
    correct: bool
    score: int
    feedback: list[Feedback]
    student_reading: str
    markers: list[Marker] = field(default_factory=list)
    pieces: list[Piece] = field(default_factory=list)

    @property
    def codes(self) -> list[str]:
        return [f.code for f in self.feedback]

    @property
    def error_codes(self) -> list[str]:
        return [f.code for f in self.feedback if f.severity == "error"]


class _Grader:
    def __init__(self, expected, spec, cfg, distractors, hint_neg):
        self.spec, self.cfg = spec, cfg
        if isinstance(expected, str):
            expected = parse_inequality(expected)
        elif isinstance(expected, Interval):
            expected = [expected]
        self.expected = list(expected)
        self.hint_neg = hint_neg
        self.fb: list[Feedback] = []
        self.cands = self._candidates(distractors or [])
        k = spec.scale
        self.tol = min(max(cfg.pos_tol_units * spec.tick_step * spec.px_per_unit,
                           cfg.pos_tol_min_px * k), cfg.pos_tol_max_px * k)

    def add(self, code, severity="error", **kw):
        if any(f.code == code and f.message == MESSAGES[code].format(**kw) for f in self.fb):
            return
        self.fb.append(Feedback(code, MESSAGES[code].format(**kw), severity))

    # 候選值：格點、常見錯誤值、正確端點
    def _candidates(self, distractors):
        spec, cfg = self.spec, self.cfg
        step = Fraction(str(cfg.snap_step or spec.tick_step / 2))
        vmin, vmax = Fraction(str(spec.vmin)), Fraction(str(spec.vmax))
        c: dict[Fraction, tuple] = {}
        k = math.ceil(vmin / step)
        while k * step <= vmax:
            c[k * step] = ("grid", None)
            k += 1
        ends = [e for iv in self.expected for e, _, _ in iv.finite_endpoints]
        if cfg.auto_distractors:
            for e in ends:
                if e != 0:
                    c[-e] = ("sign_flip", None)
                    if e.denominator != 1:
                        c[1 / e] = ("reciprocal", None)
        for d in distractors:
            v, label = (d if isinstance(d, tuple) else (d, "常見錯誤"))
            c[_num(v)] = ("custom", label)
        for e in ends:
            c[e] = ("expected", None)
        return {v: t for v, t in c.items() if vmin <= v <= vmax}

    def nearest(self, x):
        return min(self.cands, key=lambda v: abs(self.spec.v2x(v) - x))

    def check_layout(self):
        for iv in self.expected:
            for e, _, _ in iv.finite_endpoints:
                ex = self.spec.v2x(e)
                others = [(abs(self.spec.v2x(v) - ex), v) for v in self.cands if v != e]
                if others:
                    gap, v = min(others)
                    if gap < self.cfg.min_resolvable_px * self.spec.scale:
                        self.add("ENDPOINT_TOO_CLOSE", "warning", exp=fmt_num(e),
                                 other=fmt_num(v), gap=gap / self.spec.scale)

    def read_value(self, m: Marker) -> str:
        return fmt_num(self.nearest(m.cx))

    def check_endpoint(self, e, closed, end, piece, markers, x_of_end):
        """回傳 (位置分是否拿到, 開閉分是否拿到)"""
        spec = self.spec
        if end[0] == "marker":
            m = markers[end[1]]
            nv = self.nearest(m.cx)
            pos_ok = nv == e and abs(m.cx - spec.v2x(e)) <= self.tol
            if not pos_ok:
                kind, label = self.cands.get(nv, ("grid", None))
                got = fmt_num(nv)
                if kind == "sign_flip":
                    self.add("ENDPOINT_SIGN_FLIP", exp=fmt_num(e), got=got)
                elif kind == "reciprocal":
                    self.add("ENDPOINT_RECIPROCAL", exp=fmt_num(e), got=got)
                elif kind == "custom":
                    self.add("ENDPOINT_CUSTOM", exp=fmt_num(e), got=got, label=label)
                else:
                    self.add("ENDPOINT_POSITION", exp=fmt_num(e), got=got)
            if m.kind == "ambiguous":
                self.add("CIRCLE_AMBIGUOUS", exp=fmt_num(e))
                type_ok = False
            else:
                type_ok = m.closed == closed
                if not type_ok:
                    self.add("OPEN_SHOULD_BE_CLOSED" if closed else "CLOSED_SHOULD_BE_OPEN",
                             exp=fmt_num(e))
            return pos_ok, type_ok
        # 沒有圓圈
        self.add("MISSING_MARKER", exp=fmt_num(e))
        pos_ok = end[0] == "dangling" and abs(x_of_end - spec.v2x(e)) <= self.tol
        return pos_ok, False

    def run(self, markers, pieces) -> tuple[int, bool]:
        spec, cfg = self.spec, self.cfg
        self.check_layout()
        total = earned = 0
        used_p, used_m = set(), set()
        for iv in self.expected:
            ea, eb = spec.v2x(iv.lo), spec.v2x(iv.hi)
            exp_set = str(iv)
            n_fin = len(iv.finite_endpoints)
            total += 50 * n_fin + 30
            best, best_ov = None, 0.0
            for i, p in enumerate(pieces):
                if i in used_p:
                    continue
                ov = min(p.xb, eb) - max(p.xa, ea)
                if ov > best_ov:
                    best, best_ov = i, ov
            if best is not None and best_ov >= 0.3 * (eb - ea):
                p = pieces[best]
                used_p.add(best)
                dir_ok = True
                for side, end, xe in (("lo", p.left, p.xa), ("hi", p.right, p.xb)):
                    if end[0] == "marker":
                        used_m.add(end[1])
                    bound = iv.lo if side == "lo" else iv.hi
                    if bound in (INF, -INF):
                        if end[0] == "inf":
                            continue
                        side_word = "左" if side == "lo" else "右"
                        if end[0] == "marker":
                            self.add("SHOULD_BE_RAY", exp_set=exp_set, side=side_word)
                            dir_ok = False
                        else:  # dangling
                            fin = [x for x in (ea, eb) if x not in (spec.x0, spec.x1)]
                            length = abs(xe - fin[0]) if fin else spec.axis_len
                            if length >= cfg.min_ray_frac * spec.axis_len and not cfg.strict_edge:
                                self.add("RAY_SHORT", "warning")
                            else:
                                self.add("RAY_NOT_TO_EDGE", exp_set=exp_set,
                                         got=fmt_num(self.nearest(xe)))
                                dir_ok = False
                    else:
                        closed = iv.lo_closed if side == "lo" else iv.hi_closed
                        pos_ok, type_ok = self.check_endpoint(bound, closed, end, p, markers, xe)
                        earned += 30 * pos_ok + 20 * type_ok
                        if end[0] == "inf":
                            dir_ok = False
                earned += 30 * dir_ok
                continue
            # 沒有對得上的線段 → 診斷常見錯誤
            earned += self.diagnose_unmatched(iv, markers, pieces, used_p, used_m)
        # 剩下沒用到的筆跡
        penalty = 0
        for i, p in enumerate(pieces):
            if i in used_p:
                continue
            shared = [e[1] for e in (p.left, p.right) if e[0] == "marker" and e[1] in used_m]
            if shared:
                self.add("BOTH_SIDES")
            else:
                self.add("EXTRA_MARK", got=fmt_num(self.nearest((p.xa + p.xb) / 2)))
            for e in (p.left, p.right):
                if e[0] == "marker":
                    used_m.add(e[1])
            penalty += 15
        for i, m in enumerate(markers):
            if i not in used_m:
                self.add("EXTRA_MARK", got=self.read_value(m))
                penalty += 15
        score = 0 if total == 0 else round(100 * earned / total) - penalty
        score = max(0, min(100, score))
        correct = score == 100 and not any(f.severity == "error" for f in self.fb)
        return score, correct

    def diagnose_unmatched(self, iv, markers, pieces, used_p, used_m) -> int:
        spec = self.spec
        exp_set = str(iv)
        fins = iv.finite_endpoints

        def marker_near(e):
            ex = spec.v2x(e)
            cands = [(abs(m.cx - ex), i) for i, m in enumerate(markers)
                     if i not in used_m and self.nearest(m.cx) == e and abs(m.cx - ex) <= self.tol]
            return min(cands)[1] if cands else None

        def type_points(i, e, closed):
            m = markers[i]
            if m.kind == "ambiguous":
                self.add("CIRCLE_AMBIGUOUS", exp=fmt_num(e))
                return 0
            if m.closed != closed:
                self.add("OPEN_SHOULD_BE_CLOSED" if closed else "CLOSED_SHOULD_BE_OPEN",
                         exp=fmt_num(e))
                return 0
            return 20

        earned = 0
        if len(fins) == 1:
            e, closed, side = fins[0]
            mi = marker_near(e)
            if mi is not None:
                used_m.add(mi)
                earned += 30 + type_points(mi, e, closed)
                goes_right = side == "lo"           # x > a：從 a 往右
                same = [j for j, p in enumerate(pieces) if j not in used_p and
                        (p.left if goes_right else p.right) == ("marker", mi)]
                opp = [j for j, p in enumerate(pieces) if j not in used_p and
                       (p.right if goes_right else p.left) == ("marker", mi)]
                if same:                             # 方向對但太短
                    used_p.add(same[0])
                    p = pieces[same[0]]
                    self.add("RAY_NOT_TO_EDGE", exp_set=exp_set,
                             got=fmt_num(self.nearest(p.xb if goes_right else p.xa)))
                elif opp:
                    used_p.add(opp[0])
                    self.add("DIRECTION_REVERSED", exp_set=exp_set, exp=fmt_num(e),
                             side="右" if side == "lo" else "左")
                    if self.hint_neg:
                        self.add("NEG_DIVISION_TIP", "info")
                else:
                    self.add("MISSING_RAY", side="右" if side == "lo" else "左")
                return earned
        elif len(fins) == 2:
            (a, ca, _), (b, cb, _) = fins
            ma, mb = marker_near(a), marker_near(b)
            for mi, e, c in ((ma, a, ca), (mb, b, cb)):
                if mi is not None:
                    used_m.add(mi)
                    earned += 30 + type_points(mi, e, c)
            outward = [j for j, p in enumerate(pieces) if j not in used_p and
                       ((ma is not None and p.right == ("marker", ma) and p.left[0] == "inf") or
                        (mb is not None and p.left == ("marker", mb) and p.right[0] == "inf"))]
            if outward:
                used_p.update(outward)
                self.add("OUTWARD_RAYS_FOR_SEGMENT", exp_set=exp_set, a=fmt_num(a), b=fmt_num(b))
            elif ma is not None or mb is not None:
                self.add("MISSING_SEGMENT", a=fmt_num(a), b=fmt_num(b))
            else:
                self.add("NOTHING_MATCHES", exp_set=exp_set)
            return earned
        self.add("NOTHING_MATCHES", exp_set=exp_set)
        return 0


def _describe(markers, pieces, g: _Grader) -> str:
    parts = []
    used = set()
    for p in pieces:
        def side(end, xe, lo):
            if end[0] == "marker":
                used.add(end[1])
                m = markers[end[1]]
                sym = {"open": "<", "closed": "≤", "ambiguous": "?"}[m.kind]
                return g.read_value(m), sym
            if end[0] == "inf":
                return None, None
            return "≈" + fmt_num(g.nearest(xe)), "<"
        lv, ls = side(p.left, p.xa, True)
        rv, rs = side(p.right, p.xb, False)
        if lv is None and rv is None:
            parts.append("整條數線")
        elif lv is None:
            parts.append(f"x {rs} {rv}")
        elif rv is None:
            parts.append(f"x {'>' if ls == '<' else '≥' if ls == '≤' else '?'} {lv}")
        else:
            parts.append(f"{lv} {ls} x {rs} {rv}")
    for i, m in enumerate(markers):
        if i not in used:
            parts.append(f"單獨的{'實心點' if m.closed else '空心圈' if m.kind == 'open' else '圓圈'} {g.read_value(m)}")
    return "；".join(parts) if parts else "（沒有作答）"


def grade(expected, *, spec: NumberLineSpec, image: Image.Image | None = None,
          template: Image.Image | None = None, strokes=None, mask: Image.Image | None = None,
          config: GraderConfig | None = None, distractors: Iterable | None = None,
          hint_negative_division: bool = False) -> GradeResult:
    """判一題。expected 可為字串（"x>=3"）、Interval 或 Interval 串列。
    三選一提供：strokes（筆跡座標）、image(+template)、或現成 mask。"""
    cfg = config or GraderConfig()
    if mask is None:
        if strokes is not None:
            mask = ink_mask_from_strokes(strokes, (spec.width, spec.height), spec.pen_width)
        elif image is not None:
            mask = ink_mask_from_image(image, template, cfg.ink_threshold)
        else:
            raise ValueError("需要 strokes、image 或 mask 其中之一")
    g = _Grader(expected, spec, cfg, distractors, hint_negative_division)
    if mask.getbbox() is None:
        g.add("NO_INK")
        return GradeResult(False, 0, g.fb, "（沒有作答）")
    markers = detect_markers(mask, spec, cfg)
    pieces = detect_pieces(mask, spec, cfg, markers)
    score, correct = g.run(markers, pieces)
    return GradeResult(correct, score, g.fb, _describe(markers, pieces, g), markers, pieces)


# ---------------------------------------------------------------------------
# 6. 畫空白數線、模擬學生筆跡（給測試與 QA 產生可重現的題目圖）
# ---------------------------------------------------------------------------

def render_template(spec: NumberLineSpec, color=(0, 0, 0), labels=True) -> Image.Image:
    img = Image.new("RGB", (spec.width, spec.height), (255, 255, 255))
    d = ImageDraw.Draw(img)
    k, ay = spec.scale, spec.axis_y
    lw = max(1, round(2 * k))
    d.line([(spec.x0 - 14 * k, ay), (spec.x1 + 14 * k, ay)], fill=color, width=lw)
    for sgn, xe in ((-1, spec.x0 - 14 * k), (1, spec.x1 + 14 * k)):  # 兩端箭頭
        d.line([(xe, ay), (xe - sgn * 7 * k, ay - 5 * k)], fill=color, width=lw)
        d.line([(xe, ay), (xe - sgn * 7 * k, ay + 5 * k)], fill=color, width=lw)
    try:
        font = ImageFont.load_default(size=max(8, round(12 * k)))
    except TypeError:  # Pillow < 10.1
        font = ImageFont.load_default()
    n = round((spec.vmax - spec.vmin) / spec.tick_step)
    for i in range(n + 1):
        v = spec.vmin + i * spec.tick_step
        x = spec.v2x(v)
        d.line([(x, ay - 5 * k), (x, ay + 5 * k)], fill=color, width=lw)
        if labels:
            t = fmt_num(Fraction(str(round(v, 6))))
            tw = d.textlength(t, font=font)
            d.text((x - tw / 2, ay + spec.r_max + 6 * k), t, fill=color, font=font)
    return img


def plan_from_intervals(intervals, *, style="axis", radius=None):
    """把正確解集合轉成「畫法計畫」，測試時再故意改錯。
    每段 = dict(lo, hi, lo_mark, hi_mark, style, reach, radius)
      lo/hi：數值或 ±INF；*_mark：'open' | 'closed' | None（不畫圈）
      reach：射線長度佔「端點到盡頭」的比例（1.0=畫到底）"""
    if isinstance(intervals, str):
        intervals = parse_inequality(intervals)
    elif isinstance(intervals, Interval):
        intervals = [intervals]
    out = []
    for iv in intervals:
        out.append(dict(lo=iv.lo, hi=iv.hi,
                        lo_mark=None if iv.lo == -INF else ("closed" if iv.lo_closed else "open"),
                        hi_mark=None if iv.hi == INF else ("closed" if iv.hi_closed else "open"),
                        style=style, reach=1.0, radius=radius))
    return out


def _circle_pts(cx, cy, r, rng, wobble, n=36, overlap=0.15):
    pts = []
    a0 = rng.uniform(0, 2 * math.pi)
    for i in range(int(n * (1 + overlap)) + 1):
        a = a0 + 2 * math.pi * i / n
        rr = r + rng.uniform(-wobble, wobble) * 0.5
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def simulate_strokes(spec: NumberLineSpec, plan, *, seed=0, wobble=1.0, jitter_px=0.0,
                     arrow=True):
    """依計畫產生一組手寫筆跡（list of list of (x, y)），含輕微抖動。"""
    rng = random.Random(seed)
    k, pen, ay = spec.scale, spec.pen_width, spec.axis_y
    wob = wobble * k
    strokes = []
    for seg in plan:
        r = (seg.get("radius") or (9 if spec.width / k < 600 else 12)) * k
        style = seg.get("style", "axis")
        reach = seg.get("reach", 1.0)
        xs = {}
        for key in ("lo", "hi"):
            v = seg[key]
            if v in (INF, -INF):
                xs[key] = None
                continue
            x = spec.v2x(v) + rng.uniform(-jitter_px, jitter_px) * k
            xs[key] = x
            mark = seg[f"{key}_mark"]
            if mark == "open":
                strokes.append(_circle_pts(x, ay + rng.uniform(-wob, wob), r, rng, wob))
            elif mark == "closed":
                rr = r
                while rr > 0:
                    strokes.append(_circle_pts(x, ay, rr, rng, wob * 0.5, overlap=0.05))
                    rr -= pen * 0.8
                strokes.append([(x, ay)])
        # 線的左右端
        def lx():
            if xs["lo"] is not None:
                return xs["lo"] + (r + pen / 2 if style == "axis" and seg["lo_mark"] else 0)
            far = spec.x0 - 6 * k
            return xs["hi"] - reach * (xs["hi"] - far) if xs["hi"] is not None else far

        def rx():
            if xs["hi"] is not None:
                return xs["hi"] - (r + pen / 2 if style == "axis" and seg["hi_mark"] else 0)
            far = spec.x1 + 6 * k
            return xs["lo"] + reach * (far - xs["lo"]) if xs["lo"] is not None else far

        xa, xb = lx(), rx()
        if style == "axis":
            n = max(2, int((xb - xa) / (6 * k)))
            line = [(xa + (xb - xa) * i / n, ay + wob * 1.2 * math.sin(i * 0.9 + seed))
                    for i in range(n + 1)]
            strokes.append(line)
            yline = ay
        else:  # 課本式：圈上方往上折，再水平
            h = min(spec.band_up * 0.6, r + 28 * k)
            yline = ay - h
            pts = []
            if xs["lo"] is not None:
                pts.append((xs["lo"], ay - (r if seg["lo_mark"] else 0) - pen / 2))
            pts.append((xa, yline))
            n = max(2, int((xb - xa) / (6 * k)))
            pts += [(xa + (xb - xa) * i / n, yline + wob * math.sin(i)) for i in range(1, n + 1)]
            if xs["hi"] is not None:
                pts.append((xs["hi"], ay - (r if seg["hi_mark"] else 0) - pen / 2))
            strokes.append(pts)
        if arrow:
            if xs["hi"] is None:
                strokes.append([(xb - 8 * k, yline - 6 * k), (xb, yline), (xb - 8 * k, yline + 6 * k)])
            if xs["lo"] is None:
                strokes.append([(xa + 8 * k, yline - 6 * k), (xa, yline), (xa + 8 * k, yline + 6 * k)])
    # 不讓座標超出畫布
    W, H = spec.width - 1, spec.height - 1
    return [[(min(W, max(0, x)), min(H, max(0, y))) for x, y in s] for s in strokes]


def render_answer_image(spec: NumberLineSpec, strokes, ink=(30, 90, 220),
                        template: Image.Image | None = None) -> Image.Image:
    img = (template or render_template(spec)).copy()
    layer = ink_mask_from_strokes(strokes, img.size, spec.pen_width)
    img.paste(Image.new("RGB", img.size, ink), mask=layer)
    return img
