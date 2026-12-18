import base64
from io import BytesIO
from math import dist

import pytest
from PIL import Image
from sympy import simplify, sympify, sqrt, pi as exact_pi

from agent_domains_candidate.gh_math3a_u01_tangent_circles_v3 import _arc, build, geometry
from core.checkers.multi_part_answer_checker import check_multi_part_answer
from core.practice_student_payload import student_question_payload


ROWS = {2101362: {'id': 2101362,
           'problem_text': '如右圖，大小相同半徑為 \\(2\\) 的三個圓互相外切，其中 \\(A,\\ B,\\ C\\) 為三圓的圓心，且 \\(P,\\ Q,\\ R\\) 為切點。\n'
                           '(1)\t選出 \\(\\angle A\\) 的弧度值。\n'
                           '①\\(\\frac { \\pi } { 2 }\\) 弳\u3000②\\(\\frac { \\pi } { 3 }\\) 弳\u3000③\\(\\frac { \\pi } { 4 }\\) '
                           '弳\u3000④\\(\\frac { \\pi } { 5 }\\) 弳。\n'
                           '(2)\t鋪色區域的周長。\n'
                           '(3)\t鋪色區域的面積。',
           'skill_id': 'gh_ArcLengthAndAreaOfASector',
           'source_chapter': '單元1 弧度量',
           'source_curriculum': 'general',
           'source_description': '例題6 [source_type=textbook_example | dedupe=0ff3c945d5b6a517]',
           'source_volume': '數學3A'},
 2101367: {'id': 2101367,
           'problem_text': '如右圖，已知半徑分別為 \\(1\\) 與3的兩圓外切，且直線AB為其外公切線，求鋪色區域的周長與面積。',
           'skill_id': 'gh_ArcLengthAndAreaOfASector',
           'source_chapter': '單元1 弧度量',
           'source_curriculum': 'general',
           'source_description': '隨堂練習7 [source_type=in_class_practice | linked_example=例題6 | dedupe=f67200ac56bb3b52]',
           'source_volume': '數學3A'}}


def test_actual_shapes_answers_and_student_contract():
    for sid, source in ROWS.items():
        stems=set()
        for seed in range(48):
            q=build(source,seed)
            stems.add(q["question_text"])
            r=q["radius"]
            circles, arcs, points=geometry(sid,r)
            for i, (p,rr) in enumerate(circles):
                for b,s in circles[i+1:]:
                    assert dist(p,b) == pytest.approx(rr+s)
            paths=[_arc(*args) for args in arcs]
            for a,b in zip(paths,paths[1:]):
                assert dist(a[-1],b[0]) < 1e-8
            if sid==2101362:
                assert dist(paths[-1][-1], paths[0][0]) < 1e-8
            else:
                assert paths[0][0]==pytest.approx(points["A"]) and paths[-1][-1]==pytest.approx(points["B"])
                assert all(p[1]==rr for p,rr in circles)
            boundary=[item for path in paths for item in path]
            # Independent numerical line integral, giving area directly from sampled rendered arcs.
            pairs=list(zip(boundary,boundary[1:]+boundary[:1]))
            area=abs(sum(p[0]*p2[1]-p[1]*p2[0] for p,p2 in pairs))/2
            perimeter=sum(dist(p,p2) for p,p2 in pairs)
            assert float(sympify(q["answer"]["area"]))==pytest.approx(area,rel=.001)
            assert float(sympify(q["answer"]["perimeter"]))==pytest.approx(perimeter,rel=.001)
            assert area>0
            image=Image.open(BytesIO(base64.b64decode(q["image_base64"].split(",",1)[1],validate=True)))
            assert image.size==(660,450)
            assert any(n>100 and rgb==(158,203,229) for n,rgb in image.getcolors(maxcolors=1000))
            shape=list(q["answer"])
            assert shape==(["angle","perimeter","area"] if sid==2101362 else ["perimeter","area"])
            contract=q["answer_contract"]
            assert check_multi_part_answer(q["answer"],q["answer"],answer_contract=contract)["is_correct"]
            for key in shape:
                wrong={**q["answer"],key: "D" if key=="angle" and q["answer"][key]!="D" else "0"}
                assert not check_multi_part_answer(wrong,q["answer"],answer_contract=contract)["is_correct"]
                partial={k:v for k,v in q["answer"].items() if k!=key}
                assert not check_multi_part_answer(partial,q["answer"],answer_contract=contract)["is_correct"]
            public=student_question_payload(q)
            assert "answer" not in public and "reference_solution" not in public and "explanation_steps" not in public
            assert all("expected_answer" not in part for part in public["answer_contract"]["parts"])
            if sid==2101362:
                angles=public["answer_contract"]["parts"][0]["choices"]
                assert len(angles)==4 and "π/3" in next(o["text"] for o in angles if o["label"]==q["answer"]["angle"])
        assert len(stems)>=9


def test_original_values_and_source_change_gate():
    a=build(ROWS[2101362],0)["answer"]
    assert a["angle"]=="B" and sympify(a["perimeter"])==2*exact_pi
    assert simplify(sympify(a["area"])-(4*sqrt(3)-2*exact_pi))==0
    b=build(ROWS[2101367],0)["answer"]
    assert simplify(sympify(b["perimeter"])-(2*sqrt(3)+5*exact_pi/3))==0
    assert simplify(sympify(b["area"])-(4*sqrt(3)-11*exact_pi/6))==0
    for source in ROWS.values():
        for key,v in (("problem_text","different"),("source_description","other"),("source_volume","數學3B")):
            with pytest.raises(ValueError):
                build({**source,key:v},7)
