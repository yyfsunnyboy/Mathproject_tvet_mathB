"""Student entry points for the isolated Math4A unit 4 candidate."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u04_verified_source/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u04_candidate_coverage.json").read_text(encoding="utf-8"))
PRIVATE = {
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "proof_reference", "chapter_reference_solution",
}
CHAPTER = {"volume": "數學4A", "chapter": "單元4 三階行列式"}
NAV = {"nav_volume": "數學4A", "nav_chapter": "單元4 三階行列式"}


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
    path = directory / "u04-candidate-runtime.sqlite"
    if path.exists():
        path.unlink()
    uri = "sqlite:///" + path.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    app = create_app()
    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        MATH4A_U04_ISOLATED_CANDIDATE=True,
        MATH4A_U04_ISOLATED_DB=str(path),
        MATH4A_U04_ISOLATED_SNAPSHOT=str(SNAPSHOT),
        MATH4A_U04_ISOLATED_SNAPSHOT_SHA256=COVERAGE["stage1_snapshot"]["sha256"],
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
                    chapter="單元4 三階行列式", section="4.三階行列式", display_order=1,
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
                    source_chapter="單元4 三階行列式",
                    source_section="4.三階行列式",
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
        writable = [part for part in parts if not part.get("choices") and part.get("checker") not in {"true_false", "choice", "multi_choice", "classification"}]
        if writable:
            groups = question.get("keyboard_groups") or []
            assert "vector_pair" in groups, (key, groups)
            assert {"(", ")", ",", "-", "/", "√"} <= set(_keyboard_symbols(groups))
        delivered.add(pin["source_id"])
    assert len(delivered) == 35


def _keyboard_symbols(groups):
    source = (ROOT / "static/js/mathlive_input.js").read_text(encoding="utf-8")
    symbols = set()
    for group in groups:
        match = re.search(rf"^\s*{re.escape(group)}: (.*(?:\n\s+\.\.\..*)?)", source, re.MULTILINE)
        if match:
            symbols.update(re.findall(r"'(.)'", match.group(1)))
            symbols.update(re.findall(r"label: '\\u([0-9a-fA-F]{4})'", match.group(1)))
    return {chr(int(symbol, 16)) if len(symbol) == 4 else symbol for symbol in symbols}


def test_grading_correct_wrong_equivalent_and_missing(student):
    _app, client = student
    question = _question(client, "q1")
    ids = _ids(question)
    missing = client.post("/check_answer", json={**ids, "answer": {"cross": "(-4, -9, 10)", "signed": "", "volume": "14"}}).get_json()
    assert missing["correct"] is False
    assert "沒有填寫" in missing["result"]
    wrong = client.post("/check_answer", json={
        **ids, "answer": {"cross": "(-4, -9, 10)", "signed": "14", "volume": "14"},
    }).get_json()
    assert wrong["correct"] is False
    correct = client.post("/check_answer", json={
        **ids, "answer": {"cross": "(-4,-9,10)", "signed": "-14", "volume": "14"},
    }).get_json()
    assert correct["correct"] is True
    assert "correct_answer" not in correct

    practice = _question(client, "pr9")
    assert client.post("/check_answer", json={
        **_ids(practice), "answer": {"base": "10sqrt(17)", "height": "6/sqrt(17)"},
    }).get_json()["correct"] is True
    roots = _question(client, "q7")
    assert client.post("/check_answer", json={
        **_ids(roots), "answer": {"solution1": "1", "solution2": "-5", "coplanar": "-2"},
    }).get_json()["correct"] is True
    roots = _question(client, "q7")
    assert client.post("/check_answer", json={
        **_ids(roots), "answer": {"solution1": "-5", "solution2": "-5", "coplanar": "-2"},
    }).get_json()["correct"] is False
    cube = _question(client, "q11")
    assert client.post("/check_answer", json={**_ids(cube), "answer": {"signed": "-8"}}).get_json()["correct"] is False
    cube = _question(client, "q11")
    assert client.post("/check_answer", json={**_ids(cube), "answer": {"signed": "+8"}}).get_json()["correct"] is True
    maximum = _question(client, "q12")
    assert client.post("/check_answer", json={**_ids(maximum), "answer": {"maximum": "24"}}).get_json()["correct"] is True
    kind = _question(client, "q10")
    assert client.post("/check_answer", json={
        **_ids(kind), "answer": {"kind": "至少有兩邊相等的三角形（含正三角形）"},
    }).get_json()["correct"] is True


def test_multiple_choice_entries_accept_multiple_selections(student):
    _app, client = student
    for key, correct, missing, extra in (
        ("q3", "1,2,4,5", "1,2,4", "1,2,3,4,5"),
        ("q6", "1,3,4", "1,3", "1,2,3,4"),
    ):
        question = _question(client, key)
        assert question["presentation_mode"] == "multi_choice", key
        assert question["answer_contract"]["parts"][0]["checker"] == "multi_choice"
        assert len(question.get("choices") or []) in {4, 5}
        assert [choice["label"] for choice in question["choices"]] == [str(i) for i in range(1, len(question["choices"]) + 1)]
        assert not re.search(r"\n\s*\(1\)", question["question_text"]), key
        assert not re.search(r"\n\s*\(1\)", question.get("new_question_text") or question["question_text"]), key
        from agent_domains_candidate.math4a_u04_third_order_determinant.binding import ReviewedBinding
        source_text = ReviewedBinding(SNAPSHOT).build_local(key, 0)["question_text"]
        assert re.search(r"\n\s*\(1\)", source_text), key
        assert client.post("/check_answer", json={**_ids(question), "answer": correct}).get_json()["correct"] is True
        chapter_item = 8 if key == "q3" else 11
        chapter = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": chapter_item}))
        assert chapter["textbook_example_id"] == COVERAGE["sources"][key]["source_id"]
        assert chapter["presentation_mode"] == "multi_choice"
        assert not re.search(r"\n\s*\(1\)", chapter["question_text"]), key
        assert len(chapter.get("choices") or []) == len(question["choices"])
        question = _question(client, key)
        assert client.post("/check_answer", json={**_ids(question), "answer": missing}).get_json()["correct"] is False
        question = _question(client, key)
        assert client.post("/check_answer", json={**_ids(question), "answer": extra}).get_json()["correct"] is False
        question = _question(client, key)
        assert client.post("/check_answer", json={
            **_ids(question), "answer": correct.split(","),
        }).get_json()["correct"] is True


def test_chapter_has_seventeen_positions_in_textbook_order(student):
    _app, client = student
    expected = [slot["example"] for slot in COVERAGE["worksheet"]]
    seen = []
    for position in range(1, 18):
        response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position})
        assert response.status_code == 200, response.get_data(as_text=True)[:300]
        question = _chapter_question(response)
        seen.append(question["textbook_example_id"])
        assert PRIVATE.isdisjoint(_keys(question))
        assert str(question["problem_type_id"]).startswith("m4a_u04_assessment_")
        if position <= 5:
            assert question["answer_contract"]["answer_type"] == "single_choice"
            assert len(question["answer_contract"]["parts"]) == 1
    assert seen == expected


def test_chapter_grading_and_reference_do_not_record_mastery(student):
    app, client = student
    from models import StudentProblemTypeMastery

    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 12}))
    assert question["textbook_example_id"] == 2101850
    from agent_domains_candidate.math4a_u04_third_order_determinant.binding import ReviewedBinding

    binding = ReviewedBinding(SNAPSHOT)
    answer = None
    for seed in range(200):
        candidate = binding.build_local("q7", seed)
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
        for position in range(1, 18)
    }
    renewed = client.post(
        "/chapter-self-practice?volume=數學4A&chapter=單元4 三階行列式&item=12",
        data={"action": "regenerate"},
    )
    assert renewed.status_code in {200, 302, 303}
    after = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))["question_text"]
        for position in range(1, 18)
    }
    for position in range(1, 18):
        if position != 12:
            assert after[position] == before[position], position
    assert after[12] != before[12]


def test_fixed_figure_chapter_item_is_labelled_original(student):
    _app, client = student
    response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 16})
    question = _chapter_question(response)
    assert question["textbook_example_id"] == 2101852
    assert "教材原題" in response.get_data(as_text=True)
    assert question["figure_media"]


def test_disabled_candidate_does_not_open_unit_3(student):
    app, _client = student
    app.config["MATH4A_U04_ISOLATED_CANDIDATE"] = False
    from core.math4a_u04_candidate_runtime import catalog
    with app.app_context():
        assert catalog() is None


def test_unit_4_skill_stage_routes_follow_curriculum_navigation(student):
    app, _client = student
    from core.general_high_practice_policy import general_high_stage_routes

    for skill in ("gh_VolumeOfParallelepiped", "gh_ThirdOrderDeterminant"):
        with app.test_request_context(f"/practice/{skill}?nav_volume=數學4A&nav_chapter=單元4 三階行列式"):
            routes = general_high_stage_routes(skill)
            assert routes and all(str(key).startswith("m4a_u04_") for key in routes), (skill, routes)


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
