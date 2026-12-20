"""Draw question figures from the same parameters as the stem. Never plot the answer curve."""
from __future__ import annotations

import base64
from hashlib import sha256
from io import BytesIO
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SNAP = Path(__file__).resolve().parents[2] / "instance" / "u02_verified_source"
INK, CURVE, GRID, AXIS = "#182b43", "#c0392b", "#d0d7e2", "#334155"


def _font(size=16):
    for path in (
        Path(r"C:\Windows\Fonts\msjh.ttc"),
        Path(r"C:\Windows\Fonts\arial.ttf"),
        Path(r"C:\Windows\Fonts\calibri.ttf"),
    ):
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def png_b64(image):
    buf = BytesIO()
    image.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def load_snapshot(name):
    raw = (SNAP / name).read_bytes()
    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


def verified_png_b64(raw, expected_sha256):
    """Render only the exact, size-bounded and verified source bytes."""
    if (not isinstance(raw, bytes) or not raw.startswith(b"\x89PNG\r\n\x1a\n")
            or len(raw) > 16 * 1024 * 1024 or sha256(raw).hexdigest() != expected_sha256):
        raise ValueError("Required source figure integrity check failed")
    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


def _axes(draw, box, xlim, ylim, font):
    x0, y0, x1, y1 = box
    def px(x, y):
        xx = x0 + (x - xlim[0]) / (xlim[1] - xlim[0]) * (x1 - x0)
        yy = y1 - (y - ylim[0]) / (ylim[1] - ylim[0]) * (y1 - y0)
        return xx, yy
    draw.rectangle(box, outline=GRID)
    ox, oy = px(0, 0)
    draw.line([(x0, oy), (x1, oy)], fill=AXIS, width=2)
    draw.line([(ox, y0), (ox, y1)], fill=AXIS, width=2)
    draw.text((x1 - 12, oy - 16), "x", fill=INK, font=font)
    draw.text((ox + 6, y0 + 2), "y", fill=INK, font=font)
    return px


def plot_period_curve(fn, *, start, end, amplitude=1, labels=None, marks=None, size=(560, 280)):
    im = Image.new("RGB", size, "white")
    draw = ImageDraw.Draw(im)
    font = _font(15)
    pad = 36
    xlim = (min(float(start), 0) - 0.4, float(end) + 0.5)
    ylim = (-abs(amplitude) - 0.6, abs(amplitude) + 0.8)
    px = _axes(draw, (pad, 16, size[0] - 16, size[1] - 28), xlim, ylim, font)
    pts = []
    n = 240
    for i in range(n + 1):
        x = float(start) + (float(end) - float(start)) * i / n
        y = amplitude * (sin(x) if fn == "sin" else cos(x) if fn == "cos" else sin(x))
        pts.append(px(x, y))
    draw.line(pts, fill=CURVE, width=3)
    for text, x, y in labels or ():
        xx, yy = px(float(x), float(y))
        draw.text((xx, yy), text, fill=INK, font=font, anchor="mm")
    for x, y in marks or ():
        xx, yy = px(float(x), float(y))
        draw.ellipse((xx - 4, yy - 4, xx + 4, yy + 4), fill=CURVE)
    return png_b64(im)


def plot_reference_wave(fn="sin", *, amplitude=1, show_label=True, xmin=-2 * pi, xmax=4 * pi, ymin=-2.2, ymax=2.2, size=(640, 300)):
    im = Image.new("RGB", size, "white")
    draw = ImageDraw.Draw(im)
    font = _font(15)
    px = _axes(draw, (40, 16, size[0] - 16, size[1] - 28), (xmin, xmax), (ymin, ymax), font)
    for k in range(int(xmin / pi) - 1, int(xmax / pi) + 2):
        x = k * pi
        if xmin <= x <= xmax:
            xx, yy = px(x, 0)
            draw.line([(xx, yy - 4), (xx, yy + 4)], fill=AXIS, width=1)
            label = "0" if k == 0 else ("π" if k == 1 else ("-π" if k == -1 else f"{k}π"))
            draw.text((xx, yy + 14), label, fill=INK, font=font, anchor="mm")
    pts = []
    for i in range(361):
        x = xmin + (xmax - xmin) * i / 360
        y = amplitude * (sin(x) if fn == "sin" else cos(x))
        pts.append(px(x, y))
    draw.line(pts, fill="#64748b", width=2)
    if show_label:
        draw.text(px(xmax - 1.1, 1.25), f"y={fn} x", fill=INK, font=font)
    return png_b64(im)


def plot_model_wave(*, period, amplitude, midline, span, size=(520, 280)):
    im = Image.new("RGB", size, "white")
    draw = ImageDraw.Draw(im)
    font = _font(15)
    ymax = midline + amplitude + 10
    px = _axes(draw, (40, 16, size[0] - 16, size[1] - 28), (-1, span + 2), (-5, ymax), font)
    pts = []
    for i in range(361):
        x = span * i / 360
        y = midline + amplitude * sin(2 * pi * x / period)
        pts.append(px(x, y))
    draw.line(pts, fill=CURVE, width=3)
    for height in (midline-amplitude, midline, midline+amplitude):
        x, y = px(0, height)
        draw.line([(x, y), px(span, height)], fill="#94a3b8", width=1)
        draw.text((x-5, y), f"{height:g}", fill=INK, font=font, anchor="rm")
    xx, yy = px(span, 0)
    draw.text((xx, yy + 14), str(span), fill=INK, font=font, anchor="mm")
    return png_b64(im)


def plot_oscilloscope(*, amplitude, grids_per_period, cycles=4, size=(560, 280)):
    im = Image.new("RGB", size, "#111827")
    draw = ImageDraw.Draw(im)
    font = _font(14)
    box = (36, 24, size[0] - 24, size[1] - 28)
    draw.rectangle(box, outline="#38bdf8", width=2)
    cols = grids_per_period * cycles
    rows = 8
    x0, y0, x1, y1 = box
    for i in range(cols + 1):
        x = x0 + (x1 - x0) * i / cols
        draw.line([(x, y0), (x, y1)], fill="#1f2937" if i % grids_per_period else "#334155")
    for j in range(rows + 1):
        y = y0 + (y1 - y0) * j / rows
        draw.line([(x0, y), (x1, y)], fill="#1f2937")
    mid = (y0 + y1) / 2
    draw.line([(x0, mid), (x1, mid)], fill="#94a3b8")
    vertical = 3 * (y1-y0) / rows
    pts = []
    for i in range(401):
        t = cycles * 2 * pi * i / 400
        x = x0 + (x1 - x0) * i / 400
        y = mid - vertical * sin(t)
        pts.append((x, y))
    draw.line(pts, fill="#facc15", width=2)
    for y, voltage in ((mid-vertical, amplitude), (mid, 0), (mid+vertical, -amplitude)):
        draw.text((x0-5, y), str(voltage), fill="#e5e7eb", font=font, anchor="rm")
    return png_b64(im)


def plot_peak_trough(*, px, py, qx, qy, level, marks, size=(560, 280)):
    im = Image.new("RGB", size, "white")
    draw = ImageDraw.Draw(im)
    font = _font(15)
    xs = [x for _, x, _ in marks] + [px, qx, 0]
    xmin, xmax = min(xs) - 1.5, max(xs) + 1.5
    ymin, ymax = min(py, qy, level) - 1, max(py, qy) + 1
    mapper = _axes(draw, (40, 16, size[0] - 16, size[1] - 28), (xmin, xmax), (ymin, ymax), font)
    a = (py - qy) / 2
    period = 2 * (qx - px)
    b = 2 * pi / period
    pts = []
    for i in range(361):
        x = xmin + (xmax - xmin) * i / 360
        y = a * sin(b * x)
        pts.append(mapper(x, y))
    draw.line(pts, fill=CURVE, width=3)
    ylev = mapper(0, level)[1]
    draw.line([(mapper(xmin, level)[0], ylev), (mapper(xmax, level)[0], ylev)], fill="#16a34a", width=2)
    for name, x, y in (("P", px, py), ("Q", qx, qy), *marks):
        xx, yy = mapper(x, y)
        draw.ellipse((xx - 4, yy - 4, xx + 4, yy + 4), fill="#b91c1c")
        draw.text((xx, yy - 12), f"{name}({x:g},{y:g})" if name in {"P", "Q"} else name, fill=INK, font=font, anchor="mm")
    return png_b64(im)


def plot_turbine(blade, hub, size=(280, 320)):
    im = Image.new("RGB", size, "white")
    draw = ImageDraw.Draw(im)
    font = _font(15)
    cx, cy = 140, 150
    draw.rectangle((132, cy, 148, 290), fill="#334155")
    draw.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill="#0f172a")
    draw.line([(cx, cy), (cx, cy - 90)], fill="#0f172a", width=4)
    draw.ellipse((cx - 6, cy - 96, cx + 6, cy - 84), fill="#b91c1c")
    draw.text((cx + 10, cy - 100), "P", fill=INK, font=font)
    draw.line([(200, cy - 90), (200, cy)], fill=INK)
    draw.text((206, cy - 50), str(blade), fill=INK, font=font)
    draw.line([(200, cy), (200, 290)], fill=INK)
    draw.text((206, 210), str(hub), fill=INK, font=font)
    draw.line([(40, 290), (240, 290)], fill=AXIS, width=2)
    return png_b64(im)
