"""Student entry points for the isolated Math4A unit 2 candidate."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u02_verified_source/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u02_candidate_coverage.json").read_text(encoding="utf-8"))
PRIVATE = {
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes",
}
CHAPTER = {"volume": "數學4A", "chapter": "單元2 空間向量的坐標表示法"}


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

    directory = Path(tempfile.gettempdir()) / f"math4a-u02-{tmp_path.name}"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "u02-candidate-runtime.sqlite"
    if path.exists():
        path.unlink()
    uri = "sqlite:///" + path.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    app = create_app()
    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        MATH4A_U02_ISOLATED_CANDIDATE=True,
        MATH4A_U02_ISOLATED_DB=str(path),
        MATH4A_U02_ISOLATED_SNAPSHOT=str(SNAPSHOT),
        MATH4A_U02_ISOLATED_SNAPSHOT_SHA256=COVERAGE["stage1_snapshot"]["sha256"],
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
                    chapter="單元2 空間向量的坐標表示法", section="2.空間向量的坐標表示法", display_order=1,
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
                    source_chapter="單元2 空間向量的坐標表示法",
                    source_section="2.空間向量的坐標表示法",
                    notes=json.dumps(notes, ensure_ascii=False),
                ))
            user = User(
                username="math4a-u02-student", role="student", curriculum_code="general",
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


def test_skill_entries_deliver_sources_figures_hints_and_hide_answers(student):
    _app, client = student
    delivered = set()
    for key, pin in COVERAGE["sources"].items():
        response = client.get("/get_next_question", query_string={
            "skill": pin["skill_id"], "component_id": f"src_{pin['source_id']}",
            "problem_type": pin["operation"], "gen_seed": 0,
        })
        assert response.status_code == 200, (key, response.get_data(as_text=True)[:300])
        question = response.get_json()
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
        ]
        if figures:
            assert question["visual_spec"]["placement"] == "stem_with_handwriting"
            assert question["visual_spec"]["handwriting_allowed"] is True
        if key != "ex9" and any(part.get("checker") not in {"true_false", "yes_no"} for part in (question.get("answer_contract") or {}).get("parts", [])):
            assert question.get("keyboard_groups") == ["vector_pair"], (key, question.get("keyboard_groups"))
        delivered.add(pin["source_id"])
    assert len(delivered) == 40


def test_example9_self_study_entry_does_not_grade(student):
    _app, client = student
    response = client.get("/get_next_question", query_string={
        "skill": "gh_LinearCombinationAndDivisionFormulaOfSpaceVectors", "component_id": "src_2101784",
    })
    assert response.status_code == 200, response.get_data(as_text=True)[:300]
    question = response.get_json()
    assert question["textbook_example_id"] == 2101784
    assert question["graded"] is False
    result = client.post("/check_answer", json={**_ids(question), "answer": "[drawing]"})
    assert result.status_code == 200
    assert result.get_json()["graded"] is False
    page = client.get("/practice/gh_LinearCombinationAndDivisionFormulaOfSpaceVectors")
    assert page.status_code == 200
    html = page.get_data(as_text=True)
    assert 'id="math4a-u02-self-study-link"' in html
    assert "component_id=src_2101784" in html


def test_grading_correct_wrong_equivalent_and_missing(student):
    _app, client = student
    response = client.get("/get_next_question", query_string={
        "skill": "gh_SpatialCoordinateSystem", "component_id": "src_2101769",
        "problem_type": "m4a_u02_assessment_cuboid_vertices_from_edges", "gen_seed": 0,
    })
    question = response.get_json()
    assert question["textbook_example_id"] == 2101769
    ids = _ids(question)
    missing = client.post("/check_answer", json={**ids, "answer": {"A": "", "B": "", "G": "", "F": ""}}).get_json()
    assert missing["correct"] is False
    wrong = client.post("/check_answer", json={
        **ids, "answer": {"A": "(2, 0, 0)", "B": "(2, 6, 0)", "G": "(0, 6, 4)", "F": "(2, 6, 4)"},
    }).get_json()
    assert wrong["correct"] is False
    correct = client.post("/check_answer", json={
        **ids, "answer": {"A": "(-2,0,0)", "B": "(-2, 6, 0)", "G": "(0, 6, 4)", "F": "(-2, 6, 4)"},
    }).get_json()
    assert correct["correct"] is True
    assert "correct_answer" not in correct

    fraction = client.get("/get_next_question", query_string={
        "skill": "gh_LinearCombinationAndDivisionFormulaOfSpaceVectors", "component_id": "src_2101787",
        "problem_type": "m4a_u02_linear_combination_area_ratio", "gen_seed": 0,
    }).get_json()
    equivalent = client.post("/check_answer", json={**_ids(fraction), "answer": {"ratio": "3/4"}}).get_json()
    assert equivalent["correct"] is True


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
        assert str(question["problem_type_id"]).startswith("m4a_u02_assessment_")
    assert seen == expected
    assert len(seen) == 19


def test_chapter_grading_does_not_record_mastery(student):
    app, client = student
    from models import StudentProblemTypeMastery

    response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 7})
    question = _chapter_question(response)
    assert question["textbook_example_id"] == 2101770
    from agent_domains_candidate.math4a_u02_space_vector_coordinates.binding import ReviewedBinding
    from agent_domains_candidate.math4a_u02_space_vector_coordinates import source_contracts as src

    binding = ReviewedBinding(SNAPSHOT)
    answer = None
    for seed in range(200):
        candidate = binding.build_local("q2", seed)
        if candidate["question_text"] == question["question_text"]:
            answer = candidate["answer"]
            break
    assert answer, question["question_text"]
    assert "q2" in src.WORKSHEET
    correct = client.post("/check_answer", json={**_ids(question), "answer": answer})
    assert correct.status_code == 200 and correct.get_json()["correct"] is True, correct.get_json()
    with app.app_context():
        assert StudentProblemTypeMastery.query.count() == 0


def test_chapter_regeneration_changes_only_current_position(student):
    _app, client = student
    before = {}
    for position in range(1, 20):
        before[position] = _chapter_question(client.get("/chapter-self-practice", query_string={
            **CHAPTER, "item": position,
        }))["question_text"]
    renewed = client.post(
        "/chapter-self-practice?volume=數學4A&chapter=單元2 空間向量的坐標表示法&item=8",
        data={"action": "regenerate"},
    )
    assert renewed.status_code in {200, 302, 303}
    after = {}
    for position in range(1, 20):
        after[position] = _chapter_question(client.get("/chapter-self-practice", query_string={
            **CHAPTER, "item": position,
        }))["question_text"]
    for position in range(1, 20):
        if position != 8:
            assert after[position] == before[position], position
    assert after[8] != before[8]


def test_disabled_candidate_does_not_open_unit_2(student):
    app, _client = student
    app.config["MATH4A_U02_ISOLATED_CANDIDATE"] = False
    from core.math4a_u02_candidate_runtime import catalog
    with app.app_context():
        assert catalog() is None


def test_tutor_returns_three_initial_hints(student):
    _app, client = student
    question = client.get("/get_next_question", query_string={
        "skill": "gh_AdditionSubtractionAndScalarMultiplicationOfSpaceVectors",
        "component_id": "src_2101776",
        "problem_type": "m4a_u02_three_vector_linear_operation_and_length",
        "gen_seed": 0,
    }).get_json()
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
    answer_text = json.dumps(question.get("answer", {}), ensure_ascii=False)
    assert answer_text == "{}"
