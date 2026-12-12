"""B1 3-1 / 3-2 mastery is based on the task and response mode, not source count."""
from importlib import import_module
import re

import pytest
import sympy as sp

from core.practice_type_rotation import get_practice_type_pool

PREFIX = "vh_數學B1_"
EXPECTED = {
    "PolynomialBasicConcepts": (4, 9),
    "PolynomialEquality": (2, 4),
    "PolynomialArithmeticOperations": (9, 17),
    "PolynomialSyntheticDivision": (1, 3),
    "RemainderTheorem": (16, 28),
    "FactorTheorem": (7, 15),
}
X = sp.Symbol("x")


def _skill(name):
    return import_module(f"skills.{PREFIX}{name}")


def _pt(skill, cid):
    return skill.generate(seed=7, component_id=f"src_{cid}")["problem_type_id"]


@pytest.mark.parametrize(("name", "expected"), EXPECTED.items())
def test_denominator_and_coverage(name, expected):
    pool = get_practice_type_pool(PREFIX + name)
    assert (len(pool), sum(map(len, pool.values()))) == expected


def test_forward_and_inverse_reasoning_and_modes_are_distinct():
    arith = _skill("PolynomialArithmeticOperations")
    assert _pt(arith, 4613) == _pt(arith, 4624) == _pt(arith, 4635)
    assert _pt(arith, 4613) != _pt(arith, 4706)
    assert len({_pt(arith, cid) for cid in (4614, 4718, 4719, 4720)}) == 4

    rem = _skill("RemainderTheorem")
    assert _pt(rem, 4643) == _pt(rem, 4657) == _pt(rem, 4668)
    assert _pt(rem, 4656) == _pt(rem, 4667)
    assert len({_pt(rem, cid) for cid in (4627, 4628, 4639, 4643, 4644, 4649, 4656,
                                         4707, 4708, 4721, 4722)}) == 11
    factor = _skill("FactorTheorem")
    assert _pt(factor, 4710) == _pt(factor, 4711)
    assert len({_pt(factor, cid) for cid in (4646, 4647, 4648, 4650, 4655, 4710, 4712)}) == 7


def _value(q):
    answer = q["correct_answer"]
    if q.get("choices"):
        return next(c["text"] for c in q["choices"] if c["label"] == answer)
    return answer


@pytest.mark.parametrize(("cid", "degree"), [(4643, 6), (4657, 5), (4668, 4), (4707, 5)])
def test_high_degree_evaluation_is_not_generic_remainder(cid, degree):
    skill = _skill("RemainderTheorem")
    for seed in range(20):
        q = skill.generate(component_id=f"src_{cid}", seed=seed)
        text = q["question_text"]
        assert "綜合除法" in text
        raw, root = re.search(r"設\$f\(x\)=(.*?)\$.*?\$f\((\d+)\)\$", text).groups()
        poly = sp.sympify(re.sub(r"(\d)x", r"\1*x", raw.replace("^{", "**").replace("}", "")), locals={"x": X})
        assert sp.degree(poly, X) == degree
        expected = str(poly.subs(X, int(root)))
        ans = _value(q)
        values = list(ans.values()) if isinstance(ans, dict) else [ans]
        assert values == [expected] * (2 if cid == 4643 else 1)


def test_high_exponent_choice_requires_parity():
    skill = _skill("RemainderTheorem")
    for seed in range(20):
        q = skill.generate(component_id="src_4721", seed=seed)
        stem = q["question_text"]
        assert "$x+1$" in stem
        raw = re.search(r"設\$f\(x\)=(.*?)\$", stem).group(1)
        poly = sp.sympify(re.sub(r"(\d)x", r"\1*x", raw.replace("^{", "**").replace("}", "")), locals={"x": X})
        exps = {t[0][0] for t in sp.Poly(poly, X).terms()}
        assert max(exps) >= 21 and any(e % 2 == 0 and e for e in exps)
        assert _value(q) == str(poly.subs(X, -1))


@pytest.mark.parametrize(("name", "old", "cases"), [
    ("PolynomialArithmeticOperations", "polynomial_product_term_coefficient", [4613, 4624, 4706]),
    ("RemainderTheorem", "remainder_theorem_find_params", [4644, 4658, 4722, 4649]),
    ("FactorTheorem", "factor_theorem_linear_param_solve", [4646, 4651, 4710, 4655]),
])
def test_student_practice_repeats_only_count_once(tmp_path, monkeypatch, name, old, cases):
    from app import create_app
    from config import Config
    from core.practice_type_mastery import get_skill_type_progress, list_required_problem_types
    from models import SkillInfo, StudentProblemTypeMastery, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path / 'ch3-mastery.db'}")
    app = create_app()
    app.config.update(TESTING=True)
    skill = _skill(name)
    sid = skill.SKILL_ID
    with app.app_context():
        user = User(username="b1_ch3", password_hash="x", role="student", curriculum_code="vocational")
        db.session.add(user)
        db.session.add(SkillInfo(skill_id=sid, skill_en_name=sid, skill_ch_name=name, category="3",
                                 description="fixture", gemini_prompt="fixture", is_active=True))
        db.session.flush()
        uid = user.id
        db.session.add(StudentProblemTypeMastery(user_id=uid, skill_id=sid, problem_type_id=old, status="MASTERED"))
        db.session.commit()
        assert get_skill_type_progress(uid, sid)["mastered_count"] == 0

    client = app.test_client()
    with client.session_transaction() as session:
        session.update(_user_id=str(uid), _fresh=True)
    response = client.get(f"/practice/{sid}")
    assert response.status_code == 200
    assert f"已掌握題型 0/{len(list_required_problem_types(sid))}" in response.get_data(as_text=True)

    required = set(list_required_problem_types(sid))
    earned = set()
    for index, cid in enumerate(cases):
        component = f"src_{cid}"
        response = client.get("/get_next_question", query_string={
            "skill": sid, "component_id": component, "level": 1, "gen_seed": 7})
        q = response.get_json()
        answer = skill.generate(component_id=component, seed=7)["correct_answer"]
        assert response.status_code == 200 and q["problem_type_id"] == _pt(skill, cid), q
        result = client.post("/check_answer", json={
            "skill_id": sid, "question_uid": q["question_uid"],
            "problem_type_id": q["problem_type_id"], "answer": answer})
        assert result.status_code == 200 and result.get_json()["correct"] is True, result.get_json()
        earned.add(q["problem_type_id"])
        assert len(earned) == max(1, index)
        with app.app_context():
            progress = get_skill_type_progress(uid, sid)
            assert progress["total_types"] == len(required)
            assert {v["problem_type_id"] for v in progress["types"] if v["status"] == "MASTERED"} == earned
            assert StudentProblemTypeMastery.query.filter_by(user_id=uid, skill_id=sid, problem_type_id=old
                                                              ).one().status == "MASTERED"

    # Finish the actual exercise flow for every remaining type, not just the sample split.
    for type_id, templates in get_practice_type_pool(sid).items():
        if type_id in earned or type_id not in required:
            continue
        component = templates[0]["component_id"]
        q = client.get("/get_next_question", query_string={
            "skill": sid, "component_id": component, "level": 1, "gen_seed": 7}).get_json()
        assert q["problem_type_id"] == type_id
        answer = skill.generate(component_id=component, seed=7)["correct_answer"]
        result = client.post("/check_answer", json={
            "skill_id": sid, "question_uid": q["question_uid"],
            "problem_type_id": type_id, "answer": answer})
        assert result.status_code == 200 and result.get_json()["correct"] is True, (component, result.get_json())
    with app.app_context():
        progress = get_skill_type_progress(uid, sid)
        assert progress["mastered_count"] == progress["total_types"] == len(required)
