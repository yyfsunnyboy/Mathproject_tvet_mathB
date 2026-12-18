"""Independent numerical/exact checks from the displayed stems."""
import re
from fractions import Fraction
from math import cos, pi, radians, sin, tan
from pathlib import Path
import runpy

from sympy import sympify

domain = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                            "agent_domains_candidate/math3a_u01_angles/domain.py"))


def parse(tex):
    tex = re.sub(r"\\sqrt\{(\d+)\}", r"sqrt(\1)", tex)
    tex = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", tex)
    tex = tex.replace(r"\pi", "pi")
    return sympify(re.sub(r"(\d)pi", r"\1*pi", tex))


def angle(tex):
    if tex.endswith(r"^\circ"):
        return int(tex[:-6])
    return int(parse(tex) * 180 / sympify("pi"))


def test_math3a_angle_variants_against_stems():
    for op in domain["OPERATIONS"]:
        stems, answers = set(), set()
        for seed in range(100):
            data = domain["generate"](op, seed)
            stem, answer = data["question_text"], data["answer"]
            stems.add(stem)
            answers.add(answer)
            assert data["solution"]
            inline = re.findall(r"\\\((.*?)\\\)", stem)
            if op == "radian_definition":
                radius, arc = map(int, re.findall(r"\d+", stem))
                assert parse(answer) == Fraction(arc, radius)
            elif op == "signed_degrees_to_radians":
                assert parse(answer) == angle(inline[0]) * sympify("pi") / 180
            elif op == "signed_pi_radians_to_degrees":
                assert int(answer) == angle(inline[0])
            elif op.startswith("plain_"):
                exact = parse(inline[0]) * 180 / sympify("pi")
                actual = round(float(exact)) if op.endswith("nearest_degree") else exact
                assert parse(answer) == actual
            elif op == "coterminal_angles_multi_select":
                values = data["choices"]
                assert tuple(values) == tuple("ABCDE")
                assert len(set(values.values())) == 5
                assert answer == tuple(k for k, v in values.items()
                                       if (angle(v) - angle(inline[0])) % 360 == 0)
                assert len(answer) in (2, 3)
            else:
                match = re.fullmatch(r"\\(sin|cos|tan)\((.*)\)", inline[0])
                fn, arg = match.groups()
                deg = angle(arg)
                if fn == "tan" and deg % 180 == 90:
                    assert answer == "不存在"
                else:
                    assert abs(float(parse(answer)) - {"sin": sin, "cos": cos, "tan": tan}[fn](radians(deg))) < 1e-12
        assert len(stems) > 10 and len(answers) > 3, op
