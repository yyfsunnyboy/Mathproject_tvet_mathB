"""B2 reuses the tested B1 stage UI without changing the mastery ledger schema."""
from importlib import import_module
from pathlib import Path
import re

import pytest

from core.b1_practice_stages import LABELS, _b2_archived_stages, is_staged_skill, pick_stage
from core.practice_type_mastery import get_skill_type_progress, list_required_problem_types, normalize_type_id

B2 = "vh_數學B2_"
SKILLS = sorted(p.stem for p in (Path(__file__).resolve().parents[1] / "skills").glob(B2 + "*.py"))


def test_b2_inventory_is_exactly_partitioned_and_empty_stages_skip():
    assert len(SKILLS) == 42
    for sid in SKILLS:
        registry = set(list_required_problem_types(sid))
        assert is_staged_skill(sid) and registry
        p = get_skill_type_progress(0, sid)
        assigned = [pt for stage in p["stages"] for pt in stage["types"]]
        assert [stage["label"] for stage in p["stages"]] == list(LABELS.values())
        assert len(assigned) == len(registry) == p["total_types"]
        assert set(assigned) == registry
        assert pick_stage(p["stages"]) == next(stage for stage in p["stages"] if stage["total"])
        for stage in p["stages"]:
            if not stage["total"]:
                assert not stage["unlocked"] and not stage["complete"]
                assert pick_stage(p["stages"], stage["id"]) is None
    assert not is_staged_skill(B2+"SubSection_1_4_1")
    assert not is_staged_skill("vh_數學B3_SubSection_4_1_1")


@pytest.fixture
def student_app(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillInfo, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path / 'b2-stage.db'}")
    app = create_app()
    app.config.update(TESTING=True)
    with app.app_context():
        user = User(username="staged_b2", password_hash="x", role="student", curriculum_code="vocational")
        db.session.add(user)
        for sid in SKILLS:
            db.session.add(SkillInfo(skill_id=sid, skill_en_name=sid, skill_ch_name=sid,
                                     category="fixture", description="fixture", gemini_prompt="fixture", is_active=True))
        db.session.flush()
        uid = user.id
        db.session.commit()
    client = app.test_client()
    with client.session_transaction() as sess:
        sess.update(_user_id=str(uid), _fresh=True)
    return app, client, uid


def test_student_can_open_every_b2_card_and_receive_its_first_type(student_app):
    app, client, uid = student_app
    for sid in SKILLS:
        with app.app_context():
            stages = get_skill_type_progress(uid, sid)["stages"]
            expected = pick_stage(stages)
        page = client.get(f"/practice/{sid}")
        body = page.get_data(as_text=True)
        assert page.status_code == 200 and 'id="b1-stage-panel"' in body, sid
        for stage in stages:
            assert f"{stage['label']} 0/{stage['total']}" in body, sid
        served = client.get("/get_next_question", query_string={
            "skill": sid, "mode": "type_rotation", "gen_seed": 7, "level": 1,
        })
        q = served.get_json()
        assert served.status_code == 200 and q["practice_stage"] == expected["id"], (sid, q)
        assert normalize_type_id(q["problem_type_id"]) == expected["types"][0], (sid, q)


def test_real_source_takes_precedence_over_archive_not_the_choice_count(student_app):
    from core.practice_type_rotation import get_practice_type_pool
    from models import TextbookExample, db

    app, _, uid = student_app
    sid = B2 + "SubSection_3_2_2"
    with app.app_context():
        target = [(pt, row) for pt, rows in get_practice_type_pool(sid).items()
                  for row in rows if row["textbook_example_id"] == 11821]
        assert len(target) == 1  # If ownership is revisited, choose an equivalent source fixture.
        pt = normalize_type_id(target[0][0])
        assert "assessment" in _b2_archived_stages()[11821]
        assert pt in get_skill_type_progress(uid, sid)["stages"][2]["types"]
        # Local explicit source metadata wins for this record, not choice format.
        related = get_practice_type_pool(sid)[target[0][0]]
        for row in related:
            db.session.add(TextbookExample(id=row["textbook_example_id"], skill_id=sid,
                                          source_curriculum="vocational", source_volume="數學B2",
                                          source_chapter="第3章 向量", source_section="3-2 向量",
                                          source_description="3-2習題 基礎題 1",
                                          problem_type="basic_exercise", problem_text="fixture"))
        db.session.commit()
        assert pt in get_skill_type_progress(uid, sid)["stages"][0]["types"]


def test_basic_only_b2_card_completes_without_empty_review(student_app):
    app, client, uid = student_app
    sid = B2 + "RatioAndRatioValue"
    mod = import_module("skills." + sid)
    query = {"skill": sid, "mode": "type_rotation", "gen_seed": 7, "level": 1}
    with app.app_context():
        start = get_skill_type_progress(uid, sid)["stages"]
    stage = pick_stage(start)
    assert stage["total"] == 1
    for empty in (s for s in start if not s["total"]):
        assert client.get("/get_next_question", query_string={**query, "review_stage": empty["id"]}).status_code == 400
    q = client.get("/get_next_question", query_string=query).get_json()
    generated = mod.generate(component_id=q["component_id"], seed=7)
    answer = generated["correct_answer"]
    out = client.post("/check_answer", json={"skill_id": sid, "question_uid": q["question_uid"],
                                            "problem_type_id": q["problem_type_id"], "answer": answer}).get_json()
    assert out["correct"] and out["skill_complete"]
    assert out["mastered_types"] == out["total_types"] == 1
    assert next(s for s in out["practice_stages"] if s["id"] == stage["id"])["complete"]


def test_pure_b2_merges_preserve_evidence_without_migrating_records(student_app):
    from models import StudentProblemTypeMastery, db

    app, _, uid = student_app
    sid = B2 + "SubSection_2_2_3"
    former = "solve_height_decimal_from_sight_line_elevation"
    current = "solve_height_from_sight_line_elevation"
    with app.app_context():
        db.session.add(StudentProblemTypeMastery(
            user_id=uid, skill_id=sid, problem_type_id=former, status="MASTERED",
        ))
        db.session.commit()
        p = get_skill_type_progress(uid, sid)
        assert p["mastered_count"] == 1
        assert former not in list_required_problem_types(sid)
        assert next(r for r in p["types"] if r["problem_type_id"] == current)["status"] == "MASTERED"
        assert StudentProblemTypeMastery.query.filter_by(user_id=uid, skill_id=sid).one().problem_type_id == former


@pytest.mark.parametrize(("eid", "old", "new"), [
    (11583, "TrigonometricFunctionsOfAcuteAngles", "ArcLengthAndAreaOfSector"),
    (11584, "TrigonometricValuesOfSpecialAngles", "TrigonometricFunctionsOfAcuteAngles"),
    (11655, "SubSection_1_4_3", "SubSection_1_4_4"),
    (11671, "SubSection_1_4_4", "SubSection_1_4_3"),
    (11673, "SubSection_1_4_4", "CalculatingFunctionValuesUsingCalculator"),
    (11697, "SubSection_2_2_5", "SubSection_2_2_3"),
])
def test_old_direct_practice_link_follows_published_owner(student_app, eid, old, new):
    from urllib.parse import parse_qs, unquote, urlsplit
    from models import TextbookExample, db

    app, client, _ = student_app
    with app.app_context():
        db.session.add(TextbookExample(
            id=eid, skill_id=B2+old, source_curriculum="vocational", source_volume="數學B2",
            source_chapter="fixture", source_section="fixture", source_description="fixture",
            problem_text="Old locally bound row",
        ))
        db.session.commit()
    page = client.get(f"/practice/{B2+old}", query_string={"textbook_example_id": eid})
    assert page.status_code == 302
    url = urlsplit(page.location)
    assert unquote(url.path) == f"/practice/{B2+new}"
    assert parse_qs(url.query) == {"component_id": [f"src_{eid}"]}
    old_api = client.get("/get_next_question", query_string={"skill": B2+old, "component_id": f"src_{eid}"})
    assert old_api.status_code == 409 and old_api.get_json()["error_code"] == "B2_COMPONENT_MOVED"
    api = client.get("/get_next_question", query_string={"skill": B2+new, "textbook_example_id": eid, "gen_seed": 7})
    assert api.status_code == 200 and api.get_json()["component_id"] == f"src_{eid}"
    with app.app_context():
        assert db.session.get(TextbookExample, eid).skill_id == B2+old


def test_b2_mastery_overlay_keeps_generator_and_checker_unchanged(student_app, monkeypatch):
    from core import b2_mastery_taxonomy as taxonomy
    from core.practice_type_rotation import get_practice_type_pool
    from models import StudentProblemTypeMastery, db

    sid = B2 + "TrigonometricFunctionsOfAcuteAngles"
    old = "solve_acute_trig_constraints"
    renamed = {
        f"src_{eid}": "acute_one_ratio_to_others" if eid in {11558, 11568} else "acute_constraint_combination"
        for eid in (11558, 11568, 11577, 11579, 11582)
    }
    orig = taxonomy.load_b2_mastery_overrides
    monkeypatch.setattr(taxonomy, "load_b2_mastery_overrides", lambda *a: {**orig(*a), **renamed})
    app, client, uid = student_app
    with app.app_context():
        db.session.add(StudentProblemTypeMastery(user_id=uid, skill_id=sid, problem_type_id=old, status="MASTERED"))
        db.session.commit()
        progress = get_skill_type_progress(uid, sid)
        assert progress["mastered_count"] == 0
        assert old not in {row["problem_type_id"] for row in progress["types"]}
        assert StudentProblemTypeMastery.query.filter_by(user_id=uid, skill_id=sid).one().problem_type_id == old

    pool = get_practice_type_pool(sid)
    assert {r["component_id"] for r in pool["acute_one_ratio_to_others"]} == {"src_11558", "src_11568"}
    mod = import_module("skills." + sid)
    generated = mod.generate(problem_type_id="acute_one_ratio_to_others", seed=7)
    assert generated["component_id"] in renamed
    assert generated["problem_type_id"] == generated["metadata"]["problem_type_id"] == "acute_one_ratio_to_others"
    assert generated["answer_contract"]["checker"]
    response = client.get("/get_next_question", query_string={
        "skill": sid, "component_id": generated["component_id"], "gen_seed": 7,
    })
    assert response.status_code == 200
    question = response.get_json()
    assert question["component_id"] == generated["component_id"]
    assert question["problem_type_id"] == generated["problem_type_id"]
    verdict = client.post("/check_answer", json={
        "skill_id": sid, "question_uid": question["question_uid"],
        "problem_type_id": question["problem_type_id"], "answer": generated["correct_answer"],
    }).get_json()
    assert verdict["correct"]


def test_every_b2_template_matches_effective_family_and_is_reachable(student_app):
    from collections import defaultdict
    from core.b2_mastery_taxonomy import load_b2_mastery_overrides
    from core.practice_type_rotation import get_practice_type_pool

    _, client, _ = student_app
    all_components = set()
    for sid in SKILLS:
        pool = get_practice_type_pool(sid)
        families = defaultdict(set)
        for pt, rows in pool.items():
            mod = import_module("skills." + sid)
            for row in rows:
                cid = row["component_id"]
                assert cid not in all_components, cid
                all_components.add(cid)
                generated = mod.generate(component_id=cid, seed=7)
                assert generated["component_id"] == cid
                assert normalize_type_id(generated["problem_type_id"]) == normalize_type_id(pt)
                presentation = generated.get("presentation_mode") or generated.get("metadata", {}).get("presentation_mode")
                contract = generated.get("answer_contract") or {}
                mode = (
                    "choice" if presentation in {"multiple_choice", "single_choice", "choice", "mcq"}
                    or (contract.get("answer_type") in {"single_choice", "multiple_choice", "choice"})
                    else "drawing" if presentation in {"drawing", "vector_drawing"} else "written"
                )
                families[pt].add(mode)
                response = client.get("/get_next_question", query_string={"skill": sid, "component_id": cid, "gen_seed": 7})
                actual = response.get_json() or {}
                assert response.status_code == 200, (cid, actual)
                assert actual["component_id"] == cid
                assert normalize_type_id(actual["problem_type_id"]) == normalize_type_id(pt)
        assert all(len(modes) == 1 for modes in families.values()), (sid, families)
    assert set(load_b2_mastery_overrides()) <= all_components
    assert "src_11575" not in all_components  # incomplete historical source token; do not enable by counting


def test_reclassified_b2_templates_keep_source_components_and_answer_contracts():
    from core.b2_mastery_taxonomy import load_b2_mastery_overrides
    from core.gencode.runtime_skill_wrapper import _load_v3_skill_router
    from core.practice_type_rotation import get_practice_type_pool

    root = str(Path(__file__).resolve().parents[1] / "agent_skills_v3")
    changes = load_b2_mastery_overrides()
    assert changes, "the published audit must contain reviewed overrides"
    for sid in SKILLS:
        facade = import_module("skills." + sid)
        router = _load_v3_skill_router(sid, root)
        for new, rows in get_practice_type_pool(sid).items():
            for row in rows:
                cid = row["component_id"]
                if cid not in changes:
                    continue
                assert new == changes[cid]
                for seed in (0, 17, 41):
                    raw = router.generate(component_id=cid, seed=seed)
                    q = facade.generate(component_id=cid, seed=seed)
                    assert q["problem_type_id"] == new
                    assert q["component_id"] == raw["component_id"] == cid
                    for key in ("question_text", "question", "correct_answer", "answer_contract", "choices"):
                        assert q.get(key) == raw.get(key), (sid, cid, seed, key)


def test_b2_revised_denominators_match_the_audit():
    from collections import Counter
    from core.practice_type_rotation import get_practice_type_pool

    by_chapter = Counter()
    for sid in SKILLS:
        chapter = int(sid.split("SubSection_", 1)[1][0]) if "SubSection_" in sid else 1
        by_chapter[chapter] += len(list_required_problem_types(sid))
    assert by_chapter == {1: 44, 2: 27, 3: 53, 4: 38}

    def ids(name):
        return {row["textbook_example_id"]: pt
                for pt, rows in get_practice_type_pool(B2 + name).items() for row in rows}

    acute = ids("TrigonometricFunctionsOfAcuteAngles")
    assert acute[11558] == acute[11568]
    assert acute[11577] == acute[11579]
    assert len({acute[11558], acute[11577], acute[11582]}) == 3
    circles = ids("SubSection_4_2_2")
    assert circles[11853] == circles[11869]
    assert circles[11855] == circles[11868] and circles[11868] != circles[11883]
    vector = ids("SubSection_3_1_4")
    assert vector[11748] != vector[11751]


def test_b2_safe_circle_merges_keep_old_progress(student_app):
    from models import StudentProblemTypeMastery, db

    app, _, uid = student_app
    sid = B2 + "SubSection_4_2_2"
    old_to_current = {
        "count_line_circle_intersections": "classify_line_circle_relation_written",
        "compute_storm_path_length_in_circle": "compute_chord_length",
        "solve_axis_tangent_parameter": "solve_line_circle_tangent_parameter_written",
        "solve_line_circle_relation_ranges_multipart": "solve_line_circle_parameter_range",
    }
    with app.app_context():
        for old in old_to_current:
            db.session.add(StudentProblemTypeMastery(user_id=uid, skill_id=sid, problem_type_id=old, status="MASTERED"))
        db.session.commit()
        p = get_skill_type_progress(uid, sid)
        assert p["mastered_count"] == len(old_to_current)
        assert {r["problem_type_id"] for r in p["types"] if r["status"] == "MASTERED"} == set(old_to_current.values())
        assert {r.problem_type_id for r in StudentProblemTypeMastery.query.filter_by(user_id=uid, skill_id=sid)} == set(old_to_current)


@pytest.mark.parametrize("component_id", ["src_11861", "src_11862", "src_11872"])
def test_tangent_pair_student_submission_accepts_both_orders(student_app, component_id):
    _, client, _ = student_app
    sid = B2 + "SubSection_4_2_3"
    query = {"skill": sid, "component_id": component_id, "gen_seed": 0}
    generated = import_module("skills." + sid).generate(component_id=component_id, seed=0)
    first, second = generated["correct_answer"].values()

    def submit(answer):
        resp = client.get("/get_next_question", query_string=query)
        assert resp.status_code == 200
        issued = resp.get_json()
        assert issued["component_id"] == component_id
        assert "順序不限" in issued["question_text"]
        sent = client.post("/check_answer", json={
            "skill_id": sid, "question_uid": issued["question_uid"],
            "problem_type_id": issued["problem_type_id"], "answer": answer,
        })
        assert sent.status_code == 200
        return sent.get_json()

    assert not submit({"切線一": second, "切線二": second})["correct"]
    assert not submit({"切線一": second, "切線二": ""})["correct"]
    assert submit({"切線一": second, "切線二": first})["correct"]
    assert submit({"切線一": first, "切線二": second})["correct"]


def test_tangent_graph_reference_excludes_answer_curve_and_grades_period(student_app):
    from xml.etree import ElementTree

    _, client, _ = student_app
    sid = B2 + "SubSection_1_4_3"
    issued = client.get("/get_next_question", query_string={
        "skill": sid, "component_id": "src_11671", "gen_seed": 7,
    }).get_json()
    assert issued["component_id"] == "src_11671"
    assert "最小正週期" in issued["question_text"]
    assert "依來源圖" not in issued["question_text"]
    visual = issued["visual_spec"]
    assert visual["required"] and visual["usage"] == "practice_scratchpad_background"
    assert visual["asset_path"].startswith("/static/question_assets/")
    assert issued["visual_aids"][0]["asset_path"] == visual["asset_path"]
    response = client.get(visual["asset_path"])
    assert response.status_code == 200 and response.mimetype == "image/svg+xml"
    svg = ElementTree.fromstring(response.data)
    title = svg.find("{http://www.w3.org/2000/svg}title").text
    assert title == "y = tan x 的參考圖"
    assert b"|tan" not in response.data and b"abs(" not in response.data
    # Each original tangent branch rises through zero; no absolute-value curve.
    curve_paths = [x for x in svg if x.get("stroke") == "#18738b"]
    assert len(curve_paths) == 3
    assert all(float(x.get("d").split()[1]) > 147 > float(x.get("d").split()[-1]) for x in curve_paths)
    def submit(question, period):
        return client.post("/check_answer", json={
            "skill_id": sid, "question_uid": question["question_uid"],
            "problem_type_id": question["problem_type_id"], "answer": {"period": period},
        }).get_json()
    assert not submit(issued, "2π")["correct"]
    fresh = client.get("/get_next_question", query_string={
        "skill": sid, "component_id": "src_11671", "gen_seed": 7,
    }).get_json()
    assert submit(fresh, "π")["correct"]


def test_circle_grouped_ocr_to_student_submission(student_app, monkeypatch):
    from core.routes import adaptive_api

    _, client, _ = student_app
    sid = B2 + "SubSection_4_1_1"
    issued = client.get("/get_next_question", query_string={
        "skill": sid, "component_id": "src_11826", "gen_seed": 0,
    }).get_json()
    assert issued["component_id"] == "src_11826"
    monkeypatch.setattr(adaptive_api, "_call_ai_handwriting_checker", lambda payload, ctx: {
        "mode": "final_answer_only", "confidence": 0.99,
        "recognized_answer": "（2）半徑3，圓心(3,-4)（1）圓心(0,0)，半徑5（3）(4,0)，2/3",
    })
    ocr = client.post("/api/practice/ai-check-handwriting", json={
        "question_uid": issued["question_uid"],
        "image_base64": "data:image/png;base64,fake-test-image",
    })
    assert ocr.status_code == 200
    result = ocr.get_json()
    assert result["normalized_answer"]["(2)圓心"] == "(3,-4)"
    assert result["normalized_answer"]["(3)半徑"] == "2/3"
    assert result["is_correct"]
    checked = client.post("/check_answer", json={
        "skill_id": sid, "question_uid": issued["question_uid"],
        "problem_type_id": issued["problem_type_id"], "answer": result["normalized_answer"],
    })
    assert checked.status_code == 200 and checked.get_json()["correct"]


@pytest.mark.parametrize("second_radius", ["3", "7"])
def test_circle_tutor_reports_missing_field_without_misgrading_correct_radius(
    student_app, monkeypatch, second_radius,
):
    from core.routes import adaptive_api, analysis

    app, client, uid = student_app
    sid = B2 + "SubSection_4_1_1"
    issued = client.get("/get_next_question", query_string={
        "skill": sid, "component_id": "src_11826", "gen_seed": 45,
    }).get_json()
    assert issued["component_id"] == "src_11826"
    assert "9\\left( x+4" in issued["question_text"]
    transcription = rf"（2）圓心(3,3)，半徑{second_radius}（3）圓心(-4,0)，半徑\frac{{2}}{{3}}"
    monkeypatch.setattr(adaptive_api, "_call_ai_handwriting_checker", lambda payload, ctx: {
        "mode": "process_only", "confidence": 0.99, "recognized_answer": transcription,
    })
    def unexpected_model(*args, **kwargs):
        raise AssertionError("Partial, structured answers must not be reassessed by the tutor model.")
    monkeypatch.setattr(analysis, "call_ai", unexpected_model)
    monkeypatch.setattr(analysis, "call_google_model", unexpected_model)
    image = "data:image/png;base64,ZmFrZV9pbmtfOTo5"
    ocr = client.post("/api/practice/ai-check-handwriting", json={
        "question_uid": issued["question_uid"], "image_base64": image,
    })
    assert ocr.status_code == 200
    recognized = ocr.get_json()
    assert recognized["completion_state"] == "in_progress"
    assert recognized["normalized_answer"]["(1)半徑"] == ""
    assert recognized["normalized_answer"]["(3)半徑"] == r"\frac{2}{3}"
    response = client.post("/analyze_handwriting", json={
        "question_uid": issued["question_uid"], "image_data_url": image,
        "normalized_answer": recognized["normalized_answer"],
    })
    assert response.status_code == 200
    data = response.get_json()
    assert "第 (1) 小題" in data["reply"]
    if second_radius == "7":
        assert "核對(2) 半徑" in data["reply"]
    else:
        assert "已辨識到的答案都對" in data["reply"]
    assert "(3)" not in data["reply"]
    assert "第九題" not in str(data["suggested_questions"])
    assert "[object Object]" not in str(data)
    assert data["handwriting_analysis"]["analysis_source"] == "multipart_missing_fields"
    assert "(3) 半徑" in data["handwriting_analysis"]["recognized_expression"]
    assert not data["correct"] and not data["next_question"] and not data["is_process_correct"]
    with app.app_context():
        assert get_skill_type_progress(uid, sid)["mastered_count"] == 0


def test_student_receives_nonright_triangle_and_matches_diagram_and_choice(student_app):
    """The learner must not get A=30°, C=60° while the stem says 非直角."""
    _, client, _ = student_app
    import sympy as sp
    from sympy.parsing.sympy_parser import (
        implicit_multiplication_application, parse_expr, standard_transformations,
    )
    from core.checkers.math_input_normalization import latex_to_plain

    sid = B2 + "SubSection_2_2_4"
    for seed in range(12):
        response = client.get("/get_next_question", query_string={
            "skill": sid, "component_id": "src_11702", "gen_seed": seed,
        })
        q = response.get_json()
        assert response.status_code == 200 and q["component_id"] == "src_11702"
        assert "非直角" in q["question_text"]
        diagram = q["diagram_spec"]["parameters"]
        a = sp.Rational(str(diagram["angles_deg"]["A"]))
        c = sp.Rational(str(diagram["angles_deg"]["C"]))
        assert 90 not in (a, c, 180 - a - c)
        assert 0 < a + c < 180
        known = sp.sympify(diagram["sides"]["a"])
        expected = sp.simplify(known * sp.sin(sp.rad(c)) / sp.sin(sp.rad(a)))
        parse_choice = lambda text: parse_expr(
            latex_to_plain(text),
            transformations=standard_transformations + (implicit_multiplication_application,),
        )
        options = [o["label"] for o in q["choices"]
                   if sp.simplify(parse_choice(o["text"]) - expected) == 0]
        assert len(options) == 1
        verdict = client.post("/check_answer", json={
            "skill_id": sid, "question_uid": q["question_uid"],
            "problem_type_id": q["problem_type_id"], "answer": options[0],
        })
        assert verdict.status_code == 200 and verdict.get_json()["correct"]


def test_student_11799_is_graded_as_angle_not_cosine(student_app):
    _, client, _ = student_app
    import sympy as sp
    from core.checkers.math_input_normalization import latex_to_plain

    sid = B2 + "SubSection_3_3_1"
    for seed in (0, 3, 7, 8):
        q = client.get("/get_next_question", query_string={
            "skill": sid, "component_id": "src_11799", "gen_seed": seed,
        }).get_json()
        assert q["component_id"] == "src_11799"
        assert q["problem_type_id"] == "compute_angle_from_vectors_written"
        assert "試求兩向量的夾角" in q["question_text"] and "度為單位" in q["question_text"]
        assert not q.get("choices")
        pairs = re.findall(r"\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)",
                                         latex_to_plain(q["question_text"]))
        assert len(pairs) == 2, q["question_text"]
        a, b = (sp.Matrix([int(v) for v in row]) for row in pairs)
        cosine = sp.simplify(a.dot(b) / (a.norm() * b.norm()))
        angle = sp.simplify(sp.deg(sp.acos(cosine)))
        body = {"skill_id": sid, "question_uid": q["question_uid"], "problem_type_id": q["problem_type_id"]}
        wrong = client.post("/check_answer", json={**body, "answer": str(cosine)})
        assert wrong.status_code == 200 and not wrong.get_json()["correct"]
        right = client.post("/check_answer", json={**body, "answer": f"{angle}°"})
        assert right.status_code == 200 and right.get_json()["correct"]
