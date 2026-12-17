from fractions import Fraction
from pathlib import Path
import re
import runpy

from sympy import Poly, Symbol, sympify


def test_reviewed_b1_remainder_variants_against_visible_question():
    root = Path(__file__).resolve().parents[1]
    components = next((root / 'agent_skills_v3').glob('*B1_RemainderTheorem')) / 'components'
    x = Symbol('x')
    for source in (4638, 4639, 4642, 4664, 4654, 4649, 4628):
        build = runpy.run_path(str(components / f'src_{source}' / 'generate.py'))['generate']
        stems, answers = set(), set()
        for seed in range(64):
            q = build(seed=seed)
            stem, answer = q['question_text'], q['answer']
            stems.add(stem)
            answers.add(str(answer))
            assert q['component_id'] == f'src_{source}'
            if source in (4638, 4664):
                divisors = re.findall(r"\$x([+-]\d+)\$", stem)
                a,b = [-int(v) for v in divisors]
                assert (a<0<b) if source == 4638 else (b<0<a)
                assert answer == {'part_1':f'f({a})', 'part_2':f'f({b})'}
                assert all(p['checker_key']=='text_short_checker' for p in q['answer_contract']['parts'])
            elif source in (4639, 4642):
                polys = re.findall(r"\$f\(x\)=([^$]+)\$", stem)
                def poly(text):
                    body = re.sub(r"\^\{(\d+)\}", r"**\1", text)
                    return sympify(re.sub(r"(\d)x",r"\1*x",body))
                assert len(polys)==(1 if source == 4639 else 2)
                if source == 4639:
                    expected = [poly(polys[0]).subs(x,a) for a in (1,-1)]
                else:
                    m, = re.findall(r"\$(\d+)x\+1\$", stem)
                    expected = [poly(polys[0]).subs(x,1), poly(polys[1]).subs(x,sympify(f'-1/{m}'))]
                assert list(answer.values())==list(map(str,expected))
            elif source == 4654:
                a,b = map(int,re.findall(r"\$(-?\d+)\$",stem))
                n,k = map(int,re.findall(r"\^\{(\d+)\}",stem))
                assert n==k and a>0>b and a!=abs(b)
                assert Fraction(answer['part_1'])==a**n+b**n
            elif source == 4649:
                roots = re.findall(r"\$x([+-]\d+)?\$", stem)
                h, = re.findall(r"\$f\(x([+-]\d+)\)\$",stem)
                assert -int(roots[1] or '0')+int(h)==-int(roots[0])
                expected, = re.findall(r"\$(-?\d+)\$", stem)
                assert answer['part_1']==expected
            else:
                p,r = [-int(v) for v in re.findall(r"left\(x([+-]\d+)\\right",stem)]
                correct = next(int(k['text']) for k in q['choices'] if k['label']==answer)
                candidates = []
                for choice in q['choices']:
                    c = int(choice['text'])
                    f = Poly(x*x-(p+r)*x+c,x)
                    if f.rem(Poly((x-p)**2,x)).eval(r)==0 and f.rem(Poly((x-r)**2,x)).eval(p)==0:
                        candidates.append(c)
                assert candidates==[correct]
        assert len(stems)>=7 and len(answers)>=4, (source,len(stems),len(answers))
