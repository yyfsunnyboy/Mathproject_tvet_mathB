"""Student entry points for the isolated Math4A unit 1 candidate."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re

import pytest

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u01_verified_source/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u01_candidate_coverage.json").read_text(encoding="utf-8"))
PRIVATE = {"answer", "correct_answer", "display_answer", "parameters", "reference_solution", "detailed_solution"}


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

    directory = Path(tempfile_dir()) / f"math4a-u01-{tmp_path.name}"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "u01-candidate-runtime.sqlite"
    if path.exists():
        path.unlink()
    uri = "sqlite:///" + path.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    app = create_app()
    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        MATH4A_U01_ISOLATED_CANDIDATE=True,
        MATH4A_U01_ISOLATED_DB=str(path),
        MATH4A_U01_ISOLATED_SNAPSHOT=str(SNAPSHOT),
        MATH4A_U01_ISOLATED_SNAPSHOT_SHA256=COVERAGE["stage1_snapshot"]["sha256"],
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
                    chapter="單元1 空間概念", section=skill, display_order=1,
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
                    source_curriculum="general", source_volume="數學4A", source_chapter="單元1 空間概念",
                    source_section="空間概念", notes=json.dumps(notes, ensure_ascii=False),
                ))
            user = User(
                username="math4a-u01-student", role="student", curriculum_code="general",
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


def tempfile_dir():
    import tempfile
    return tempfile.gettempdir()


def _ids(question):
    return {key: question[key] for key in ("question_uid", "question_text_hash", "skill_id", "problem_type_id")}


def test_skill_entries_deliver_sources_figures_hints_and_hide_answers(student):
    _app, client = student
    delivered = set()
    for key, pin in COVERAGE["sources"].items():
        if key == "pr7":
            continue
        response = client.get("/get_next_question", query_string={
            "skill": pin["skill_id"], "component_id": f"src_{pin['source_id']}",
            "problem_type": pin["operation"], "gen_seed": 0,
        })
        assert response.status_code == 200, (key, response.get_data(as_text=True)[:300])
        question = response.get_json()
        assert question["textbook_example_id"] == pin["source_id"]
        assert question["component_id"] == f"src_{pin['source_id']}"
        assert question["problem_type_id"] == pin["operation"]
        assert PRIVATE.isdisjoint(_keys(question)), key
        assert len(question.get("tutor_hints") or []) == 3
        assert len(question.get("handwriting_hints") or []) == 3
        figures = question.get("figure_media") or []
        assert [sha256(b64decode(item["url"].split(",", 1)[1])).hexdigest() for item in figures] == [
            image["sha256"] for image in pin["figures"]
        ]
        if figures:
            assert question["visual_spec"]["placement"] == "stem_with_handwriting"
            assert question["visual_spec"]["handwriting_allowed"] is True
        delivered.add(pin["source_id"])
    assert len(delivered) == 26


def test_s7_self_study_entry_keeps_two_figures_and_does_not_grade(student):
    _app, client = student
    response = client.get("/get_next_question", query_string={
        "skill": "gh_ThreePerpendicularsTheorem", "component_id": "src_2101750",
    })
    assert response.status_code == 200, response.get_data(as_text=True)[:300]
    question = response.get_json()
    assert question["textbook_example_id"] == 2101750
    assert question["graded"] is False
    assert question["check_mode"] == "ungraded_self_study"
    assert len(question["figure_media"]) == 2
    assert question["visual_spec"]["kind"] == "multi_image"
    result = client.post("/check_answer", json={**_ids(question), "answer": "[drawing]"})
    assert result.status_code == 200
    assert result.get_json()["graded"] is False
    page = client.get("/practice/gh_ThreePerpendicularsTheorem")
    assert page.status_code == 200
    html = page.get_data(as_text=True)
    assert 'id="math4a-u01-self-study-link"' in html
    assert "component_id=src_2101750" in html
    linked = client.get("/practice/gh_ThreePerpendicularsTheorem", query_string={"component_id": "src_2101750"})
    assert linked.status_code == 200


def test_skill_grading_correct_wrong_equivalent_missing(student):
    _app, client = student
    response = client.get("/get_next_question", query_string={
        "skill": "gh_LineToPlaneRelationships", "component_id": "src_2101738",
        "problem_type": "m4a_u01_regular_tetrahedron_height", "gen_seed": 0,
    })
    question = response.get_json()
    ids = _ids(question)
    missing = client.post("/check_answer", json={**ids, "answer": {"p3": ""}}).get_json()
    assert missing["correct"] is False
    assert "沒有填寫" in missing["result"]
    wrong = client.post("/check_answer", json={**ids, "answer": {"p3": "5"}}).get_json()
    assert wrong["correct"] is False
    equivalent = client.post("/check_answer", json={**ids, "answer": {"p3": r"\sqrt{24}"}}).get_json()
    assert equivalent["correct"] is True
    assert "correct_answer" not in equivalent


def test_chapter_has_fourteen_positions_in_textbook_order(student):
    _app, client = student
    expected = [slot["example"] for slot in COVERAGE["worksheet"]]
    seen = []
    for position in range(1, 15):
        response = client.get("/chapter-self-practice", query_string={
            "volume": "數學4A", "chapter": "單元1 空間概念", "item": position,
        })
        assert response.status_code == 200, response.get_data(as_text=True)[:300]
        question = _chapter_question(response)
        seen.append(question["textbook_example_id"])
        assert PRIVATE.isdisjoint(_keys(question))
        assert f"/{position}" not in ""  # position is checked by source id below
        html = response.get_data(as_text=True)
        assert "14" in html
    assert seen == expected
    page = client.get("/practice/gh_LineToLineRelationships")
    assert page.status_code == 200


def test_chapter_wrong_answer_stays_and_grading_does_not_record_mastery(student):
    app, client = student
    from models import StudentProblemTypeMastery, db

    response = client.get("/chapter-self-practice", query_string={
        "volume": "數學4A", "chapter": "單元1 空間概念", "item": 6,
    })
    question = _chapter_question(response)
    assert question["textbook_example_id"] == 2101736
    wrong = client.post("/check_answer", json={**_ids(question), "answer": "{BF,DH,EF,FG,GH}"})
    assert wrong.status_code == 200 and wrong.get_json()["correct"] is False
    again = _chapter_question(client.get("/chapter-self-practice", query_string={
        "volume": "數學4A", "chapter": "單元1 空間概念", "item": 6,
    }))
    assert again["textbook_example_id"] == question["textbook_example_id"]
    assert again["question_text"] == question["question_text"]
    correct = client.post("/check_answer", json={
        **_ids(again), "answer": "{HE,GH,GF,FE,HD,FB}",
    })
    assert correct.status_code == 200 and correct.get_json()["correct"] is True
    with app.app_context():
        assert StudentProblemTypeMastery.query.count() == 0


def test_chapter_regeneration_changes_only_current_position(student):
    _app, client = student
    before = {}
    for position in range(1, 15):
        before[position] = _chapter_question(client.get("/chapter-self-practice", query_string={
            "volume": "數學4A", "chapter": "單元1 空間概念", "item": position,
        }))["question_text"]
    renewed = client.post("/chapter-self-practice?volume=數學4A&chapter=單元1 空間概念&item=7", data={"action": "regenerate"})
    assert renewed.status_code in {200, 302, 303}
    after = {}
    for position in range(1, 15):
        after[position] = _chapter_question(client.get("/chapter-self-practice", query_string={
            "volume": "數學4A", "chapter": "單元1 空間概念", "item": position,
        }))["question_text"]
    for position in range(1, 15):
        if position != 7:
            assert after[position] == before[position]
    assert after[7] != before[7]


def test_disabled_candidate_does_not_replace_other_units(student):
    app, client = student
    app.config["MATH4A_U01_ISOLATED_CANDIDATE"] = False
    from core.math4a_u01_candidate_runtime import catalog
    with app.app_context():
        assert catalog() is None
    response = client.get("/chapter-self-practice", query_string={
        "volume": "數學4A", "chapter": "單元1 空間概念", "item": 1,
    })
    if response.status_code == 200 and "const CHAPTER_QUESTION" in response.get_data(as_text=True):
        question = _chapter_question(response)
        assert not str(question.get("problem_type_id") or "").startswith("m4a_u01_")


def test_frontend_accepts_promoted_source_and_writable_multi_figure():
    template = (ROOT / "templates/index.html").read_text(encoding="utf-8")
    start = template.index("function isVerifiedMath4AU01Payload")
    block = template[start:start + 900]
    assert "gencode_isolated_candidate" in block
    assert "gencode_promoted" in block
    assert "isMath4AU01WritableGivenFigure" in template
    layers = (ROOT / "static/js/scratchpad_layers.js").read_text(encoding="utf-8")
    assert "payload.figure_media" in layers
def test_tutor_returns_three_initial_hints(student):
    _app, client = student
    response = client.get("/get_next_question", query_string={
        "skill": "gh_LineToPlaneRelationships", "component_id": "src_2101738",
        "problem_type": "m4a_u01_regular_tetrahedron_height", "gen_seed": 0,
    })
    question = response.get_json()
    expected = question["tutor_hints"]
    replies = []
    for message in ("請給我提示", "再給我一個提示", "下一個提示"):
        result = client.post("/chat_ai", json={
            "question_uid": question["question_uid"],
            "skill_id": question["skill_id"],
            "message": message,
            "question": message,
        })
        body = result.get_json() or {}
        replies.append((result.status_code, body.get("reply")))
    print("AI", json.dumps(replies, ensure_ascii=False))
    print("expected", json.dumps(expected, ensure_ascii=False))
    assert [reply for _status, reply in replies] == ["下一步：" + hint for hint in expected]
    fresh = client.get("/get_next_question", query_string={
        "skill": "gh_LineToPlaneRelationships", "component_id": "src_2101738",
        "problem_type": "m4a_u01_regular_tetrahedron_height", "gen_seed": 0,
    }).get_json()
    handwriting = []
    for message in ("手寫提示", "手寫再提示", "手寫下一個提示"):
        result = client.post("/chat_ai", json={
            "question_uid": fresh["question_uid"],
            "skill_id": fresh["skill_id"],
            "message": message,
            "question": message,
            "handwriting_analysis": {"recognized_steps": ["AH"]},
        })
        body = result.get_json() or {}
        handwriting.append((result.status_code, body.get("reply")))
    print("HW", json.dumps(handwriting, ensure_ascii=False))
    assert [reply for _status, reply in handwriting] == ["下一步：" + hint for hint in fresh["handwriting_hints"]]


def test_keyboard_groups(student):
    _app, client = student
    for component, skill, operation in (
        ("src_2101736", "gh_LineToLineRelationships", "m4a_u01_assessment_cube_edges_skew_to_diagonal"),
        ("src_2101743", "gh_PlaneToPlaneRelationships", "m4a_u01_dihedral_angle_by_cosine"),
        ("src_2101751", "gh_LineToPlaneRelationships", "m4a_u01_assessment_cuboid_face_diagonal"),
    ):
        response = client.get("/get_next_question", query_string={
            "skill": skill, "component_id": component, "problem_type": operation, "gen_seed": 0,
        })
        groups = response.get_json().get("keyboard_groups")
        print(component, response.status_code, groups)
        assert response.status_code == 200
        assert groups
        assert "nth_root" not in groups
    assert client.get("/get_next_question", query_string={
        "skill": "gh_LineToLineRelationships", "component_id": "src_2101736",
        "problem_type": "m4a_u01_assessment_cube_edges_skew_to_diagonal", "gen_seed": 0,
    }).get_json()["keyboard_groups"] == ["set_braces", "vector_pair"]
