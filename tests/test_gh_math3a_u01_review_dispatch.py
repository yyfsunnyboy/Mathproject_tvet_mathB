from collections import Counter
import os
from pathlib import Path
import sqlite3

import pytest

from agent_domains_candidate.gh_math3a_u01_review_dispatch import PINS, build, build_profile, planned_type
from core.practice_student_payload import student_question_payload


def test_review_dispatch_and_workbook_share_exact_records():
    src=os.environ.get("MATHPROJECT_MATH3A_U01_SOURCE_DB")
    if not src:
        pytest.skip("an explicit read-only source DB is required")
    with sqlite3.connect(Path(src).resolve().as_uri()+"?mode=ro",uri=True) as conn:
        conn.row_factory=sqlite3.Row
        rows={r["id"]:dict(r) for r in conn.execute(
              "select * from textbook_examples where source_curriculum=? and source_volume=? and source_chapter=?",
              ("general",PINS["volume"],PINS["chapter"]))}
    assert set(rows)=={int(k) for k in PINS["sources"]}
    profile=build_profile()
    assert [(len(v["basic"]),len(v["advanced"])) for v in profile["skills"].values()]==[(2,4),(2,6),(1,2)]
    assert [r["example"] for r in profile["worksheet"]]==[s["source_id"] for s in PINS["worksheet"]]
    assert list(Counter(r["skill"] for r in profile["worksheet"]).values())==[10,5,1]
    for id,row in rows.items():
        q=build(row,3)
        assert q["textbook_example_id"]==id and q["problem_type_id"]==planned_type(id)
        assert q["skill_id"]==row["skill_id"]
        assert not {"answer","correct_answer","reference_solution"} & student_question_payload(q).keys()
        with pytest.raises(ValueError):
            build({**row,"source_volume":"other"},3)
