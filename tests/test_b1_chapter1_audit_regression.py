"""Regression cases from the B1 chapter 1 student-practice audit."""

from fractions import Fraction
import importlib
import re

import pytest

from core.gencode.midpoint_source_fidelity import generate_source_faithful_payload
from core.handwriting_ai_check import HandwritingCheckContext, normalize_multi_part_handwriting_answer
from core.services.drawing_answer_analysis_service import evaluate_line_graph


def _wrapper(name):
    return importlib.import_module(f"skills.vh_數學B1_{name}")


def _verdict(result):
    if isinstance(result, dict):
        return bool(result.get("overall_correct", result.get("is_correct", result.get("correct"))))
    return bool(result)


def test_absolute_value_unbounded_interval_uses_open_infinity():
    mod = _wrapper("AbsoluteValueInequality")
    q = mod.generate(component_id="src_4400", seed=0)
    assert r"\ge 13" in q["question_text"]
    assert q["correct_answer"] == "(-∞,-13] ∪ [13,∞)"
    assert _verdict(mod.check("x<=-13 或 x>=13", q["correct_answer"], q))
    assert not _verdict(mod.check("x<-13 或 x>13", q["correct_answer"], q))


@pytest.mark.parametrize("cid", ["src_4479", "src_4487", "src_4498"])
def test_strict_parameter_range_excludes_vertex_equality(cid):
    mod = _wrapper("QuadraticInequalitySolution")
    seen = set()
    for seed in range(24):
        q = mod.generate(component_id=cid, seed=seed)
        answer = q["correct_answer"]
        kind = q["metadata"]["template_variant"]
        seen.add(kind)
        if kind == "always_positive_m":
            assert answer == "(1,∞)"
            assert _verdict(mod.check("m>1", answer, q))
            assert not _verdict(mod.check("m>=1", answer, q))
        else:
            assert answer == "(-∞,-2)"
            assert _verdict(mod.check("k<-2", answer, q))
            assert not _verdict(mod.check("k<=-2", answer, q))
    assert seen == {"always_positive_m", "always_negative_k"}


@pytest.mark.parametrize("source_id", [4422, 4429, 4440, 4443, 4447, 4511, 4514])
def test_geometric_vertices_span_nonzero_area(source_id):
    for seed in range(80):
        q = generate_source_faithful_payload(source_id, seed)
        coords = q["metadata"]["generation_coords"]
        (ax, ay), (bx, by), (cx, cy) = [coords[k] for k in "ABC"]
        assert (bx-ax)*(cy-ay) != (by-ay)*(cx-ax)
        if source_id in {4422, 4429, 4440}:
            assert coords["D"] == [ax+cx-bx, ay+cy-by]


def test_quadratic_value_grades_zero_and_exact_equivalent_fractions_without_leaking():
    mod = _wrapper("VertexFormOfQuadraticFunction")
    q = mod.generate(component_id="src_4456", seed=15)
    assert q["correct_answer"] == 0
    assert _verdict(mod.check("0", 0, q))
    assert not _verdict(mod.check("", 0, q))
    q = mod.generate(component_id="src_4456", seed=0)
    assert Fraction(q["correct_answer"]) == -Fraction(3, 4)
    assert _verdict(mod.check("-6/8", q["correct_answer"], q))
    assert _verdict(mod.check("-0.75", q["correct_answer"], q))
    assert not _verdict(mod.check("3/4", q["correct_answer"], q))
    assert "答案範例" not in q["question_text"]
    assert "向上" not in mod.generate(component_id="src_4452", seed=0)["question_text"]


def test_trisection_matches_independent_ratio_and_is_not_a_linear_function_type():
    line, division = _wrapper("LinearFunction"), _wrapper("DivisionPointCoordinates")
    assert "src_4426" not in line.GENERATOR_KEYS
    with pytest.raises(RuntimeError, match="unknown_component_id"):
        line.generate(component_id="src_4426", seed=0)
    for seed in range(16):
        q = division.generate(component_id="src_4426", seed=seed)
        assert q["skill_id"] == division.SKILL_ID and q["component_id"] == "src_4426"
        fact = q["validation_facts"]
        expected = tuple((a + 2*d)//3 for a,d in zip(fact["point_a"], fact["point_d"]))
        assert _verdict(division.check(str(expected), q["correct_answer"], q))
        assert not _verdict(division.check(str(fact["point_b"]), q["correct_answer"], q))


def test_medial_triangle_is_centroid_but_two_distances_are_a_different_type():
    mod = _wrapper("MidpointCoordinates")
    medial = mod.generate(component_id="src_4514", seed=0)
    distances = mod.generate(component_id="src_4418", seed=0)
    assert medial["problem_type_id"] == "centroid_coordinate"
    assert distances["problem_type_id"] == "multi_part_midpoint_application"
    assert distances["answer_type"] == "multi_part"
    answer = distances["correct_answer"]
    equivalent = {"part_1": "sqrt(20)", "part_2": "sqrt(26)"}
    assert _verdict(mod.check(equivalent, answer, distances))
    assert not _verdict(mod.check({"part_1": "sqrt(20)", "part_2": ""}, answer, distances))


@pytest.mark.parametrize("markers", [("（１）", "（２）"), ("①", "②"), ("(1)", "(2)"), ("(1) ", " (2) ")])
def test_chapter1_numbered_handwriting_transcript(markers):
    mod = _wrapper("LinearFunction")
    q = mod.generate(component_id="src_4425", seed=0)
    correct = {k: str(v) for k,v in q["correct_answer"].items()}
    ctx = HandwritingCheckContext(skill_id=mod.SKILL_ID, answer_contract=q["answer_contract"],
                                  correct_answer=q["correct_answer"])
    transcript = markers[0] + correct["part_1"] + markers[1] + correct["part_2"]
    assert normalize_multi_part_handwriting_answer(transcript, ctx) == correct
    assert normalize_multi_part_handwriting_answer("（１）" + correct["part_1"], ctx)["part_2"] == ""


@pytest.mark.parametrize("cid", ["src_4433", "src_4434", "src_4448", "src_4449"])
def test_synthetic_drawing_geometry_not_ocr(cid):
    q = _wrapper("LinearFunction").generate(component_id=cid, seed=0)
    spec = q["expected_drawing_spec"]
    points = spec["expected_line"]["points"]
    good = {"confidence": 0.99, "line": {"detected": True, "is_straight": True, "points_on_line": points}}
    bad = {**good, "line": {**good["line"], "points_on_line": [(x,y+3) for x,y in points]}}
    assert evaluate_line_graph(good, spec)["is_correct"] is True
    assert evaluate_line_graph(bad, spec)["is_correct"] is False


def test_source_golf_vertex_and_tiered_basic_fee_are_not_generic_substitutes():
    extremum = _wrapper("QuadraticFunctionExtremum")
    linear = _wrapper("LinearFunction")
    for seed in range(16):
        q = extremum.generate(component_id="src_4459", seed=seed)
        a,b,c = map(int,re.search(r"y=-(\d+)t\^2\+(\d+)t\+(\d+)",q["question_text"]).groups())
        h = Fraction(b,2*a)
        assert q["correct_answer"] == {"part_1": h, "part_2": -a*h*h+b*h+c}
        assert _verdict(extremum.check(q["correct_answer"], q["correct_answer"], q))
        cake = extremum.generate(component_id="src_4502", seed=seed)
        a,b,c = map(int,re.search(r"y=(\d+)x\^2-(\d+)x\+(\d+)",cake["question_text"]).groups())
        h = Fraction(b,2*a)
        correct = next(o["text"] for o in cake["choices"] if o["label"]==cake["correct_answer"])
        assert correct == f"{h} 個，{a*h*h-b*h+c} 元"
        for cid in ("src_4425", "src_4445"):
            p = linear.generate(component_id=cid,seed=seed)
            m = p["metadata"]["givens"]
            pts = p["visual_spec"]["breakpoints"]
            assert pts[0]["y"] == pts[1]["y"] == m["base_fee"]
            expected = {"part_1":m["base_fee"],"part_2":m["base_fee"]+(m["duration"]-m["limit"])*m["overage_rate"]}
            assert p["correct_answer"] == expected


@pytest.mark.parametrize("source", [4477, 4478, 4485, 4486, 4496, 4497, 4508, 4518, 4475, 4483, 4489, 4494, 4495])
def test_restored_quadratic_inequality_variants(source):
    import sympy as sp
    from core.checkers.inequality_solution_checker import parse_real_solution_set, real_solution_sets_equal
    mod = _wrapper("QuadraticInequalitySolution")
    x = sp.Symbol("x", real=True)
    for seed in range(8):
        q = mod.generate(component_id=f"src_{source}", seed=seed)
        ans = q["correct_answer"]
        assert _verdict(mod.check(str(ans) if isinstance(ans,int) else ans, ans, q))
        if source == 4518:
            a, b = map(int,re.search(r"f\(x\)=(\d+)x\^2\+(\d+)x", q["question_text"]).groups())
            actual = next(o["text"] for o in q["choices"] if o["label"] == ans)
            assert actual == f"k>{Fraction(b*b,4*a)}"
        elif source == 4495:
            b, c = re.search(r"P\(x\)=x\^2([+-][0-9]+x)?-([0-9]+)",q["question_text"]).groups()
            b = int(b[:-1]) if b else 0
            assert ans == next(n for n in range(1,100) if n*n+b*n-int(c)>0)
        elif source in (4475,4483,4489,4494):
            c, op, ulo, v = re.search(r"ax\^2\+bx(-\d+)([>≥])0.*?x[<≤](-\d+).*?x[>≥](\d+)",q["question_text"]).groups()
            a,b=ans.values()
            polynomial=a*x*x+b*x+int(c)
            should_be = sp.Interval(-sp.oo,int(ulo),True,op==">") | sp.Interval(int(v),sp.oo,op==">",True)
            assert sp.solve_univariate_inequality(polynomial>0 if op==">" else polynomial>=0,x,relational=False)==should_be
        else:
            a,b,c,op = re.search(r"(\d+)x\^2-(\d+)x\+(\d+)([<>≤≥])0",q["question_text"]).groups()
            expr=int(a)*x*x-int(b)*x+int(c)
            relation={">":expr>0,"≥":expr>=0,"<":expr<0,"≤":expr<=0}[op]
            actual = ans if source != 4508 else next(o["text"] for o in q["choices"] if o["label"]==ans)
            assert real_solution_sets_equal(parse_real_solution_set(actual), sp.solve_univariate_inequality(relation,x,relational=False))


def test_isolated_student_dashboard_and_four_section_http_grading(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path / 'chapter1.db'}")
    app = create_app()
    app.config.update(TESTING=True)
    chapter = "1 坐標系與函數圖形"
    cases = [
        ("1-1 數線與絕對值", "AbsoluteValueInequality", "絕對值不等式", "src_4400", 0),
        ("1-2 平面坐標系與線型函數", "MidpointCoordinates", "中點坐標", "src_4418", 0),
        ("1-3 二次函數", "VertexFormOfQuadraticFunction", "二次函數的頂點式", "src_4456", 15),
        ("1-4 一元二次不等式", "QuadraticInequalitySolution", "一元二次不等式解法", "src_4479", 0),
    ]
    with app.app_context():
        user = User(username="b1_ch1_test_user", password_hash="x", role="student", curriculum_code="vocational")
        db.session.add(user)
        for i, (section, suffix, title, _, _) in enumerate(cases):
            sid = _wrapper(suffix).SKILL_ID
            db.session.add(SkillInfo(skill_id=sid, skill_en_name=sid, skill_ch_name=title,
                                     category=section, description=title, gemini_prompt="fixture", is_active=True))
            db.session.flush()
            db.session.add(SkillCurriculum(skill_id=sid, curriculum="vocational", grade=10, volume="數學B1",
                                           chapter=chapter, section=section, display_order=i))
        db.session.commit()
        user_id = user.id
    client = app.test_client()
    with client.session_transaction() as session:
        session["_user_id"], session["_fresh"] = str(user_id), True
    dashboard = client.get("/dashboard", query_string={
        "view":"curriculum","curriculum":"vocational","volume":"數學B1","chapter":chapter,
    })
    assert dashboard.status_code == 200
    assert all(row[0] in dashboard.get_data(as_text=True) for row in cases)
    for _, suffix, _, cid, seed in cases:
        mod = _wrapper(suffix)
        raw = mod.generate(component_id=cid, seed=seed)
        resp = client.get("/get_next_question", query_string={"skill":mod.SKILL_ID,"component_id":cid,"level":1,"gen_seed":seed})
        assert resp.status_code == 200, resp.get_data(as_text=True)
        delivered = resp.get_json()
        assert "correct_answer" not in delivered
        assert delivered["component_id"] == cid
        given = raw["correct_answer"]
        if isinstance(given, int):
            given = str(given)
        body = {"skill_id":mod.SKILL_ID,"question_uid":delivered["question_uid"],
                "problem_type_id":delivered["problem_type_id"],"answer":given}
        if isinstance(given,dict):
            body["answers"] = given
        result = client.post("/check_answer",json=body)
        assert result.status_code == 200 and result.get_json()["correct"] is True, result.get_json()


CHAPTER_SKILLS = (
    # NumberLine is a historical inactive skill in the tracked deployment report.
    # Keep smoke coverage of its source without enabling its student card.
    "NumberLine", "AbsoluteValue", "AbsoluteValueInequality",
    "AbsoluteValueInequalityExpansionAndGeometricMeaning", "CartesianCoordinateSystemEstablishment",
    "DistanceBetweenTwoPointsInPlane", "MidpointCoordinates", "DivisionPointCoordinates", "LinearFunction",
    "QuadraticFunctionGraph", "VertexFormOfQuadraticFunction", "CompletingTheSquare",
    "QuadraticFunctionExtremum", "QuadraticInequalityAndFactoring", "QuadraticInequalitySolution",
)


@pytest.mark.parametrize("suffix", CHAPTER_SKILLS)
def test_all_registered_components_smoke_16_seeds(suffix):
    mod = _wrapper(suffix)
    for cid in mod.GENERATOR_KEYS:
        for seed in range(16):
            q = mod.generate(component_id=cid, seed=seed)
            assert q["component_id"] == cid and q["skill_id"] == mod.SKILL_ID, (cid, seed)
            assert str(q.get("question_text") or q.get("question") or "").strip(), (cid, seed)
            answer = q["correct_answer"]
            if q.get("expected_drawing_spec"):
                spec = q["expected_drawing_spec"]
                pts = spec["expected_line"]["points"]
                good = {"confidence": 0.99, "line": {"detected": True, "is_straight": True, "points_on_line": pts}}
                bad = {**good, "line": {**good["line"], "points_on_line": [(x,y+4) for x,y in pts]}}
                assert evaluate_line_graph(good, spec)["is_correct"] is True, (cid, seed)
                assert evaluate_line_graph(bad, spec)["is_correct"] is False, (cid, seed)
                continue
            choices = q.get("choices") or []
            if choices:
                # Some legacy wrappers return four unlabeled strings. The
                # student route supplies A–D in their original order.
                normalized = [c if isinstance(c, dict) else {"label": label, "text": c}
                              for label, c in zip("ABCD", choices)]
                assert len(choices) == 4 and {c["label"] for c in normalized} == set("ABCD"), (cid, seed)
                assert len({c["text"] for c in normalized}) == 4, (cid, seed)
                assert answer in {c["label"] for c in normalized}, (cid, seed)
                wrong = next(c["label"] for c in normalized if c["label"] != answer)
            elif isinstance(answer, dict):
                wrong = {k: "-987654" for k in answer}
            else:
                wrong = "-987654"
            val = str(answer) if isinstance(answer, int) else answer
            assert _verdict(mod.check(val, answer, q)), (cid, seed, q.get("answer_type"))
            assert not _verdict(mod.check(wrong, answer, q)), (cid, seed, q.get("answer_type"))


@pytest.mark.parametrize(("suffix", "same", "different"), [
    ("CartesianCoordinateSystemEstablishment", (4417, 4435, 4510), 4509),
    ("MidpointCoordinates", (4423, 4443, 4514), 4418),
    ("DivisionPointCoordinates", (4420, 4426, 4427, 4512), 4513),
    ("VertexFormOfQuadraticFunction", (4456, 4504), 4452),
    ("QuadraticFunctionExtremum", (4458, 4464, 4470, 4472), 4454),
    ("QuadraticFunctionGraph", (4460, 4466), 4450),
    ("QuadraticInequalitySolution", (4477, 4485, 4496, 4508), 4478),
    ("QuadraticInequalitySolution", (4476, 4488, 4495), 4517),
])
def test_mastery_uses_mathematical_task_not_answer_surface(suffix, same, different):
    mod = _wrapper(suffix)
    by_source = {r["textbook_example_id"]: r["problem_type_id"] for r in mod.GENERATOR_SPECS}
    assert len({by_source[n] for n in same}) == 1
    assert by_source[different] != by_source[same[0]]
    for source in (*same, different):
        q = mod.generate(component_id=f"src_{source}", seed=0)
        assert q["problem_type_id"] == by_source[source]


def test_centroid_no_longer_routed_as_division_point():
    old = _wrapper("DivisionPointCoordinates")
    assert "src_4423" not in old.GENERATOR_KEYS
    with pytest.raises(RuntimeError, match="unknown_component_id"):
        old.generate(component_id="src_4423", seed=0)
