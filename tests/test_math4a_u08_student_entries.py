"""Student entry points for the isolated Math4A unit 8 candidate."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u08_verified_source/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u08_candidate_coverage.json").read_text(encoding="utf-8"))
PRIVATE = {
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "proof_reference", "chapter_reference_solution",
    "generation_details",
}
CHAPTER = {"volume": "數學4A", "chapter": "單元8 三元一次聯立方程式"}
NAV = {"nav_volume": "數學4A", "nav_chapter": "單元8 三元一次聯立方程式"}
SKILLS = ("gh_AdditionSubtractionEliminationMethod", "gh_GaussianElimination")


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


@pytest.fixture
def student(tmp_path, monkeypatch):
    if not SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshot is local and is not committed")
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, TextbookExample, User, db
    from werkzeug.security import generate_password_hash

    directory = Path(tempfile.gettempdir()) / f"math4a-u08-{tmp_path.name}"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "u08-candidate-runtime.sqlite"
    if path.exists():
        path.unlink()
    uri = "sqlite:///" + path.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    app = create_app()
    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        MATH4A_U08_ISOLATED_CANDIDATE=True,
        MATH4A_U08_ISOLATED_DB=str(path),
        MATH4A_U08_ISOLATED_SNAPSHOT=str(SNAPSHOT),
        MATH4A_U08_ISOLATED_SNAPSHOT_SHA256=COVERAGE["stage1_snapshot"]["sha256"],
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
                    chapter="單元8 三元一次聯立方程式", section="8.三元一次聯立方程式", display_order=1,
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
                    source_chapter="單元8 三元一次聯立方程式",
                    source_section="8.三元一次聯立方程式",
                    notes=json.dumps(notes, ensure_ascii=False),
                ))
            user = User(
                username="math4a-u08-student", role="student", curriculum_code="general",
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


def _keyboard_symbols(groups):
    source = (ROOT / "static/js/mathlive_input.js").read_text(encoding="utf-8")
    symbols = set()
    for group in groups:
        match = re.search(rf"^\s*{re.escape(group)}: (.*)$", source, re.MULTILINE)
        if match:
            symbols.update(re.findall(r"'(.)'", match.group(1)))
    return symbols


def test_skill_entries_deliver_sources_figures_hints_and_hide_answers(student):
    _app, client = student
    delivered = set()
    for key, pin in COVERAGE["sources"].items():
        question = _question(client, key)
        assert question["textbook_example_id"] == pin["source_id"]
        assert question["component_id"] == f"src_{pin['source_id']}"
        assert question["problem_type_id"] == pin["operation"]
        assert PRIVATE.isdisjoint(_keys(question)), (key, PRIVATE.intersection(_keys(question)))
        for part in question["answer_contract"]["parts"]:
            assert {"answer", "system", "equation", "solution_kind", "condition_value"}.isdisjoint(part), (key, part)
        assert len(question.get("tutor_hints") or []) == 3, key
        assert len(question.get("handwriting_hints") or []) == 3, key
        assert question.get("handwriting_allowed") is True
        figures = question.get("figure_media") or []
        assert [sha256(b64decode(item["url"].split(",", 1)[1])).hexdigest() for item in figures] == [
            image["sha256"] for image in pin["figures"]
        ], key
        if key == "ex5":
            assert question["visual_spec"]["placement"] == "stem_with_handwriting"
            assert question["visual_spec"]["handwriting_allowed"] is True
        if key == "pr6":
            assert question["answer_type"] == "table_fill"
            assert len(question["table_data"]["blank_cells"]) == 15
            assert question["table_data"]["visible_table"][2][1] == r"\(x+z=4\)"
        parts = question["answer_contract"]["parts"]
        writable = [part for part in parts if not part.get("choices")]
        if writable:
            groups = question.get("keyboard_groups")
            assert groups and groups[0] == "m4a_u08_system", (key, groups)
            assert {"x", "y", "z", "t", "/", "-", "=", "+"} <= _keyboard_symbols(groups[:1]), (key, groups)
        delivered.add(pin["source_id"])
    assert len(delivered) == 31


def _submit(client, question, answer):
    response = client.post("/check_answer", json={**_ids(question), "answer": answer})
    assert response.status_code == 200, response.get_data(as_text=True)[:300]
    return response.get_json()


def test_grading_correct_wrong_equivalent_and_missing(student):
    _app, client = student
    question = _question(client, "ex1")
    assert _submit(client, question, {"x": "1", "y": "2", "z": "4"})["correct"] is True
    question = _question(client, "ex1")
    missing = _submit(client, question, {"x": "1", "y": "2", "z": ""})
    assert missing["correct"] is False
    assert "沒有填寫" in missing["result"]
    assert {item["key"]: item["reason"] for item in missing["per_part_results"]}["z"] == "missing_part"

    question = _question(client, "ex2")
    assert _submit(client, question, {"status": "無解"})["correct"] is True
    question = _question(client, "ex6")
    assert _submit(client, question, {"x": "1/6", "y": "1/2", "z": "1/3"})["correct"] is True
    question = _question(client, "ex3")
    assert _submit(client, question, {"x": "-2*s", "y": "-3+2*s", "z": "2*s"})["correct"] is True
    question = _question(client, "ex3")
    assert _submit(client, question, {"x": "0", "y": "-3", "z": "0"})["correct"] is False
    question = _question(client, "ex5")
    assert _submit(client, question, {"single": "19", "double": "12", "triple": "19"})["correct"] is True

    table = {
        "m1_r1c1": "3", "m1_r1c2": "-2", "m1_r1c3": "1", "m1_r1c4": "2",
        "m1_r2c1": "5", "m1_r2c2": "2", "m1_r2c3": "-1", "m1_r2c4": "6",
        "m1_r3c1": "1", "m1_r3c2": "0", "m1_r3c3": "1", "m1_r3c4": "4",
        "eq2_r1": "x-2y+5z=7", "eq2_r2": "2x+y=4", "eq2_r3": "3y-z=-6",
    }
    question = _question(client, "pr6")
    assert _submit(client, question, json.dumps(table))["correct"] is True
    question = _question(client, "pr6")
    wrong = _submit(client, question, json.dumps(dict(table, m1_r3c2="")))
    assert wrong["correct"] is False
    assert {item["key"]: item["reason"] for item in wrong["per_part_results"]}["m1_r3c2"] == "missing_part"
    question = _question(client, "pr6")
    wrong = _submit(client, question, json.dumps(dict(table, eq2_r3="3y-z=6")))
    assert wrong["correct"] is False
    assert {item["key"]: item["reason"] for item in wrong["per_part_results"]}["eq2_r3"] == "incorrect"

    question = _question(client, "ex9")
    assert _submit(client, question, {
        "critical": "1", "other": "a≠1 時無解", "inf_x": "5-9t", "inf_y": "-1+4t", "inf_z": "t",
    })["correct"] is True
    question = _question(client, "ex10")
    assert _submit(client, question, {"x": "1/2", "y": "1", "z": "1/3"})["correct"] is True

    question = _question(client, "q1")
    q1 = {
        "p1_x": "1", "p1_y": "2", "p1_z": "3",
        "p2_status": "無解",
        "p3_x": "-2-2/3t", "p3_y": "2-2/3t", "p3_z": "t",
    }
    assert _submit(client, question, q1)["correct"] is True
    question = _question(client, "q1")
    missing = _submit(client, question, dict(q1, p2_status="", p3_z=""))
    reasons = {item["key"]: item["reason"] for item in missing["per_part_results"]}
    assert missing["correct"] is False
    assert reasons["p2_status"] == "missing_part"
    assert reasons["p3_z"] == "missing_part"
    question = _question(client, "q3")
    assert _submit(client, question, {
        "p1_x": "1", "p1_y": "1", "p1_z": "2", "p2_status": "無解",
    })["correct"] is True
    question = _question(client, "q3")
    assert _submit(client, question, {"p1_status": "有解", "p2_status": "無解"})["correct"] is False


def test_chapter_has_ten_positions_in_textbook_order(student):
    _app, client = student
    expected = [slot["example"] for slot in COVERAGE["worksheet"]]
    seen = []
    for position in range(1, 11):
        response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position})
        assert response.status_code == 200, response.get_data(as_text=True)[:300]
        question = _chapter_question(response)
        seen.append(question["textbook_example_id"])
        assert PRIVATE.isdisjoint(_keys(question))
        assert str(question["problem_type_id"]).startswith("m4a_u08_assessment_")
        if position <= 3:
            assert question["answer_contract"]["answer_type"] == "single_choice"
            assert len(question["answer_contract"]["parts"]) == 1
        page = response.get_data(as_text=True)
        assert "總分" not in page
        skill_question = _question(client, next(
            key for key, pin in COVERAGE["sources"].items() if pin["source_id"] == question["textbook_example_id"]
        ))
        assert skill_question["problem_type_id"] == question["problem_type_id"]
        assert skill_question["component_id"] == question["component_id"]
    assert seen == expected == [2102010, 2102011, 2102026, 2102012, 2102013, 2102027, 2102028, 2102029, 2102030, 2102014]


def test_chapter_grading_does_not_record_mastery(student):
    app, client = student
    from models import StudentProblemTypeMastery

    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 4}))
    assert question["textbook_example_id"] == 2102012
    reference = client.post("/check_answer", json={**_ids(question), "answer": "", "reference_only": True}).get_json()
    assert reference["graded"] is False
    assert reference["reference_solution"]
    incomplete = client.post("/check_answer", json={**_ids(question), "answer": {
        "p1_status": "有解", "p2_status": "無解", "p3_status": "有解",
    }})
    assert incomplete.get_json()["correct"] is False
    reasons = {item["key"]: item["reason"] for item in incomplete.get_json()["per_part_results"]}
    assert reasons["p1_x"] == "missing_part"
    assert reasons["p3_z"] == "missing_part"
    question = _question(client, "q1")
    answer = {
        "p1_x": "1", "p1_y": "2", "p1_z": "3", "p2_status": "無解",
        "p3_x": "-2-2/3t", "p3_y": "2-2/3t", "p3_z": "t",
    }
    assert _submit(client, question, answer)["correct"] is True
    question = _question(client, "q7")
    assert question["textbook_example_id"] == 2102014
    assert _submit(client, question, {"days": "20"})["correct"] is True
    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 10}))
    assert question["textbook_example_id"] == 2102014
    assert client.post("/check_answer", json={**_ids(question), "answer": {"days": ""}}).get_json()["correct"] is False
    with app.app_context():
        assert StudentProblemTypeMastery.query.count() == 0


def test_chapter_regeneration_changes_only_current_position(student):
    _app, client = student
    before = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        for position in range(1, 11)
    }
    renewed = client.post(
        "/chapter-self-practice",
        query_string={**CHAPTER, "item": 4},
        data={"action": "regenerate"},
    )
    assert renewed.status_code in {200, 302, 303}
    after = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        for position in range(1, 11)
    }
    for position in range(1, 11):
        assert after[position]["textbook_example_id"] == before[position]["textbook_example_id"]
        if position != 4:
            assert after[position]["question_text"] == before[position]["question_text"], position
    assert after[4]["question_text"] != before[4]["question_text"]


def test_disabled_candidate_does_not_open_unit_8(student):
    app, _client = student
    app.config["MATH4A_U08_ISOLATED_CANDIDATE"] = False
    from core.math4a_u08_candidate_runtime import catalog
    with app.app_context():
        assert catalog() is None


def test_unit_8_skill_stage_routes_follow_curriculum_navigation(student):
    app, _client = student
    from core.general_high_practice_policy import general_high_stage_routes

    stages = set()
    for skill in SKILLS:
        with app.test_request_context(f"/practice/{skill}", query_string=NAV):
            routes = general_high_stage_routes(skill)
            assert routes and all(str(key).startswith("m4a_u08_") for key in routes), (skill, routes)
            stages.update(str(key) for key in routes)
        with app.test_request_context(
            f"/practice/{skill}",
            query_string={"nav_volume": "數學3A", "nav_chapter": "單元8 三元一次聯立方程式"},
        ):
            routes = general_high_stage_routes(skill)
            assert not any(str(key).startswith("m4a_u08_") for key in (routes or {})), (skill, routes)
    assert any(key.startswith("m4a_u08_assessment_") for key in stages)
    for summary in COVERAGE["skills"].values():
        if isinstance(summary, dict) and "assessment_in_mastery_denominator" in summary:
            assert summary["assessment_in_mastery_denominator"] == 0
    for skill, stages_config in COVERAGE["skills"].items():
        assert set(stages_config) >= {"basic", "advanced"}


def test_tutor_returns_three_initial_hints(student):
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
            replies.append((result.get_json() or {}).get("reply"))
        assert replies == ["下一步：" + hint for hint in question["tutor_hints"]], (key, replies)
        assert "answer" not in question
