import hashlib

import pytest

from scripts.build_math3a_u01_v3_review_draft import SOURCE_IDS, _source_map, compile_draft, verify_native


def _synthetic_catalog():
    rows = [
        {"id":int(n),"source_curriculum":"general","source_volume":"數學3A",
         "source_chapter":"unit","source_description":"example","skill_id":"test_skill",
         "problem_text":f"source {n}"} for n in sorted(SOURCE_IDS)
    ]
    ledger={"chapter":"unit","sources":{
        str(row["id"]):{"source_label":"example","skill":"test_skill",
                          "stem_sha256":hashlib.sha256(row["problem_text"].encode()).hexdigest()}
        for row in rows
    }}
    return rows,ledger


def test_exact_catalog_rejects_stale_stem_and_duplicate():
    rows,ledger=_synthetic_catalog()
    _source_map(rows,ledger)
    with pytest.raises(ValueError,match="37 distinct"):
        _source_map(rows+[rows[0]],ledger)
    rows[0]["problem_text"]+=" altered"
    with pytest.raises(ValueError,match="Untrusted or stale"):
        _source_map(rows,ledger)


def test_existing_output_is_never_overwritten(tmp_path):
    with pytest.raises(ValueError,match="new directory"):
        compile_draft([],dispatcher="unused",verifier="unused",output=tmp_path)
    assert not list(tmp_path.iterdir())


def test_native_select_all_and_multipart_evidence():
    payload={"answer_contract":{"answer_type":"multi_choice"},"correct_answer":["A","C"],
             "choices":[{"label":k} for k in "ABC"]}
    assert all(verify_native({"id":2101346},payload,1).values())
    with pytest.raises(ValueError,match="Unreviewed select-all"):
        verify_native({"id":2101347},payload,1)
    payload={"answer_contract":{"answer_type":"multi_part","parts":[
        {"key":"angle","checker":"expression_checker"}]},"correct_answer":{"angle":"pi/3"}}
    assert all(verify_native({"id":2101347},payload,1).values())
