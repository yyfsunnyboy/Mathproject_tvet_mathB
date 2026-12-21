"""Real Flask practice endpoints; temporary SQLite and a synthetic student only."""
import json
import re
from pathlib import Path

import pytest


@pytest.fixture
def trial(monkeypatch, tmp_path):
    from config import Config
    from core.math3a_u03_candidate_runtime import SNAPSHOT

    if not SNAPSHOT.exists():
        pytest.skip("Requires local sanitized verified Stage 1 U03 snapshot")
    source = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    data_file = tmp_path / "u03-candidate-runtime.sqlite"
    uri = "sqlite:///" + data_file.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    monkeypatch.setenv("SEED_DB_ONLY", "1")
    monkeypatch.setenv("SECRET_KEY", "isolated-math3a-u03-test-never-use-in-production")
    from app import create_app
    from models import SkillCurriculum, SkillInfo, TextbookExample, User, db

    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False, WTF_CSRF_ENABLED=False,
                      MATH3A_U03_ISOLATED_CANDIDATE=True, MATH3A_U03_ISOLATED_DB=data_file)
    with app.app_context():
        assert Path(db.engine.url.database).resolve() == data_file.resolve()
        student = User(username="qa_3a_u03", password_hash="unused",
                       role="student", curriculum_code="general")
        db.session.add(student)
        for skill in {row["skill_id"] for row in source["rows"]}:
            db.session.add(SkillInfo(skill_id=skill, skill_en_name=skill, skill_ch_name=skill,
                                     category="qa", description="qa", gemini_prompt="qa"))
            db.session.add(SkillCurriculum(skill_id=skill, curriculum="general", grade=11,
                                           volume=source["volume"], chapter=source["chapter"], section="3"))
        for row in source["rows"]:
            db.session.add(TextbookExample(
                **{k: row[k] for k in ("id", "skill_id", "problem_text", "source_description", "problem_type")},
                source_curriculum="general", source_volume=source["volume"],
                source_chapter=source["chapter"], source_section="3"))
        db.session.commit()
        uid = student.id
    client = app.test_client()
    with client.session_transaction() as state:
        state.update(_user_id=str(uid), _fresh=True, current_curriculum="general")
        state["chapter_assessment_rounds"] = {f"gh:{source['volume']}:{source['chapter']}": "isolated-u02"}
    return app, client, source


def _safe(question):
    secrets = {"answer", "correct_answer", "reference_solution", "explanation_steps", "expected_answer", "answer_format_example"}
    if isinstance(question, dict):
        assert not secrets & question.keys()
        for value in question.values():
            _safe(value)
    elif isinstance(question, list):
        for value in question:
            _safe(value)


def _stored(app, client, question):
    from flask import session
    from core.practice_question_store import get_question_by_uid

    with client.session_transaction() as state:
        assert "current_answer" not in state
        pointers = dict(state)
    with app.test_request_context():
        session.update(pointers)
        row = get_question_by_uid(question["question_uid"], skill_id=question["skill_id"])
        assert row is not None
        return row


def _submit(client, question, answer):
    args = {k: question[k] for k in ("skill_id", "question_uid", "question_text_hash", "problem_type_id")}
    args["answers" if isinstance(answer, (dict, list)) else "answer"] = answer
    response = client.post("/check_answer", json=args)
    assert response.status_code == 200, response.get_data(as_text=True)[:300]
    return response.get_json()



def test_only_opt_in_exact_temp_database_and_source(trial):
    from core import math3a_u03_candidate_runtime as runtime
    from core.general_high_practice_policy import general_high_chapter_preview, general_high_stage_routes
    from models import TextbookExample, db

    app, _, source = trial
    scope = source["volume"], source["chapter"]
    with app.test_request_context():
        assert general_high_chapter_preview(*scope)
        assert all(general_high_stage_routes(skill) for skill in runtime.SKILLS)
        expected = {
            "gh_SineAndCosineSumAndDifferenceFormulas": (2, 2, 5),
            "gh_TangentSumAndDifferenceFormulas": (1, 3, 3),
            "gh_DoubleAngleFormulas": (1, 4, 5),
            "gh_HalfAngleFormulas": (1, 3, 5),
        }
        for skill, counts in expected.items():
            stages = [stage for stage, _ in runtime.staged(skill)[0].values()]
            assert tuple(stages.count(name) for name in ("basic", "advanced", "assessment")) == counts
    for flag in ("TESTING", "MATH3A_U03_ISOLATED_CANDIDATE", "MATH3A_U03_ISOLATED_DB"):
        old = app.config[flag]
        app.config[flag] = False
        with app.test_request_context():
            assert not runtime.enabled()
            assert runtime.catalog() is None
        app.config[flag] = old
    with app.app_context():
        db.session.get(TextbookExample, source["rows"][0]["id"]).problem_text += "tampered"
        db.session.commit()
    with app.test_request_context():
        assert runtime.catalog() is None


def _chapter(client, source, pos, path=None):
    url = "/chapter-self-practice"
    query = {k: source[k] for k in ("volume", "chapter")}
    response = client.get(path) if path else client.get(url, query_string=dict(query, item=pos))
    assert response.status_code == 200, (pos, response.get_data(as_text=True)[:200])
    html = response.get_data(as_text=True)
    q = json.loads(re.search(r"const CHAPTER_QUESTION = (.*?);\s*\n", html)[1])
    mode = json.loads(re.search(r"const CHAPTER_ASSESSMENT = (.*?);\s*\n", html)[1])
    assert (pos, 18) == (mode["pos"], mode["total"])
    _safe(q)
    return q, mode


def test_chapter_order_reroll_and_no_progress(trial):
    from agent_domains_candidate.gh_math3a_u03_review_dispatch import build_profile
    from models import PracticeAttempt, db

    app, client, source = trial
    url = "/chapter-self-practice"
    query = {k: source[k] for k in ("volume", "chapter")}
    expected_ids = [s["example"] for s in build_profile()["worksheet"]]
    for pos in range(1, 19):
        q, _ = _chapter(client, source, pos)
        assert q["textbook_example_id"] == expected_ids[pos - 1]
        expected = _stored(app, client, q)["correct_answer"]
        assert _submit(client, q, "!malformed")["correct"] is False
        if isinstance(expected, dict):
            incomplete = dict(expected)
            del incomplete[next(iter(incomplete))]
            assert _submit(client, q, incomplete)["correct"] is False
            assert "angle" in q["keyboard_groups"]
        assert _submit(client, q, expected)["correct"] is True, (pos, expected)
    signature = lambda q: (q["question_text"], q.get("choices"), q.get("image_base64"))
    first, neighbor = (_chapter(client, source, pos)[0] for pos in (1, 2))
    renewed = client.post(url, query_string=dict(query, item=1), data={"action": "regenerate"})
    assert renewed.status_code == 303
    assert signature(_chapter(client, source, 1, path=renewed.location)[0]) != signature(first)
    assert signature(_chapter(client, source, 2)[0]) == signature(neighbor)
    with app.app_context():
        assert db.session.query(PracticeAttempt).count() == 0


def test_basics_student_payload_and_skill_grading(trial):
    app, client, source = trial
    skill = "gh_SineAndCosineSumAndDifferenceFormulas"
    response = client.get("/get_next_question", query_string={"mode": "type_rotation", "skill": skill, "gen_seed": 0})
    assert response.status_code == 200, response.get_json()
    q = response.get_json()
    assert q["practice_stage"] == "basic" and q["mastery_problem_type_id"]
    _safe(q)
    assert _submit(client, q, _stored(app, client, q)["correct_answer"])["correct"] is True

def test_verified_handwriting_grader_reuses_formal_answers_and_checks_work(trial):
    from flask import session
    from core.handwriting_ai_check import HandwritingCheckContext, build_handwriting_check_response
    from core.math3a_u03_candidate_runtime import grade, is_verified_question
    from core.routes.analysis import _math3a_u03_tutor_answers, _tutor_reply_compliance

    app, client, source = trial
    q, _ = _chapter(client, source, 6)
    stored = _stored(app, client, q)
    expected = stored["correct_answer"]
    assert isinstance(expected, dict)
    with client.session_transaction() as state:
        pointer = dict(state)
    with app.test_request_context():
        session.update(pointer)
        assert is_verified_question(stored)
        ctx = HandwritingCheckContext(
            correct_answer=expected, answer_contract=stored["answer_contract"], skill_id=stored["skill_id"],
            question_text=stored["question_text"], component_id=stored["component_id"],
            problem_type_id=stored["problem_type_id"], presentation_mode=stored["presentation_mode"],
            verified_math3a_u03_grader=lambda recognized: grade(stored, recognized)["correct"],
        )
        outcome = {"recognized_answer": expected, "mode": "solution_with_steps", "confidence": 0.99,
                   "completion_state": "completed", "process_correct": True}
        from PIL import Image, ImageDraw
        from io import BytesIO
        import base64
        img = Image.new("RGB", (200, 100), "white")
        ImageDraw.Draw(img).line((20, 30, 100, 60), fill="black", width=6)
        buf = BytesIO()
        img.save(buf, format="PNG")
        capture = base64.b64encode(buf.getvalue()).decode()
        exact = build_handwriting_check_response(image_base64=capture, ctx=ctx,
             ai_result=dict(outcome, recognized_steps=["1+1=2"]))
        bad = build_handwriting_check_response(image_base64=capture, ctx=ctx,
             ai_result=dict(outcome, recognized_steps=["1+1=3"]))
        assert exact["is_correct"] and exact["should_record_attempt"], exact
        assert bad["completion_state"] == "needs_process_revision" and not bad["should_record_attempt"], bad
        omitted = dict(expected)
        del omitted[next(iter(omitted))]
        missing = build_handwriting_check_response(image_base64=capture, ctx=ctx,
             ai_result=dict(outcome, recognized_answer=omitted))
        assert missing["completion_state"] == "in_progress" and not missing["should_record_attempt"], missing
        known = _math3a_u03_tutor_answers(stored)
        assert known
        assert _tutor_reply_compliance("\u8acb\u7d66\u6211\u63d0\u793a", f"\u7b54\u6848\u662f {known[0]}", str(expected), "", False,
                                      scoped_answers=known) == "over_reveal"

def test_symbolic_tangent_and_mixed_part_delivery(trial):
    app, client, source = trial
    q18, _ = _chapter(client, source, 18)
    assert q18["keyboard_groups"][:2] == ["trig", "angle"]
    row = next(row for row in source["rows"] if row["id"] == 2101456)
    response = client.get("/get_next_question", query_string={"skill": row["skill_id"], "component_id": "src_2101456",
                                                              "gen_seed": 0})
    assert response.status_code == 200, response.get_json()
    q = response.get_json()
    assert q["answer_contract"]["answer_type"] == "multi_part"
    assert not q.get("choices")
    part1, part2 = q["answer_contract"]["parts"]
    assert part1["input_type"] == "select" and len(part1["choices"]) == 5
    assert part1["choices"][1]["text"] == "(B) \u03b8/2"
    assert part2["key"] == "p2" and "angle" in q["keyboard_groups"]
    expected = _stored(app, client, q)["correct_answer"]
    assert _submit(client, q, {"p1": "B"})["correct"] is False
    verdict = _submit(client, q, expected)
    assert verdict["correct"], verdict



def _seed_promoted_fixture(app, source, tmp_path, monkeypatch):
    from shutil import copyfile

    from core import math3a_u03_candidate_runtime as runtime
    from core.domain.promoted.math3a_u03_angle_formulas import domain
    from models import TextbookExample, db

    media = tmp_path / "uploads" / "question_assets"
    media.mkdir(parents=True)
    monkeypatch.setattr(app, "root_path", str(tmp_path))
    monkeypatch.setitem(app.config, "MATH3A_U03_RELEASE_SMOKE", True)
    with app.app_context():
        for row in source["rows"]:
            assets = []
            for image in row["images"]:
                filename = image["file"]
                copyfile(runtime.SNAPSHOT.parent / filename, media / filename)
                assets.append({"path": f"uploads/question_assets/{filename}", "sha256": image["sha256"],
                               "source_page": image["source_page"], "bbox": image["bbox"]})
            saved = db.session.get(TextbookExample, row["id"])
            saved.source_section = domain.PINS["section"]
            saved.correct_answer = row["correct_answer"]
            saved.detailed_solution = row["detailed_solution"]
            saved.notes = json.dumps({
                "question_anchor": {key: row[key] for key in ("anchor_id", "source_order")},
                "linked_example_inference": {"linked_example": row["linked_example"]},
                "image_assets": assets,
            }, ensure_ascii=False)
        db.session.commit()
    return media


def test_released_registry_dispatch_exact_sources_figures_and_student_flow(trial, tmp_path, monkeypatch):
    from hashlib import sha256

    from agent_domains_candidate import gh_math3a_u03_review_dispatch as candidate
    from core import math3a_u03_candidate_runtime as runtime
    from models import PracticeAttempt, TextbookExample, db

    app, client, source = trial
    media = _seed_promoted_fixture(app, source, tmp_path, monkeypatch)
    with app.test_request_context():
        assert runtime.catalog()["reviewed_math3a_u03_release"] is True
        for row in source["rows"]:
            sid, skill = row["id"], row["skill_id"]
            for seed in (0, 17):
                built = runtime.generate(skill, f"src_{sid}", seed, operation=candidate.planned_type(sid))
                match = candidate.build(row, seed)
                for key in ("question_text", "correct_answer", "image_base64"):
                    assert built.get(key) == match.get(key), (key, sid, seed)
                assert built["source_kind"] == "gencode_promoted"
                assert runtime.is_verified_question(built)
                if sid in {2101441, 2101453}:
                    from core.practice_keyboard_shortcuts import keyboard_shortcut_groups
                    assert ("set_braces" if sid == 2101441 else "trig") in keyboard_shortcut_groups(built)
                assert runtime.grade(built, built["correct_answer"])["correct"] is True
                assert runtime.grade(built, "unambiguously incorrect")["correct"] is False

    for pos in range(1, 19):
        q, mode = _chapter(client, source, pos)
        assert q["source_kind"] == "gencode_promoted"
        stored = _stored(app, client, q)
        hint = "銳角與鈍角"
        if pos == 9:
            assert q["component_id"] == "src_2101441"
            assert q["problem_type_id"] == "m3a_u03_worksheet_09_task"
            assert hint in q["question_text"] == q["new_question_text"]
            assert "逗號隔開，順序不限" in q["question_text"]
            angles = stored["correct_answer"]
            assert len(angles) == 2
            assert not _submit(client, q, str(angles[0]))["correct"]
            assert not _submit(client, q, str(angles[1]))["correct"]
            assert _submit(client, q, ", ".join(map(str, angles)))["correct"]
            assert _submit(client, q, ", ".join(map(str, reversed(angles))))["correct"]
        elif pos in (8, 10):
            assert hint not in q["question_text"]
        if pos in (9, 13, 15, 18):
            keys = ("skill_id", "question_uid", "question_text_hash", "problem_type_id")
            reference = client.post("/check_answer", json={**{key: q[key] for key in keys}, "reference_only": True})
            assert reference.status_code == 200
            result = reference.get_json()
            assert not result["graded"] and result["correct"] is None
            display = result["reference_solution"][-1]
            assert not any(fragment in display for fragment in ("p1", "p2", "p3", "[", "'")), display
            if pos == 9:
                assert display.count("\u00b0") == 2
            elif pos == 13:
                assert display.count(r"\(") == display.count(r"\)") == 3
                assert all(f"({n})" in display for n in (1, 2, 3))
            elif pos == 15:
                assert all(f"({label})" in display for label in stored["correct_answer"])
                assert display.count("\u3001") == len(stored["correct_answer"]) - 1
            else:
                assert r"\(\tan 2\theta\)" in display
                assert display.count("\u00b0") == 1
        assert _submit(client, q, stored["correct_answer"])["correct"], pos
    with app.app_context():
        assert PracticeAttempt.query.count() == 0

    image_row = next(row for row in source["rows"] if row["images"])
    sid, skill = image_row["id"], image_row["skill_id"]
    original = media / image_row["images"][0]["file"]
    assert sha256(original.read_bytes()).hexdigest() == image_row["images"][0]["sha256"]
    original.write_bytes(original.read_bytes() + b" changed")
    with app.test_request_context(), pytest.raises(ValueError):
        runtime.generate(skill, f"src_{sid}", 0)
    with app.app_context():
        db.session.get(TextbookExample, sid).problem_text += " changed"
        db.session.commit()
    with app.test_request_context():
        assert runtime.catalog() is None
