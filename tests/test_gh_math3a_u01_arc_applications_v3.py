import base64
from io import BytesIO
from math import acos, floor, isclose, radians
import re

from PIL import Image
from sympy import sympify

from agent_domains_candidate.gh_math3a_u01_arc_applications_v3 import generate_candidate
from core.checkers.multi_part_answer_checker import check_multi_part_answer


def test_arc_applications_sources_math_and_grading():
    for seed in range(48):
        for number in (2101363,2101364):
            q=generate_candidate(number,seed=seed)
            formulae=re.findall(r"\\\((.*?)\\\)",q["question_text"])
            picture=Image.open(BytesIO(base64.b64decode(q["image_base64"].split(",",1)[1],validate=True)))
            assert picture.size in ((610,366),(620,310))
            actual={k:float(sympify(a)) for k,a in q["answer"].items()}
            if number==2101363:
                d,angle,_=map(lambda x:float(x.removesuffix(r"^\circ")),formulae)
                assert isclose(actual["angle"],radians(angle))
                assert actual["radius"]==floor(d/radians(angle)+0.5)
            else:
                def value(t):
                    return float(sympify(re.sub(r"(?<=\d)\s*\\sqrt\{([0-9]+)\}",r"*sqrt(\1)",t)))
                r,width=map(lambda f:value(f.split("=")[1]),formulae[-2:])
                angle=acos((2*r-width)/(2*r))
                assert isclose(actual["centers"],2*r-width)
                assert isclose(actual["angle"],angle)
                assert isclose(actual["arc"],r*angle)
            check=lambda a:check_multi_part_answer(a,q["answer"],answer_contract=q["answer_contract"])["is_correct"]
            assert check(q["answer"])
            assert not check({})
            assert not check({**q["answer"],"angle":"0"})
