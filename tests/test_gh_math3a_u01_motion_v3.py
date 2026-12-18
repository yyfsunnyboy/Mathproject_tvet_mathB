import base64
import math
import re
from io import BytesIO

from PIL import Image
from sympy import sympify

from agent_domains_candidate.gh_math3a_u01_motion_v3 import generate_candidate
from core.checkers.multi_part_answer_checker import check_multi_part_answer


def test_motion_v3_actual_stem_picture_and_contract():
    for seed in range(48):
        for source in (2101368, 2101361):
            q = generate_candidate(source, seed=seed)
            assert q["component_id"] == f"src_{source}"
            picture = Image.open(BytesIO(base64.b64decode(q["image_base64"].split(",",1)[1],validate=True)))
            assert picture.size == (620,280) and picture.getpixel((26,213 if source==2101368 else 224)) != (255,255,255)
            vals = [int(v) for v in re.findall(r"\d+", q["question_text"])]
            if source == 2101368:
                r, theta = vals
                assert int(q["answer"]) == math.floor(0.5 + math.radians(360-theta)*r)
                assert q["answer_contract"]["checker_key"] == "integer_checker"
                continue
            h,d,t,passed,_,_,_ = vals
            angle=math.tau*passed/t
            solved={"rotation_rad":angle,"distance_m":angle*d/2,"height_m":h-d/2*math.cos(angle)}
            assert all(math.isclose(v,float(sympify(q["answer"][k]))) for k,v in solved.items())
            assert check_multi_part_answer(q["answer"],q["answer"],answer_contract=q["answer_contract"])["is_correct"]
            for answer in ({**q["answer"],"height_m":"0"},{k:v for k,v in q["answer"].items() if k!="height_m"}):
                assert not check_multi_part_answer(answer,q["answer"],answer_contract=q["answer_contract"])["is_correct"]
