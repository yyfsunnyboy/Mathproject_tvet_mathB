"""Student entry points for the isolated Math4A unit 5 candidate."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u05_verified_source/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u05_candidate_coverage.json").read_text(encoding="utf-8"))
PRIVATE = {
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "proof_reference", "chapter_reference_solution",
}
CHAPTER = {"volume": "數學4A", "chapter": "單元5 空間中的平面"}
NAV = {"nav_volume": "數學4A", "nav_chapter": "單元5 空間中的平面"}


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

    directory = Path(tempfile.gettempdir()) / f"math4a-u04-{tmp_path.name}"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "u05-candidate-runtime.sqlite"
    if path.exists():
        path.unlink()
    uri = "sqlite:///" + path.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    app = create_app()
    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        MATH4A_U05_ISOLATED_CANDIDATE=True,
        MATH4A_U05_ISOLATED_DB=str(path),
        MATH4A_U05_ISOLATED_SNAPSHOT=str(SNAPSHOT),
        MATH4A_U05_ISOLATED_SNAPSHOT_SHA256=COVERAGE["stage1_snapshot"]["sha256"],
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
                    chapter="單元5 空間中的平面", section="5.空間中的平面", display_order=1,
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
                    source_chapter="單元5 空間中的平面",
                    source_section="5.空間中的平面",
                    notes=json.dumps(notes, ensure_ascii=False),
                ))
            user = User(
                username="math4a-u04-student", role="student", curriculum_code="general",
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
        match = re.search(rf"^\s*{re.escape(group)}: (.*(?:\n\s+\.\.\..*)?)", source, re.MULTILINE)
        if match:
            symbols.update(re.findall(r"'(.)'", match.group(1)))
            symbols.update(re.findall(r"label: '\\u([0-9a-fA-F]{4})'", match.group(1)))
    return {chr(int(symbol, 16)) if len(symbol) == 4 else symbol for symbol in symbols}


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
            assert "plane" not in part or isinstance(part["plane"], str)
            assert not isinstance(part.get("plane"), list)
            assert "normal" not in part
        assert len(question.get("tutor_hints") or []) == 3, key
        assert len(question.get("handwriting_hints") or []) == 3, key
        assert question.get("handwriting_allowed") is True
        figures = question.get("figure_media") or []
        assert [sha256(b64decode(item["url"].split(",", 1)[1])).hexdigest() for item in figures] == [
            image["sha256"] for image in pin["figures"]
        ], key
        if figures:
            assert question["visual_spec"]["placement"] == "stem_with_handwriting"
            assert question["visual_spec"]["handwriting_allowed"] is True
        parts = (question.get("answer_contract") or {}).get("parts", [])
        writable = [part for part in parts if not part.get("choices") and part.get("checker") not in {"true_false", "choice", "multi_choice", "classification"}]
        if writable:
            groups = question.get("keyboard_groups") or []
            symbols = _keyboard_symbols(groups)
            assert {"x", "y", "z", "=", "+", "-", "/", "√"} <= symbols, (key, groups, symbols)
            if any(part.get("angle") for part in parts):
                assert "°" in symbols, (key, groups, symbols)
        if key == "pr5":
            table = question["table_data"]
            assert question["question_text"] == "完成下表。"
            assert table["headers"] == ["平面", "xy平面", "yz平面", "xz平面"]
            assert len(table["blank_cells"]) == 4
            assert "z=0" in json.dumps(table, ensure_ascii=False)
        delivered.add(pin["source_id"])
    assert len(delivered) == 31


def _submit(client, question, answer):
    response = client.post("/check_answer", json={**_ids(question), "answer": answer})
    assert response.status_code == 200, response.get_data(as_text=True)[:300]
    return response.get_json()


def test_grading_correct_wrong_equivalent_and_missing(student):
    _app, client = student
    question = _question(client, "ex1")
    missing = _submit(client, question, {"plane": ""})
    assert missing["correct"] is False
    assert "沒有填寫" in missing["result"]

    question = _question(client, "ex1")
    assert _submit(client, question, {"plane": "3x-2y+z=3"})["correct"] is False
    for answer in ("3x - 2y + z = 2", "-3x+2y-z=-2", "6x-4y+2z=4", "z-2y+3x=2",
                   "3(x-1)-2(y-2)+(z-3)=0", "3x-2y=2-z"):
        question = _question(client, "ex1")
        result = _submit(client, question, {"plane": answer})
        assert result["correct"] is True, answer
        assert "correct_answer" not in result

    question = _question(client, "ex4")
    assert _submit(client, question, {"plane": "x/2+y/3+z/5=1"})["correct"] is True

    question = _question(client, "pr7")
    assert _submit(client, question, {"sine": "sqrt(6)/3", "angle1": "125°", "angle2": "55°"})["correct"] is True
    question = _question(client, "pr7")
    assert _submit(client, question, {"sine": "√6/3", "angle1": "55", "angle2": "55"})["correct"] is False
    question = _question(client, "pr7")
    assert _submit(client, question, {"sine": "√6/3", "angle1": "55", "angle2": ""})["correct"] is False

    question = _question(client, "q8")
    assert _submit(client, question, {"plane": "-3x+4y+5z=-2", "angle1": "135", "angle2": "45"})["correct"] is True
    question = _question(client, "pr6")
    assert _submit(client, question, {"angle": "90°"})["correct"] is True
    question = _question(client, "pr6")
    assert _submit(client, question, {"angle": "120"})["correct"] is False

    question = _question(client, "pr8")
    assert _submit(client, question, {"solution1": "11", "solution2": "d=-1"})["correct"] is True
    question = _question(client, "pr8")
    assert _submit(client, question, {"solution1": "-1", "solution2": "-1"})["correct"] is False
    question = _question(client, "pr8")
    missing = _submit(client, question, {"solution1": "-1", "solution2": ""})
    assert missing["correct"] is False and "沒有填寫" in missing["result"]
    question = _question(client, "pr9")
    assert _submit(client, question, {"solution1": "-9"})["correct"] is False
    question = _question(client, "pr9")
    assert _submit(client, question, {"solution1": "11", "solution2": "-9"})["correct"] is True

    question = _question(client, "pr5")
    assert _submit(client, question, ["(-2,0,0)", "(0,3,0)", "2x=0", "-y=0"])["correct"] is True
    question = _question(client, "pr5")
    assert _submit(client, question, {
        "yz_normal": "(1,0,0)", "xz_normal": "(0,1,0)", "yz_equation": "x=0", "xz_equation": "",
    })["correct"] is False

    question = _question(client, "q10")
    assert _submit(client, question, {"hd": "6", "ad": r"3\sqrt{2}"})["correct"] is True
    question = _question(client, "q7")
    assert _submit(client, question, {"maximum": "2√2"})["correct"] is True
    question = _question(client, "tf4")
    assert _submit(client, question, {"truth": "×"})["correct"] is True
    question = _question(client, "tf4")
    assert _submit(client, question, {"truth": "○"})["correct"] is False


def test_chapter_has_fourteen_positions_in_textbook_order(student):
    _app, client = student
    expected = [slot["example"] for slot in COVERAGE["worksheet"]]
    seen = []
    for position in range(1, 15):
        response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position})
        assert response.status_code == 200, response.get_data(as_text=True)[:300]
        question = _chapter_question(response)
        seen.append(question["textbook_example_id"])
        assert PRIVATE.isdisjoint(_keys(question))
        assert str(question["problem_type_id"]).startswith("m4a_u05_assessment_")
        if position <= 4:
            assert question["answer_contract"]["answer_type"] == "single_choice"
            assert len(question["answer_contract"]["parts"]) == 1
            assert len(question.get("choices") or question["answer_contract"]["parts"][0].get("choices") or []) == 2
        page = response.get_data(as_text=True)
        assert f"{position}" in page
    assert seen == expected
    assert len(seen) == 14


def test_chapter_grading_and_reference_do_not_record_mastery(student):
    app, client = student
    from models import StudentProblemTypeMastery

    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 14}))
    assert question["textbook_example_id"] == 2101892
    correct = client.post("/check_answer", json={**_ids(question), "answer": {"hd": "6", "ad": "3√2"}})
    assert correct.status_code == 200 and correct.get_json()["correct"] is True, correct.get_json()
    reference = client.post("/check_answer", json={**_ids(question), "answer": "", "reference_only": True}).get_json()
    assert reference["graded"] is False
    assert reference["reference_solution"]
    text = json.dumps(reference["reference_solution"], ensure_ascii=False)
    assert "6" in text and "3√2" in text
    with app.app_context():
        assert StudentProblemTypeMastery.query.count() == 0

    angle = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 12}))
    assert angle["textbook_example_id"] == 2101900
    reference = client.post("/check_answer", json={**_ids(angle), "answer": "", "reference_only": True}).get_json()
    text = json.dumps(reference["reference_solution"], ensure_ascii=False)
    assert "45°" in text and "135°" in text


def test_chapter_regeneration_changes_only_current_position(student):
    _app, client = student
    before = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        for position in range(1, 15)
    }
    renewed = client.post(
        "/chapter-self-practice?volume=數學4A&chapter=單元5 空間中的平面&item=11",
        data={"action": "regenerate"},
    )
    assert renewed.status_code in {200, 302, 303}
    after = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        for position in range(1, 15)
    }
    for position in range(1, 15):
        if position != 11:
            assert after[position]["question_text"] == before[position]["question_text"], position
            assert after[position]["textbook_example_id"] == before[position]["textbook_example_id"]
    assert before[11]["textbook_example_id"] == 2101908
    assert after[11]["question_text"] != before[11]["question_text"]

    for position in (6, 12, 14):
        fixed = client.post(
            f"/chapter-self-practice?volume=數學4A&chapter=單元5 空間中的平面&item={position}",
            data={"action": "regenerate"},
        )
        assert fixed.status_code in {200, 302, 303, 400, 409}
        current = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        assert current["question_text"] == before[position]["question_text"]
        assert current.get("figure_media")


@pytest.mark.parametrize("position, source_id", [(6, 2101889), (12, 2101900), (14, 2101892)])
def test_fixed_figure_chapter_item_is_labelled_original(student, position, source_id):
    _app, client = student
    response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position})
    question = _chapter_question(response)
    assert question["textbook_example_id"] == source_id
    assert "教材原題" in response.get_data(as_text=True)
    assert question["figure_media"]
    assert question["visual_spec"]["placement"] == "stem_with_handwriting"


def test_disabled_candidate_does_not_open_unit_5(student):
    app, _client = student
    app.config["MATH4A_U05_ISOLATED_CANDIDATE"] = False
    from core.math4a_u05_candidate_runtime import catalog
    with app.app_context():
        assert catalog() is None


def test_unit_5_skill_stage_routes_follow_curriculum_navigation(student):
    app, _client = student
    from core.general_high_practice_policy import general_high_stage_routes

    for skill in ("gh_PlaneEquation", "gh_AngleBetweenTwoPlanes", "gh_PointToPlaneDistance"):
        with app.test_request_context(f"/practice/{skill}?nav_volume=數學4A&nav_chapter=單元5 空間中的平面"):
            routes = general_high_stage_routes(skill)
            assert routes and all(str(key).startswith("m4a_u05_") for key in routes), (skill, routes)
        with app.test_request_context(f"/practice/{skill}?nav_volume=數學4A&nav_chapter=單元4 三階行列式"):
            routes = general_high_stage_routes(skill)
            assert not any(str(key).startswith("m4a_u05_") for key in (routes or {})), (skill, routes)


def test_tutor_returns_three_initial_hints(student):
    _app, client = student
    for key in ("ex6", "pr7", "q10", "pr5"):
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
        assert replies == ["下一步：" + hint for hint in question["tutor_hints"]], key
        assert "answer" not in question
