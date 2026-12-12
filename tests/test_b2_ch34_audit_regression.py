"""Independent mathematics and emitted practice types for B2 chapters 3–4."""
from importlib import import_module
import re

import pytest
import sympy as sp
from sympy.parsing.sympy_parser import (
    implicit_multiplication_application, parse_expr, standard_transformations,
)

from core.checkers.inequality_solution_checker import (
    parse_real_solution_set, real_solution_sets_equal,
)
from core.domain.circle_plane_domain import build_circle_plane_matrix
from core.domain.vector_plane_domain import build_vector_plane_matrix
from core.practice_type_rotation import get_practice_type_pool


def _skill(suffix):
    return import_module(f"skills.vh_數學B2_SubSection_{suffix}")


def _linear_form(equation):
    symbols = dict(zip("xyk", sp.symbols("x y k")))
    return sp.Poly(parse_expr(
        equation.split("=")[0], local_dict=symbols,
        transformations=standard_transformations + (implicit_multiplication_application,),
    ), *symbols.values())


def _menu(question):
    return next(option["text"] for option in question["choices"]
                if option["label"] == question["correct_answer"])


def test_line_relation_ranges_oracle_uses_coefficients_printed_in_stem():
    for seed in (0, 2, 6, 9, 21):
        q = _skill("4_2_2").generate(component_id="src_11868", seed=seed)
        line, radius2 = re.search(r"L:([^$]+)\$.*?y\^\{2\}=(\d+)\$", q["question_text"]).groups()
        a, b, c = (_linear_form(line).coeff_monomial(s) for s in sp.symbols("x y k"))
        edge = sp.sqrt(sp.Integer(radius2) * (a*a+b*b)) / abs(c)
        correct = q["correct_answer"]
        assert real_solution_sets_equal(
            parse_real_solution_set(correct["(2)相割"]), sp.Interval.open(-edge, edge),
        )
        assert real_solution_sets_equal(
            parse_real_solution_set(correct["(1)不相交"]),
            sp.Interval.open(-sp.oo, -edge) | sp.Interval.open(edge, sp.oo),
        )


def test_point_outside_requires_real_positive_radius():
    q = _skill("4_2_1").generate(component_id="src_11875", seed=4)
    assert "圓外" in q["question_text"]
    assert real_solution_sets_equal(parse_real_solution_set(q["correct_answer"]), sp.Interval.open(-7, 1))


@pytest.mark.parametrize(("cid", "parallel"), [(11861, True), (11872, True), (11862, False)])
def test_tangents_are_exact_and_have_correct_direction(cid, parallel):
    vx, vy = sp.symbols("x y")
    for seed in (0, 1, 2, 15):
        q = _skill("4_2_3").generate(component_id=f"src_{cid}", seed=seed)
        g = q["metadata"]["givens"]
        h, k, r, a, b = map(sp.sympify, (g["h"], g["k"], g["r"], g["a"], g["b"]))
        assert len(set(q["correct_answer"].values())) == 2
        for line in q["correct_answer"].values():
            poly = _linear_form(line)
            aa, bb, cc = [poly.coeff_monomial(mon) for mon in (vx, vy, 1)]
            assert sp.simplify((aa*h + bb*k + cc)**2 - r**2*(aa**2 + bb**2)) == 0
            assert (aa*b-bb*a if parallel else aa*a+bb*b) == 0


def test_tangent_lengths_really_start_outside_both_circles():
    for seed in (0, 67, 121, 144):
        q = build_circle_plane_matrix(operation="compute_tangent_segment_lengths", seed=seed)
        g = q["givens"]
        px, py = map(sp.sympify, g["point"])
        for i, circle in enumerate(g["circles"], 1):
            if circle["form"] == "general":
                dd, ee, ff = map(sp.sympify, (circle["d"], circle["e"], circle["f"]))
                h, k, r2 = -dd/2, -ee/2, (dd*dd+ee*ee)/4-ff
            else:
                h, k, r2 = map(sp.sympify, (circle["h"], circle["k"], circle["r2"]))
            power = (px-h)**2+(py-k)**2-r2
            assert power > 0
            assert sp.sympify(q["answer"]["value"][f"({i})"])**2 == power


def test_through_center_is_not_a_second_true_relation_choice():
    q = build_circle_plane_matrix(operation="classify_line_circle_relation_mcq", seed=2)
    h, k, a, b, c = (sp.sympify(q["givens"][x]) for x in ("h", "k", "a", "b", "c"))
    assert a*h+b*k+c == 0 and q["answer"]["value"] == "相交"
    assert not any("過圓心" in x["text"] for x in q["choices"])


def test_vector_geometry_never_calls_coincident_or_collinear_points_a_triangle():
    for seed in range(35):
        p = build_vector_plane_matrix(operation="solve_parallelogram_fourth_vertex", seed=seed)
        A, B, C = (p["givens"][x] for x in ("a", "b", "c"))
        assert (B[0]-A[0])*(C[1]-A[1]) != (B[1]-A[1])*(C[0]-A[0])
        t = build_vector_plane_matrix(operation="compute_triangle_chain_and_perimeter", seed=seed)
        ab, bc = (t["givens"][x] for x in ("ab", "bc"))
        assert ab[0]*bc[1] != ab[1]*bc[0]


def test_vector_source_targets_match_original_questions():
    for seed in range(12):
        q = _skill("3_1_2").generate(component_id="src_11733", seed=seed)
        assert "-" not in q["question_text"]
        q = _skill("3_1_3").generate(component_id="src_11735", seed=seed)
        assert "-" in q["question_text"]

        q = _skill("3_2_2").generate(component_id="src_11779", seed=seed)
        assert "BC" in q["correct_answer"] and "AC" not in q["correct_answer"]

        q = _skill("3_3_1").generate(component_id="src_11824", seed=seed)
        g = q["metadata"]["givens"]
        a,b = (sp.Matrix(g[k]) for k in ("a", "b"))
        angle = g["angle_degrees"]
        assert sp.simplify(a.dot(b)/(a.norm()*b.norm()) - sp.cos(sp.pi*angle/180)) == 0
        assert str(angle) in _menu(q) and "試求兩向量的夾角" in q["question_text"]

        q = _skill("3_3_5").generate(component_id="src_11825", seed=seed)
        g = q["metadata"]["givens"]
        A,B,t = map(sp.sympify,(g["mag_a"],g["mag_b"],g["angle_degrees"]))
        expected = A*A+4*B*B-4*A*B*sp.cos(sp.pi*t/180)
        value = next(c.get("value") or c["text"] for c in q["choices"] if c["label"] == q["correct_answer"])
        assert sp.simplify(sp.sympify(value)**2 - expected) == 0

    q = _skill("3_3_3").generate(component_id="src_11804", seed=0)
    assert "東方" in q["question_text"] and "北方" in q["question_text"]
    assert not any(label in q["question_text"] for label in (r"A\left(", r"B\left("))
    assert not {p["label"] for p in q["visual_spec"]["points"]} & {"A","B"}


def test_circle_general_card_uses_general_form_as_input():
    q = _skill("4_1_2").generate(component_id="src_11849", seed=0)
    initial = q["question_text"].split("。")[0]
    assert "x^{2}+y^{2}" in initial and r"\left(" not in initial


@pytest.mark.parametrize(("suffix", "written", "choice"), [
    ("3_2_2","compute_vector_sum_difference_written","compute_vector_sum_difference_choice"),
    ("3_2_6","compute_scaled_direction_vector_written","compute_scaled_direction_vector_choice"),
    ("3_3_1","compute_cosine_of_angle_from_dot_written","compute_angle_from_vectors_choice"),
    ("3_3_5","compute_dot_product_from_magnitudes_angle_written","compute_norm_of_vector_difference_choice"),
    ("4_2_2","solve_line_circle_tangent_parameter_written","solve_line_circle_tangent_parameter_choice"),
])
def test_new_mastery_groups_are_selectable_and_match_emitted_forms(suffix, written, choice):
    skill = _skill(suffix)
    pool = get_practice_type_pool(skill.SKILL_ID, module=skill)
    for mode, type_id in (("short_answer",written),("single_choice",choice)):
        assert type_id in pool
        for seed in (0,3,8):
            q = skill.generate(problem_type_id=type_id,seed=seed)
            assert q["problem_type_id"] == type_id
            assert q["presentation_mode"] == mode
            verdict = skill.check(q["correct_answer"],q["correct_answer"],q)
            assert verdict is True or isinstance(verdict,dict) and verdict.get("correct") is True


def test_line_circle_written_single_and_multiple_items_share_one_type():
    skill = _skill("4_2_2")
    pool = get_practice_type_pool(skill.SKILL_ID,module=skill)
    assert {r["component_id"] for r in pool["classify_line_circle_relation_written"]} == {
        "src_11853","src_11854","src_11867","src_11869",
    }
    assert "classify_lines_vs_circle_multipart" not in pool


def test_student_route_can_request_the_new_vector_type(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillInfo, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path/'b234.db'}")
    app = create_app()
    app.config.update(TESTING=True)
    sid = _skill("3_3_5").SKILL_ID
    with app.app_context():
        student = User(username="b2_ch34_test",password_hash="x",role="student",curriculum_code="vocational")
        db.session.add(student)
        db.session.add(SkillInfo(skill_id=sid,skill_en_name=sid,skill_ch_name=sid,
                                 description="fixture",category="fixture",gemini_prompt="fixture",is_active=True))
        db.session.commit()
        uid = student.id
    client = app.test_client()
    with client.session_transaction() as sess:
        sess["_user_id"],sess["_fresh"] = str(uid),True
    r = client.get("/get_next_question",query_string={
        "skill":sid,"mode":"type_rotation","problem_type":"compute_norm_of_vector_difference_choice",
        "gen_seed":0,"level":1,
    })
    assert r.status_code == 200
    payload = r.get_json()
    assert payload["component_id"] == "src_11825"
    assert payload["presentation_mode"] == "single_choice"
    assert "correct_answer" not in payload


def test_collinear_section_source_keeps_oriented_one_basis_task():
    skill = _skill("3_1_4")
    positions = dict(A=0, C=1, D=2, B=3)
    cases = set()
    for seed in range(25):
        q = skill.generate(component_id="src_11748", seed=seed)
        assert q["presentation_mode"] == "short_answer"
        assert "AC=CD=DB" in q["question_text"]
        giv, target = re.findall(r"\\overrightarrow\{([A-D]{2})\}", q["question_text"])
        a, b = (positions[x[1]] - positions[x[0]] for x in (giv,target))
        expected = sp.Rational(b,a) * sp.Symbol("a" if giv == "AC" else "b")
        assert sp.sympify(q["correct_answer"]) == expected
        for candidate,is_correct in ((expected,True),(-expected,False)):
            verdict = skill.check(str(candidate),q["correct_answer"],q)
            assert (verdict.get("correct") if isinstance(verdict,dict) else verdict) is is_correct
        cases.add((giv,target))
    assert cases == {("AC","AD"),("AC","BD"),("AB","AC"),("AB","BC")}
    peer = skill.generate(component_id="src_11741",seed=0)
    assert "三等分點" in peer["question_text"] and "AC=CD=DB" not in peer["question_text"]
