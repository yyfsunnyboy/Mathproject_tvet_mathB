"""Dry local structural/number QA; no real IDs, figures, registration or database."""
from hashlib import sha256
from io import BytesIO

from PIL import Image
import pytest
from sympy import cos, pi, sin, simplify, sqrt

from agent_domains_candidate.math3a_u04_superposition import checkers, domain, source_contracts as src


def test_scope_and_denominators():
    assert len(src.ORDER)==len(set(src.ORDER))==28
    assert src.WORKSHEET==("tf1","tf2","tf3","tf4","b1","b2","b3","b4","b5","b6","a7","a8","a9","a10")
    assert len(src.FIGURED)==5
    assert [sum(owner==skill for owner in src.OWNERS.values()) for skill in (src.SKILL_PHASE,src.SKILL_EXTREMA)]==[8,20]


@pytest.mark.parametrize("key",[k for k in src.ORDER if k not in src.FIGURED])
@pytest.mark.parametrize("seed",range(8))
def test_source_contract_is_unpublished_and_complete(key,seed):
    q=src.build(key,seed)
    assert q["runtime_enabled"] is False and "textbook_example_id" not in q
    assert q["question_text"] and q["reference_solution"]
    assert set(q["answer"])=={p["key"] for p in q["answer_contract"]["parts"]}
    assert not checkers.grade(q,{})
    if key in src.WORKSHEET:
        assert q["chapter_position"]==src.WORKSHEET.index(key)+1
        assert not q["records_skill_mastery"] and not q["shows_total_score"]
    if key in {"ex1","pr1","ex2","pr2","b1"}:
        assert all(item["checker"]=="sine_form" for item in q["answer_contract"]["parts"])
    else:
        assert checkers.grade(q,q["answer"]), (key,seed,q["answer"])


def test_fixed_image_requires_matching_reviewed_source_and_bytes():
    image=BytesIO()
    Image.new("RGB",(2,2),"white").save(image,format="PNG")
    raw=image.getvalue()
    for key in src.FIGURED:
        dummy={"local_key":key,"skill_id":src.OWNERS[key],"problem_text":"synthetic question only",
               "figure_sha256":sha256(raw).hexdigest()}
        with pytest.raises(ValueError):
            src.build(key,3)
        with pytest.raises(ValueError):
            src.build(key,3,reviewed_source=dummy,figure_loader=lambda *_:raw+b"x")
        q=src.build(key,3,reviewed_source=dummy,figure_loader=lambda *_:raw)
        assert q["generator_mode"]=="original_fallback"
        assert q["question_text"]=="synthetic question only"
        assert q["image_base64"].startswith("data:image/png;base64,")
        assert q["runtime_enabled"] is False


def test_independent_original_math():
    assert checkers.grade(src.build("ex1",0),"2sin(x+pi/6)")
    assert checkers.grade(src.build("ex1",0),"2sin(pi/6+x)")
    assert checkers.grade(src.build("ex1",0),r"2\sin(\frac{\pi}{6}+x)")
    assert checkers.grade(src.build("ex1",0),"2sin(5pi/6-x)")
    assert not checkers.grade(src.build("ex1",0),"2sin(2x+pi/6)")
    assert not checkers.grade(src.build("ex1",0),"2sin(x^2+pi/6)")
    assert checkers.grade(src.build("ex1",0),r"2\sin\left(x+\frac{\pi}{6}\right)")
    assert checkers.grade(src.build("ex1",0),"-2sin(x-5*pi/6)")
    assert not checkers.grade(src.build("ex1",0),"sqrt(3)sin(x)+cos(x)")
    assert not checkers.grade(src.build("ex1",0),"2sin(x-pi/6)")
    assert checkers.grade(src.build("pr6",0),"x=pi, x=pi/2")
    assert not checkers.grade(src.build("pr6",0),"pi/2")
    assert not checkers.grade(src.build("pr6",0),"pi/2,pi/2")
    assert checkers.grade(src.build("b5",0),"240°")
    assert [src.build(f"tf{i}",0)["answer"]["choice"] for i in range(1,5)]==["A","B","A","A"]
    assert checkers.grade(src.build("b4",0), {"max1":"2+2sqrt(3)","xmax1":"pi/3","min1":"2-2sqrt(3)","xmin1":"4pi/3",
                                              "max2":"2+2sqrt(3)","xmax2":"pi/3","min2":"2-sqrt(3)","xmin2":"pi"})
    assert domain.equation_roots(-pi/3,pi/6,0,2*pi)==[pi/2,7*pi/6]
    assert domain.equation_roots(pi/6,-pi/2,0,2*pi,left_closed=False)==[4*pi/3]
    assert domain.extrema(2,-pi/3,5,0,pi)==(7,[5*pi/6],5-sqrt(3),[0])
    with pytest.raises(ValueError):
        domain.extrema(2,0,0,0,pi/2,right_closed=False)


def test_every_resampled_text_type_has_meaningful_variation():
    for key in set(src.ORDER)-src.FIGURED:
        qs=[src.build(key,i) for i in range(1,9)]
        assert len({q["question_text"] for q in qs})>=2, key
        assert len({str(q["answer"]) for q in qs})>=2, key
