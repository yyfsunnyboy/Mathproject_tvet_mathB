from pathlib import Path
import json

import pytest

from core.checkers.b4_finite_listing_checker import check_finite_listing


@pytest.mark.parametrize(("expected","valid","invalid"),[
    ("{}, {a}, {b}, {a,b}", "{{b,a},∅,{b},{a}}", "{},{a},{b},{a,a,b}"),
    ("{1,2},{1,3}", "{３、１}；{２、１}", "(1,2),(1,3)"),
    ("(1,2),(3,4)", "{（３，４）、（１，２）}", "(2,1),(3,4)"),
    ("HH,HT,TH,TT", "反反、正反、反正、正正", "HH,HT,TH,TT,TT"),
    ("H1,T3", "反3,正1", "1H,3T"),
    ("2,3,5", "{5；3、２}", "2,3,5,"),
    ("HH", "正面正面", "HH 加油"),
    ("HH", "hh", "HH()"),
])
def test_listing_conventions(expected,valid,invalid):
    assert check_finite_listing(valid,expected)
    assert not check_finite_listing(invalid,expected)


def test_all_eleven_reviewed_questions_require_exact_lists():
    data=json.loads(Path("configs/b4_reference_grade_sets.json").read_text(encoding="utf-8"))
    assert len(data)==11
    for spec in data.values():
        assert len(spec["source_sha256"])==64
        fields=[f for f in spec["fields"] if f["kind"]=="finite_listing"]
        assert fields
        for field in fields:
            expected=field["answer"]
            assert check_finite_listing(expected,expected)
            assert not check_finite_listing(expected+",?",expected)
            assert not check_finite_listing("9876543",expected)
            assert not check_finite_listing(expected*2050,expected)
