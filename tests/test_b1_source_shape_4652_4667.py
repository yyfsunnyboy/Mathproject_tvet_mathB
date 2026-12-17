from pathlib import Path
import re
import runpy

from sympy import Poly, Rational, Symbol, solve, sympify


def test_b1_reviewed_4652_and_4667_preserve_exact_source_math():
    x, a, b = (Symbol(n) for n in ('x', 'a', 'b'))
    def parse(expr):
        expr = re.sub(r"\^\{(\d+)\}", r"**\1", expr).replace('^', '**')
        expr = re.sub(r"(\d)([xab])", r"\1*\2", expr)
        return sympify(expr.replace('ax', 'a*x').replace('bx', 'b*x'))
    for source in (4652, 4667):
        component, = Path('agent_skills_v3').glob(f'*B1_*/components/src_{source}/generate.py')
        generate = runpy.run_path(str(component))['generate']
        stems = set()
        for seed in range(64):
            q = generate(seed=seed)
            stem, answer = q['question_text'], q['answer']
            stems.add(stem)
            assert q['component_id'] == f'src_{source}'
            if source == 4652:
                divisor, dividend, _, _ = re.findall(r"\$(.*?)\$", stem)
                f = parse(dividend.removeprefix('f(x)='))
                assert Poly(f, x).degree() == 4
                constraints = Poly(f, x).rem(Poly(parse(divisor), x)).all_coeffs()
                solution = solve(constraints, (a, b))
                assert solution[a].q == 3
                assert {a: Rational(answer['part_1']), b: Rational(answer['part_2'])} == solution
            else:
                inner, m = re.search(r"\{\((.*?)\)\}\^\{4\}\\div \((\d+)x - 1\)", stem).groups()
                f = Poly(parse(inner), x)
                assert f.degree() == 3
                assert f.eval(Rational(1, int(m))) ** 4 == Rational(answer['part_1'])
        assert len(stems) >= 12
