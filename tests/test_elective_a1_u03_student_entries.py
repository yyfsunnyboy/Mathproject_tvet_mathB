"""Isolated student entries for elective mathematics A upper unit 3."""
from base64 import b64decode, b64encode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sqlite3
import tempfile

import pytest

from agent_domains_candidate.elective_a1_u03_differentiation.binding import ReviewedBinding

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DB = ROOT / "instance/kumon_math.db"
PRODUCTION_DB = Path("C:/Projects/Mathproject_tvet_mathB/instance/kumon_math.db")
SNAPSHOT = ROOT / "core/domain/promoted/elective_a1_u03_differentiation/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_elective_a1_u03_candidate_coverage.json").read_text(encoding="utf-8"))
PRIVATE = {
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "chapter_reference_solution",
    "generation_details", "reference_image",
}
CHAPTER = {"volume": "選修數學甲(上)", "chapter": "單元3 微分"}
NAV = {"nav_volume": CHAPTER["volume"], "nav_chapter": CHAPTER["chapter"]}
SKILLS = tuple(COVERAGE["skills"])
FIGURES = {
    "basic9": "b664a59c5b5531185b0ba6b4556d37a503d29ff64bf5bb2c10c4730116d17db1",
    "adv17": "0d1e0d42bb69e592e79c9f6e773048c3c1648daecb34e1c99b710b1df2664475",
}
SOLUTION_FIGURES = {
    "ex1": "49459a04a2bfa49df1a9fd963da9d8eef1707222b92488e139da5bfd56b85135",
    "ex2": "a8e723c3a26029c3b443f3ee3fcf7fac904ba696c563372a5185b90557bfc179",
    "ex3": "83127c4c14b7fc43e02e446391c383590923e0c3a2c4ef6e08c8c1b814073070",
    "ex11": "b44582ac7c5ca808a38c26a72c60b842693d2d2f56bcc3bcc16b78fb69aa0e49",
    "ex16": "1ec49c44bcb569d24633e3d057506b7474254f4b34f02c9ac53323b9361979ae",
    "ex17": "128702fc9a211919216fbb43ea8d960cab8d0c127c3aca06d7757f347dcadbe7",
}
UNGRADED = set()
FIXED = {"tf1", "tf2", "tf3", "tf4", "basic9", "adv17"}


def _keys(value):
    if isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from _keys(item)
    elif isinstance(value, list):
        for item in value:
            yield from _keys(item)


def _chapter_question(response):
    text = response.get_data(as_text=True)
    match = re.search(r"const CHAPTER_QUESTION = (.*?);\s*\n", text)
    assert match, text[:300]
    return json.loads(match.group(1))


def _answer(question):
    return {
        part["key"]: part["answer"]
        for part in question["answer_contract"]["parts"]
        if part.get("scored", True)
    }


def _stored(question):
    from core import practice_question_store

    uid = str(question["question_uid"])
    with practice_question_store._STORE_LOCK:
        for questions in practice_question_store._STORE.values():
            row = questions.get(uid)
            if isinstance(row, dict) and isinstance(row.get("answer_contract"), dict):
                return row
    raise AssertionError("stored question unavailable")


@pytest.fixture
def student(tmp_path, monkeypatch):
    if not SOURCE_DB.exists():
        pytest.skip("isolated U3 database unavailable")
    from app import create_app
    from config import Config
    from models import User, db
    from werkzeug.security import generate_password_hash

    directory = Path(tempfile.gettempdir()) / f"elective-a1-u03-{tmp_path.name}"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "elective-a1-u03-candidate-runtime.sqlite"
    if path.exists():
        path.unlink()
    source = sqlite3.connect(f"file:{SOURCE_DB.as_posix()}?mode=ro", uri=True)
    target = sqlite3.connect(path)
    try:
        source.backup(target)
    finally:
        source.close()
        target.close()
    uri = "sqlite:///" + path.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    app = create_app()
    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        ELECTIVE_A1_U03_ISOLATED_CANDIDATE=True,
        ELECTIVE_A1_U03_ISOLATED_DB=str(path),
        ELECTIVE_A1_U03_ISOLATED_SNAPSHOT=str(SNAPSHOT),
        ELECTIVE_A1_U03_ISOLATED_SNAPSHOT_SHA256=COVERAGE["stage1_snapshot"]["sha256"],
    )
    try:
        with app.app_context():
            assert Path(db.engine.url.database).resolve() == path.resolve()
            user = User(
                username=f"elective-a1-u03-student-{tmp_path.name}", role="student",
                curriculum_code="general",
                password_hash=generate_password_hash("scratch-only-test"),
            )
            db.session.add(user)
            db.session.commit()
            uid = str(user.id)
        with app.test_client() as client:
            with client.session_transaction() as state:
                state["_user_id"] = uid
                state["_fresh"] = True
            yield app, client, int(uid)
    finally:
        with app.app_context():
            db.session.remove()
            db.engine.dispose()
        if path.exists():
            path.unlink()


def _ids(question):
    return {key: question[key] for key in ("question_uid", "question_text_hash", "skill_id", "problem_type_id") if key in question}


def _direct(client, key, seed=0):
    pin = COVERAGE["sources"][key]
    operation = pin["operation"]
    if pin["stage"] == "assessment":
        operation = f"elective_a1_u03_assessment_{key}"
    response = client.get("/get_next_question", query_string={
        "skill": pin["skill_id"], "component_id": f"src_{pin['id']}",
        "problem_type": operation, "gen_seed": seed, **NAV,
    })
    assert response.status_code == 200, (key, response.status_code, response.get_data(as_text=True)[:400])
    return response.get_json()


def _normal(client, skill, seed=None):
    query = {"skill": skill, "mode": "type_rotation", **NAV}
    if seed is not None:
        query["gen_seed"] = seed
    response = client.get("/get_next_question", query_string=query)
    assert response.status_code == 200, (skill, response.status_code, response.get_data(as_text=True)[:400])
    return response.get_json()


def _submit(client, question, answer, **extra):
    response = client.post("/check_answer", json={**_ids(question), "answer": answer, **extra})
    assert response.status_code == 200, (response.status_code, response.get_data(as_text=True)[:400])
    return response.get_json()


def _page(client, skill):
    response = client.get(f"/practice/{skill}", query_string={**NAV, "mode": "type_rotation"})
    assert response.status_code == 200, response.get_data(as_text=True)[:300]
    return response.get_data(as_text=True)


def _stored_answer(question):
    return _answer(_stored(question))


def _wrong(answer):
    wrong = {}
    for key, value in answer.items():
        text = str(value)
        if text in {"○", "×"}:
            wrong[key] = "×" if text == "○" else "○"
        elif text in {"存在", "不存在"}:
            wrong[key] = "不存在" if text == "存在" else "存在"
        elif text in {"可微分", "不可微分"}:
            wrong[key] = "不可微分" if text == "可微分" else "可微分"
        elif text in {"相等", "不相等"}:
            wrong[key] = "不相等" if text == "相等" else "相等"
        elif text in {"有", "沒有"}:
            wrong[key] = "沒有" if text == "有" else "有"
        elif text == "不存在":
            wrong[key] = "0"
        elif re.fullmatch(r"[1-5](,[1-5])*", text):
            wrong[key] = "4" if text != "4" else "2"
        elif key.endswith("domain") or key.endswith("range") or key in {"domain", "range"}:
            wrong[key] = "{99999}"
        else:
            wrong[key] = "99999"
    return wrong


def _mastery(app, uid):
    from models import StudentProblemTypeMastery

    with app.app_context():
        return {
            (row.skill_id, row.problem_type_id): row.status
            for row in StudentProblemTypeMastery.query.filter_by(user_id=uid).all()
        }


def _progress(result):
    keys = (
        "correct", "practice_stage", "mastered_types", "stage_progress", "type_mastery",
        "mastery", "progress", "next_stage", "skill_completed", "assisted_mastery_notice",
    )
    return {key: result.get(key) for key in keys if key in result}


def test_isolated_candidate_catalog_and_disabled_default(student):
    app, _client, _uid = student
    from core.elective_a1_u03_candidate_runtime import catalog

    with app.app_context():
        profile = catalog()
        assert profile is not None
        assert len(profile["worksheet"]) == 21
    app.config["ELECTIVE_A1_U03_ISOLATED_CANDIDATE"] = False
    with app.app_context():
        assert catalog() is None
    assert COVERAGE["human_review"] == "not_approved"
    assert COVERAGE["runtime_enabled"] is False


def test_direct_sources_deliver_all_61_with_anchors_figures_and_hidden_answers(student):
    _app, client, _uid = student
    delivered = set()
    for key, pin in COVERAGE["sources"].items():
        question = _direct(client, key)
        assert question["textbook_example_id"] == pin["id"], key
        assert question["source_anchor_id"] == pin["anchor_id"], key
        assert question["source_kind"] == "gencode_isolated_candidate", key
        assert PRIVATE.isdisjoint(_keys(question)), (key, PRIVATE.intersection(_keys(question)))
        for part in question["answer_contract"]["parts"]:
            assert "answer" not in part, (key, part)
            assert "accepted_forms" not in part, (key, part)
        assert len(question.get("tutor_hints") or []) == 3, key
        assert len(question.get("handwriting_hints") or []) == 3, key
        assert question.get("graded") is not False, key
        if key in FIGURES:
            media = question.get("figure_media") or []
            assert len(media) == 1, key
            assert sha256(b64decode(media[0]["url"].split(",", 1)[1])).hexdigest() == FIGURES[key]
        else:
            assert not question.get("figure_media"), key
        parts = question["answer_contract"]["parts"]
        if any(not part.get("choices") for part in parts):
            assert "elective_a1_u03_derivative" in (question.get("keyboard_groups") or []), key
        delivered.add(question["source_anchor_id"])
    assert len(delivered) == 61
    for key in FIXED:
        assert _direct(client, key).get("fixed_original") is True, key
    for key in ("ex3", "pr3"):
        parts = _direct(client, key)["answer_contract"]["parts"]
        choice_parts = [part for part in parts if part.get("choices")]
        assert choice_parts and all(part.get("input_type") == "select" for part in choice_parts), key


def test_normal_skill_entry_starts_at_basic_stage(student):
    _app, client, _uid = student
    for skill in SKILLS:
        html = _page(client, skill)
        assert "isVerifiedElectiveA1U03Payload" in html
        question = _normal(client, skill)
        assert str(question.get("problem_type_id", "")).startswith("elective_a1_u03_"), (skill, question.get("problem_type_id"))
        assert question.get("practice_stage") == "basic", (skill, question.get("practice_stage"))
        assert PRIVATE.isdisjoint(_keys(question))


def _anchor_key(question):
    anchor = question.get("source_anchor_id")
    for key, pin in COVERAGE["sources"].items():
        if pin["anchor_id"] == anchor:
            return key
    return None


@pytest.mark.parametrize("skill", SKILLS)
def test_normal_path_progresses_through_basic_advanced_and_assessment(student, skill):
    app, client, uid = student
    stages = []
    assessment_types = set()
    trace = []
    for _step in range(160):
        question = _normal(client, skill)
        stage = question.get("practice_stage")
        problem_type = str(question.get("problem_type_id"))
        key = _anchor_key(question)
        answer = _stored_answer(question)
        wrong = _submit(client, question, _wrong(answer))
        assert wrong["correct"] is False, (skill, problem_type, key, wrong)
        result = _submit(client, question, answer)
        assert result["correct"] is True, (skill, problem_type, key, result)
        stages.append(stage)
        if stage == "assessment":
            assessment_types.add(problem_type)
        trace.append({"stage": stage, "type": problem_type, "source": key, "progress": _progress(result)})
        if result.get("skill_completed") is True:
            break
        expected_count = sum(
            pin["stage"] == "assessment" and pin["skill_id"] == skill
            for pin in COVERAGE["sources"].values()
        )
        if len(assessment_types) == expected_count and stages.count("assessment") >= expected_count + 1:
            mastered = _mastery(app, uid)
            if all(mastered.get((skill, item)) == "MASTERED" for item in assessment_types):
                break
    order = []
    for stage in stages:
        if not order or order[-1] != stage:
            order.append(stage)
    expected_order = ["basic"]
    if COVERAGE["skills"][skill]["advanced"]:
        expected_order.append("advanced")
    expected_order.append("assessment")
    assert order == expected_order, (skill, order, trace)
    expected_assessment = {
        "elective_a1_u03_assessment_%s" % key
        for key, pin in COVERAGE["sources"].items()
        if pin["stage"] == "assessment" and pin["skill_id"] == skill
    }
    assert assessment_types == expected_assessment, (skill, assessment_types, expected_assessment, trace)
    mastered = _mastery(app, uid)
    for item in assessment_types:
        assert mastered.get((skill, item)) == "MASTERED", (skill, item, mastered)
    Path(tempfile.gettempdir(), "elective-a1-u03-progress-%s.json" % skill).write_text(
        json.dumps(trace, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )


def test_all_sources_grade_correct_wrong_and_missing(student):
    _app, client, _uid = student
    for key in COVERAGE["sources"]:
        question = _direct(client, key)
        answer = _stored_answer(question)
        wrong = _submit(client, question, _wrong(answer))
        assert wrong["correct"] is False, (key, wrong)
        question = _direct(client, key)
        if len(answer) > 1:
            partial = dict(answer)
            partial[next(iter(partial))] = ""
            missing = _submit(client, question, partial)
            assert missing["correct"] is False, (key, missing)
            assert "沒有填寫" in str(missing.get("result")), (key, missing)
            question = _direct(client, key)
        correct = _submit(client, question, answer)
        assert correct["correct"] is True, (key, correct)


def test_absolute_value_types_and_linear_estimate_difference_on_student_path(student):
    _app, client, _uid = student
    question = _direct(client, "ex3")
    assert _submit(client, question, {"left": "-1", "right": "1", "exists": "不存在"})["correct"] is True
    question = _direct(client, "ex3")
    assert _submit(client, question, {"left": "-1", "right": "1", "exists": "存在"})["correct"] is False
    for seed in range(1, 20):
        question = _direct(client, "ex3", seed=seed)
        answer = _stored_answer(question)
        assert answer["exists"] == "不存在"
        assert answer["left"] != answer["right"]
        labels = [part["label"] for part in question["answer_contract"]["parts"]]
        point = re.search(r"x=(-?\d+)", labels[0]).group(1)
        assert ("x=" + point) in re.sub(r"[\s{}\\]|\\left|\\right", "", question["question_text"]).replace("(", "").replace(")", "")
    question = _direct(client, "pr3")
    assert _submit(client, question, {"left": "-1", "right": "-1", "differentiable": "可微分", "value": "-1"})["correct"] is True
    question = _direct(client, "pr3")
    assert _submit(client, question, {"left": "-1", "right": "-1", "differentiable": "不可微分", "value": "-1"})["correct"] is False

    question = _direct(client, "pr18")
    labels = {part["key"]: part["label"] for part in question["answer_contract"]["parts"]}
    assert list(labels) == ["p1", "p2", "p3_exact", "p3_difference"]
    assert labels["p3_difference"] == "(3) 精確值與(2)近似值的差"
    assert "兩欄" in question["answer_instruction"]
    assert _submit(client, question, {"p1": "4+6(x-1)", "p2": "3.82", "p3_exact": "3.823573", "p3_difference": "0.003573"})["correct"] is True
    for rejected in ("3.823573", "-0.003573", "", "0.0036"):
        question = _direct(client, "pr18")
        result = _submit(client, question, {"p1": "6x-2", "p2": "3.82", "p3_exact": "3.823573", "p3_difference": rejected})
        assert result["correct"] is False, (rejected, result)


def test_chapter_order_denominator_and_regeneration(student):
    app, client, uid = student
    expected = [slot["example"] for slot in COVERAGE["worksheet"]]
    before = {}
    for position in range(1, 22):
        response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position})
        assert response.status_code == 200
        question = _chapter_question(response)
        before[position] = question
        assert question["textbook_example_id"] == expected[position - 1]
        assert str(question["problem_type_id"]).startswith("elective_a1_u03_assessment_")
        assert PRIVATE.isdisjoint(_keys(question))
    for position in range(1, 22):
        question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        assert _submit(client, question, _stored_answer(question))["correct"] is True, position
    assert _mastery(app, uid) == {}

    renewed = client.post(
        "/chapter-self-practice",
        query_string={**CHAPTER, "item": 11},
        data={"action": "regenerate"},
    )
    assert renewed.status_code in {200, 302, 303}
    after = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        for position in range(1, 22)
    }
    for position in range(1, 22):
        assert after[position]["textbook_example_id"] == before[position]["textbook_example_id"]
        if position != 11:
            assert after[position]["question_text"] == before[position]["question_text"], position


def test_reference_solution_and_textbook_solution_figures(student):
    _app, client, _uid = student
    for key in COVERAGE["sources"]:
        question = _direct(client, key)
        response = client.post("/check_answer", json={**_ids(question), "answer": "", "reference_only": True})
        assert response.status_code == 200, key
        result = response.get_json()
        assert result["graded"] is False, key
        steps = result.get("reference_solution")
        assert isinstance(steps, list) and steps, key
        text = "\n".join(steps)
        assert "參考答案：" in text, key
        assert "\t" not in text, key
        assert text.count("參考答案：") == 1, (key, text)
        if key in SOLUTION_FIGURES:
            image = result.get("reference_image") or ""
            assert image.startswith("data:image/png;base64,"), key
            assert sha256(b64decode(image.split(",", 1)[1])).hexdigest() == SOLUTION_FIGURES[key], key
        else:
            assert not result.get("reference_image"), key

    for key in COVERAGE["sources"]:
        for seed in range(1, 20):
            question = _direct(client, key, seed=seed)
            response = client.post("/check_answer", json={**_ids(question), "answer": "", "reference_only": True})
            assert response.status_code == 200, (key, seed)
            result = response.get_json()
            text = "\n".join(result["reference_solution"])
            assert "參考答案：" in text and "\t" not in text, (key, seed)
            if key in SOLUTION_FIGURES and key not in FIXED:
                assert not result.get("reference_image"), (key, seed)

    for position in range(1, 22):
        question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        response = client.post("/check_answer", json={**_ids(question), "answer": "", "reference_only": True})
        assert response.status_code == 200, position
        text = "\n".join(response.get_json()["reference_solution"])
        assert text.count("參考答案：") == 1, (position, text)


def test_tutor_hints_do_not_reveal_answers_and_assisted_answer_does_not_master(student):
    app, client, uid = student
    for key in COVERAGE["sources"]:
        question = _direct(client, key)
        replies = []
        for message in ("請給我提示", "再給我一個提示", "下一個提示"):
            result = client.post("/chat_ai", json={
                "question_uid": question["question_uid"],
                "skill_id": question["skill_id"],
                "message": message,
                "question": message,
            })
            assert result.status_code == 200, (key, result.status_code)
            replies.append((result.get_json() or {}).get("reply"))
        assert len(replies) == 3 and all(isinstance(reply, str) and reply.startswith("下一步：") for reply in replies), (key, replies)
        assert replies[:2] == ["下一步：" + hint for hint in question["tutor_hints"][:2]], (key, replies)
        answer = _stored_answer(question)
        for value in answer.values():
            value = str(value)
            if len(value) >= 2 and value not in {"不存在", "存在", "可微分", "不可微分"}:
                assert all(("= " + value) not in reply and ("=" + value) not in reply for reply in replies), (key, value, replies)

    skill = "gh_DerivativeAndTangentLine"
    question = _normal(client, skill)
    hint = client.post("/chat_ai", json={
        "question_uid": question["question_uid"],
        "skill_id": question["skill_id"],
        "message": "請給我提示",
        "question": "請給我提示",
    })
    assert hint.status_code == 200
    before = _mastery(app, uid)
    result = _submit(client, question, _stored_answer(question))
    assert result["correct"] is True
    after = _mastery(app, uid)
    assert sum(status == "MASTERED" for status in after.values()) == sum(
        status == "MASTERED" for status in before.values()
    ), (before, after, result)
    assert result.get("assisted_mastery_notice"), result
    assisted_uid = question["question_uid"]
    assisted_type = question["problem_type_id"]
    fresh = None
    for _attempt in range(20):
        candidate = _normal(client, skill)
        if candidate["question_uid"] != assisted_uid and candidate["problem_type_id"] == assisted_type:
            fresh = candidate
            break
    assert fresh is not None, "normal practice did not offer a new question of the assisted type"
    independent = _submit(client, fresh, _stored_answer(fresh))
    assert independent["correct"] is True
    assert _mastery(app, uid).get((skill, assisted_type)) == "MASTERED"


def _ink_image():
    from PIL import Image, ImageDraw

    canvas = Image.new("RGB", (280, 120), "white")
    ImageDraw.Draw(canvas).line((15, 45, 222, 52), fill="black", width=5)
    buffer = BytesIO()
    canvas.save(buffer, format="PNG")
    return "data:image/png;base64," + b64encode(buffer.getvalue()).decode()


def test_simulated_handwriting_recognition_grades_multipart_and_wrong(student, monkeypatch):
    """Recognition text is simulated; this checks mapping and grading after recognition."""
    _app, client, _uid = student
    from core.routes import adaptive_api

    image = _ink_image()
    for key in ("ex1", "ex3", "pr3", "ex13", "ex14", "ex16", "ex17", "pr18", "ex20", "basic9", "adv15"):
        question = _direct(client, key)
        answer = _stored_answer(question)
        monkeypatch.setattr(adaptive_api, "_call_ai_handwriting_checker", lambda *_, values=json.dumps(answer, ensure_ascii=False): {
            "mode": "final_answer_only",
            "confidence": 0.98,
            "recognized_answer": values,
            "recognized_steps": [],
            "process_correct": True,
        })
        response = client.post("/api/practice/ai-check-handwriting", json={
            "question_uid": question["question_uid"],
            "image_base64": image,
            "skill_id": question["skill_id"],
        })
        assert response.status_code == 200, (key, response.status_code, response.get_json())
        result = response.get_json()
        assert result.get("is_correct") is True or result.get("final_answer_correct") is True, (key, result)

        question = _direct(client, key)
        wrong = _wrong(answer)
        monkeypatch.setattr(adaptive_api, "_call_ai_handwriting_checker", lambda *_, values=json.dumps(wrong, ensure_ascii=False): {
            "mode": "final_answer_only",
            "confidence": 0.98,
            "recognized_answer": values,
            "recognized_steps": [],
            "process_correct": True,
        })
        response = client.post("/api/practice/ai-check-handwriting", json={
            "question_uid": question["question_uid"],
            "image_base64": image,
            "skill_id": question["skill_id"],
        })
        assert response.status_code == 200, (key, response.get_json())
        result = response.get_json()
        assert result.get("is_correct") is not True, (key, result)
        assert result.get("final_answer_correct") is not True, (key, result)


@pytest.mark.parametrize("key,recognized,expected", [
    ("ex1", "(1) 4\n(2) 切線方程式：y-4=4(x-2)", {"p1": "4", "p2": "y-4=4(x-2)"}),
    ("ex3", "左導數：-1\n右導數：1\n導數是否存在：不存在", {"left": "-1", "right": "1", "exists": "不存在"}),
    ("pr3", "左導數：-1\n右導數：-1\n是否可微分：可微分\n導數 f'(-2)=-1", {"left": "-1", "right": "-1", "differentiable": "可微分", "value": "-1"}),
    ("pr18", "(1) 4+6(x-1)\n(2) 3.82\n(3) 精確值 3.823573，相差 0.003573", {"p1": "4+6(x-1)", "p2": "3.82", "p3_exact": "3.823573", "p3_difference": "0.003573"}),
    ("ex13", "f'(x)=3x^2+2x-2\nf''(x)=6x+2\n三階：6\n四階：0", {"d1": "3x^2+2x-2", "d2": "6x+2", "d3": "6", "d4": "0"}),
    ("ex17", "y=-2x+2或y=6x-14", {"p1": "y=-2x+2或y=6x-14"}),
])
def test_handwriting_text_with_labels_maps_to_fields(student, key, recognized, expected):
    _app, client, _uid = student
    from core.handwriting_ai_check import HandwritingCheckContext, normalize_multi_part_handwriting_answer

    question = _stored(_direct(client, key))
    context = HandwritingCheckContext(
        question_uid=str(question.get("question_uid") or ""),
        skill_id=str(question.get("skill_id") or ""),
        question_text=str(question.get("question_text") or ""),
        problem_type_id=str(question.get("problem_type_id") or ""),
        answer_contract=question.get("answer_contract"),
        checker=str(question.get("checker_key") or ""),
    )
    mapped = normalize_multi_part_handwriting_answer(recognized, context)
    assert isinstance(mapped, dict), (key, mapped)
    from agent_domains_candidate.elective_a1_u03_differentiation.checkers import grade_details

    verdict, details = grade_details(question, mapped)
    assert verdict is True, (key, mapped, details)
    assert set(expected) <= set(mapped)


def test_keyboard_first_page_contains_derivative_symbols():
    source = (ROOT / "static/js/mathlive_input.js").read_text(encoding="utf-8")
    start = source.index("elective_a1_u03_derivative: [")
    block = source[start:source.index("],", start)]
    for symbol in (r"\u221a", "| |", "分數", "f'", "f''", "三階導數記號", "f⁽⁴⁾", "∘", "或", "'x'", "'y'", "'='"):
        assert symbol in block, symbol
    assert "groups.includes('elective_a1_u03_derivative')" in source


def test_twenty_seeds_distinctness_is_recorded_and_fixed_sources_keep_original():
    binding = ReviewedBinding()
    counts = {}
    for key in COVERAGE["sources"]:
        stems = {re.sub(r"\s+", "", binding.build_local(key, seed)["question_text"]) for seed in range(20)}
        counts[key] = len(stems)
        if key in FIXED:
            assert len(stems) == 1, key
            assert binding.build_local(key, 3)["fixed_original"] is True
    Path(tempfile.gettempdir(), "elective-a1-u03-distinct-stems.json").write_text(
        json.dumps(counts, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    assert all(count >= 1 for count in counts.values())
    assert counts["ex3"] > 1 and counts["pr3"] > 1 and counts["pr18"] > 1


def test_production_database_has_released_unit_3():
    connection = sqlite3.connect("file:%s?mode=ro" % PRODUCTION_DB.as_posix(), uri=True)
    try:
        rows = connection.execute(
            "select id, notes from textbook_examples where source_curriculum='general' "
            "and source_volume=? and source_chapter=?",
            (CHAPTER["volume"], CHAPTER["chapter"]),
        ).fetchall()
        old = connection.execute("select count(*) from textbook_examples where id between 2927 and 2971").fetchone()[0]
        integrity = connection.execute("pragma integrity_check").fetchone()[0]
    finally:
        connection.close()
    assert integrity == "ok"
    assert len(rows) == 61
    assert old == 0
    formal = {(json.loads(notes or "{}").get("question_anchor") or {}).get("anchor_id"): row_id for row_id, notes in rows}
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert {row["anchor_id"]: row["id"] for row in snapshot["rows"]} == formal


def test_released_bundle_records_human_approval():
    bundle = json.loads((ROOT / "reports/elective_a1_u03_release/u03/promotion_bundle.json").read_text(encoding="utf-8"))
    assert bundle["review"]["status"] == "human_approved"
    assert bundle["review"]["approved_by"] == "admin"
    assert bundle["review"]["approved_revision"] == bundle["proposal_revision"]
    assert bundle["review"]["reviewed_candidate_commit"] == "12720d2b0aaf8309730f6f8b37a56e053531cb4c"
    assert bundle["review"]["approved_integration_commit"] == "dea3b86a2a399fba715091be81f9c89ad8876c83"
    assert bundle["review"]["approval_message_id"] == "Sentinel_a462e5f9f3e481918b38fedf34dd6f51"
    assert bundle["review"]["approved_candidate_bundle_sha256"] == (
        "e94be01aa4b9d7d68152a0c635d97a660edf7daf7b429ba22d57dc8d1bb48d8d"
    )

def test_external_qa_adv13_derivative_sign_independent_of_expected_answer(student):
    import re
    from agent_domains_candidate.elective_a1_u03_differentiation.source_contracts import rng_for, nonzero
    _, client, _ = student
    for seed in range(1, 21):
        rng = rng_for(seed, "adv13")
        b, c = nonzero(rng, -6, 6), rng.randint(-3, 3)
        k, value = nonzero(rng, -4, 4), nonzero(rng, -4, 4)
        slope, x = rng.randint(-4,4), nonzero(rng, -3,3)
        expected = (3*x*x+b)*value + (x*x*x+b*x+c)*slope + k
        question = _direct(client,"adv13",seed)
        wrong = _submit(client, question, {"p1": str(expected-2*k)})
        assert wrong["correct"] is False, (seed, expected, wrong)
        correct = _submit(client, question, {"p1": str(expected)})
        assert correct["correct"] is True, (seed, expected, correct)
