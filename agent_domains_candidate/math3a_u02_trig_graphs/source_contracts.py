"""Source-pinned Math 3A Unit 2 candidates. No runtime registration."""
from __future__ import annotations

from collections.abc import Mapping
from functools import lru_cache
from hashlib import sha256
import json
import re
from fractions import Fraction
from math import pi as fpi
from pathlib import Path
from random import Random

from sympy import Rational, pi, simplify

from . import checkers, domain, figures

ROOT = Path(__file__).resolve().parents[2]
@lru_cache(maxsize=1)
def _fixture_rows():
    snap = json.loads((ROOT / "instance/u02_verified_source/verified-stage1.json").read_text(encoding="utf-8"))
    return {row["id"]: row for row in snap["rows"]}


class _LocalFixtureRows(Mapping):
    """Explicit candidate fixture API; promoted builds do not touch this mapping."""

    def __getitem__(self, key):
        return _fixture_rows()[key]

    def __iter__(self):
        return iter(_fixture_rows())

    def __len__(self):
        return len(_fixture_rows())


ROWS = _LocalFixtureRows()
DRAWING_ORIGINAL = {2101380, 2101391, 2101383, 2101394, 2101386, 2101397, 2101399}
YES_NO = [{"label": "A", "text": "○"}, {"label": "B", "text": "╳"}]


def _row(source):
    sid = source["id"] if isinstance(source, dict) else int(source)
    row = ROWS[sid]
    if isinstance(source, dict):
        if (source.get("problem_text") != row["problem_text"] or source.get("skill_id") != row["skill_id"]
                or source.get("source_label") != row["source_label"]
                or source.get("linked_example") != row["linked_example"]):
            raise ValueError("Unit 2 source identity changed")
    return row


def _choice_payload(stem, choices, answer, steps, *, multi=False):
    labels = "ABCDE"
    packed = [{"label": labels[i], "text": text} for i, text in enumerate(choices)]
    return {
        "question_text": stem, "choices": packed, "answer": answer,
        "presentation_mode": "multi_choice" if multi else "single_choice",
        "answer_type": "multi_choice" if multi else "single_choice",
        "answer_contract": {
            "answer_type": "multi_choice" if multi else "single_choice",
            "checker": "choice_label_checker",
            "equivalence_type": "unordered_solution_set" if multi else "choice_label",
            "suppress_answer_format_example": True,
        },
        "explanation_steps": steps, "reference_solution": steps,
    }


def _parts_payload(stem, parts, steps):
    answer = {key: value for key, _, value, _ in parts}
    contract_parts = []
    for key, label, value, checker in parts:
        contract_parts.append({
            "key": key, "label": label, "display_label": label,
            "checker": checker, "expected_answer": value,
        })
    return {
        "question_text": stem, "answer": answer, "presentation_mode": "multiple_inputs",
        "answer_type": "multi_part",
        "answer_contract": {
            "answer_type": "multi_part", "checker": "multi_part_answer_checker",
            "equivalence_type": "multi_part_answer", "order_matters": True,
            "parts": contract_parts, "suppress_answer_format_example": True,
        },
        "explanation_steps": steps, "reference_solution": steps,
    }


def _short(stem, answer, steps, checker="expression_equivalence_checker"):
    return {
        "question_text": stem, "answer": answer, "presentation_mode": "short_answer",
        "answer_type": "short_answer",
        "answer_contract": {
            "answer_type": "short_answer", "checker": checker,
            "suppress_answer_format_example": True,
        },
        "explanation_steps": steps, "reference_solution": steps,
    }


def _attach(q, row, seed, **extra):
    q.update(
        textbook_example_id=row["id"], component_id=f"src_{row['id']}",
        skill_id=row["skill_id"], source_label=row["source_label"],
        linked_example=row["linked_example"], seed=seed, graded=True,
        correct_answer=q["answer"],
    )
    q.update(extra)
    if q.get("image_base64"):
        q["visual_spec"] = {"kind": "image", "usage": "practice_scratchpad_background"}
        q["requires_handwriting"] = True
    return q


def _orig_image(row):
    if not row["images"]:
        return None
    if "_verified_image_loader" in row:
        digest = row["images"][0]["sha256"]
        loader = row["_verified_image_loader"]
        if loader is None:
            raise ValueError(f"Required source figure unavailable for {row['id']}")
        return figures.verified_png_b64(loader(row["id"], 0, digest), digest)
    return figures.load_snapshot(row["images"][0]["file"])


def _drawing_original(row, seed, parts, steps, figure=None):
    q = _parts_payload(row["problem_text"], parts, steps)
    q["drawing_ungraded"] = True
    q["generator_mode"] = "original_fallback"
    q["figure_facts"] = {"mode": "original", "source_id": row["id"]}
    image = figure or _orig_image(row) or figures.plot_reference_wave("sin")
    return _attach(q, row, seed, image_base64=image)


def build_verified_row(source, seed, *, pin, load_figure=None):
    """Build from an already scoped DB source, without reading a candidate snapshot.

    The caller checks curriculum, volume, chapter, and selects the trusted pin
    by source ID. Only an injected server-approved figure loader may supply media.
    """
    source_id = source.get("id")
    label = source.get("source_description")
    stem = source.get("problem_text")
    if type(source_id) is not int or not isinstance(label, str) or not isinstance(stem, str):
        raise ValueError("Malformed Unit 2 source")
    match = re.search(r"(?:\[| \| )linked_example=([^|\]]+)", label)
    label_link = match.group(1).strip() if match else None
    if (label != pin.get("source_label") or source.get("skill_id") != pin.get("skill")
            or source.get("linked_example", label_link) != label_link
            or label_link != pin.get("linked_example")
            or sha256(stem.encode("utf-8")).hexdigest() != pin.get("stem_sha256")):
        raise ValueError("Unit 2 source identity changed")
    digests = pin.get("figure_sha256")
    if not isinstance(digests, list) or not all(isinstance(h, str) and re.fullmatch(r"[0-9a-f]{64}", h) for h in digests):
        raise ValueError("Malformed Unit 2 figure pins")
    row = {"id": source_id, "source_label": label.partition(" [source_type=")[0], "skill_id": pin["skill"], "linked_example": label_link,
           "problem_text": stem, "images": [{"sha256": h} for h in digests], "_verified_image_loader": load_figure}
    return _build_row_context(row, seed)


def build_row(source, seed):
    return _build_row_context(_row(source), seed)


def _build_row_context(row, seed):
    sid, rng = row["id"], Random(seed)
    builders = {
        2101390: _p_sine_properties, 2101380: _ex1, 2101391: _pr2, 2101381: _ex2,
        2101392: _pr3, 2101382: _ex3, 2101393: _pr4, 2101383: _ex4, 2101394: _pr5,
        2101384: _ex5, 2101395: _pr6, 2101385: _ex6, 2101396: _pr7, 2101386: _ex7,
        2101397: _pr8, 2101387: _ex8, 2101398: _pr9, 2101399: _pr10, 2101388: _ex9,
        2101400: _pr11, 2101389: _ex10, 2101401: _pr12, 2101402: _pr13,
        2101403: _tf1, 2101404: _tf2, 2101405: _tf3, 2101406: _tf4, 2101418: _tf5,
        2101407: _b1, 2101408: _b2, 2101409: _b3, 2101410: _b4, 2101411: _b5,
        2101412: _b6, 2101413: _b7, 2101414: _b8, 2101415: _adv9, 2101416: _adv10,
        2101419: _adv11, 2101417: _adv12,
    }
    q = builders[sid](row, rng, seed)
    q.setdefault("generator_mode", "variant")
    q.setdefault("figure_facts", {})
    return q


def _p_sine_properties(row, rng, seed):
    claims = [
        (r"\(y=\sin x\) 的最大值是 1", True),
        (r"\(y=\sin x\) 的最小值是 0", False),
        (r"\(y=\sin x\) 的週期是 \(2\pi\)", True),
        (r"\(y=\sin x\) 的圖形對稱於 y 軸", False),
    ]
    stem = row["problem_text"]
    if seed:
        amp = rng.choice((1, 2, 3))
        claims = [
            (rf"\(y={amp}\sin x\) 的最大值是 {amp}", True),
            (rf"\(y={amp}\sin x\) 的最小值是 0", False),
            (rf"\(y=\sin {rng.choice((2, 3))}x\) 的週期是 \(2\pi\)", False),
            (r"\(y=\cos x\) 的圖形對稱於 y 軸", True),
        ]
        rng.shuffle(claims)
        stem = "選出所有正確的選項。\n" + "\n".join(f"({i}){t}" for i, t in enumerate((c[0] for c in claims), 1))
    texts = [c[0] for c in claims]
    answer = ["ABCD"[i] for i, c in enumerate(claims) if c[1]]
    q = _choice_payload(stem, texts, answer, ["逐項核對最大值、最小值、週期與奇偶對稱。"], multi=True)
    q["figure_facts"] = {"claims": [(t, v) for t, v in claims]}
    return _attach(q, row, seed)


def _ex1(row, rng, seed):
    return _drawing_original(row, seed, [
        ("p1_period", "(1)週期", r"2\pi", "expression_equivalence_checker"),
        ("p1_max", "(1)最大值", "2", "expression_equivalence_checker"),
        ("p1_min", "(1)最小值", "0", "expression_equivalence_checker"),
        ("p2_period", "(2)週期", r"2\pi", "expression_equivalence_checker"),
        ("p2_max", "(2)最大值", "1", "expression_equivalence_checker"),
        ("p2_min", "(2)最小值", "-1", "expression_equivalence_checker"),
    ], ["上下平移不改週期；左右平移不改振幅。",
        r"(1) 最大值 2、最小值 0、週期 \(2\pi\)。",
        r"(2) 最大值 1、最小值 -1、週期 \(2\pi\)。"],
        figures.plot_reference_wave("sin"))


def _pr2(row, rng, seed):
    return _drawing_original(row, seed, [
        ("p1_period", "(1)週期", r"2\pi", "expression_equivalence_checker"),
        ("p1_max", "(1)最大值", "0", "expression_equivalence_checker"),
        ("p1_min", "(1)最小值", "-2", "expression_equivalence_checker"),
        ("p2_period", "(2)週期", r"2\pi", "expression_equivalence_checker"),
        ("p2_max", "(2)最大值", "1", "expression_equivalence_checker"),
        ("p2_min", "(2)最小值", "-1", "expression_equivalence_checker"),
    ], [r"(1) 向下平移 1，最大值 0、最小值 -2。", r"(2) 向左平移 \(\pi/2\)。"])


def _shift_select(row, rng, seed, phase_choices):
    phase = rng.choice(phase_choices)
    left, right = domain.sine_shift_equivalents(phase)
    other = simplify(2 * pi - phase)
    options = [
        rf"往左平移 \({domain.tex_pi(left)}\) 單位",
        rf"往右平移 \({domain.tex_pi(left)}\) 單位",
        rf"往左平移 \({domain.tex_pi(other)}\) 單位",
        rf"往右平移 \({domain.tex_pi(other)}\) 單位",
    ]
    stem = row["problem_text"] if not seed else (
        rf"試問 \(y=\sin\left(x+{domain.tex_pi(phase)}\right)\) 的圖形如何由 \(y=\sin x\) 的圖形平移得到？"
        "選出所有正確的選項。\n" + "\n".join(f"({i}){t}" for i, t in enumerate(options, 1)))
    q = _choice_payload(stem, options, ["A", "D"],
                        [rf"左移 \({domain.tex_pi(left)}\) 或右移 \({domain.tex_pi(other)}\)。"], multi=True)
    q["figure_facts"] = {"phase": str(phase), "left": str(left), "right_alt": str(other)}
    return _attach(q, row, seed)


def _ex2(row, rng, seed):
    return _shift_select(row, rng, seed, (3 * pi / 4,) if not seed else (3 * pi / 4, 2 * pi / 3, 5 * pi / 6, 3 * pi / 5))


def _pr3(row, rng, seed):
    return _shift_select(row, rng, seed, (pi / 5,) if not seed else (pi / 5, pi / 4, pi / 6, 2 * pi / 5))


def _phase_from_graph(row, rng, seed, form):
    if not seed:
        h = 2 * pi / 3 if form == "minus" and row["id"] == 2101382 else (
            3 * pi / 5 if form == "plus" else 7 * pi / 5)
    else:
        dens = (3, 4, 5, 6)
        den = rng.choice(dens)
        k = rng.choice([n for n in range(1, 2 * den) if n != den])
        h = simplify(pi * Rational(k, den))
    start = h if form == "minus" else -h
    if not seed and row["id"] == 2101415:
        start -= 2 * pi
    end = start + 2 * pi
    image = _orig_image(row) if not seed else _plot_shifted(form, h, start, end)
    stem = row["problem_text"] if not seed else (
        rf"已知右圖為 \(y=\sin\left(x{' -' if form=='minus' else ' +'}h\right)\) 一個週期的圖形，"
        rf"其中 \(0<h<2\pi\)，求 h 的值。")
    z = domain.tex_pi(start)
    root = rf"圖上每週期的起點 \(x={z}\) 由負向正通過 x 軸。"
    relation = r"將起點加減整數倍 \(2\pi\)，取 \(0<h<2\pi\) 的代表值。" if form == "minus" else r"在起點 \(x=-h\) 時，正弦的角度是 0。"
    q = _short(stem, domain.tex_pi(h), [root, relation, rf"所以 \(h={domain.tex_pi(h)}\)。"])
    q["figure_facts"] = {"form": form, "h": str(h), "start": str(start), "end": str(end)}
    return _attach(q, row, seed, image_base64=image)


def _plot_shifted(form, h, start, end):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (560, 280), "white")
    draw = ImageDraw.Draw(im)
    font = figures._font(15)
    px = figures._axes(draw, (36, 16, 544, 252), (min(float(start), 0) - 0.4, float(end) + 0.65), (-1.7, 1.8), font)
    pts = []
    for i in range(241):
        x = float(start) + float(end - start) * i / 240
        y = __import__("math").sin(x - float(start))
        pts.append(px(x, y))
    draw.line(pts, fill=figures.CURVE, width=3)
    for val in (start, end):
        xx, yy = px(float(val), 0)
        draw.text((xx, yy + 16), domain.pi_label(val), fill=figures.INK, font=font, anchor="mm")
    return figures.png_b64(im)


def _ex3(row, rng, seed):
    return _phase_from_graph(row, rng, seed, "minus")


def _pr4(row, rng, seed):
    return _phase_from_graph(row, rng, seed, "plus")


def _ex4(row, rng, seed):
    return _drawing_original(row, seed, [
        ("p1_period", "(1)週期", r"2\pi", "expression_equivalence_checker"),
        ("p1_max", "(1)最大值", "2", "expression_equivalence_checker"),
        ("p1_min", "(1)最小值", "-2", "expression_equivalence_checker"),
        ("p2_period", "(2)週期", r"\pi", "expression_equivalence_checker"),
        ("p2_max", "(2)最大值", "1", "expression_equivalence_checker"),
        ("p2_min", "(2)最小值", "-1", "expression_equivalence_checker"),
    ], [r"(1) 振幅變 2 倍。", r"(2) 週期變為一半。"], figures.plot_reference_wave("sin"))


def _pr5(row, rng, seed):
    return _drawing_original(row, seed, [
        ("p1_period", "(1)週期", r"2\pi", "expression_equivalence_checker"),
        ("p1_max", "(1)最大值", r"\frac{1}{2}", "expression_equivalence_checker"),
        ("p1_min", "(1)最小值", r"-\frac{1}{2}", "expression_equivalence_checker"),
        ("p2_period", "(2)週期", r"4\pi", "expression_equivalence_checker"),
        ("p2_max", "(2)最大值", "1", "expression_equivalence_checker"),
        ("p2_min", "(2)最小值", "-1", "expression_equivalence_checker"),
    ], [r"(1) 振幅減半。", r"(2) 週期變為 2 倍。"])


def _ex5(row, rng, seed):
    a, den = (4, 3) if not seed else (rng.choice((2, 3, 4, 5)), rng.choice((2, 3, 4)))
    period = domain.period_of(Rational(1, den))
    stem = row["problem_text"] if not seed else rf"求 \(y={a}\sin\left(\frac{{x}}{{{den}}}\right)\) 的週期、最大值及最小值。"
    q = _parts_payload(stem, [
        ("period", "週期", domain.tex_pi(period), "expression_equivalence_checker"),
        ("max", "最大值", str(a), "expression_equivalence_checker"),
        ("min", "最小值", str(-a), "expression_equivalence_checker"),
    ], [rf"週期 \(2\pi/(1/{den})={domain.tex_pi(period)}\)，振幅 {a}。"])
    q["figure_facts"] = {"a": a, "b": f"1/{den}"}
    return _attach(q, row, seed)


def _pr6(row, rng, seed):
    period = 3 * pi if not seed else rng.choice((3 * pi, 4 * pi, 5 * pi, 6 * pi, pi))
    b = simplify(2 * pi / period)
    stem = row["problem_text"] if not seed else rf"已知 \(y=\sin bx\) 的週期為 \({domain.tex_pi(period)}\)，其中 \(b>0\)，求 b 的值。"
    q = _short(stem, domain.tex_pi(b) if b.has(pi) else str(b),
               [rf"\(b=2\pi/T={domain.tex_pi(b)}\)。"])
    q["figure_facts"] = {"period": str(period), "b": str(b)}
    return _attach(q, row, seed)


def _ex6(row, rng, seed):
    a, b = (2, 3) if not seed else (rng.choice((2, 3, 4)), rng.choice((2, 3, 4)))
    period = domain.period_of(b)
    image = _orig_image(row) if not seed else _plot_asinbx(a, b)
    stem = row["problem_text"] if not seed else rf"已知右圖為 \(y=a\sin bx\) 一個週期的圖形，其中 \(a>0,\ b>0\)，求 a 與 b 的值。"
    q = _parts_payload(stem, [
        ("a", "a", str(a), "expression_equivalence_checker"),
        ("b", "b", str(b), "expression_equivalence_checker"),
    ], [rf"振幅 {a}，週期 \({domain.tex_pi(period)}\)，故 b={b}。"])
    q["figure_facts"] = {"a": a, "b": b, "period": str(period)}
    return _attach(q, row, seed, image_base64=image)


def _plot_asinbx(a, b):
    from math import sin
    from PIL import Image, ImageDraw
    period_exact = domain.period_of(b)
    period = float(period_exact)
    b = float(b)
    im = Image.new("RGB", (520, 280), "white")
    draw = ImageDraw.Draw(im)
    font = figures._font(15)
    px = figures._axes(draw, (36, 16, 504, 252), (-0.3, period + 0.4), (-a - 0.6, a + 0.8), font)
    pts = [px(period * i / 240, a * sin(b * period * i / 240)) for i in range(241)]
    draw.line(pts, fill=figures.CURVE, width=3)
    xx, yy = px(period, 0)
    draw.text((xx, yy + 16), domain.pi_label(period_exact), fill=figures.INK, font=font, anchor="mm")
    for level in (a, -a):
        x, y = px(0, level)
        draw.line([(x-4, y), (x+4, y)], fill=figures.AXIS)
        draw.text((x-7, y), str(level), fill=figures.INK, font=font, anchor="rm")
    return figures.png_b64(im)


def _pr7(row, rng, seed):
    b = Rational(2, 5) if not seed else rng.choice((Rational(1, 2), Rational(2, 5), Rational(1, 3), Rational(2, 3)))
    period = domain.period_of(b)
    image = _orig_image(row) if not seed else _plot_asinbx(1, b)
    stem = row["problem_text"] if not seed else r"已知右圖為 \(y=\sin bx\) 一個週期的圖形，其中 \(b>0\)，求 b 的值。"
    ans = domain.tex_pi(b) if getattr(b, "has", lambda *_: False)(pi) else (
        str(b) if not isinstance(b, Rational) or b.q == 1 else rf"\frac{{{b.p}}}{{{b.q}}}")
    if isinstance(b, Rational):
        ans = str(b.p) if b.q == 1 else rf"\frac{{{b.p}}}{{{b.q}}}"
    q = _short(stem, ans, [rf"由週期 \({domain.tex_pi(period)}\) 得 \(b={ans}\)。"])
    q["figure_facts"] = {"b": str(b), "period": str(period)}
    return _attach(q, row, seed, image_base64=image)


def _ex7(row, rng, seed):
    return _drawing_original(row, seed, [
        ("period", "週期", r"\pi", "expression_equivalence_checker"),
        ("max", "最大值", "4", "expression_equivalence_checker"),
        ("min", "最小值", "-2", "expression_equivalence_checker"),
    ], [r"改寫為 \(3\sin(2(x+\pi/3))+1\)，週期 \(\pi\)，最大值 4，最小值 -2。"],
        figures.plot_reference_wave("sin"))


def _pr8(row, rng, seed):
    return _drawing_original(row, seed, [
        ("period", "週期", r"4\pi", "expression_equivalence_checker"),
        ("max", "最大值", "0", "expression_equivalence_checker"),
        ("min", "最小值", "-4", "expression_equivalence_checker"),
    ], [r"週期 \(4\pi\)，最大值 0，最小值 -4。"])


def _ex8(row, rng, seed):
    period = 29.5 if not seed else rng.choice((28, 29.5, 30, 31))
    amp, mid = (50, 50) if not seed else rng.choice(((40, 50), (50, 50), (30, 40)))
    span = 2 * period
    params = domain.moon_parameters(period, amp, mid)
    image = _orig_image(row) if not seed else figures.plot_model_wave(
        period=float(period), amplitude=amp, midline=mid, span=float(span))
    labels = [period / 2, period, period + 1, 3 * period / 2, span]
    if seed:
        rng.shuffle(labels)
    correct = labels.index(period)
    stem = row["problem_text"] if not seed else (
        rf"圖中正弦模型 \(y=a\sin bx+c\) 的橫軸單位為天，縱軸為百分比。"
        rf"已知圖上標出跨距 {span:g} 天，且 a,b,c 為正。" "\n"
        rf"(1) 週期為下列何者？" "\n"
        + "\n".join(f"{'①②③④⑤'[i]}{labels[i]:g}天" for i in range(5))
        + "\n(2) 求 a,b。\n(3) 求 c。")
    q = _parts_payload(stem, [
        ("period_choice", "(1)", "C" if not seed else "ABCDE"[correct], "choice_label_checker"),
        ("a", "a", str(params["a"]), "expression_equivalence_checker"),
        ("b", "b", domain.tex_pi(params["b"]), "expression_equivalence_checker"),
        ("c", "c", str(params["c"]), "expression_equivalence_checker"),
    ], [rf"週期 {period:g} 天，振幅 {amp}，中線 {mid}。"])
    shown = ["14.75天", "28天", "29.5天", "30天", "59天"] if not seed else [f"{labels[i]:g}天" for i in range(5)]
    q["answer_contract"]["parts"][0]["choices"] = [
        {"label": "ABCDE"[i], "text": shown[i]} for i in range(5)
    ]
    q["choices"] = q["answer_contract"]["parts"][0]["choices"]
    q["figure_facts"] = {"period": period, "span": span, "a": amp, "c": mid, "labels": labels}
    return _attach(q, row, seed, image_base64=image)


def _pr9(row, rng, seed):
    blade, hub, seconds = (40, 67, 4) if not seed else (
        rng.choice((30, 36, 40, 45)), rng.choice((60, 67, 70, 72)), rng.choice((3, 4, 5, 6)))
    params = domain.turbine_parameters(blade, hub, seconds)
    image = _orig_image(row) if not seed else figures.plot_turbine(blade, hub)
    stem = row["problem_text"] if not seed else (rf"風力發電機葉片長 {blade} 公尺，旋轉中心離地 {hub} 公尺。"
            rf"P 點逆時針轉一圈需 {seconds} 秒，開始時 P 在最高點。"
            rf"高度 \(y=a\sin\left(bx+\frac{{\pi}}{{2}}\right)+c\)，a,b>0。求 a,b,c。")
    q = _parts_payload(stem, [
        ("a", "a", str(params["a"]), "expression_equivalence_checker"),
        ("b", "b", domain.tex_pi(params["b"]), "expression_equivalence_checker"),
        ("c", "c", str(params["c"]), "expression_equivalence_checker"),
    ], [rf"振幅即葉片長，中線即軸心高度，週期 {seconds} 秒。"])
    q["figure_facts"] = {"blade": blade, "hub": hub, "seconds": seconds}
    return _attach(q, row, seed, image_base64=image)


def _pr10(row, rng, seed):
    return _drawing_original(row, seed, [
        ("p1_max", "(1)最大值", "3", "expression_equivalence_checker"),
        ("p1_min", "(1)最小值", "1", "expression_equivalence_checker"),
        ("p1_period", "(1)週期", r"2\pi", "expression_equivalence_checker"),
        ("p2_max", "(2)最大值", "3", "expression_equivalence_checker"),
        ("p2_min", "(2)最小值", "-3", "expression_equivalence_checker"),
        ("p2_period", "(2)週期", r"2\pi", "expression_equivalence_checker"),
    ], [r"(1) 上移 2。", r"(2) 振幅 3。"])


def _compare(row, rng, seed, fn):
    xs = [1, 2, 3, 4] if not seed else rng.sample([1, 2, 3, 4, 5, 0.5, 1.2, 2.5], 4)
    names = list("abcd")
    order = domain.compare_values(fn, list(zip(names, xs)))
    stem = row["problem_text"] if not seed else (
        rf"利用 \(y=\{fn} x\) 的圖形比較 "
        + "，".join(rf"\( {n}={fn} {x}\)" for n, x in zip(names, xs))
        + " 的大小。")
    q = _short(stem, order, [rf"在 \(y={fn} x\) 圖上比較高度，得 {order}。"],
               "ordered_inequality_checker")
    q["figure_facts"] = {"fn": fn, "xs": xs, "order": order}
    return _attach(q, row, seed, image_base64=figures.plot_reference_wave(fn, xmin=-0.5, xmax=6, ymin=-1.4, ymax=1.6))


def _ex9(row, rng, seed):
    return _compare(row, rng, seed, "sin")


def _pr11(row, rng, seed):
    return _compare(row, rng, seed, "cos")


def _ex10(row, rng, seed):
    probe, end = (0, 2*pi) if not seed else rng.choice(
        ((0, pi), (pi/3, pi), (pi, 2*pi), (5*pi/3, 2*pi), (pi/2, 5*pi/3)))
    is_root = probe in (pi/3, 5*pi/3)
    count = sum(1 for root in (pi/3, 5*pi/3) if root <= end)
    stem = row["problem_text"] if not seed else (
        r"對於方程式 \(\cos(x+\pi)=\cos x+\cos\pi\)，試回答下列問題：" "\n"
        rf"(1) \(x={domain.tex_pi(probe)}\) 是否為此方程式的解？請填「是」或「否」。" "\n"
        rf"(2) 利用 \(y=\cos x\) 的圖形，求在 \(0\le x\le {domain.tex_pi(end)}\) 範圍內解的個數。")
    q = _parts_payload(stem, [
        ("is_root", "(1)是或否", "是" if is_root else "否", "expression_equivalence_checker"),
        ("count", "(2)解的個數", str(count), "expression_equivalence_checker"),
    ], [rf"方程式化為 \(\cos x=\frac{{1}}{{2}}\)。先代入 \(x={domain.tex_pi(probe)}\) 檢查。",
        rf"再數指定區間內餘弦圖形與水平線的交點，共 {count} 個。"])
    q["figure_facts"] = {"equation": "cos(x+pi)=cos(x)-1", "count": count,
                         "probe": str(probe), "end": str(end), "probe_is_root": is_root,
                         "zero_is_root": False}
    return _attach(q, row, seed, image_base64=figures.plot_reference_wave("cos", xmin=0, xmax=float(end)))


def _pr12(row, rng, seed):
    den = 10 if not seed else rng.choice((8, 10, 12, 9))
    count = domain.count_sine_line(den)
    stem = row["problem_text"] if not seed else rf"已知 \(x\ge 0\)，利用 \(y=\sin x\) 的圖形求方程式 \(\sin x=\frac{{x}}{{{den}}}\) 解的個數。"
    q = _short(stem, str(count), [rf"在 \(0\le x\le {den}\) 畫直線 \(y=x/{den}\)，交點共 {count} 個。"])
    q["figure_facts"] = {"den": den, "count": count}
    image = _orig_image(row) if not seed else figures.plot_reference_wave(
        "sin", xmin=0, xmax=max(6 * fpi, den + 1), ymin=-1.6, ymax=1.6)
    return _attach(q, row, seed, image_base64=image)


def _pr13(row, rng, seed):
    lo, hi = (0, 4) if not seed else rng.choice(((0,1), (0,2), (1,3), (2,4), (0,3)))
    count = sum(lo <= j < hi for j in (0,1))
    stem = row["problem_text"] if not seed else (
        rf"函數 \(y=\tan x\) 與 \(y=\cos x\) 在 "
        rf"\({domain.tex_pi(lo*pi/2)}<x<{domain.tex_pi(hi*pi/2)}\) 內的交點共有幾個？")
    q = _short(stem, str(count), [
        rf"當 \(\cos x\ne 0\) 時，等式化為 \(\sin x=\cos^2 x\)。第二象限和第一象限各有一個交點，後兩象限沒有。",
        rf"只數題目指定範圍內的交點，共 {count} 個。"])
    q["figure_facts"] = {"count": count, "lo_quarter": lo, "hi_quarter": hi}
    return _attach(q, row, seed)


def _tf(row, rng, seed, claim, truthful, reason):
    stem = row["problem_text"] if not seed else ("下列敘述對的打「○」，錯的打「╳」。\n" + claim)
    q = _choice_payload(stem, ["○", "╳"], "A" if truthful else "B", [reason])
    q["figure_facts"] = {"truthful": truthful, "claim": claim}
    return _attach(q, row, seed)


def _tf1(row, rng, seed):
    a, b = (2, 3) if not seed else (rng.choice((2, 3, 4)), rng.choice((2, 3, 4)))
    truthful = rng.choice((True, False)) if seed else True
    claimed = a if truthful else a + 1
    return _tf(row, rng, seed, rf"函數 \(y={a}\sin {b}x\) 的最大值為 {claimed}。",
               truthful, rf"最大值為 {a}。")


def _tf2(row, rng, seed):
    a, b = (2, 3) if not seed else (rng.choice((2, 3, 4)), rng.choice((2, 3, 4)))
    truthful = rng.choice((True, False)) if seed else True
    period = domain.period_of(b)
    claimed = domain.tex_pi(period) if truthful else domain.tex_pi(period * 2)
    return _tf(row, rng, seed, rf"函數 \(y={a}\sin {b}x\) 的週期為 \({claimed}\)。",
               truthful, rf"週期為 \({domain.tex_pi(period)}\)。")


def _tf3(row, rng, seed):
    # y=2 cos 3x is symmetric about maxima/minima, not about zeros such as π/6
    truthful = False if not seed else rng.choice((True, False))
    axis = r"\frac{\pi}{3}" if truthful else r"\frac{\pi}{6}"
    if seed and truthful:
        axis = rng.choice((r"0", r"\frac{\pi}{3}", r"\frac{2\pi}{3}"))
    return _tf(row, rng, seed, rf"函數 \(y=2\cos 3x\) 的圖形對稱於直線 \(x={axis}\)。",
               truthful, r"餘弦圖對稱於通過最高點或最低點的鉛直線。")


def _tf4(row, rng, seed):
    truthful = False if not seed else rng.choice((True, False))
    claim = r"函數 \(y=2\cos 3x\) 的圖形對稱於原點。" if not truthful else r"函數 \(y=2\sin 3x\) 的圖形對稱於原點。"
    return _tf(row, rng, seed, claim, truthful, r"正弦為奇函數，餘弦為偶函數。")


def _tf5(row, rng, seed):
    k = 100 if not seed else rng.choice((5, 20, 100, -8))
    truth = True if not seed else rng.choice((True, False))
    wording = "有交點" if truth else "沒有交點"
    return _tf(row, rng, seed, rf"函數 \(y=\tan x\) 與 \(y={k}\) 的圖形{wording}。",
               truth, r"正切函數的值域是全體實數，因此與每條水平線都有交點。")


def _b1(row, rng, seed):
    invert = bool(seed and rng.choice((True, False)))
    image = _orig_image(row) if not seed else figures.plot_reference_wave(
        "cos", amplitude=-1 if invert else 1, show_label=False, xmin=-2*fpi, xmax=4*fpi)
    options = [
        r"\(y=\sin\left(x-\frac{\pi}{2}\right)\)",
        r"\(y=\sin\left(x+\frac{\pi}{2}\right)\)",
        r"\(y=\sin\left(x-\frac{3\pi}{2}\right)\)" if not invert else r"\(y=\sin\left(x+\frac{3\pi}{2}\right)\)",
        r"\(y=\sin x+1\)",
    ]
    stem = row["problem_text"] if not seed else (
        "右圖可以是哪個函數的圖形？選出所有正確的選項。")
    q = _choice_payload(stem, options, ["A", "C"] if invert else ["B", "C"],
        [r"圖形是 \(y=-\cos x=\sin(x-\pi/2)=\sin(x+3\pi/2)\)。" if invert
         else r"圖形是 \(y=\cos x=\sin(x+\pi/2)=\sin(x-3\pi/2)\)。"], multi=True)
    q["figure_facts"] = {"shows": "-cos" if invert else "cos"}
    return _attach(q, row, seed, image_base64=image)


def _fn_tex(a, b, c, fn):
    coef = "" if a == 1 else str(a)
    if b == 1:
        arg = "x"
    elif isinstance(b, Rational) and b.p == 1:
        arg = rf"\frac{{x}}{{{b.q}}}"
    else:
        arg = f"{b}x"
    tail = f"+{c}" if c > 0 else (str(c) if c else "")
    return rf"{coef}\{fn} {arg}{tail}" if (b == 1 and c == 0 and a == 1) else (
        rf"{coef}\{fn}\left({arg}\right){tail}" if b != 1 or c else rf"{coef}\{fn} {arg}")


def _period_triplet(row, rng, seed, items):
    parts, steps, facts = [], [], []
    lines = ["求下列各函數的週期、最大值及最小值："]
    for i, (a, b, c, fn, *shifts) in enumerate(items, 1):
        shift = shifts[0] if shifts else 0
        period = domain.period_of(b)
        mx, mn = abs(a) + c, -abs(a) + c
        expression = _fn_tex(a, b, c, fn)
        if shift:
            coeff = "" if a == 1 else str(a)
            freq = "" if b == 1 else str(b)
            c_term = f"{c:+d}" if c else ""
            sign = "+" if shift > 0 else "-"
            expression = rf"{coeff}\{fn}\left({freq}x{sign}{domain.tex_pi(abs(shift))}\right){c_term}"
        lines.append(rf"({i})\(y={expression}\)。")
        parts += [
            (f"p{i}_period", f"({i})週期", domain.tex_pi(period), "expression_equivalence_checker"),
            (f"p{i}_max", f"({i})最大值", str(mx), "expression_equivalence_checker"),
            (f"p{i}_min", f"({i})最小值", str(mn), "expression_equivalence_checker"),
        ]
        steps.append(rf"({i}) 週期 \({domain.tex_pi(period)}\)，最大值 {mx}，最小值 {mn}。")
        facts.append({"a": str(a), "b": str(b), "c": str(c), "fn": fn, "shift": str(shift)})
    q = _parts_payload(row["problem_text"] if not seed else "\n".join(lines), parts, steps)
    q["figure_facts"] = {"items": facts}
    return _attach(q, row, seed)


def _b2(row, rng, seed):
    if not seed:
        items = [(3, 1, 0, "sin"), (1, Rational(1, 3), 0, "sin"), (5, 3, 0, "sin")]
    else:
        items = [(rng.choice((2, 3, 4)), 1, 0, "sin"),
                 (1, Rational(1, rng.choice((2, 3, 4))), 0, "sin"),
                 (rng.choice((3, 5, 6)), rng.choice((2, 3, 4)), 0, "sin")]
    return _period_triplet(row, rng, seed, items)


def _b3(row, rng, seed):
    options = [
        r"\(y=\sin\left(x-\frac{\pi}{3}\right)\)",
        r"\(y=\sin 2x\)",
        r"\(y=5\sin x\)",
        r"\(y=\cos x\)",
    ]
    if seed:
        options = [
            rf"\(y=\sin\left(x-\frac{{\pi}}{{{rng.choice((3,4,5,6))}}}\right)\)",
            rf"\(y=\sin {rng.choice((2,3))}x\)",
            rf"\(y={rng.choice((4,5,6))}\sin x\)",
            r"\(y=\cos x\)",
        ]
    stem = row["problem_text"] if not seed else (
        r"下列哪些函數經過左右或上下平移後會與 \(y=\sin x\) 的圖形重合？" "\n" + "\n".join(
            f"({i}){t}" for i, t in enumerate(options, 1)))
    q = _choice_payload(stem, options, ["A", "D"],
                        ["只有同週期、同振幅的平移可以重合。"], multi=True)
    q["figure_facts"] = {"options": options}
    return _attach(q, row, seed)


def _b4(row, rng, seed):
    if not seed:
        items = [(4, 1, 2, "cos"), (1, 3, 0, "sin", -pi/2), (2, 1, -1, "cos", pi/3)]
    else:
        items = [(rng.choice((3, 4, 5)), 1, rng.choice((1, 2)), "cos"),
                 (1, rng.choice((2, 3, 4)), 0, "sin", -pi/rng.choice((2,3,4))),
                 (rng.choice((2, 3)), 1, rng.choice((-2, -1, 1)), "cos", pi/rng.choice((3,4,6)))]
    return _period_triplet(row, rng, seed, items)


def _b5(row, rng, seed):
    dens = 5 if not seed else rng.choice((5, 7))
    nums = (1, 3, 7, 9) if dens == 5 else (1, 3, 5, 13)
    xs = [pi * Rational(n, dens) for n in nums]
    order = domain.compare_values("sin", list(zip("abcd", [float(x) for x in xs])))
    stem = row["problem_text"] if not seed else (
        r"利用 \(y=\sin x\) 的圖形比較 "
        + "，".join(rf"\({n}=\sin {domain.tex_pi(x)}\)" for n, x in zip("abcd", xs))
        + " 的大小。")
    q = _short(stem, order, [f"比較正弦圖高度得 {order}。"], "ordered_inequality_checker")
    q["figure_facts"] = {"xs": [str(x) for x in xs], "order": order}
    return _attach(q, row, seed, image_base64=figures.plot_reference_wave("sin"))


def _b6(row, rng, seed):
    lo, hi = (0, 4) if not seed else rng.choice(((0,2), (0,3), (1,4), (3,4), (1,2)))
    count = sum(lo <= idx <= hi for idx in (0,3,4))
    stem = row["problem_text"] if not seed else (
        rf"求方程式 \(\sin(x+\pi/2)=\sin x+\sin(\pi/2)\) 在 "
        rf"\({domain.tex_pi(lo*pi/2)}\le x\le {domain.tex_pi(hi*pi/2)}\) 範圍內解的個數。")
    q = _short(stem, str(count), [
        rf"化為 \(\sqrt{{2}}\cos(x+\pi/4)=1\)。在 \(0\le x\le 2\pi\) 的解為 \(0,\ 3\pi/2,\ 2\pi\)。",
        rf"只保留題目指定範圍內的解，共 {count} 個。"])
    q["figure_facts"] = {"count": count, "lo_quarter": lo, "hi_quarter": hi}
    return _attach(q, row, seed)


def _b7(row, rng, seed):
    end = 4 * pi if not seed else rng.choice((2 * pi, 4 * pi, 3 * pi))
    pieces = domain.cosine_leq_half_on(0, end)
    ans = domain.interval_union_tex(pieces)
    stem = row["problem_text"] if not seed else rf"求不等式 \(\cos x\le \frac{{1}}{{2}}\) 在 \(0\le x\le {domain.tex_pi(end)}\) 範圍內的解。"
    q = _short(stem, ans, [rf"在指定範圍內，解為 \({ans}\)。"], "pi_interval_checker")
    q["figure_facts"] = {"end": str(end), "pieces": [(str(a), str(b)) for a, b in pieces]}
    return _attach(q, row, seed, image_base64=figures.plot_reference_wave("cos", xmin=0, xmax=float(end) + 0.4))


def _b8(row, rng, seed):
    if not seed:
        amp, grids, dt = 10, 4, Fraction(25, 1000)
        image = _orig_image(row)
    else:
        amp, grids, dt = rng.choice((8, 10, 12)), rng.choice((4, 5, 8)), Fraction(25, 1000)
        image = figures.plot_oscilloscope(amplitude=amp, grids_per_period=grids)
    params = domain.oscilloscope_ab(amp, grids, dt)
    stem = (rf"下圖是示波器觀測的電壓波形，橫軸每格為 {float(dt)} 秒。"
            rf"電壓可表為 \(v=a\sin bt\)，a,b>0。\n"
            r"(1) 求 a 與 b 的值。" "\n"
            r"(2) 已知每一週期發電機的線圈會轉一圈，求每秒鐘線圈轉的圈數為多少？")
    if not seed:
        stem = row["problem_text"]
    q = _parts_payload(stem, [
        ("a", "(1)a", str(params["a"]), "expression_equivalence_checker"),
        ("b", "(1)b", domain.tex_pi(params["b"]), "expression_equivalence_checker"),
        ("rps", "(2)圈數", str(params["rps"]), "expression_equivalence_checker"),
    ], [rf"振幅 {amp}，一週期 {grids} 格，故 b={domain.tex_pi(params['b'])}，每秒 {params['rps']} 圈。"])
    q["figure_facts"] = {"a": amp, "grids": grids, "dt": str(dt), "rps": str(params["rps"])}
    return _attach(q, row, seed, image_base64=image)


def _adv9(row, rng, seed):
    return _phase_from_graph(row, rng, seed, "minus")


def _adv10(row, rng, seed):
    u = Rational(1, 2) if not seed else rng.choice((Rational(1,2), Rational(-1,2), 0, 1, -1))
    coeff_b, coeff_c = 2*(u+2), -2-4*u
    roots = domain.solve_quadratic_cosine(2, coeff_b, coeff_c)
    ans = ",".join(domain.tex_pi(x) for x in roots)
    constant = "" if not coeff_c else f"{'+' if coeff_c > 0 else '-'}{abs(coeff_c)}"
    stem = row["problem_text"] if not seed else (
        rf"求方程式 \(2\sin^{{2}}x+{coeff_b}\cos x{constant}=0\) 在 \(0\le x<2\pi\) 範圍內的所有解。")
    q = _short(stem, ans,
        [rf"代入 \(\sin^2 x=1-\cos^2x\)，整理後得 \(\cos x=2\) 或 \(\cos x={domain.tex_pi(u)}\)。",
         rf"因餘弦不可能等於 2，只取可行值，解得 \(x={ans}\)。"], "pi_set_checker")
    q["figure_facts"] = {"roots": [str(x) for x in roots], "cos_value": str(u), "b": int(coeff_b), "c": int(coeff_c)}
    return _attach(q, row, seed)


def _adv11(row, rng, seed):
    intercept = 1 if not seed else rng.choice((1, 2, 3))
    count = domain.count_tan_equals_linear(intercept)
    stem = row["problem_text"] if not seed else rf"求方程式 \(\tan x={intercept}-x\) 在 \(0\le x<2\pi\) 範圍內解的個數。"
    q = _short(stem, str(count), [rf"在正切三個有效分支上與直線 y={intercept}-x 相交，共 {count} 點。"])
    q["figure_facts"] = {"intercept": intercept, "count": count}
    return _attach(q, row, seed)


def _adv12(row, rng, seed):
    scale = 1 if not seed else rng.choice((1, 2, 3, 4))
    a = 2 if not seed else rng.choice((2, 4, 6, 8))
    px, qx, level = 3 * scale, 9 * scale, -a // 2
    b = pi / (6 * scale)
    A, B, C = -scale, 7 * scale, 11 * scale
    marks = (("A", A, level), ("B", B, level), ("C", C, level))
    image = _orig_image(row) if not seed else figures.plot_peak_trough(
        px=px, py=a, qx=qx, qy=-a, level=level, marks=marks)
    stem = row["problem_text"] if not seed else (
        rf"已知 \(a>0,\ b>0\)，函數 \(y=a\sin bx\) 的圖形如圖。"
        rf"相鄰的最高點、最低點分別為 \(P({px},{a})\)、\(Q({qx},{-a})\)，"
        rf"圖中標示與直線 \(y={level}\) 的三個交點 A、B、C。" "\n"
        r"(1) 求 a、b。" "\n(2) 求 AB 的長度。\n(3) 求 BC 的長度。")
    q = _parts_payload(stem, [
        ("a", "(1)a", str(a), "expression_equivalence_checker"),
        ("b", "(1)b", domain.tex_pi(b), "expression_equivalence_checker"),
        ("AB", "(2)AB", str(B - A), "expression_equivalence_checker"),
        ("BC", "(3)BC", str(C - B), "expression_equivalence_checker"),
    ], [rf"最高點給出振幅 \(a={a}\)，相鄰峰谷差 \( {qx-px} \) 是半週期，所以 \(b={domain.tex_pi(b)}\)。",
        rf"交點滿足 \(\sin bx=-\frac{{1}}{{2}}\)。圖中 A、B、C 對應 \(bx=-\pi/6,\ 7\pi/6,\ 11\pi/6\)。",
        rf"因此 x 坐標依序為 {A}、{B}、{C}，得到 AB = {B-A}、BC = {C-B}。"])
    q["figure_facts"] = {"px": px, "py": a, "qx": qx, "qy": -a, "level": level,
                         "A": A, "B": B, "C": C, "AB": B-A, "BC": C-B, "a": a, "b": str(b)}
    return _attach(q, row, seed, image_base64=image)


def build(source, seed):
    return build_row(source, seed)


def chapter_bundle(seeds):
    order = [2101403, 2101404, 2101405, 2101406, 2101418, 2101407, 2101408, 2101409,
             2101410, 2101411, 2101412, 2101413, 2101414, 2101415, 2101416, 2101419, 2101417]
    return [build_row(sid, seed) for sid, seed in zip(order, seeds)]
