import base64
from io import BytesIO

import pytest
from PIL import Image

from agent_domains_candidate.gh_math3a_u01_sector_figure_v3 import OPS, FILL, generate_candidate
from agent_domains_candidate.gh_math3a_u01_sector_geometry import sector_variant
from core.checkers.multi_part_answer_checker import check_multi_part_answer


@pytest.mark.parametrize("source", OPS)
def test_native_figure_contract_and_math(source):
    stems=set()
    for seed in range(48):
        c=sector_variant(source,seed=seed)
        q=generate_candidate(source,seed=seed)
        assert q["component_id"] == f"src_{source}"
        stems.add(q["question_text"])
        assert "需要教材原圖" not in q["question_text"]
        prefix,png=q["image_base64"].split(",",1)
        assert prefix=="data:image/png;base64"
        im=Image.open(BytesIO(base64.b64decode(png)))
        assert im.format=="PNG" and im.size==(530,350)
        assert im.getpixel((0,0))==(255,255,255)
        region=im.getcolors(maxcolors=4096)
        assert next(n for n,c in region if c==(182,215,242))>350
        expected={k:str(v) for k,v in c.answers.items()}
        assert q["answer"]==expected
        contract=q["answer_contract"]
        def grade(submission):
            return check_multi_part_answer(submission,q["answer"],answer_contract=contract)["is_correct"]
        target=next(iter(expected))
        assert grade(expected)
        assert not grade({**expected,target:"-1"})
        assert not grade({k:v for k,v in expected.items() if k!=target})
    assert len(stems)>=12


def test_seven_diagrams_are_source_specific():
    assert len({generate_candidate(s,seed=3)["image_base64"] for s in OPS})==7
