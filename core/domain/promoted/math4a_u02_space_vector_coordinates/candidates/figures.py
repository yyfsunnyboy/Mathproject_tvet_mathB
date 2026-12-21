"""Draw Math4A unit 2 variant figures whose labels match the generated question."""
from __future__ import annotations

from io import BytesIO

from PIL import Image, ImageDraw, ImageFont

SCALE = 3
INK = (25, 25, 25)
BLUE = (214, 232, 246)
RED = (196, 40, 48)


def _font(size, italic=True):
    name = "C:/Windows/Fonts/timesi.ttf" if italic else "C:/Windows/Fonts/times.ttf"
    try:
        return ImageFont.truetype(name, size * SCALE)
    except OSError:
        return ImageFont.load_default()


def _fmt(value):
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value).replace("-", "−")


class Canvas:
    def __init__(self, width, height, background="white"):
        self.image = Image.new("RGB", (width * SCALE, height * SCALE), background)
        self.draw = ImageDraw.Draw(self.image)

    def _pt(self, point):
        return (point[0] * SCALE, point[1] * SCALE)

    def line(self, a, b, *, color=INK, width=2, dashed=False):
        if not dashed:
            self.draw.line([self._pt(a), self._pt(b)], fill=color, width=width * SCALE)
            return
        x0, y0 = a
        x1, y1 = b
        length = max(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5, 1)
        steps = max(int(length / 7), 1)
        for index in range(0, steps, 2):
            t0, t1 = index / steps, min((index + 1) / steps, 1)
            self.draw.line([
                self._pt((x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0)),
                self._pt((x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)),
            ], fill=color, width=max(width - 1, 1) * SCALE)

    def polygon(self, points, fill):
        self.draw.polygon([self._pt(point) for point in points], fill=fill)

    def dot(self, point, color=INK, radius=3):
        x, y = self._pt(point)
        r = radius * SCALE
        self.draw.ellipse((x - r, y - r, x + r, y + r), fill=color)

    def text(self, point, value, *, size=15, color=INK, italic=True):
        self.draw.text(self._pt(point), str(value), fill=color, font=_font(size, italic))

    def arrow(self, a, b, *, color=INK):
        self.line(a, b, color=color)
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = max((dx * dx + dy * dy) ** 0.5, 1)
        ux, uy = dx / length, dy / length
        px, py = -uy, ux
        size = 8
        left = (b[0] - ux * size + px * size * 0.45, b[1] - uy * size + py * size * 0.45)
        right = (b[0] - ux * size - px * size * 0.45, b[1] - uy * size - py * size * 0.45)
        self.draw.polygon([self._pt(b), self._pt(left), self._pt(right)], fill=color)

    def png(self):
        output = BytesIO()
        self.image.save(output, format="PNG")
        return output.getvalue()


# Screen positions of the eight cuboid corners in an oblique view.
# x points down-left, y points right, z points up.
SHIFT = (55, 40)
CORNERS = {
    name: (point[0] + SHIFT[0], point[1] + SHIFT[1])
    for name, point in {
        "O": (150, 150),
        "X": (85, 195),
        "Y": (245, 150),
        "XY": (180, 195),
        "Z": (150, 55),
        "XZ": (85, 100),
        "YZ": (245, 55),
        "XYZ": (180, 100),
    }.items()
}
CANVAS_SIZE = (410, 310)


def _axes(canvas, origin="O"):
    ox, oy = CORNERS[origin]
    # Positive x points down and to the left, positive y to the right, positive z upward.
    canvas.arrow((ox, oy), (ox - 95, oy + 68))
    canvas.arrow((ox, oy), (ox + 120, oy))
    canvas.arrow((ox, oy), (ox, oy - 125))
    canvas.text((ox - 112, oy + 60), "x")
    canvas.text((ox + 122, oy - 10), "y")
    canvas.text((ox - 8, oy - 144), "z")


def _box(canvas, hidden_edges=True):
    p = CORNERS
    canvas.polygon([p["O"], p["X"], p["XY"], p["Y"], p["YZ"], p["Z"], p["XZ"]], BLUE)
    if hidden_edges:
        for a, b in (("O", "X"), ("O", "Y"), ("O", "Z")):
            canvas.line(p[a], p[b], dashed=True, width=1)
    for a, b in (
        ("X", "XY"), ("XY", "Y"), ("X", "XZ"), ("XY", "XYZ"), ("Y", "YZ"),
        ("Z", "XZ"), ("Z", "YZ"), ("XZ", "XYZ"), ("YZ", "XYZ"),
    ):
        canvas.line(p[a], p[b])


def _label(canvas, corner, text, offset):
    x, y = CORNERS[corner]
    canvas.text((x + offset[0], y + offset[1]), text)
    canvas.dot(CORNERS[corner])


OFFSETS = {
    "O": (5, 2),
    "X": (-18, 2),
    "Y": (6, 2),
    "XY": (6, 2),
    "Z": (6, -18),
    "XZ": (-18, -18),
    "YZ": (6, -18),
    "XYZ": (6, -18),
}


def cuboid(labels, *, coordinates=None, measurements=None, diagonal=None, shaded=True, axis_origin="O"):
    """labels maps corner keys to printed vertex names.

    coordinates maps corner keys to printed coordinate strings.
    measurements is a list of (corner_or_edge, text).
    diagonal is a pair of corner keys joined by a dashed segment, with an optional point.
    """
    canvas = Canvas(*CANVAS_SIZE)
    _box(canvas)
    _axes(canvas, axis_origin)
    coordinates = coordinates or {}
    for corner, name in labels.items():
        if not name:
            continue
        text = name
        if corner in coordinates:
            text = f"{name}{coordinates[corner]}"
        offset = OFFSETS[corner]
        if corner in coordinates:
            offset = (offset[0] - 8, offset[1] + (8 if corner in {"X", "XY", "Y", "O"} else 0))
        _label(canvas, corner, text, offset)
    for location, text in measurements or ():
        canvas.text((location[0] + SHIFT[0], location[1] + SHIFT[1]), text, size=14)
    if diagonal:
        start, end, point_name, ratio = diagonal
        a, b = CORNERS[start], CORNERS[end]
        canvas.line(a, b, dashed=True, width=1)
        point = (a[0] + (b[0] - a[0]) * ratio, a[1] + (b[1] - a[1]) * ratio)
        canvas.dot(point, radius=4)
        canvas.text((point[0] + 6, point[1] - 16), point_name)
    return canvas.png()


def negative_y_cuboid(d_text, f_text):
    """Practice 1 layout: O is on the right and B, D, F lie on the negative-y side."""
    canvas = Canvas(410, 310)
    o = (315, 190)
    b = (190, 190)
    a = (245, 240)
    d = (120, 240)
    c = (315, 85)
    f = (190, 85)
    e = (245, 135)
    g = (120, 135)
    canvas.polygon([o, a, d, b, f, c, e], BLUE)
    for start, end in ((o, b), (o, c), (b, f)):
        canvas.line(start, end, dashed=True, width=1)
    for start, end in ((o, a), (a, d), (d, b), (a, e), (d, g), (c, f), (f, g), (e, g), (c, e)):
        canvas.line(start, end)
    canvas.arrow(o, (o[0] - 105, o[1] + 75))
    canvas.arrow(o, (395, o[1]))
    canvas.arrow(o, (o[0], 25))
    canvas.text((o[0] - 122, o[1] + 66), "x")
    canvas.text((396, o[1] - 10), "y")
    canvas.text((o[0] - 7, 5), "z")
    for point, text, offset in (
        (o, "O", (6, 3)),
        (a, "A", (5, 4)),
        (b, "B", (-16, -18)),
        (c, "C", (7, -18)),
        (e, "E", (7, -4)),
        (d, "D" + d_text, (-18, 6)),
        (f, "F" + f_text, (-28, -22)),
        (g, "G", (-20, -8)),
    ):
        canvas.dot(point)
        canvas.text((point[0] + offset[0], point[1] + offset[1]), text)
    return canvas.png()


def cube(labels, coordinates):
    canvas = Canvas(*CANVAS_SIZE)
    _box(canvas)
    for corner, name in labels.items():
        text = name + coordinates.get(corner, "")
        _label(canvas, corner, text, OFFSETS[corner])
    return canvas.png()


def parallelogram():
    canvas = Canvas(250, 190)
    o, a, b, q = (45, 155), (175, 155), (85, 35), (215, 35)
    canvas.line(o, a)
    canvas.line(a, q)
    canvas.line(q, b)
    canvas.line(b, o)
    canvas.arrow(o, a)
    canvas.arrow(o, b)
    for point, name, offset in ((o, "O", (-16, 2)), (a, "A", (5, 2)), (b, "B", (-4, -20))):
        canvas.text((point[0] + offset[0], point[1] + offset[1]), name)
    return canvas.png()


def star_chart():
    canvas = Canvas(300, 180, (35, 48, 78))
    white = (240, 240, 240)
    for point in ((30, 25), (70, 140), (120, 40), (250, 150), (270, 40), (190, 20), (150, 155)):
        canvas.dot(point, color=white, radius=1)
    polaris, dubhe, merak = (55, 125), (175, 55), (205, 78)
    dipper = [(205, 78), (230, 60), (255, 70), (245, 100), (220, 112), (200, 98), (205, 78)]
    for first, second in zip(dipper, dipper[1:]):
        canvas.line(first, second, color=white, width=1)
    canvas.line(merak, polaris, color=white, width=1, dashed=True)
    for point in dipper:
        canvas.dot(point, color=white, radius=2)
    canvas.dot(polaris, color=white, radius=3)
    canvas.text((42, 132), "北極星", size=14, color=white, italic=False)
    canvas.text((145, 32), "天樞星", size=14, color=white, italic=False)
    canvas.text((212, 76), "天璇星", size=14, color=white, italic=False)
    return canvas.png()


def park_triangle():
    canvas = Canvas(300, 190, (216, 232, 190))
    a, b, c = (70, 150), (245, 140), (145, 45)
    canvas.polygon([a, b, c], (196, 220, 165))
    for first, second in ((a, b), (b, c), (c, a)):
        canvas.line(first, second)
    for point, name, offset in ((a, "A", (-16, 4)), (b, "B", (6, 2)), (c, "C", (-5, -20))):
        canvas.dot(point, radius=4)
        canvas.text((point[0] + offset[0], point[1] + offset[1]), name)
    return canvas.png()
