"""Isolated Math 3A U01 angle/radian candidate; no runtime registration."""

from fractions import Fraction
from math import pi
from random import Random


def _pi_tex(coefficient):
    n, d = coefficient.numerator, coefficient.denominator
    if not n:
        return "0"
    sign = "-" if n < 0 else ""
    numerator = (str(abs(n)) if abs(n) != 1 else "") + r"\pi"
    return sign + (numerator if d == 1 else rf"\frac{{{numerator}}}{{{d}}}")


def _frac_tex(value):
    value = Fraction(value)
    return (str(value.numerator) if value.denominator == 1 else
            rf"\frac{{{value.numerator}}}{{{value.denominator}}}")


def _trig(function, degrees):
    # Standard first-quadrant values and quadrantal endpoints, indexed exactly.
    reduced = degrees % 360
    ref = min(reduced % 180, 180 - reduced % 180)
    sin, cos = {
        0: ("0", "1"), 30: (r"\frac{1}{2}", r"\frac{\sqrt{3}}{2}"),
        45: (r"\frac{\sqrt{2}}{2}", r"\frac{\sqrt{2}}{2}"),
        60: (r"\frac{\sqrt{3}}{2}", r"\frac{1}{2}"), 90: ("1", "0"),
    }[ref]
    if function == "sin":
        return ("-" if reduced > 180 and sin != "0" else "") + sin
    if function == "cos":
        return ("-" if 90 < reduced < 270 and cos != "0" else "") + cos
    if ref == 90:
        return "不存在"
    tan = {0: "0", 30: r"\frac{\sqrt{3}}{3}", 45: "1", 60: r"\sqrt{3}"}[ref]
    return ("-" if 90 < reduced < 180 or 270 < reduced < 360 else "") + tan


OPERATIONS = (
    "radian_definition", "signed_degrees_to_radians", "signed_pi_radians_to_degrees",
    "plain_radians_to_degrees_exact", "plain_radians_nearest_degree",
    "coterminal_angles_multi_select", "signed_trig_exact_value",
)


def generate(operation, seed):
    """Return a review payload, not a student-delivery/checker contract."""
    rng = Random(seed)
    sign = rng.choice((-1, 1))
    if operation == "radian_definition":
        radius = rng.randint(2, 12)
        arc = rng.choice([n for n in range(1, 3 * radius) if n != radius])
        angle = Fraction(arc, radius)
        return {"question_text": f"圓半徑為 {radius}，圓心角對應弧長為 {arc}，求圓心角的弧度量。",
                "answer": _frac_tex(angle), "solution": rf"\theta=s/r={arc}/{radius}={_frac_tex(angle)}"}
    if operation in ("signed_degrees_to_radians", "signed_pi_radians_to_degrees"):
        deg = sign * rng.choice((15, 30, 45, 60, 75, 120, 135, 210, 225, 300, 315, 405, 450))
        rad = _pi_tex(Fraction(deg, 180))
        if operation == "signed_degrees_to_radians":
            return {"question_text": rf"將 \({deg}^\circ\) 換成弧度量。", "answer": rad,
                    "solution": rf"{deg}^\circ\cdot\frac{{\pi}}{{180^\circ}}={rad}"}
        return {"question_text": rf"將 \({rad}\) 弧度換成度數。", "answer": str(deg),
                "solution": rf"({rad})\cdot\frac{{180^\circ}}{{\pi}}={deg}^\circ"}
    if operation in ("plain_radians_to_degrees_exact", "plain_radians_nearest_degree"):
        rad = Fraction(sign * rng.choice((1, 2, 3, 5, 7)), rng.choice((1, 2, 4)))
        product = 180 * rad
        exact = ("-" if product < 0 else "") + rf"\frac{{{abs(product)}}}{{\pi}}"
        approx = float(product) / pi
        if operation.endswith("nearest_degree"):
            rounded = round(approx)
            return {"question_text": rf"將 \({_frac_tex(rad)}\) 弧度換成度數，四捨五入到最接近的整數度。",
                    "answer": str(rounded), "solution": rf"{exact}^\circ\approx {approx:.3f}^\circ\approx {rounded}^\circ"}
        return {"question_text": rf"將 \({_frac_tex(rad)}\) 弧度換成度數，以含 \(\pi\) 的精確值表示。",
                "answer": exact, "solution": rf"({_frac_tex(rad)})\cdot\frac{{180^\circ}}{{\pi}}={exact}^\circ"}
    if operation == "coterminal_angles_multi_select":
        mode = rng.choice(("degree", "radian"))
        theta = sign * rng.choice((15, 30, 45, 60, 120, 135, 225, 300))
        multipliers = rng.sample((-3, -2, -1, 1, 2, 3), 5)
        count = rng.choice((2, 3))
        values = [(theta + 360 * k, True) for k in multipliers[:count]]
        values.extend((theta + 360 * k + rng.choice((-90, -30, 30, 90, 180)), False)
                      for k in multipliers[count:])
        rng.shuffle(values)
        view = ((lambda d: rf"{d}^\circ") if mode == "degree"
                else (lambda d: _pi_tex(Fraction(d, 180))))
        return {"question_text": rf"下列哪些角與 \({view(theta)}\) 同界？（多選）",
                "choices": {key: view(value) for key, (value, _) in zip("ABCDE", values)},
                "answer": tuple(key for key, (_, good) in zip("ABCDE", values) if good),
                "solution": (r"角度相減須為 \(360^\circ\) 的整數倍。" if mode == "degree"
                             else r"弧度量相減須為 \(2\pi\) 的整數倍。")}
    if operation == "signed_trig_exact_value":
        func = rng.choice(("sin", "cos", "tan"))
        deg = sign * rng.choice((30, 45, 60, 90, 120, 135, 150, 180, 210, 225, 240, 270, 300, 315, 330, 390))
        rad = _pi_tex(Fraction(deg, 180))
        ans = _trig(func, deg)
        return {"question_text": rf"求 \(\{func}({rad})\) 的精確值；若無定義請填「不存在」。",
                "answer": ans, "solution": rf"{deg}^\circ\equiv {deg % 360}^\circ\pmod{{360^\circ}}；化成同界角再用單位圓取值。"}
    raise ValueError(f"Unknown Math 3A U01 operation: {operation}")
