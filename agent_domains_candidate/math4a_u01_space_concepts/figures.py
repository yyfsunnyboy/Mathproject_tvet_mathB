"""Draw variant figures as PNG so changed measurements match the displayed figure."""
from __future__ import annotations

from io import BytesIO

from PIL import Image, ImageDraw, ImageFont

SCALE = 3
INK = (25, 25, 25)
BLUE = (215, 228, 242)
RED = (196, 40, 48)
GREEN = (35, 130, 70)


def _font(size, italic=True):
    name = "C:/Windows/Fonts/timesi.ttf" if italic else "C:/Windows/Fonts/times.ttf"
    try:
        return ImageFont.truetype(name, size * SCALE)
    except OSError:
        return ImageFont.load_default()


class Canvas:
    def __init__(self, width, height):
        self.image = Image.new("RGB", (width * SCALE, height * SCALE), "white")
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

    def dot(self, point):
        x, y = self._pt(point)
        r = 3 * SCALE
        self.draw.ellipse((x - r, y - r, x + r, y + r), fill=INK)

    def text(self, point, value, *, size=16, color=INK):
        self.draw.text(self._pt(point), str(value), fill=color, font=_font(size))

    def right_angle(self, corner, toward_a, toward_b, size=9):
        def unit(target):
            dx, dy = target[0] - corner[0], target[1] - corner[1]
            length = max((dx * dx + dy * dy) ** 0.5, 1e-9)
            return dx / length, dy / length
        ax, ay = unit(toward_a)
        bx, by = unit(toward_b)
        p1 = (corner[0] + ax * size, corner[1] + ay * size)
        p2 = (corner[0] + (ax + bx) * size, corner[1] + (ay + by) * size)
        p3 = (corner[0] + bx * size, corner[1] + by * size)
        self.line(p1, p2, width=1)
        self.line(p2, p3, width=1)

    def png(self):
        output = BytesIO()
        self.image.save(output, format="PNG")
        return output.getvalue()


def cuboid(labels, segments=(), measurements=()):
    """Oblique cuboid. labels maps vertex keys to printed names."""
    canvas = Canvas(300, 210)
    front = {"A": (35, 55), "B": (185, 55), "C": (185, 175), "D": (35, 175)}
    shift = (55, -32)
    back = {key: (point[0] + shift[0], point[1] + shift[1]) for key, point in {
        "E": front["A"], "F": front["B"], "G": front["C"], "H": front["D"],
    }.items()}
    points = {**front, **back}
    # Caller supplies its own vertex names through the coordinate aliases.
    points.update(labels.get("_points", {}))
    canvas.polygon([points["E"], points["F"], points["G"], points["H"]], BLUE)
    for a, b in (("E", "F"), ("F", "G"), ("G", "H"), ("H", "E"), ("A", "E"), ("D", "H")):
        canvas.line(points[a], points[b], dashed=True, width=1)
    for a, b in (("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("B", "F"), ("C", "G")):
        canvas.line(points[a], points[b])
    for a, b, color in segments:
        canvas.line(points[a], points[b], color=color, width=2, dashed=color == RED)
    offsets = {"A": (-16, -18), "B": (6, -18), "C": (6, 2), "D": (-16, 2),
               "E": (-16, -18), "F": (6, -18), "G": (6, 2), "H": (-4, -20)}
    for key, name in labels.items():
        if key.startswith("_"):
            continue
        x, y = points[key]
        dx, dy = offsets.get(key, (5, 5))
        canvas.text((x + dx, y + dy), name)
        canvas.dot(points[key])
    for point, value in measurements:
        canvas.text(point, value, size=14, color=RED)
    return canvas.png()


def tetrahedron(base_label_h=True):
    canvas = Canvas(280, 220)
    a, b, c, d, h = (140, 22), (245, 155), (150, 195), (35, 135), (140, 158)
    canvas.polygon([b, c, d], BLUE)
    for p, q in ((b, c), (c, d), (a, b), (a, c), (a, d)):
        canvas.line(p, q)
    canvas.line(d, b, dashed=True, width=1)
    canvas.line(a, h, dashed=True)
    canvas.dot(h)
    for point, name, offset in ((a, "A", (-5, -20)), (b, "B", (6, -4)), (c, "C", (4, 4)),
                                (d, "D", (-18, -4)), (h, "H", (6, 2))):
        canvas.text((point[0] + offset[0], point[1] + offset[1]), name)
    return canvas.png()


def square_pyramid():
    canvas = Canvas(280, 220)
    e, a, b, c, d, h = (140, 20), (35, 150), (140, 195), (245, 140), (140, 105), (140, 150)
    canvas.polygon([a, b, c, d], BLUE)
    for p, q in ((a, b), (b, c), (e, a), (e, b), (e, c)):
        canvas.line(p, q)
    for p, q in ((c, d), (d, a), (e, d), (e, h)):
        canvas.line(p, q, dashed=True, width=1)
    canvas.dot(h)
    for point, name, offset in ((e, "E", (-5, -20)), (a, "A", (-18, -2)), (b, "B", (4, 4)),
                                (c, "C", (6, -4)), (d, "D", (-18, -16)), (h, "H", (6, 0))):
        canvas.text((point[0] + offset[0], point[1] + offset[1]), name)
    return canvas.png()


def three_perpendiculars():
    canvas = Canvas(300, 230)
    plane = [(25, 95), (235, 55), (290, 185), (80, 220)]
    canvas.polygon(plane, BLUE)
    canvas.draw.line([canvas._pt(point) for point in plane + [plane[0]]], fill=(120, 135, 160), width=SCALE)
    a, b = (215, 25), (215, 150)
    c, d = (105, 175), (65, 130)
    line_top, line_bottom = (145, 75), (55, 205)
    canvas.line(a, (215, 205))
    canvas.line(line_top, line_bottom)
    canvas.line(a, c, color=RED)
    canvas.line(a, d, color=GREEN)
    canvas.line(b, c, color=(35, 90, 180))
    canvas.right_angle(b, a, c)
    canvas.right_angle(c, b, line_top)
    for point, name, offset in ((a, "A", (6, -14)), (b, "B", (6, -4)), (c, "C", (-18, 0)),
                                (d, "D", (-18, -4)), (line_top, "L", (6, -8)), ((250, 72), "E", (0, 0))):
        canvas.text((point[0] + offset[0], point[1] + offset[1]), name)
        if name != "E" and name != "L":
            canvas.dot(point)
    return canvas.png()


def wall_corner(op, oa, ob):
    canvas = Canvas(300, 250)
    o, p, a, b = (145, 185), (145, 110), (35, 225), (275, 220)
    canvas.polygon([(145, 20), (145, 185), (35, 225), (35, 60)], (232, 232, 232))
    canvas.polygon([(145, 20), (145, 185), (275, 220), (275, 55)], (205, 205, 205))
    canvas.polygon([o, a, b], (238, 211, 170))
    canvas.line((145, 20), o, width=3)
    canvas.line(o, a)
    canvas.line(o, b)
    canvas.line(a, b)
    for point, name, offset in ((p, "P", (-18, -8)), (o, "O", (6, -4)), (a, "A", (-14, 4)), (b, "B", (5, 2))):
        canvas.dot(point)
        canvas.text((point[0] + offset[0], point[1] + offset[1]), name)
    canvas.text((150, 135), op, size=14)
    canvas.text((78, 192), oa, size=14)
    canvas.text((205, 190), ob, size=14)
    return canvas.png()


def semicircle(diameter, height, chord):
    canvas = Canvas(320, 230)
    left, right = (45, 175), (285, 175)
    canvas.draw.arc((left[0] * SCALE, 55 * SCALE, right[0] * SCALE, 295 * SCALE), 180, 360, fill=INK, width=2 * SCALE)
    canvas.line(left, right)
    c = (205, 72)
    canvas.line(right, c, color=RED)
    canvas.line(left, c)
    top = (45, 85)
    canvas.line(left, top, width=3)
    for point, name, offset in ((left, "A", (-16, 4)), (right, "B", (5, 4)), (c, "C", (5, -18)), (top, "P", (-16, -8))):
        canvas.dot(point)
        canvas.text((point[0] + offset[0], point[1] + offset[1]), name)
    canvas.text((145, 180), diameter, size=14)
    canvas.text((20, 125), height, size=14)
    canvas.text((250, 112), chord, size=14)
    return canvas.png()


def point_to_line():
    canvas = Canvas(300, 220)
    a, b, o, c = (45, 175), (190, 125), (120, 115), (120, 25)
    canvas.line((15, 185), (285, 92))
    canvas.line(o, a)
    canvas.line(o, b)
    canvas.line(c, o, width=3)
    canvas.right_angle(o, c, b)
    for point, name, offset in ((a, "A", (-6, 5)), (b, "B", (5, 3)), (o, "O", (6, -2)), (c, "C", (-4, -20)), ((260, 96), "L", (0, 0))):
        canvas.text((point[0] + offset[0], point[1] + offset[1]), name)
    return canvas.png()


def three_rectangles():
    canvas = Canvas(330, 220)
    # Two panels: the arrangement, and the same arrangement with triangle ABC.
    for shift in (0, 165):
        horizontal = [(15 + shift, 105), (75 + shift, 75), (150 + shift, 105), (90 + shift, 135)]
        vertical = [(55 + shift, 35), (105 + shift, 55), (105 + shift, 180), (55 + shift, 160)]
        upright = [(25 + shift, 65), (135 + shift, 65), (135 + shift, 145), (25 + shift, 145)]
        for polygon in (horizontal, upright, vertical):
            canvas.draw.line([canvas._pt(point) for point in polygon + [polygon[0]]], fill=INK, width=2 * SCALE)
    a, b, c = (220, 55), (190, 135), (280, 140)
    canvas.line(a, b, color=RED, dashed=True)
    canvas.line(b, c, color=RED, dashed=True)
    canvas.line(c, a, color=RED, dashed=True)
    for point, name, offset in ((a, "A", (-4, -20)), (b, "B", (-16, -4)), (c, "C", (5, -2))):
        canvas.dot(point)
        canvas.text((point[0] + offset[0], point[1] + offset[1]), name)
    return canvas.png()


def dihedral():
    canvas = Canvas(280, 220)
    o, b, c, a, m = (205, 105), (55, 70), (95, 190), (165, 25), (75, 130)
    canvas.polygon([o, b, c], BLUE)
    for p, q in ((o, b), (b, c), (c, o), (a, b), (a, c), (a, o)):
        canvas.line(p, q)
    canvas.line(b, c, dashed=True, width=1)
    canvas.line(a, m, color=RED)
    canvas.line(o, m, dashed=True)
    for point, name, offset in ((a, "A", (5, -16)), (b, "B", (-18, -8)), (c, "C", (-4, 5)),
                                (o, "O", (6, -6)), (m, "M", (-20, 0))):
        canvas.dot(point)
        canvas.text((point[0] + offset[0], point[1] + offset[1]), name)
    return canvas.png()
