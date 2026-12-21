"""Student entry points for the isolated Math4A unit 9 candidate."""
from hashlib import sha256
import json
from pathlib import Path
import re
import tempfile

import pytest

from agent_domains_candidate.math4a_u09_matrix_operations.binding import ReviewedBinding

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u09_verified_source/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u09_candidate_coverage.json").read_text(encoding="utf-8"))
PRIVATE = {
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "chapter_reference_solution",
    "generation_details",
}
CHAPTER = {"volume": "數學4A", "chapter": "單元9 矩陣的運算"}
NAV = {"nav_volume": "數學4A", "nav_chapter": "單元9 矩陣的運算"}
SKILLS = (
    "gh_MatrixMeaningAndEquality", "gh_MatrixAdditionSubtractionScalarMultiplication",
    "gh_MatrixMultiplication", "gh_InverseOfSecondOrderMatrix",
)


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


@pytest.fixture
def student(tmp_path, monkeypatch):
    if not SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshot is local and is not committed")
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, TextbookExample, User, db
    from werkzeug.security import generate_password_hash

    directory = Path(tempfile.gettempdir()) / f"math4a-u09-{tmp_path.name}"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "u09-candidate-runtime.sqlite"
    if path.exists():
        path.unlink()
    uri = "sqlite:///" + path.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    app = create_app()
    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        MATH4A_U09_ISOLATED_CANDIDATE=True,
        MATH4A_U09_ISOLATED_DB=str(path),
        MATH4A_U09_ISOLATED_SNAPSHOT=str(SNAPSHOT),
        MATH4A_U09_ISOLATED_SNAPSHOT_SHA256=COVERAGE["stage1_snapshot"]["sha256"],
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
                    chapter="單元9 矩陣的運算", section="9.矩陣的運算", display_order=1,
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
                    source_chapter="單元9 矩陣的運算",
                    source_section="9.矩陣的運算",
                    notes=json.dumps(notes, ensure_ascii=False),
                ))
            user = User(
                username="math4a-u09-student", role="student", curriculum_code="general",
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


def _submit(client, question, answer):
    response = client.post("/check_answer", json={**_ids(question), "answer": answer})
    assert response.status_code == 200, response.get_data(as_text=True)[:300]
    return response.get_json()


def test_skill_entries_deliver_sources_matrix_layout_hints_and_hide_answers(student):
    _app, client = student
    delivered = set()
    for key, pin in COVERAGE["sources"].items():
        question = _question(client, key)
        assert question["textbook_example_id"] == pin["source_id"]
        assert question["component_id"] == f"src_{pin['source_id']}"
        assert question["problem_type_id"] == pin["operation"]
        assert PRIVATE.isdisjoint(_keys(question)), (key, PRIVATE.intersection(_keys(question)))
        for part in question["answer_contract"]["parts"]:
            assert {"answer", "root_values", "identity_coefficient", "availability"}.isdisjoint(part), (key, part)
            if part.get("role") == "matrix_cell":
                assert {"matrix_group", "matrix_rows", "matrix_cols", "matrix_row", "matrix_col", "matrix_label"} <= set(part), (key, part)
        assert len(question.get("tutor_hints") or []) == 3, key
        assert len(question.get("handwriting_hints") or []) == 3, key
        assert question.get("handwriting_allowed") is True
        assert not question.get("figure_media")
        parts = question["answer_contract"]["parts"]
        writable = [part for part in parts if not part.get("choices")]
        if writable:
            groups = question.get("keyboard_groups")
            assert groups and groups[0] == "m4a_u09_matrix", (key, groups)
            assert {"-", "/", "I", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9"} <= _keyboard_symbols(groups[:1]), (key, groups)
        delivered.add(pin["source_id"])
    assert len(delivered) == 54
    js = (ROOT / "static/js/mathlive_input.js").read_text(encoding="utf-8")
    assert "groups.includes('m4a_u09_matrix')) return [all, []]" in js


def test_grading_correct_wrong_equivalent_shape_and_missing(student):
    _app, client = student
    for key in COVERAGE["sources"]:
        question = _question(client, key)
        result = _submit(client, question, _answer(_trusted(key)))
        assert result["correct"] is True, (key, result)

    question = _question(client, "q4")
    answer = _answer(_trusted("q4"))
    missing = _submit(client, question, dict(answer, X_r3_c2=""))
    assert missing["correct"] is False
    assert "沒有填寫" in missing["result"]
    assert {item["key"]: item["reason"] for item in missing["per_part_results"]}["X_r3_c2"] == "missing_part"
    question = _question(client, "q4")
    assert _submit(client, question, {"X": "[[3,-6,-2],[-2,4,4]]"})["correct"] is False
    question = _question(client, "q4")
    assert _submit(client, question, {"X": r"\begin{bmatrix}3&-6\\-2&-2\\4&4\end{bmatrix}"})["correct"] is True

    question = _question(client, "pr17")
    equivalent = {"Ainv_r1_c1": "-4/2", "Ainv_r1_c2": "6/4", "Ainv_r2_c1": "2/2", "Ainv_r2_c2": "-2/4"}
    assert _submit(client, question, equivalent)["correct"] is True
    question = _question(client, "pr17")
    assert _submit(client, question, {"Ainv_r1_c1": "-2", "Ainv_r1_c2": "1", "Ainv_r2_c1": "3/2", "Ainv_r2_c2": "-1/2"})["correct"] is False

    question = _question(client, "ex8")
    answer = _answer(_trusted("ex8"))
    assert _submit(client, question, answer)["correct"] is True
    question = _question(client, "ex16")
    answer = _answer(_trusted("ex16"))
    assert answer["Binv_status"] == "沒有反方陣"
    assert _submit(client, question, answer)["correct"] is True

    question = _question(client, "q8")
    assert _submit(client, question, {"root1": "3", "root2": "-4"})["correct"] is True
    question = _question(client, "q8")
    assert _submit(client, question, {"root1": "3", "root2": "3"})["correct"] is False
    question = _question(client, "q15")
    assert _submit(client, question, {"a": "1", "b": "3", "c": "1", "d": "4"})["correct"] is True
    question = _question(client, "q14")
    assert _submit(client, question, _answer(_trusted("q14")))["correct"] is True
    question = _question(client, "pr1")
    assert _submit(client, question, {"selection": ["5", "2"]})["correct"] is True
    question = _question(client, "pr1")
    assert _submit(client, question, {"selection": ["2", "5", "5"]})["correct"] is False


def test_chapter_has_eighteen_positions_in_textbook_order(student):
    _app, client = student
    expected = [slot["example"] for slot in COVERAGE["worksheet"]]
    seen = []
    for position in range(1, 19):
        response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position})
        assert response.status_code == 200, response.get_data(as_text=True)[:300]
        question = _chapter_question(response)
        seen.append(question["textbook_example_id"])
        assert PRIVATE.isdisjoint(_keys(question))
        assert str(question["problem_type_id"]).startswith("m4a_u09_assessment_")
        page = response.get_data(as_text=True)
        assert "總分" not in page
    assert seen == expected == [
        2102048, 2102065, 2102078, 2102036, 2102037, 2102049, 2102050, 2102066, 2102067,
        2102068, 2102079, 2102080, 2102081, 2102082, 2102069, 2102070, 2102083, 2102084,
    ]


def test_chapter_grading_does_not_record_mastery(student):
    app, client = student
    from models import StudentProblemTypeMastery

    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 8}))
    assert question["textbook_example_id"] == 2102066
    reference = client.post("/check_answer", json={**_ids(question), "answer": "", "reference_only": True}).get_json()
    assert reference["graded"] is False
    assert reference["reference_solution"]
    assert any("MMULT" in str(step) for step in reference["reference_solution"])
    from agent_domains_candidate.math4a_u09_matrix_operations.algebra import equal as equal_product, mul, parse_matrix_text, power

    matrices = [parse_matrix_text(r"\begin{array}" + block.split(r"\end{array}")[0] + r"\end{array}")
                for block in question["question_text"].split(r"\begin{array}")[1:]]
    A, B, C = matrices[:3]
    expected = {}
    for name, value in (("AB", mul(A, B)), ("CA", mul(C, A)), ("C2", power(C, 2))):
        for i, row in enumerate(value):
            for j, entry in enumerate(row):
                expected[f"{name}_r{i + 1}_c{j + 1}"] = str(entry)
    assert client.post("/check_answer", json={**_ids(question), "answer": expected}).get_json()["correct"] is True
    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 18}))
    assert question["textbook_example_id"] == 2102084
    from agent_domains_candidate.math4a_u09_matrix_operations.algebra import inverse2

    assert r"\right]A=B" in question["question_text"]
    matrices = [parse_matrix_text(r"\begin{array}" + block.split(r"\end{array}")[0] + r"\end{array}")
                for block in question["question_text"].split(r"\begin{array}")[1:][-2:]]
    A, B = matrices[-2:]
    X = mul(B, inverse2(A))
    assert equal_product(mul(X, A), B)
    password = {"a": str(X[0][0]), "b": str(X[0][1]), "c": str(X[1][0]), "d": str(X[1][1])}
    assert client.post("/check_answer", json={**_ids(question), "answer": password}).get_json()["correct"] is True
    swapped = {"a": password["a"], "b": password["c"], "c": password["b"], "d": password["d"]}
    if swapped != password:
        question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 18}))
        assert client.post("/check_answer", json={**_ids(question), "answer": swapped}).get_json()["correct"] is False
    with app.app_context():
        assert StudentProblemTypeMastery.query.count() == 0


def test_chapter_regeneration_changes_only_current_position(student):
    _app, client = student
    before = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        for position in range(1, 19)
    }
    renewed = client.post(
        "/chapter-self-practice",
        query_string={**CHAPTER, "item": 5},
        data={"action": "regenerate"},
    )
    assert renewed.status_code in {200, 302, 303}
    after = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        for position in range(1, 19)
    }
    for position in range(1, 19):
        assert after[position]["textbook_example_id"] == before[position]["textbook_example_id"]
        if position != 5:
            assert after[position]["question_text"] == before[position]["question_text"], position
    assert after[5]["question_text"] != before[5]["question_text"]


def test_disabled_candidate_does_not_open_unit_9(student):
    app, _client = student
    app.config["MATH4A_U09_ISOLATED_CANDIDATE"] = False
    from core.math4a_u09_candidate_runtime import catalog
    with app.app_context():
        assert catalog() is None


def test_unit_9_skill_stage_routes_follow_curriculum_navigation(student):
    app, _client = student
    from core.general_high_practice_policy import general_high_stage_routes

    stages = set()
    for skill in SKILLS:
        with app.test_request_context(f"/practice/{skill}", query_string=NAV):
            routes = general_high_stage_routes(skill)
            assert routes and all(str(key).startswith("m4a_u09_") for key in routes), (skill, routes)
            stages.update(str(key) for key in routes)
        with app.test_request_context(
            f"/practice/{skill}",
            query_string={"nav_volume": "數學3A", "nav_chapter": "單元9 平面向量的運算"},
        ):
            routes = general_high_stage_routes(skill)
            assert not any(str(key).startswith("m4a_u09_") for key in (routes or {})), (skill, routes)
    assert any(key.startswith("m4a_u09_assessment_") for key in stages)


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
            replies.append((result.get_json() or {}).get("reply"))
        assert replies == ["下一步：" + hint for hint in question["tutor_hints"]], (key, replies)
        assert "answer" not in question
        display = str(_trusted(key).get("display_answer") or "")
        if len(display) > 12:
            assert display not in replies[0], key


def test_u09_status_first_verified_http_and_original_q5(student):
    _, client = student
    yes, no = "\u6709\u610f\u7fa9", "\u6c92\u6709\u610f\u7fa9"
    inv_yes, inv_no = "\u6709\u53cd\u65b9\u9663", "\u6c92\u6709\u53cd\u65b9\u9663"
    original = _question(client, "ex8", 0)
    parts = original["answer_contract"]["parts"]
    statuses = {p["key"]: p for p in parts if p.get("role") == "status"}
    assert set(statuses) == {"AB_status", "BA_status"}
    for status in statuses.values():
        assert {"availability", "optional_when_filled", "answer"}.isdisjoint(status)
    for group in ("AB", "BA"):
        assert any(p.get("role") == "matrix_cell" and p.get("matrix_group") == group for p in parts)
    verdict = _submit(client, original, {"AB_status": no, "BA_status": yes})
    assert verdict["correct"] is False
    assert {r["key"]: r["reason"] for r in verdict["per_part_results"]} == {
        "AB_status": "incorrect", "BA_status": "incorrect"
    }
    answers = _answer(_trusted("ex8"))
    assert not _submit(client, _question(client, "ex8"), {k: v for k, v in answers.items() if k != "AB_status"})["correct"]
    assert _submit(client, _question(client, "ex8"), answers)["correct"]

    variants = [_trusted("ex16", seed) for seed in range(1, 12)]
    assert {q["answer"]["Ainv_status"] for q in variants} == {inv_yes, inv_no}
    baseline = _question(client, "ex16", 0)["answer_contract"]
    for seed in (0, *[q["parameters"]["seed"] for q in variants]):
        item = _question(client, "ex16", seed)
        assert item["answer_contract"] == baseline
        trusted = _trusted("ex16", seed)
        answer = _answer(trusted)
        wrong = {key: (inv_no if value == inv_yes else inv_yes)
                 for key, value in answer.items() if key.endswith("_status")}
        verdict = _submit(client, item, wrong)
        assert not verdict["correct"] and {r["reason"] for r in verdict["per_part_results"]} == {"incorrect"}
        assert _submit(client, _question(client, "ex16", seed), answer)["correct"]

    complete = {}
    for group, matrix in {
        "AB": [[9, 1], [16, 11]], "CA": [[1, -2, -4], [4, 2, 0]], "C2": [[-1, -1], [2, -2]],
    }.items():
        complete.update({f"{group}_r{i}_c{j}": str(v)
                         for i, row in enumerate(matrix, 1) for j, v in enumerate(row, 1)})
    assert _submit(client, _question(client, "q5", 0), complete)["correct"]
    complete["C2_r2_c2"] = "2"
    assert not _submit(client, _question(client, "q5", 0), complete)["correct"]
