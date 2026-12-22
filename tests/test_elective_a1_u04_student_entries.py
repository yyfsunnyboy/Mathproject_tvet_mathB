"""Isolated student entries for elective mathematics A upper unit 4."""
from base64 import b64decode, b64encode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sqlite3
import tempfile

import pytest

from agent_domains_candidate.elective_a1_u04_function_properties.binding import ReviewedBinding

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DB = ROOT / "instance/kumon_math.db"
PRODUCTION_DB = Path("C:/Projects/Mathproject_tvet_mathB/instance/kumon_math.db")
SNAPSHOT = ROOT / "core/domain/promoted/elective_a1_u04_function_properties/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_elective_a1_u04_candidate_coverage.json").read_text(encoding="utf-8"))
PRIVATE = {
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "chapter_reference_solution",
    "generation_details", "reference_image",
}
CHAPTER = {"volume": "選修數學甲(上)", "chapter": "單元4 函數性質的判定"}
NAV = {"nav_volume": CHAPTER["volume"], "nav_chapter": CHAPTER["chapter"]}
SKILLS = tuple(COVERAGE["skills"])
FIGURES = {
    "pr9": ["53c7afb6442eb5e8c1a4377dea43ed9e6f3f3e4f912f5a96f4bb10268de8aaea"],
    "ex14": ["508f770f19532b99c97f5c9772405dd5a744c56d03a6e21c9a12ffc1c28ef24a"],
    "pr15": ["a210967056ca655f15f2230ebc5c072fe18fd7338c1dc01935ec8b621021acff"],
    "ex15": ["aabd88abbfac29d78cf065f74adf2acc36c35f1054575ea859455fa2365c9ee2"],
    "pr16": ["4497882a91b154019a797567b10215079a9351b616802b7ee28085f9f4ee3a3e"],
    "ex16": ["30295153bf60d73114bd1099a63ef61de1ab020739efc664f375f35350ed8e00"],
    "pr17": ["5418c9ed676079233fc7341d9ae1588493d41b99f4ca97a7ad7513c3e8ddaeff"],
    "basic10": ["d4d84de991fb7829aeba93b33120b0775ca6bf78516fbdff900706002849e622"],
    "adv15": ["76ba15e28bb0465f7d0f3a8cbdab7e91fa5b011b52746cf1b86e6eb447ad7ed8"],
    "adv16": [
        "662c7c4694c19e47d633da4e51277374e65e6b3cd4de19a571cc94cb6c916710",
        "9f96a2148dd7fd9359f18ad8c2ffce9fda76c197077dfd4a61f6b3e859982c9a",
    ],
}
SOLUTION_FIGURES = {}
UNGRADED = set()
DRAWING = {"ex6", "pr6", "ex7", "pr7", "ex8", "pr8", "basic4"}
FIXED = DRAWING | set(FIGURES) | {"tf1", "tf2", "tf3", "tf4", "tf5"}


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
        pytest.skip("isolated U4 database unavailable")
    from app import create_app
    from config import Config
    from models import User, db
    from werkzeug.security import generate_password_hash

    directory = Path(tempfile.gettempdir()) / f"elective-a1-u04-{tmp_path.name}"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "elective-a1-u04-candidate-runtime.sqlite"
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
        ELECTIVE_A1_U04_ISOLATED_CANDIDATE=True,
        ELECTIVE_A1_U04_ISOLATED_DB=str(path),
        ELECTIVE_A1_U04_ISOLATED_SNAPSHOT=str(SNAPSHOT),
        ELECTIVE_A1_U04_ISOLATED_SNAPSHOT_SHA256=COVERAGE["stage1_snapshot"]["sha256"],
    )
    try:
        with app.app_context():
            assert Path(db.engine.url.database).resolve() == path.resolve()
            user = User(
                username=f"elective-a1-u04-student-{tmp_path.name}", role="student",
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
        operation = f"elective_a1_u04_assessment_{key}"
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
    from core.elective_a1_u04_candidate_runtime import catalog

    with app.app_context():
        profile = catalog()
        assert profile is not None
        assert len(profile["worksheet"]) == 21
    app.config["ELECTIVE_A1_U04_ISOLATED_CANDIDATE"] = False
    with app.app_context():
        assert catalog() is None
    assert COVERAGE["human_review"] == "not_approved"
    assert COVERAGE["runtime_enabled"] is False


def test_direct_sources_deliver_all_54_with_anchors_figures_and_hidden_answers(student):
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
            assert len(media) == len(FIGURES[key]), key
            assert [sha256(b64decode(item["url"].split(",", 1)[1])).hexdigest() for item in media] == FIGURES[key]
        else:
            assert not question.get("figure_media"), key
        parts = question["answer_contract"]["parts"]
        if any(not part.get("choices") for part in parts):
            assert "elective_a1_u04_function_properties" in (question.get("keyboard_groups") or []), key
        delivered.add(question["source_anchor_id"])
    assert len(delivered) == 54
    for key in FIXED:
        assert _direct(client, key).get("fixed_original") is True, key
    for key in DRAWING:
        question = _direct(client, key)
        assert question.get("drawing_question") is True, key
        assert question.get("drawing_graded") is False, key
        assert "作圖不自動評分" in question.get("answer_instruction", ""), key
        assert all(part["key"] != "drawing" and not part["key"].endswith("_drawing")
                   for part in question["answer_contract"]["parts"]), key
        assert question["question_text"].strip().startswith("描繪"), key


def test_normal_skill_entry_starts_at_basic_stage(student):
    _app, client, _uid = student
    for skill in SKILLS:
        html = _page(client, skill)
        assert "isVerifiedElectiveA1U04Payload" in html
        question = _normal(client, skill)
        assert str(question.get("problem_type_id", "")).startswith("elective_a1_u04_"), (skill, question.get("problem_type_id"))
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
        "elective_a1_u04_assessment_%s" % key
        for key, pin in COVERAGE["sources"].items()
        if pin["stage"] == "assessment" and pin["skill_id"] == skill
    }
    assert assessment_types == expected_assessment, (skill, assessment_types, expected_assessment, trace)
    mastered = _mastery(app, uid)
    for item in assessment_types:
        assert mastered.get((skill, item)) == "MASTERED", (skill, item, mastered)
    Path(tempfile.gettempdir(), "elective-a1-u04-progress-%s.json" % skill).write_text(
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


def test_endpoint_extrema_intervals_and_drawing_features_on_student_path(student):
    _app, client, _uid = student
    question = _direct(client, "pr9")
    answer = _stored_answer(question)
    assert answer == {"local_max": "5,3,-1", "local_min": "1,-3,-2", "maximum": "5", "minimum": "-3"}
    assert _submit(client, question, {
        "local_max": "-1 或 3 或 5", "local_min": "-2, -3, 1", "maximum": "5", "minimum": "-3",
    })["correct"] is True
    question = _direct(client, "pr9")
    # Omitting the endpoint local extrema contradicts the textbook definition.
    assert _submit(client, question, {
        "local_max": "3,-1", "local_min": "1,-3", "maximum": "5", "minimum": "-3",
    })["correct"] is False

    question = _direct(client, "ex10")
    answer = _stored_answer(question)
    assert answer == {"maximum": "20", "minimum": "-16"}
    assert _submit(client, question, answer)["correct"] is True

    question = _direct(client, "ex12")
    assert _stored_answer(question) == {"local_max": "沒有", "local_min": "-25"}
    assert _submit(client, question, {"local_max": "沒有", "local_min": "-25"})["correct"] is True
    question = _direct(client, "ex12")
    assert _submit(client, question, {"local_max": "2", "local_min": "-25"})["correct"] is False

    question = _direct(client, "ex6")
    answer = _stored_answer(question)
    equivalent = dict(answer)
    equivalent["increasing"] = r"(-\infty,-1) \cup (1,\infty)"
    equivalent["decreasing"] = "(-1,1)"
    assert _submit(client, question, equivalent)["correct"] is True
    question = _direct(client, "ex6")
    wrong = dict(answer, inflection="(0,3)")
    assert _submit(client, question, wrong)["correct"] is False

    question = _direct(client, "ex4")
    assert _submit(client, question, {
        "concave_up": r"(1,\infty) 與 (-\infty,-1)",
        "concave_down": "(-1,1)",
        "inflection": "(1,0);(-1,0)",
    })["correct"] is True

    question = _direct(client, "basic10")
    answer = _stored_answer(question)
    equivalent = dict(answer, relation="2*x^2 + 2*y^2 = 1800", range="(0,30)")
    assert _submit(client, question, equivalent)["correct"] is True

    question = _direct(client, "adv16")
    assert len(question.get("figure_media") or []) == 2
    assert _stored_answer(question)["a"] == "4"
    assert _stored_answer(question)["b"] == "1"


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
        assert str(question["problem_type_id"]).startswith("elective_a1_u04_assessment_")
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

    skill = "gh_FunctionIncreaseAndDecrease"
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
    for key in ("ex1", "ex3", "ex4", "ex6", "pr9", "ex10", "ex12", "ex14", "basic4", "basic10", "adv13", "adv16"):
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
    ("ex3", "凹口向上的區間：(0,\\infty)\n凹口向下的區間：(-\\infty,0)", {"concave_up": "(0,\\infty)", "concave_down": "(-\\infty,0)"}),
    ("ex4", "凹口向上的區間：(-\\infty,-1) \\cup (1,\\infty)\n凹口向下的區間：(-1,1)\n反曲點：(-1,0);(1,0)", {"inflection": "(-1,0);(1,0)"}),
    ("ex5", "a：-6\nb：7", {"a": "-6", "b": "7"}),
    ("ex6", "極大點：(-1,4)\n極小點：(1,0)\n反曲點：(0,2)\n嚴格遞增區間：(-\\infty,-1] \\cup [1,\\infty)\n嚴格遞減區間：[-1,1]\n凹口向上區間：(0,\\infty)\n凹口向下區間：(-\\infty,0)", {"local_max_points": "(-1,4)"}),
    ("pr9", "極大值：5,3,-1\n極小值：1,-3,-2\n最大值：5\n最小值：-3", {"local_max": "5,3,-1"}),
    ("ex13", "f(x)=x^3-3x^2+2", {"function": "x^3-3x^2+2"}),
    ("basic10", "(1) x與y的關係式：x^2+y^2=900\n(2) x的範圍：0<x<30\n(3) f(x)：f(x)=kx(900-x^2)\n(4) x：10\\sqrt{3}\n(4) y：10\\sqrt{6}", {"relation": "x^2+y^2=900"}),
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
    from agent_domains_candidate.elective_a1_u04_function_properties.checkers import grade_details

    verdict, details = grade_details(question, mapped)
    assert verdict is True, (key, mapped, details)
    assert set(expected) <= set(mapped)


def test_keyboard_first_page_contains_interval_symbols():
    source = (ROOT / "static/js/mathlive_input.js").read_text(encoding="utf-8")
    start = source.index("elective_a1_u04_function_properties: [")
    block = source[start:source.index("],", start)]
    for symbol in (r"\u221a", "分數", "∞", "∪", "'<'", "'>'", "≤", "≥", "或", "沒有", "'x'", "'y'", "'['", "']'", "'='"):
        assert symbol in block, symbol
    assert "groups.includes('elective_a1_u04_function_properties')" in source


def test_twenty_seeds_distinctness_is_recorded_and_fixed_sources_keep_original():
    binding = ReviewedBinding()
    counts = {}
    for key in COVERAGE["sources"]:
        stems = {re.sub(r"\s+", "", binding.build_local(key, seed)["question_text"]) for seed in range(20)}
        counts[key] = len(stems)
        if key in FIXED:
            assert len(stems) == 1, key
            assert binding.build_local(key, 3)["fixed_original"] is True
    Path(tempfile.gettempdir(), "elective-a1-u04-distinct-stems.json").write_text(
        json.dumps(counts, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    assert all(count >= 1 for count in counts.values())
    for key, count in counts.items():
        if key not in FIXED:
            assert count == 20, (key, count)


def test_production_database_has_released_unit_4():
    connection = sqlite3.connect("file:%s?mode=ro" % PRODUCTION_DB.as_posix(), uri=True)
    try:
        rows = connection.execute(
            "select id, notes from textbook_examples where source_curriculum='general' "
            "and source_volume=? and source_chapter=?",
            (CHAPTER["volume"], CHAPTER["chapter"]),
        ).fetchall()
        old = connection.execute("select count(*) from textbook_examples where id between 2972 and 2999").fetchone()[0]
        integrity = connection.execute("pragma integrity_check").fetchone()[0]
    finally:
        connection.close()
    if len(rows) == 28:
        pytest.skip("U4 has not yet been replaced in the production database")
    assert integrity == "ok"
    assert len(rows) == 54
    assert old == 0
    formal = {(json.loads(notes or "{}").get("question_anchor") or {}).get("anchor_id"): row_id for row_id, notes in rows}
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert set(row["anchor_id"] for row in snapshot["rows"]) == set(formal)


def test_released_bundle_records_delegated_authorization():
    path = ROOT / "reports/elective_a1_u04_release/u04/promotion_bundle.json"
    if not path.exists():
        pytest.skip("U4 release bundle is not recorded yet")
    bundle = json.loads(path.read_text(encoding="utf-8"))
    assert bundle["review"]["status"] == "human_approved"
    assert bundle["review"]["approved_by"] == "admin"
    assert bundle["review"]["approved_revision"] == bundle["proposal_revision"]
    assert bundle["review"]["approval_message_id"] == "Sentinel_164be7b70f048191b4870154dce5d3f5"
    assert bundle["review"]["authorization_kind"] == "delegated_release_judgment"
