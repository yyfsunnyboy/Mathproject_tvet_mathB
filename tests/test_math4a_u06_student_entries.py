"""Student entry points for the isolated Math4A unit 6 candidate."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u06_verified_source/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u06_candidate_coverage.json").read_text(encoding="utf-8"))
PRIVATE = {
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "proof_reference", "chapter_reference_solution",
}
CHAPTER = {"volume": "數學4A", "chapter": "單元6 空間中的直線"}
NAV = {"nav_volume": "數學4A", "nav_chapter": "單元6 空間中的直線"}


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

    directory = Path(tempfile.gettempdir()) / f"math4a-u06-{tmp_path.name}"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "u06-candidate-runtime.sqlite"
    if path.exists():
        path.unlink()
    uri = "sqlite:///" + path.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    app = create_app()
    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        MATH4A_U06_ISOLATED_CANDIDATE=True,
        MATH4A_U06_ISOLATED_DB=str(path),
        MATH4A_U06_ISOLATED_SNAPSHOT=str(SNAPSHOT),
        MATH4A_U06_ISOLATED_SNAPSHOT_SHA256=COVERAGE["stage1_snapshot"]["sha256"],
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
                    chapter="單元6 空間中的直線", section="6.空間中的直線", display_order=1,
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
                    source_chapter="單元6 空間中的直線",
                    source_section="6.空間中的直線",
                    notes=json.dumps(notes, ensure_ascii=False),
                ))
            user = User(
                username="math4a-u06-student", role="student", curriculum_code="general",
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
            assert {"answer", "line", "planes", "plane", "endpoints", "normal"}.isdisjoint(part), (key, part)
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
            assert question["fixed_original"] is True
            assert question["variation_available"] is False
        parts = (question.get("answer_contract") or {}).get("parts", [])
        writable = [part for part in parts if not part.get("choices") and part.get("checker") not in {
            "true_false", "choice", "multi_choice", "classification", "relation_class", "membership",
        }]
        if writable:
            groups = question.get("keyboard_groups") or []
            symbols = _keyboard_symbols(groups)
            assert {"x", "y", "z", "=", "+", "-", "/", "√"} <= symbols, (key, groups, symbols)
            if any(part.get("checker") in {"parametric_line", "two_plane_line"} for part in writable):
                assert "t" in symbols, (key, groups, symbols)
        delivered.add(pin["source_id"])
    assert len(delivered) == 46


def _submit(client, question, answer):
    response = client.post("/check_answer", json={**_ids(question), "answer": answer})
    assert response.status_code == 200, response.get_data(as_text=True)[:300]
    return response.get_json()


def test_grading_correct_wrong_equivalent_and_missing(student):
    _app, client = student
    question = _question(client, "ex1")
    missing = _submit(client, question, {"parametric": "", "p": "", "q": ""})
    assert missing["correct"] is False
    assert "沒有填寫" in missing["result"]

    question = _question(client, "ex1")
    assert _submit(client, question, {
        "parametric": "(x, y, z) = (3, 1, 1) + t(-2, -4, 4)", "p": "是", "q": "否",
    })["correct"] is True
    question = _question(client, "ex1")
    assert _submit(client, question, {
        "parametric": "(x, y, z) = (2, 3, -1) + t(1, -2, 2)", "p": "是", "q": "否",
    })["correct"] is False

    question = _question(client, "ex4")
    assert _submit(client, question, {
        "two_planes": "x+2y+3z=-4, 6x+4y+2z=8",
        "parametric": "x=4+t, y=-4-2t, z=t",
    })["correct"] is True

    question = _question(client, "ex9")
    assert _submit(client, question, {"plane": "-10x - 2z = -8"})["correct"] is True
    question = _question(client, "ex5")
    assert _submit(client, question, {"first": "恰交於一點", "second": "包含", "third": "平行"})["correct"] is True
    question = _question(client, "ex8")
    assert _submit(client, question, {"first": "交於一點", "second": "平行"})["correct"] is False

    question = _question(client, "q8")
    assert _submit(client, question, {"volume": "54√2"})["correct"] is True
    question = _question(client, "q8")
    assert _submit(client, question, {"volume": "27√2"})["correct"] is False
    question = _question(client, "q13")
    assert _submit(client, question, {"plane": "2x-2y+4z=10", "radius": "√2"})["correct"] is True
    question = _question(client, "q14")
    assert _submit(client, question, {"q": "(7, 8, 9)", "parallel_distance": "6", "skew_distance": "6"})["correct"] is True
    question = _question(client, "pr14")
    assert _submit(client, question, {"camera": "(13, 15, 2)"})["correct"] is True
    question = _question(client, "pr14")
    assert _submit(client, question, {"camera": "(15, 13, 2)"})["correct"] is False
    question = _question(client, "q9")
    assert _submit(client, question, {"hole": "(17, 0, 2)"})["correct"] is True
    question = _question(client, "tf1")
    assert _submit(client, question, {"truth": "×"})["correct"] is True
    question = _question(client, "tf1")
    assert _submit(client, question, {"truth": "○"})["correct"] is False


def test_chapter_has_nineteen_positions_in_textbook_order(student):
    _app, client = student
    expected = [slot["example"] for slot in COVERAGE["worksheet"]]
    seen = []
    for position in range(1, 20):
        response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position})
        assert response.status_code == 200, response.get_data(as_text=True)[:300]
        question = _chapter_question(response)
        seen.append(question["textbook_example_id"])
        assert PRIVATE.isdisjoint(_keys(question))
        assert str(question["problem_type_id"]).startswith("m4a_u06_assessment_")
        if position <= 5:
            assert question["answer_contract"]["answer_type"] == "single_choice"
            assert len(question["answer_contract"]["parts"]) == 1
        page = response.get_data(as_text=True)
        assert "總分" not in page
    assert seen == expected
    assert len(seen) == 19


def test_chapter_grading_and_reference_do_not_record_mastery(student):
    app, client = student
    from models import StudentProblemTypeMastery

    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 19}))
    assert question["textbook_example_id"] == 2101954
    correct = client.post("/check_answer", json={
        **_ids(question), "answer": {"q": "(7, 8, 9)", "parallel_distance": "6", "skew_distance": "6"},
    })
    assert correct.status_code == 200 and correct.get_json()["correct"] is True, correct.get_json()
    reference = client.post("/check_answer", json={**_ids(question), "answer": "", "reference_only": True}).get_json()
    assert reference["graded"] is False
    assert reference["reference_solution"]
    text = json.dumps(reference["reference_solution"], ensure_ascii=False)
    assert "6" in text and "7, 8, 9" in text or "(7,8,9)" in text.replace(" ", "")
    with app.app_context():
        assert StudentProblemTypeMastery.query.count() == 0


def test_chapter_regeneration_changes_only_current_position(student):
    _app, client = student
    before = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        for position in range(1, 20)
    }
    renewed = client.post(
        "/chapter-self-practice?volume=數學4A&chapter=單元6 空間中的直線&item=7",
        data={"action": "regenerate"},
    )
    assert renewed.status_code in {200, 302, 303}
    after = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        for position in range(1, 20)
    }
    for position in range(1, 20):
        if position != 7:
            assert after[position]["question_text"] == before[position]["question_text"], position
            assert after[position]["textbook_example_id"] == before[position]["textbook_example_id"]
    assert before[7]["textbook_example_id"] == 2101922
    assert after[7]["question_text"] != before[7]["question_text"]

    for position in (13, 18, 19):
        fixed = client.post(
            f"/chapter-self-practice?volume=數學4A&chapter=單元6 空間中的直線&item={position}",
            data={"action": "regenerate"},
        )
        assert fixed.status_code in {200, 302, 303, 400, 409}
        current = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        assert current["question_text"] == before[position]["question_text"]
        assert current.get("figure_media")


@pytest.mark.parametrize("position, source_id", [(13, 2101951), (18, 2101931), (19, 2101954)])
def test_fixed_figure_chapter_item_is_labelled_original(student, position, source_id):
    _app, client = student
    response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position})
    question = _chapter_question(response)
    assert question["textbook_example_id"] == source_id
    assert "教材原題" in response.get_data(as_text=True)
    assert question["figure_media"]
    assert question["visual_spec"]["placement"] == "stem_with_handwriting"


def test_disabled_candidate_does_not_open_unit_6(student):
    app, _client = student
    app.config["MATH4A_U06_ISOLATED_CANDIDATE"] = False
    from core.math4a_u06_candidate_runtime import catalog
    with app.app_context():
        assert catalog() is None


def test_unit_6_skill_stage_routes_follow_curriculum_navigation(student):
    app, _client = student
    from core.general_high_practice_policy import general_high_stage_routes

    for skill in ("gh_LineEquations", "gh_RelationshipBetweenLinesAndPlanes", "gh_RelationshipBetweenLines", "gh_DistancesRelatedToLines"):
        with app.test_request_context(f"/practice/{skill}?nav_volume=數學4A&nav_chapter=單元6 空間中的直線"):
            routes = general_high_stage_routes(skill)
            assert routes and all(str(key).startswith("m4a_u06_") for key in routes), (skill, routes)
        with app.test_request_context(f"/practice/{skill}?nav_volume=數學3A&nav_chapter=單元6 空間中的直線"):
            routes = general_high_stage_routes(skill)
            assert not any(str(key).startswith("m4a_u06_") for key in (routes or {})), (skill, routes)


def test_tutor_returns_three_initial_hints(student):
    _app, client = student
    for key in ("ex1", "ex6", "pr14", "q14"):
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
