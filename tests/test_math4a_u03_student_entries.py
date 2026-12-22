"""Student entry points for the isolated Math4A unit 3 candidate."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u03_verified_source/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u03_candidate_coverage.json").read_text(encoding="utf-8"))
PRIVATE = {
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "proof_reference", "chapter_reference_solution",
}
CHAPTER = {"volume": "數學4A", "chapter": "單元3 空間向量的運算"}
NAV = {"nav_volume": "數學4A", "nav_chapter": "單元3 空間向量的運算"}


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

    directory = Path(tempfile.gettempdir()) / f"math4a-u03-{tmp_path.name}"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "u03-candidate-runtime.sqlite"
    if path.exists():
        path.unlink()
    uri = "sqlite:///" + path.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    app = create_app()
    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        MATH4A_U03_ISOLATED_CANDIDATE=True,
        MATH4A_U03_ISOLATED_DB=str(path),
        MATH4A_U03_ISOLATED_SNAPSHOT=str(SNAPSHOT),
        MATH4A_U03_ISOLATED_SNAPSHOT_SHA256=COVERAGE["stage1_snapshot"]["sha256"],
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
                    chapter="單元3 空間向量的運算", section="3.空間向量的運算", display_order=1,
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
                    source_chapter="單元3 空間向量的運算",
                    source_section="3.空間向量的運算",
                    notes=json.dumps(notes, ensure_ascii=False),
                ))
            user = User(
                username="math4a-u03-student", role="student", curriculum_code="general",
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


def test_skill_entries_deliver_sources_figures_hints_and_hide_answers(student):
    _app, client = student
    delivered = set()
    for key, pin in COVERAGE["sources"].items():
        question = _question(client, key)
        assert question["textbook_example_id"] == pin["source_id"]
        assert question["component_id"] == f"src_{pin['source_id']}"
        assert question["problem_type_id"] == pin["operation"]
        assert PRIVATE.isdisjoint(_keys(question)), (key, PRIVATE.intersection(_keys(question)))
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
        writable = [part for part in parts if not part.get("choices") and part.get("checker") not in {"true_false", "choice"}]
        if key != "pr10" and writable:
            groups = question.get("keyboard_groups") or []
            assert "vector_pair" in groups, (key, groups)
            assert {"(", ")", ",", "-", "/", "√"} <= set(_keyboard_symbols(groups))
        delivered.add(pin["source_id"])
    assert len(delivered) == 45


def _keyboard_symbols(groups):
    source = (ROOT / "static/js/mathlive_input.js").read_text(encoding="utf-8")
    symbols = set()
    for group in groups:
        match = re.search(rf"^\s*{re.escape(group)}: (.*(?:\n\s+\.\.\..*)?)", source, re.MULTILINE)
        if match:
            symbols.update(re.findall(r"'(.)'", match.group(1)))
            symbols.update(re.findall(r"label: '\\u([0-9a-fA-F]{4})'", match.group(1)))
    return {chr(int(symbol, 16)) if len(symbol) == 4 else symbol for symbol in symbols}


def test_practice10_self_study_entry_keeps_reference_without_grading(student):
    _app, client = student
    question = _question(client, "pr10")
    assert question["textbook_example_id"] == 2101832
    assert question["graded"] is False
    assert "proof_reference" not in question
    result = client.post("/check_answer", json={**_ids(question), "answer": "證明"})
    assert result.status_code == 200
    assert result.get_json()["graded"] is False
    assert not result.get_json().get("reference_solution")
    reference = client.post("/check_answer", json={**_ids(question), "answer": "", "reference_only": True})
    assert reference.status_code == 200
    payload = reference.get_json()
    assert payload["graded"] is False
    assert any("i×j" in step for step in payload["reference_solution"])
    page = client.get("/practice/gh_CrossProductOfSpaceVectors", query_string=NAV)
    assert page.status_code == 200
    html = page.get_data(as_text=True)
    assert 'id="math4a-u03-self-study-link"' in html
    assert "component_id=src_2101832" in html


def test_grading_correct_wrong_equivalent_and_missing(student):
    _app, client = student
    question = _question(client, "q10")
    ids = _ids(question)
    missing = client.post("/check_answer", json={**ids, "answer": {"AB": "(0, 6, 1)", "AD": "", "cos": ""}}).get_json()
    assert missing["correct"] is False
    assert "沒有填寫" in missing["result"]
    wrong = client.post("/check_answer", json={
        **ids, "answer": {"AB": "(0, 6, 1)", "AD": "(6, 0, 1)", "cos": "1/37"},
    }).get_json()
    assert wrong["correct"] is False
    correct = client.post("/check_answer", json={
        **ids, "answer": {"AB": "(0,6,1)", "AD": "(-6, 0, 1)", "cos": "1/37"},
    }).get_json()
    assert correct["correct"] is True
    assert "correct_answer" not in correct

    radical = _question(client, "q12")
    assert client.post("/check_answer", json={**_ids(radical), "answer": {"area": "15√17"}}).get_json()["correct"] is True
    face = _question(client, "pr2")
    assert client.post("/check_answer", json={
        **_ids(face), "answer": {"cos": r"2/\sqrt{6}", "angle": "35"},
    }).get_json()["correct"] is True
    roots = _question(client, "q8")
    assert client.post("/check_answer", json={
        **_ids(roots), "answer": {"solution1": "0", "solution2": "-2"},
    }).get_json()["correct"] is True
    roots = _question(client, "q8")
    assert client.post("/check_answer", json={
        **_ids(roots), "answer": {"solution1": "-2", "solution2": "-2"},
    }).get_json()["correct"] is False
    normal = _question(client, "q9")
    assert client.post("/check_answer", json={
        **_ids(normal), "answer": {"solution1": "(2, -3, -6)", "solution2": "(-2, 3, 6)"},
    }).get_json()["correct"] is True
    relation = _question(client, "q14")
    assert client.post("/check_answer", json={
        **_ids(relation), "answer": {"relation": "3x + 4y + 5z = 12", "minimum": "72/25"},
    }).get_json()["correct"] is True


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
        assert str(question["problem_type_id"]).startswith("m4a_u03_assessment_")
        if position <= 5:
            assert question["answer_contract"]["answer_type"] == "single_choice"
            assert len(question["answer_contract"]["parts"]) == 1
    assert seen == expected


def test_chapter_grading_and_reference_do_not_record_mastery(student):
    app, client = student
    from models import StudentProblemTypeMastery

    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 13}))
    assert question["textbook_example_id"] == 2101839
    from agent_domains_candidate.math4a_u03_space_vector_operations.binding import ReviewedBinding

    binding = ReviewedBinding(SNAPSHOT)
    answer = None
    for seed in range(200):
        candidate = binding.build_local("q8", seed)
        if candidate["question_text"] == question["question_text"]:
            answer = candidate["answer"]
            break
    assert answer, question["question_text"]
    correct = client.post("/check_answer", json={**_ids(question), "answer": answer})
    assert correct.status_code == 200 and correct.get_json()["correct"] is True, correct.get_json()
    reference = client.post("/check_answer", json={**_ids(question), "answer": "", "reference_only": True}).get_json()
    assert reference["graded"] is False
    assert reference["reference_solution"]
    with app.app_context():
        assert StudentProblemTypeMastery.query.count() == 0


def test_chapter_regeneration_changes_only_current_position(student):
    _app, client = student
    before = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))["question_text"]
        for position in range(1, 20)
    }
    renewed = client.post(
        "/chapter-self-practice?volume=數學4A&chapter=單元3 空間向量的運算&item=13",
        data={"action": "regenerate"},
    )
    assert renewed.status_code in {200, 302, 303}
    after = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))["question_text"]
        for position in range(1, 20)
    }
    for position in range(1, 20):
        if position != 13:
            assert after[position] == before[position], position
    assert after[13] != before[13]


def test_fixed_figure_chapter_item_is_labelled_original(student):
    _app, client = student
    response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 15})
    question = _chapter_question(response)
    assert question["textbook_example_id"] == 2101810
    assert "教材原題" in response.get_data(as_text=True)
    assert question["figure_media"]


def test_disabled_candidate_does_not_open_unit_3(student):
    app, _client = student
    app.config["MATH4A_U03_ISOLATED_CANDIDATE"] = False
    from core.math4a_u03_candidate_runtime import catalog
    with app.app_context():
        assert catalog() is None


def test_shared_skill_stage_routes_follow_curriculum_navigation(student):
    app, _client = student
    from core.general_high_practice_policy import general_high_stage_routes
    from core.math3a_u09_candidate_runtime import staged as staged_u09

    with app.test_request_context("/practice/gh_OrthogonalProjection?nav_volume=數學4A&nav_chapter=單元3 空間向量的運算"):
        routes = general_high_stage_routes("gh_OrthogonalProjection")
        assert routes and all(str(key).startswith("m4a_u03_") for key in routes)
    with app.test_request_context("/practice/gh_OrthogonalProjection"):
        routes = general_high_stage_routes("gh_OrthogonalProjection")
        if staged_u09("gh_OrthogonalProjection")[0]:
            assert not any(str(key).startswith("m4a_u03_") for key in routes)


def test_tutor_returns_three_initial_hints(student):
    _app, client = student
    question = _question(client, "ex5")
    replies = []
    for message in ("請給我提示", "再給我一個提示", "下一個提示"):
        result = client.post("/chat_ai", json={
            "question_uid": question["question_uid"],
            "skill_id": question["skill_id"],
            "message": message,
            "question": message,
        })
        replies.append((result.get_json() or {}).get("reply"))
    assert replies == ["下一步：" + hint for hint in question["tutor_hints"]]
    assert "answer" not in question
