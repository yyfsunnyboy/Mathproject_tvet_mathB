"""Figure helpers for Unit 3 candidates.

Original verified PNGs are loaded from the local Stage 1 fixture and checked
against the recorded SHA-256. Redrawn diagrams use the same parameters as the stem.
"""
from __future__ import annotations

import base64
from hashlib import sha256
from io import BytesIO
from math import atan, cos, degrees, pi, sin, tan
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SNAP = Path(__file__).resolve().parents[2] / "instance" / "u03_verified_source"
INK = "#182b43"
LINE = "#1f2937"
BG = "#dcecf8"
RED = "#c0392b"


def _font(size=18):
    for path in (Path(r"C:\Windows\Fonts\msjh.ttc"), Path(r"C:\Windows\Fonts\arial.ttf")):
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def png_b64(image):
    buf = BytesIO()
    image.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def load_snapshot(name, expected_sha256):
    if Path(name).name != name:
        raise ValueError("figure name must stay inside the verified source directory")
    raw = (SNAP / name).read_bytes()
    if not raw.startswith(b"\x89PNG\r\n\x1a\n") or sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("Required source figure integrity check failed")
    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


def _label(draw, xy, text, size=18, anchor="mm"):
    draw.text(xy, str(text), fill=INK, font=_font(size), anchor=anchor)


def slope_lines(m1, m2):
    im = Image.new("RGB", (420, 320), BG)
    d = ImageDraw.Draw(im)
    ox, oy = 150, 230
    d.line([(20, oy), (400, oy)], fill=LINE, width=2)
    d.line([(ox, 300), (ox, 20)], fill=LINE, width=2)
    _label(d, (392, oy - 12), "x")
    _label(d, (ox + 12, 26), "y")
    _label(d, (ox - 12, oy + 14), "O")
    for slope, symbol in ((m1, "α"), (m2, "β")):
        slope = float(slope)
        pts = []
        for x in range(-180, 240):
            y = slope * x
            px, py = ox + x, oy - y
            if 0 <= py <= 320:
                pts.append((px, py))
        if len(pts) > 1:
            d.line(pts, fill=LINE, width=3)
        angle = atan(slope)
        lx = ox + 95 * cos(angle)
        ly = oy - 95 * sin(angle)
        text = f"y={_slope_text(slope)}x"
        _label(d, (min(lx + 35, 360), max(ly - 12, 18)), text, 16)
        _label(d, (ox + 28 * cos(angle / 2), oy - 28 * sin(angle / 2)), symbol, 16)
    return png_b64(im)


def _slope_text(slope):
    from fractions import Fraction
    value = Fraction(slope).limit_denominator(20)
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def bisector_triangle(ac, label_name, label_value, *, right_at="C"):
    im = Image.new("RGB", (300, 340), BG)
    d = ImageDraw.Draw(im)
    if right_at == "C":
        A, C, B = (40, 290), (240, 290), (240, 40)
        D = (240, 190)
        d.polygon([A, C, B], outline=LINE)
        d.line([A, D], fill=LINE, width=2)
        _label(d, (28, 300), "A")
        _label(d, (252, 300), "C")
        _label(d, (252, 32), "B")
        _label(d, (254, 190), "D")
        _label(d, (72, 268), "θ", 16)
        _label(d, (92, 282), "θ", 16)
        _label(d, (140, 305), str(ac))
        if label_name == "AD":
            _label(d, (145, 220), str(label_value))
        else:
            _label(d, (254, 240), str(label_value))
        d.rectangle([224, 274, 240, 290], outline=LINE)
    else:
        A, B, C = (50, 300), (240, 300), (240, 30)
        D = (240, 180)
        d.polygon([A, B, C], outline=LINE)
        d.line([A, D], fill=LINE, width=2)
        _label(d, (36, 310), "A")
        _label(d, (252, 310), "B")
        _label(d, (252, 24), "C")
        _label(d, (254, 180), "D")
        _label(d, (82, 278), "θ", 16)
        _label(d, (104, 292), "θ", 16)
        d.rectangle([224, 284, 240, 300], outline=LINE)
    return png_b64(im)


def unit_circle(parts):
    im = Image.new("RGB", (340, 340), "white")
    d = ImageDraw.Draw(im)
    cx, cy, r = 170, 175, 125
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=LINE, width=2)
    points = []
    for i in range(parts):
        angle = pi / 2 - 2 * pi * i / parts
        x, y = cx + r * cos(angle), cy - r * sin(angle)
        points.append((x, y))
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=LINE)
        _label(d, (cx + (r + 18) * cos(angle), cy - (r + 18) * sin(angle)), f"A{i + 1}", 15)
    d.line([points[0], points[1]], fill="#e67e22", width=3)
    d.line([(cx, cy), points[0]], fill="#e67e22", width=2)
    d.line([(cx, cy), points[1]], fill="#e67e22", width=2)
    mx, my = (points[0][0] + points[1][0]) / 2, (points[0][1] + points[1][1]) / 2
    d.line([(cx, cy), (mx, my)], fill="#27ae60", width=3)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=LINE)
    _label(d, (cx - 12, cy + 14), "O")
    _label(d, ((cx + points[0][0]) / 2 + 10, (cy + points[0][1]) / 2), "1", 15)
    return png_b64(im)


def isosceles(bc, bd):
    im = Image.new("RGB", (360, 280), BG)
    d = ImageDraw.Draw(im)
    B, C, A = (40, 240), (320, 240), (180, 35)
    # D lies on AB; altitude from C meets AB at D.
    ratio = min(max(float(bd) / max(float(bc), 1), 0.25), 0.7)
    D = (B[0] + (A[0] - B[0]) * ratio, B[1] + (A[1] - B[1]) * ratio)
    d.polygon([A, B, C], outline=LINE)
    d.line([C, D], fill=LINE, width=2)
    _label(d, (180, 22), "A")
    _label(d, (28, 252), "B")
    _label(d, (332, 252), "C")
    _label(d, (D[0] - 16, D[1] - 8), "D")
    _label(d, (180, 256), str(bc))
    _label(d, ((B[0] + D[0]) / 2 - 12, (B[1] + D[1]) / 2), str(bd))
    return png_b64(im)
