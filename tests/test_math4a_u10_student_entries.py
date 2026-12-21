"""Student entry points for the isolated Math4A unit 10 candidate."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import tempfile

import pytest

from agent_domains_candidate.math4a_u10_matrix_applications.binding import ReviewedBinding

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u10_verified_source/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u10_candidate_coverage.json").read_text(encoding="utf-8"))
PRIVATE = {
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "chapter_reference_solution",
    "generation_details",
}
CHAPTER = {"volume": "數學4A", "chapter": "單元10 矩陣的應用"}
NAV = {"nav_volume": "數學4A", "nav_chapter": "單元10 矩陣的應用"}
SKILLS = (
    "gh_LinearTransformationsOnAPlane", "gh_ImportantLinearTransformations",
    "gh_AreaRatioOfLinearTransformations", "gh_TransitionMatrices",
)
FIGURES = {
    2102099: "9eff5b1985169c230108858a2baef28f5f3fee14ea5fd299857fc1a1227a538d",
    2102100: "f0f0bbbd6c3f0b079f07c151b6631685d4feb2aabadd539d176ea370327a6512",
    2102101: "56b79a4d06494d9d347cfb2301477881063ac08ef5aa2bd48f5309e478b22d73",
    2102108: "15007d7ffcc3cc1b19132c730e0053052d096c1bcf3170080cec3c84e89d00b0",
}


def _keys(value):
    if isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from _keys(item)
    elif isinstance(value, list):
        for item in value:
            yield from _keys(item)


def _chapter_question(response):
    match = re.search(r"const CHAPTER_QUESTION = (.*?);\s*\n", response.get_data(as_text=True))
    assert match, response.get_data(as_text=True)[:300]
    return json.loads(match.group(1))


def _trusted(key, seed=0):
    return ReviewedBinding().build_local(key, seed)


def _answer(question):
    return {part["key"]: part["answer"] for part in question["answer_contract"]["parts"]}


def _stored_answer(question):
    from core import practice_question_store

    uid = str(question["question_uid"])
    with practice_question_store._STORE_LOCK:
        for questions in practice_question_store._STORE.values():
            row = questions.get(uid)
            if isinstance(row, dict) and isinstance(row.get("answer_contract"), dict):
                return {
                    part["key"]: part["answer"]
                    for part in row["answer_contract"].get("parts") or []
                    if "answer" in part
                }
    raise AssertionError("stored chapter question unavailable")


@pytest.fixture
def student(tmp_path, monkeypatch):
    if not SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshot is local and is not committed")
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, TextbookExample, User, db
    from werkzeug.security import generate_password_hash

    directory = Path(tempfile.gettempdir()) / f"math4a-u10-{tmp_path.name}"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "u10-candidate-runtime.sqlite"
    if path.exists():
        path.unlink()
    uri = "sqlite:///" + path.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    app = create_app()
    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        MATH4A_U10_ISOLATED_CANDIDATE=True,
        MATH4A_U10_ISOLATED_DB=str(path),
        MATH4A_U10_ISOLATED_SNAPSHOT=str(SNAPSHOT),
        MATH4A_U10_ISOLATED_SNAPSHOT_SHA256=COVERAGE["stage1_snapshot"]["sha256"],
    )
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    try:
        with app.app_context():
            assert Path(db.engine.url.database).resolve() == path.resolve()
            for skill in COVERAGE["skills"]:
                db.session.add(SkillInfo(
                    skill_id=skill, skill_en_name=skill, skill_ch_name=skill,
                    category="qa", description="qa", gemini_prompt="qa",
                ))
                db.session.add(SkillCurriculum(
                    skill_id=skill, curriculum="general", grade=11, volume="數學4A",
                    chapter="單元10 矩陣的應用", section="10.矩陣的應用", display_order=1,
                ))
            for row in snapshot["rows"]:
                notes = {
                    "question_anchor": {"anchor_id": row["anchor_id"], "source_order": row["source_order"]},
                    "image_assets": [
                        {"path": image["file"], "sha256": image["sha256"], "visual_status": "accepted"}
                        for image in row["images"]
                    ],
                }
                db.session.add(TextbookExample(
                    id=row["id"], skill_id=row["skill_id"], problem_text=row["problem_text"],
                    source_description=row["source_description"], problem_type=row["problem_type"],
                    detailed_solution=row["detailed_solution"], correct_answer=row["correct_answer"],
                    source_curriculum="general", source_volume="數學4A",
                    source_chapter="單元10 矩陣的應用",
                    source_section="10.矩陣的應用",
                    notes=json.dumps(notes, ensure_ascii=False),
                ))
            user = User(
                username="math4a-u10-student", role="student", curriculum_code="general",
                password_hash=generate_password_hash("scratch-only-test"),
            )
            db.session.add(user)
            db.session.commit()
            uid = str(user.id)
        with app.test_client() as client:
            with client.session_transaction() as state:
                state["_user_id"] = uid
                state["_fresh"] = True
            yield app, client
    finally:
        with app.app_context():
            db.session.remove()
            db.engine.dispose()
        if path.exists():
            path.unlink()


def _ids(question):
    return {key: question[key] for key in ("question_uid", "question_text_hash", "skill_id", "problem_type_id")}


def _question(client, key, seed=0):
    pin = COVERAGE["sources"][key]
    response = client.get("/get_next_question", query_string={
        "skill": pin["skill_id"], "component_id": f"src_{pin['source_id']}",
        "problem_type": pin["operation"], "gen_seed": seed, **NAV,
    })
    assert response.status_code == 200, (key, response.get_data(as_text=True)[:300])
    return response.get_json()


def _submit(client, question, answer):
    response = client.post("/check_answer", json={**_ids(question), "answer": answer})
    assert response.status_code == 200, response.get_data(as_text=True)[:300]
    return response.get_json()


def test_skill_entries_deliver_sources_figures_keyboard_and_hide_answers(student):
    _app, client = student
    delivered = set()
    for key, pin in COVERAGE["sources"].items():
        question = _question(client, key)
        assert question["textbook_example_id"] == pin["source_id"]
        assert question["component_id"] == f"src_{pin['source_id']}"
        assert question["problem_type_id"] == pin["operation"]
        assert question["skill_id"] == pin["skill_id"]
        assert PRIVATE.isdisjoint(_keys(question)), (key, PRIVATE.intersection(_keys(question)))
        for part in question["answer_contract"]["parts"]:
            assert "answer" not in part, (key, part)
            if part.get("role") == "matrix_cell":
                assert {"matrix_group", "matrix_rows", "matrix_cols", "matrix_row", "matrix_col", "matrix_label"} <= set(part)
        assert len(question.get("tutor_hints") or []) == 3, key
        assert len(question.get("handwriting_hints") or []) == 3, key
        assert question.get("handwriting_allowed") is True
        sid = pin["source_id"]
        if sid in FIGURES:
            media = question.get("figure_media") or []
            assert len(media) == 1, key
            assert sha256(b64decode(media[0]["url"].split(",", 1)[1])).hexdigest() == FIGURES[sid]
            assert question["visual_spec"]["usage"] == "practice_scratchpad_background"
            assert question["visual_spec"]["placement"] == "stem_with_handwriting"
            assert question["visual_spec"]["background_separate_from_ink"] is True
            assert question.get("fixed_original") is True
        else:
            assert not question.get("figure_media"), key
        parts = question["answer_contract"]["parts"]
        writable = [part for part in parts if not part.get("choices")]
        if writable:
            groups = question.get("keyboard_groups")
            assert groups and groups[0] == "m4a_u10_transform", (key, groups)
        delivered.add(sid)
    assert len(delivered) == 37
    js = (ROOT / "static/js/mathlive_input.js").read_text(encoding="utf-8")
    start = js.index("m4a_u10_transform:")
    group = js[start:js.index("],", start)]
    for token in ("\\\\sqrt{#0}", "'/'", "'-'", "'('", "')'", r"\u00b0"):
        assert token in group, token
    assert "groups.includes('m4a_u10_transform')" in js
    renderer = (ROOT / "static/js/multipart_field_renderer.js").read_text(encoding="utf-8")
    assert "/^m4a_u(?:09|10)_/" in renderer
    pr4 = _question(client, "pr4")
    assert [part["key"] for part in pr4["answer_contract"]["parts"]] == ["ratio"]
    assert pr4.get("drawing_auto_graded") is False


def test_skill_route_grades_correct_wrong_and_missing_answers(student):
    _app, client = student
    for key in COVERAGE["sources"]:
        question = _question(client, key)
        result = _submit(client, question, _answer(_trusted(key)))
        assert result["correct"] is True, (key, result)
        question = _question(client, key)
        assert _submit(client, question, {})["correct"] is False, key

    question = _question(client, "ex5")
    assert _submit(client, question, {
        "Q1_x": "2 + sqrt(3)", "Q1_y": "1 - 2sqrt(3)",
        "Q2_x": "2 - sqrt(3)", "Q2_y": "1 + 2sqrt(3)",
    })["correct"] is True
    question = _question(client, "ex5")
    assert _submit(client, question, {
        "Q1_x": "1 + 2sqrt(3)", "Q1_y": "2 - sqrt(3)",
        "Q2_x": "2 + sqrt(3)", "Q2_y": "1 - 2sqrt(3)",
    })["correct"] is False
    question = _question(client, "ex5")
    missing = _submit(client, question, {"Q1_x": "2 - sqrt(3)", "Q1_y": "1 + 2sqrt(3)"})
    assert missing["correct"] is False
    assert "沒有填寫" in missing["result"]

    question = _question(client, "pr4")
    assert _submit(client, question, {"ratio": "3:1"})["correct"] is True
    question = _question(client, "pr4")
    assert _submit(client, question, {"ratio": "6 : 2"})["correct"] is True
    question = _question(client, "pr4")
    assert _submit(client, question, {"ratio": "1:3"})["correct"] is False

    question = _question(client, "pr9")
    assert _submit(client, question, {
        "A_r1_c1": "17/20", "A_r1_c2": "3/20", "A_r2_c1": "7/20", "A_r2_c2": "13/20",
        "step1": "60%", "step2": "65%",
    })["correct"] is False
    question = _question(client, "ex12")
    answer = _answer(_trusted("ex12"))
    assert len(answer) == 6
    missing = dict(answer)
    missing.pop("k")
    assert _submit(client, question, missing)["correct"] is False


def test_chapter_has_fifteen_positions_in_textbook_order(student):
    _app, client = student
    expected = [slot["example"] for slot in COVERAGE["worksheet"]]
    seen = []
    for position in range(1, 16):
        response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position})
        assert response.status_code == 200, response.get_data(as_text=True)[:300]
        question = _chapter_question(response)
        seen.append(question["textbook_example_id"])
        assert PRIVATE.isdisjoint(_keys(question))
        assert str(question["problem_type_id"]).startswith("m4a_u10_assessment_")
        assert "總分" not in response.get_data(as_text=True)
    assert seen == expected == [
        2102103, 2102104, 2102111, 2102118,
        2102091, 2102092, 2102105, 2102106, 2102112, 2102119, 2102120,
        2102093, 2102107, 2102108, 2102121,
    ]
    for position, key in enumerate(["tf1", "tf2", "tf3", "tf4"], start=1):
        question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        reference = client.post("/check_answer", json={**_ids(question), "answer": "", "reference_only": True}).get_json()
        assert reference["graded"] is False
        shown = "\n".join(reference["reference_solution"])
        expected_answer = _stored_answer(question)
        assert expected_answer["statement"] in shown
        assert _submit(client, question, expected_answer)["correct"] is True
        question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        wrong = "○" if expected_answer["statement"] == "×" else "×"
        assert _submit(client, question, {"statement": wrong})["correct"] is False
    assert [_answer(_trusted(key))["statement"] for key in ("tf1", "tf2", "tf3", "tf4")] == ["×", "○", "○", "×"]


def test_chapter_grading_submits_answers_without_mastery(student):
    app, client = student
    from models import StudentProblemTypeMastery

    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 13}))
    assert question["textbook_example_id"] == 2102107
    equation = _stored_answer(question)["equation"]
    assert _submit(client, question, {"equation": equation})["correct"] is True
    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 13}))
    assert _submit(client, question, {"equation": "x^2+y^2=999"})["correct"] is False

    original = _trusted("q9")
    assert _answer(original)["equation"] == "(x+1)^2+(y-sqrt(3))^2=4"

    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 15}))
    assert question["textbook_example_id"] == 2102121
    expected = _stored_answer(question)
    assert _submit(client, question, expected)["correct"] is True
    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 15}))
    expected = _stored_answer(question)
    transposed = dict(expected)
    transposed["A_r1_c2"], transposed["A_r2_c1"] = transposed["A_r2_c1"], transposed["A_r1_c2"]
    if transposed != expected:
        assert _submit(client, question, transposed)["correct"] is False

    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 14}))
    assert question["textbook_example_id"] == 2102108
    media = question.get("figure_media") or []
    assert len(media) == 1
    assert sha256(b64decode(media[0]["url"].split(",", 1)[1])).hexdigest() == FIGURES[2102108]
    assert _submit(client, question, {"Q_x": "sqrt(3)-1", "Q_y": "sqrt(3)+1"})["correct"] is True

    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 8}))
    angle = _stored_answer(question)["angle"]
    assert _submit(client, question, {"angle": "-" + angle})["correct"] is False
    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 8}))
    assert _submit(client, question, {"angle": angle + "°"})["correct"] is True
    assert _answer(_trusted("q4"))["angle"] == "45"

    with app.app_context():
        assert StudentProblemTypeMastery.query.count() == 0


def test_chapter_regeneration_changes_only_current_position(student):
    _app, client = student
    before = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        for position in range(1, 16)
    }
    renewed = client.post(
        "/chapter-self-practice",
        query_string={**CHAPTER, "item": 7},
        data={"action": "regenerate"},
    )
    assert renewed.status_code in {200, 302, 303}
    after = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        for position in range(1, 16)
    }
    for position in range(1, 16):
        assert after[position]["textbook_example_id"] == before[position]["textbook_example_id"]
        if position != 7:
            assert after[position]["question_text"] == before[position]["question_text"], position
    assert after[7]["question_text"] != before[7]["question_text"]
    renewed = client.post(
        "/chapter-self-practice",
        query_string={**CHAPTER, "item": 14},
        data={"action": "regenerate"},
    )
    assert renewed.status_code in {200, 302, 303, 400, 409}
    fixed = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 14}))
    assert fixed["textbook_example_id"] == 2102108
    assert fixed["question_text"] == before[14]["question_text"]


def test_disabled_candidate_does_not_open_unit_10(student):
    app, _client = student
    app.config["MATH4A_U10_ISOLATED_CANDIDATE"] = False
    from core.math4a_u10_candidate_runtime import catalog
    with app.app_context():
        assert catalog() is None


def test_unit_10_skill_stage_routes_follow_curriculum_navigation(student):
    app, _client = student
    from core.general_high_practice_policy import general_high_stage_routes

    stages = set()
    for skill in SKILLS:
        with app.test_request_context(f"/practice/{skill}", query_string=NAV):
            routes = general_high_stage_routes(skill)
            assert routes and all(str(key).startswith("m4a_u10_") for key in routes), (skill, routes)
            stages.update(str(key) for key in routes)
        with app.test_request_context(
            f"/practice/{skill}",
            query_string={"nav_volume": "數學4A", "nav_chapter": "單元9 矩陣的運算"},
        ):
            routes = general_high_stage_routes(skill)
            assert not any(str(key).startswith("m4a_u10_") for key in (routes or {})), (skill, routes)
    assert any(key.startswith("m4a_u10_assessment_") for key in stages)


def test_tutor_returns_three_initial_hints_without_answers(student):
    _app, client = student
    for key in COVERAGE["sources"]:
        question = _question(client, key)
        replies = []
        for message in ("請給我提示", "再給我一個提示", "下一個提示"):
            result = client.post("/chat_ai", json={
                "question_uid": question["question_uid"],
                "skill_id": question["skill_id"],
                "message": message,
                "question": message,
            })
            assert result.status_code == 200, (key, result.get_data(as_text=True)[:300])
            replies.append((result.get_json() or {}).get("reply"))
        assert replies == ["下一步：" + hint for hint in question["tutor_hints"]], (key, replies)
        display = str(_trusted(key).get("display_answer") or "")
        if len(display) > 12:
            assert display not in replies[0], key
