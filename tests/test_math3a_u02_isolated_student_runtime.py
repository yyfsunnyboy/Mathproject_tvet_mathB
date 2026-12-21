"""Real Flask practice endpoints; temporary SQLite and a synthetic student only."""
import json
import re
from pathlib import Path

import pytest


@pytest.fixture
def trial(monkeypatch, tmp_path):
    from config import Config
    from core.math3a_u02_candidate_runtime import SNAPSHOT

    if not SNAPSHOT.exists():
        pytest.skip("Requires local sanitized verified Stage 1 U02 snapshot")
    source = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    data_file = tmp_path / "u02-candidate-runtime.sqlite"
    uri = "sqlite:///" + data_file.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    monkeypatch.setenv("SEED_DB_ONLY", "1")
    monkeypatch.setenv("SECRET_KEY", "isolated-math3a-u02-test-never-use-in-production")
    from app import create_app
    from models import SkillCurriculum, SkillInfo, TextbookExample, User, db

    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False, WTF_CSRF_ENABLED=False,
                      MATH3A_U02_ISOLATED_CANDIDATE=True, MATH3A_U02_ISOLATED_DB=data_file)
    with app.app_context():
        assert Path(db.engine.url.database).resolve() == data_file.resolve()
        student = User(username="qa_3a_u02", password_hash="unused",
                       role="student", curriculum_code="general")
        db.session.add(student)
        for skill in {row["skill_id"] for row in source["rows"]}:
            db.session.add(SkillInfo(skill_id=skill, skill_en_name=skill, skill_ch_name=skill,
                                     category="qa", description="qa", gemini_prompt="qa"))
            db.session.add(SkillCurriculum(skill_id=skill, curriculum="general", grade=11,
                                           volume=source["volume"], chapter=source["chapter"], section="2"))
        for row in source["rows"]:
            db.session.add(TextbookExample(
                **{k: row[k] for k in ("id", "skill_id", "problem_text", "source_description", "problem_type")},
                source_curriculum="general", source_volume=source["volume"],
                source_chapter=source["chapter"], source_section="2"))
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


def test_opt_in_stage_scope_and_source_change_fails_closed(trial):
    from core.general_high_practice_policy import general_high_chapter_preview, general_high_stage_routes
    from models import TextbookExample, db

    app, _, source = trial
    scope = source["volume"], source["chapter"]
    sine = "gh_SineAndCosineFunctionGraphs"
    with app.test_request_context():
        assert general_high_chapter_preview(*scope)
        assert general_high_stage_routes(sine)
    app.config["MATH3A_U02_ISOLATED_CANDIDATE"] = False
    with app.test_request_context():
        assert general_high_chapter_preview(*scope) is None
        assert not general_high_stage_routes(sine)
    app.config["MATH3A_U02_ISOLATED_CANDIDATE"] = True
    with app.app_context():
        db.session.get(TextbookExample, 2101380).problem_text += "tampered"
        db.session.commit()
    with app.test_request_context():
        assert general_high_chapter_preview(*scope) is None


def test_real_chapter_positions_grades_and_single_item_resample(trial):
    from agent_domains_candidate.gh_math3a_u02_review_dispatch import build_profile
    from models import PracticeAttempt, db

    app, client, source = trial
    url = "/chapter-self-practice"
    query = {k: source[k] for k in ("volume", "chapter")}

    def get(pos, *, path=None):
        response = client.get(path) if path else client.get(url, query_string=dict(query, item=pos))
        assert response.status_code == 200, (pos, response.get_data(as_text=True)[:200])
        html = response.get_data(as_text=True)
        q = json.loads(re.search(r"const CHAPTER_QUESTION = (.*?);\s*\n", html)[1])
        mode = json.loads(re.search(r"const CHAPTER_ASSESSMENT = (.*?);\s*\n", html)[1])
        assert (pos, 17) == (mode["pos"], mode["total"])
        _safe(q)
        return q

    expected_ids = [s["example"] for s in build_profile()["worksheet"]]
    for pos, source_id in enumerate(expected_ids, 1):
        q = get(pos)
        assert q["textbook_example_id"] == source_id
        expected = _stored(app, client, q)["correct_answer"]
        if source_id == 2101411:
            assert q["keyboard_groups"] == ["relation", "coefficients"]
        if source_id in (2101413, 2101416):
            assert "angle" in q["keyboard_groups"]
            expected = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", expected).replace(r"\pi", "pi")
        assert _submit(client, q, "unambiguously-wrong")["correct"] is False
        assert _submit(client, q, expected)["correct"] is True, (pos, source_id, expected)
    first, neighbor = get(1), get(2)
    renewed = client.post(url, query_string=dict(query, item=1), data={"action": "regenerate"})
    assert renewed.status_code == 303
    signature = lambda x: (x["question_text"], x.get("choices"), x.get("image_base64"))
    assert signature(get(1, path=renewed.location)) != signature(first)
    assert signature(get(2)) == signature(neighbor)
    with app.app_context():
        assert db.session.query(PracticeAttempt).count() == 0


def test_real_skill_endpoint_stages_and_choice_grade(trial):
    app, client, _ = trial
    skill = "gh_SineAndCosineFunctionGraphs"
    response = client.get("/get_next_question", query_string={"mode": "type_rotation", "skill": skill, "gen_seed": 33})
    assert response.status_code == 200, response.get_json()
    q = response.get_json()
    assert q["practice_stage"] == "basic" and q["mastery_problem_type_id"]
    _safe(q)
    saved = _stored(app, client, q)
    assert _submit(client, q, saved["correct_answer"])["correct"] is True
    response = client.get("/get_next_question", query_string={"skill": skill, "component_id": "src_2101380", "gen_seed": 0})
    assert response.status_code == 200, response.get_json()
    q = response.get_json()
    assert q["graded"] is True and q["fixed_textbook_practice"] == "graded"
    assert q["generator_mode"] == "original_fallback"
    assert "\u4f5c\u5716\u4e0d\u81ea\u52d5\u8a55\u5206" in q["question_text"]
    _safe(q)
    objective = _stored(app, client, q)["correct_answer"]
    incomplete = dict(objective)
    del incomplete[next(iter(objective))]
    assert _submit(client, q, incomplete)["correct"] is False
    assert _submit(client, q, objective)["correct"] is True
    reconfirmed = client.get("/get_next_question", query_string={"skill": skill, "component_id": "src_2101380", "gen_seed": 9}).get_json()
    assert (q["question_text"], q["image_base64"]) == (reconfirmed["question_text"], reconfirmed["image_base64"])




def test_compiled_draft_reads_database_and_digest_checked_assets(trial, tmp_path):
    import importlib
    import shutil
    from hashlib import sha256

    from agent_domains_candidate import gh_math3a_u02_review_dispatch as dispatch
    from core.math3a_u02_candidate_runtime import SNAPSHOT
    from models import TextbookExample, db
    from scripts.build_math3a_u02_v3_review_draft import CAPABILITY_CHECKER, compile_draft

    app, _, source = trial
    out = tmp_path / "u02-draft"
    report = compile_draft(out)
    assert report["fixture_checks"] == 160 and report["wrapper_components"] == 40
    assert report["preflight"]["passed"] is False
    assert set(item.split(":")[0] for item in report["preflight"]["blockers"]) == {
        "human_review_not_approved", "approved_revision_mismatch",
    }
    media_root = tmp_path / "uploads/question_assets"
    media_root.mkdir(parents=True)
    with app.app_context():
        for row in source["rows"]:
            assets = []
            for asset in row["images"]:
                shutil.copyfile(SNAPSHOT.parent / asset["file"], media_root / asset["file"])
                assets.append({"path": "uploads/question_assets/" + asset["file"], "sha256": asset["sha256"]})
            db.session.get(TextbookExample, row["id"]).notes = json.dumps({"image_assets": assets})
        db.session.commit()

    name = "_u02_pending_promotion_fixture"
    spec = importlib.util.spec_from_file_location(
        name, out / "package/__init__.py", submodule_search_locations=[str(out / "package")]
    )
    import sys
    sys.modules[name] = importlib.util.module_from_spec(spec)
    original_root = app.root_path
    app.root_path = str(tmp_path)
    try:
        domain = importlib.import_module(name + ".domain")
        with app.app_context():
            for row in source["rows"]:
                source_id = row["id"]
                operation = dispatch.planned_type(source_id)
                for seed in (0, 17):
                    kwargs = {"domain_operation": operation}
                    matrix = domain.build_source(seed=seed, constraints={"source_id": source_id}, **kwargs)
                    payload = domain.adapt_source(matrix, **kwargs)
                    fixture = dispatch.build(row, seed)
                    for field in ("question_text", "answer", "choices", "image_base64"):
                        if field == "question_text" and source_id in dispatch.graphs.DRAWING_ORIGINAL:
                            assert payload["question_text"].startswith(fixture["question_text"] + "\n")
                            assert payload["fixed_textbook_practice"] == "graded"
                        else:
                            assert payload.get(field) == fixture.get(field), (source_id, seed, field)
                    assert payload["answer_contract"]["checker_key"] == CAPABILITY_CHECKER
                    assert domain.grade_verified(payload, payload["correct_answer"]) is True
                    assert domain.grade_verified(payload, "unambiguously-wrong") is False
            # Assert the actual packaged reader rejects a modified source,
            # not just an invalid compiler input or a lookup in fixture memory.
            row = db.session.get(TextbookExample, 2101382)
            row.problem_text += "tampered after review"
            db.session.commit()
            with pytest.raises(ValueError, match="source identity changed"):
                domain.build_source(seed=0, domain_operation=dispatch.planned_type(row.id),
                                    constraints={"source_id": row.id})
            p = media_root / "2101387-1.png"
            assert sha256(p.read_bytes()).hexdigest() == domain.PINS["sources"]["2101387"]["figure_sha256"][0]
            p.write_bytes(p.read_bytes() + b"changed")
            with pytest.raises(ValueError, match="exact reviewed figure missing"):
                domain.build_source(seed=0, domain_operation=dispatch.planned_type(2101387),
                                    constraints={"source_id": 2101387})
    finally:
        app.root_path = original_root
        for module in tuple(sys.modules):
            if module == name or module.startswith(name + "."):
                del sys.modules[module]



def test_promoted_release_student_entry_without_review_fixture_path(trial, monkeypatch):
    from core import math3a_u02_candidate_runtime as runtime
    from core.general_high_practice_policy import general_high_stage_routes
    from models import TextbookExample, db

    app, client, source = trial
    app.config["MATH3A_U02_RELEASE_SMOKE"] = True
    app.config["MATH3A_U02_ISOLATED_CANDIDATE"] = False
    monkeypatch.setattr(runtime, "_verified_profile", lambda: pytest.fail("review fixture used for release"))
    query = {k: source[k] for k in ("volume", "chapter")}
    response = client.get("/chapter-self-practice", query_string=dict(query, item=12))
    assert response.status_code == 200, response.get_data(as_text=True)[:500]
    html = response.get_data(as_text=True)
    q = json.loads(re.search(r"const CHAPTER_QUESTION = (.*?);\s*\n", html)[1])
    mode = json.loads(re.search(r"const CHAPTER_ASSESSMENT = (.*?);\s*\n", html)[1])
    assert (q["textbook_example_id"], mode["total"]) == (2101413, 17)
    assert "angle" in q["keyboard_groups"]
    _safe(q)
    assert not _submit(client, q, "[0,0]")["correct"]
    expected = _stored(app, client, q)["correct_answer"]
    assert _submit(client, q, expected)["correct"]
    with app.test_request_context():
        routes = general_high_stage_routes("gh_SineAndCosineFunctionGraphs")
        assert len(routes) == 34
    response = client.get("/get_next_question", query_string={"mode": "type_rotation",
        "skill": "gh_SineAndCosineFunctionGraphs", "gen_seed": 33})
    assert response.status_code == 200, response.get_data(as_text=True)[:500]
    assert response.get_json()["practice_stage"] == "basic"
    with app.app_context():
        db.session.get(TextbookExample, 2101413).problem_text += "\n"
        db.session.commit()
    with app.test_request_context():
        assert runtime.catalog() is None


@pytest.mark.parametrize("source_id", (2101388, 2101400, 2101411))
@pytest.mark.parametrize("released", (False, True))
def test_comparison_palette_from_skill_entry_and_both_order_directions(trial, source_id, released):
    app, client, _ = trial
    app.config["MATH3A_U02_RELEASE_SMOKE"] = released
    response = client.get("/get_next_question", query_string={
        "skill": "gh_SineAndCosineFunctionGraphs",
        "component_id": f"src_{source_id}",
        "gen_seed": 17,
    })
    assert response.status_code == 200, response.get_json()
    q = response.get_json()
    assert q["textbook_example_id"] == source_id
    assert q["keyboard_groups"] == ["relation", "coefficients"]
    _safe(q)
    descending = _stored(app, client, q)["correct_answer"]
    ascending = "<".join(reversed(descending.split(">")))
    assert not _submit(client, q, descending.replace(">", "<"))["correct"]
    assert not _submit(client, q, descending.replace(">", ">>", 1))["correct"]
    assert not _submit(client, q, ">" + descending)["correct"]
    assert _submit(client, q, descending)["correct"]
    renewed = client.get("/get_next_question", query_string={
        "skill": q["skill_id"], "component_id": f"src_{source_id}", "gen_seed": 17,
    }).get_json()
    assert _submit(client, renewed, ascending)["correct"]



def test_released_oscilloscope_ocr_partial_feedback_and_wrong_process_guard(trial, monkeypatch):
    import base64
    from io import BytesIO
    from PIL import Image, ImageDraw

    from core.routes import adaptive_api, analysis
    from models import PracticeAttempt, db

    app, client, _ = trial
    app.config["MATH3A_U02_RELEASE_SMOKE"] = True
    response = client.get("/get_next_question", query_string={
        "skill": "gh_SineAndCosineFunctionGraphs", "component_id": "src_2101414", "gen_seed": 17,
    })
    assert response.status_code == 200, response.get_json()
    q = response.get_json()
    assert q["textbook_example_id"] == 2101414 and "0.025" in q["question_text"]
    assert q["image_base64"].startswith("data:image/png;base64,")
    # Visible graph peak ±12, five grid spacings per cycle and 0.025 s/grid:
    # T=1/8 s, angular frequency b=16π, rotational frequency 8/s.
    full = {"a": "12", "b": "16*pi", "rps": "8"}
    one_line = Image.new("RGB", (280, 120), "white")
    ImageDraw.Draw(one_line).line((15, 45, 222, 52), fill="black", width=5)
    buf = BytesIO()
    one_line.save(buf, format="PNG")
    image = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

    def recognize(values, *, wrong_step=False):
        monkeypatch.setattr(adaptive_api, "_call_ai_handwriting_checker", lambda *_: {
            "mode": "solution_with_steps" if wrong_step else "final_answer_only",
            "confidence": .98,
            "recognized_answer": values,
            "recognized_steps": ["2+2=5"] if wrong_step else [],
            "process_correct": True,
        })
        reply = client.post("/api/practice/ai-check-handwriting", json={
            "question_uid": q["question_uid"], "image_base64": image,
            "skill_id": "client_cannot_spoof_skill",
        })
        assert reply.status_code == 200, reply.get_json()
        return reply.get_json()

    def no_external_model(*args, **kwargs):
        pytest.fail("missing-field explanation must remain deterministic")

    monkeypatch.setattr(analysis, "call_ai", no_external_model)
    monkeypatch.setattr(analysis, "call_google_model", no_external_model)
    partial = recognize({"a": "12", "b": "16*pi"})
    assert partial["completion_state"] == "in_progress"
    assert not partial["is_correct"] and not partial["should_record_attempt"]
    assert partial["completion_feedback_only"] is True
    assert "圈數" in partial["feedback"]
    assert "16" not in partial["feedback"]
    conflict = recognize(full, wrong_step=True)
    assert conflict["completion_state"] == "needs_process_revision"
    assert conflict["final_answer_correct"] is True and not conflict["should_record_attempt"]
    assert conflict["error_type"] == "arithmetic"
    corrected = recognize(full)
    assert corrected["completion_state"] == "completed" and corrected["is_correct"]
    assert corrected["should_record_attempt"]
    with app.app_context():
        assert db.session.query(PracticeAttempt).count() == 0
