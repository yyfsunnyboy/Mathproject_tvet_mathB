import hashlib
import os
import re
import sqlite3
from io import BytesIO
from pathlib import Path

from PIL import Image
from sympy import pi, sqrt, sympify

from agent_domains_candidate.gh_math3a_u01_triangle_v3 import FIGURES, OPS, generate_candidate, _geometry
from core.checkers.expression_equivalence_checker import check_expression_equivalence_answer
from core.checkers.multi_part_answer_checker import check_multi_part_answer


def run_test():
    path = Path(os.environ["MATHPROJECT_MATH3A_U01_SOURCE_DB"])
    assets = path.parent.parent / "uploads/question_assets/general/longteng"
    for sid, name in ((2101366,"*49527ec6*fig1.png"),(2101371,"*32bcd64e*fig1.png")):
        actual = next(assets.rglob(name))
        assert hashlib.sha256(actual.read_bytes()).hexdigest() == FIGURES[sid]
        with sqlite3.connect(path.as_uri()+"?mode=ro",uri=True) as conn:
            conn.row_factory=sqlite3.Row
            row=dict(conn.execute("select * from textbook_examples where id=?",(sid,)).fetchone())
        for seed in range(32):
            q=generate_candidate(row,seed=seed)
            assert q["textbook_example_id"]==sid and q["component_id"]==f"src_{sid}"
            assert q["problem_type_id"]==OPS[sid]
            from base64 import b64decode
            im=Image.open(BytesIO(b64decode(q["image_base64"].split(",",1)[1])))
            assert im.size==(420,365)
            radius=int(re.search(r"\b(\d+)\b",q["question_text"]).group(1))
            a=q["answer"]
            if sid==2101366:
                # A 120-degree chord follows directly from the law of cosines.
                assert tuple(a)==("angle","arc","side")
                assert [sympify(x) for x in a.values()]==[2*pi/3,2*pi*radius/3,sqrt(3*radius**2)]
                g=lambda s:check_multi_part_answer(s,a,answer_contract=q["answer_contract"])["overall_correct"]
                assert g(a) and not g({**a,"arc":"1"}) and not g({"angle":a["angle"],"side":a["side"]})
            else:
                # Equilateral altitude is thrice the distance from centroid to side.
                assert sympify(a)==(3*radius)/(sqrt(3)/2)
                assert check_expression_equivalence_answer(a,a,answer_contract=q["answer_contract"])
                assert not check_expression_equivalence_answer("1",a,answer_contract=q["answer_contract"])
                assert not check_expression_equivalence_answer("",a,answer_contract=q["answer_contract"])
        try:
            generate_candidate({**row,"notes":"{}"},seed=0)
        except ValueError:
            pass
        else:
            raise AssertionError("Missing figure pin accepted")
    for sid in OPS:
        pts, segment = _geometry(sid)
        mag2 = lambda t: sum(x*x for x in t)
        assert abs(mag2(pts[segment[1]])-1)<1e-12
        if sid==2101366:
            assert all(abs(mag2(pts[k])-1)<1e-12 for k in "ABC")
        else:
            assert all(abs(mag2(pts[k])-4)<1e-12 for k in "ABC")
            assert all(abs(v-(a+b)/2)<1e-12 for v,a,b in zip(pts["D"],pts["A"],pts["B"]))


if __name__=="__main__":
    run_test()
    print("PASS: 64 exact generated/checker and geometry cases")
