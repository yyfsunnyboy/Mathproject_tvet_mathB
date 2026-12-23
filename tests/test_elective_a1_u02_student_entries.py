"""Isolated student entries for elective mathematics A upper unit 2."""
from base64 import b64decode, b64encode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sqlite3
import tempfile

import pytest

from agent_domains_candidate.elective_a1_u02_function_limits.binding import ReviewedBinding

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DB = ROOT / "instance/kumon_math.db"
PRODUCTION_DB = Path("C:/Projects/Mathproject_tvet_mathB/instance/kumon_math.db")
SNAPSHOT = ROOT / "core/domain/promoted/elective_a1_u02_function_limits/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_elective_a1_u02_candidate_coverage.json").read_text(encoding="utf-8"))
PRIVATE = {
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "chapter_reference_solution",
    "generation_details", "reference_image",
}
CHAPTER = {"volume": "選修數學甲(上)", "chapter": "單元2 函數與函數的極限"}
NAV = {"nav_volume": CHAPTER["volume"], "nav_chapter": CHAPTER["chapter"]}
SKILLS = tuple(COVERAGE["skills"])
FIGURES = {
    "basic2": "37975f32ef238ec6c7a259c48e4f688a66a2e728dc21646386cd3934e21a0fcc",
    "basic6": "267f5ec67f4ebec720e44f3eb59a51bd99181d4eb5ec3701106795ff4f653bec",
}
SOLUTION_FIGURES = {
    "ex1": "15dbf4cb5ad115c3bd13d3a41130a2d73aa2d0751c14f0294e4e9374804925d2",
    "ex2": "00af1413f7715def8903d2950963d391cb7f50340fd581a66a34541af8204f59",
    "ex6": "582a43a7ef30d56e03b54266ee17a134bf8c0214872b20f9569d49e92eed0ccc",
    "ex7": "662c4015f42877142a608523b8633b21fcd0b4f5b4fc503f5933e644fe19110e",
    "ex8": "1130a8d1a89b741d964e9fe73149da199aaaa9fa3809a386174bcf0195c5485c",
    "ex9": "605c9ae8c378d27377833d783783b1aa5065aaf169d62bb0a65c36fe09dae94d",
    "ex15": "3ca4f3f2b8a0f03d796f77fc6912d12fdea1faea2124308ffe8de4688f9bff95",
    "ex16": "5adf2859311062acd0e83d066af755fb9b769e2e5a181a5eecd83018145e42aa",
}
UNGRADED = {"pr2", "ex17", "pr18", "basic12"}
FIXED = {"ex1", "pr1", "ex2", "pr2", "ex6", "pr7", "ex17", "pr18", "basic12", "basic2", "basic6"}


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
        pytest.skip("isolated U2 database unavailable")
    from app import create_app
    from config import Config
    from models import User, db
    from werkzeug.security import generate_password_hash

    directory = Path(tempfile.gettempdir()) / f"elective-a1-u02-{tmp_path.name}"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "elective-a1-u02-candidate-runtime.sqlite"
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
        ELECTIVE_A1_U02_ISOLATED_CANDIDATE=True,
        ELECTIVE_A1_U02_ISOLATED_DB=str(path),
        ELECTIVE_A1_U02_ISOLATED_SNAPSHOT=str(SNAPSHOT),
        ELECTIVE_A1_U02_ISOLATED_SNAPSHOT_SHA256=COVERAGE["stage1_snapshot"]["sha256"],
    )
    try:
        with app.app_context():
            assert Path(db.engine.url.database).resolve() == path.resolve()
            user = User(
                username=f"elective-a1-u02-student-{tmp_path.name}", role="student",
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
        operation = f"elective_a1_u02_assessment_{key}"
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
    from core.elective_a1_u02_candidate_runtime import catalog

    with app.app_context():
        profile = catalog()
        assert profile is not None
        assert len(profile["worksheet"]) == 20
    app.config["ELECTIVE_A1_U02_ISOLATED_CANDIDATE"] = False
    with app.app_context():
        assert catalog() is None
    assert COVERAGE["human_review"] == "not_approved"
    assert COVERAGE["runtime_enabled"] is False


def test_direct_sources_deliver_all_55_with_anchors_figures_and_hidden_answers(student):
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
        assert len(question.get("tutor_hints") or []) == 3, key
        assert len(question.get("handwriting_hints") or []) == 3, key
        if key in FIGURES:
            media = question.get("figure_media") or []
            assert len(media) == 1, key
            assert sha256(b64decode(media[0]["url"].split(",", 1)[1])).hexdigest() == FIGURES[key]
        if key in UNGRADED:
            assert question.get("check_mode") == "ungraded_self_study", key
            assert question.get("graded") is False, key
        delivered.add(question["source_anchor_id"])
    assert len(delivered) == 55
    for key in FIXED:
        assert _direct(client, key).get("fixed_original") is True, key


def test_normal_skill_entry_starts_at_basic_stage(student):
    _app, client, _uid = student
    for skill in SKILLS:
        html = _page(client, skill)
        assert skill in html or "practice" in html
        question = _normal(client, skill)
        assert str(question.get("problem_type_id", "")).startswith("elective_a1_u02_"), (skill, question.get("problem_type_id"))
        assert question.get("practice_stage") == "basic", (skill, question.get("practice_stage"))
        assert PRIVATE.isdisjoint(_keys(question))
        parts = question["answer_contract"]["parts"]
        if any(not part.get("choices") for part in parts):
            assert (question.get("keyboard_groups") or [None])[0] == "elective_a1_u02_function"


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
    for _step in range(120):
        question = _normal(client, skill)
        stage = question.get("practice_stage")
        problem_type = str(question.get("problem_type_id"))
        key = _anchor_key(question)
        if key in UNGRADED:
            result = _submit(client, question, {})
            assert result.get("correct") is None, (skill, key, result)
            assert result.get("graded") is False, (skill, key, result)
            stages.append(stage)
            if stage == "assessment":
                assessment_types.add(problem_type)
            trace.append({"stage": stage, "type": problem_type, "source": key, "ungraded": True, "progress": _progress(result)})
            continue
        answer = _stored_answer(question)
        wrong = _submit(client, question, _wrong(answer))
        assert wrong["correct"] is False, (skill, problem_type, key, wrong)
        result = _submit(client, question, answer)
        assert result["correct"] is True, (skill, problem_type, key, result)
        stages.append(stage)
        if stage == "assessment":
            assessment_types.add(problem_type)
        trace.append({
            "stage": stage,
            "type": problem_type,
            "source": key,
            "uid": question.get("question_uid"),
            "progress": _progress(result),
        })
        if result.get("skill_completed") is True:
            break
        expected_count = sum(
            pin["stage"] == "assessment" and pin["skill_id"] == skill and not pin["ungraded_self_study"]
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
    if COVERAGE["skills"][skill]["advanced"] and skill != "gh_ContinuousFunctions":
        expected_order.append("advanced")
    expected_order.append("assessment")
    assert order == expected_order, (skill, order, trace)
    expected_assessment = {
        f"elective_a1_u02_assessment_{key}"
        for key, pin in COVERAGE["sources"].items()
        if pin["stage"] == "assessment" and pin["skill_id"] == skill and not pin["ungraded_self_study"]
    }
    assert assessment_types == expected_assessment, (skill, assessment_types, expected_assessment, trace)
    mastered = _mastery(app, uid)
    for item in assessment_types:
        if item == "elective_a1_u02_assessment_basic12":
            assert mastered.get((skill, item)) != "MASTERED", (skill, item, mastered)
            continue
        assert mastered.get((skill, item)) == "MASTERED", (skill, item, mastered)
    Path(tempfile.gettempdir(), f"elective-a1-u02-progress-{skill}.json").write_text(
        json.dumps(trace, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )


def test_all_sources_grade_correct_wrong_missing_and_ungraded(student):
    _app, client, _uid = student
    for key in COVERAGE["sources"]:
        question = _direct(client, key)
        if key in UNGRADED:
            result = _submit(client, question, {})
            assert result.get("correct") is None, (key, result)
            assert result.get("graded") is False, (key, result)
            assert "下一題" in str(result.get("result")), (key, result)
            continue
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


def test_equivalent_sets_intervals_absolute_values_existence_and_choices(student):
    _app, client, _uid = student
    question = _direct(client, "ex1")
    assert _submit(client, question, {"domain": r"x\ne 0", "range": "{-1,1}"})["correct"] is True
    question = _direct(client, "ex1")
    assert _submit(client, question, {"domain": r"\mathbb{R}", "range": "{-1,1}"})["correct"] is False

    question = _direct(client, "pr1")
    assert _submit(client, question, {"domain": "ℝ", "range": r"x\ge 0"})["correct"] is True
    question = _direct(client, "pr1")
    assert _submit(client, question, {"domain": "R", "range": r"(0,\infty)"})["correct"] is False

    question = _direct(client, "ex2")
    assert _submit(client, question, {"domain": r"(-\infty,\infty)", "range": "ℤ"})["correct"] is True

    question = _direct(client, "ex4")
    answer = _stored_answer(question)
    equivalent = dict(answer)
    equivalent["p1_domain"] = r"0\le x\le 1"
    equivalent["p4_domain"] = r"0\le x<1"
    equivalent["p3_expr"] = r"\sqrt{x(1-x)}"
    assert _submit(client, question, equivalent)["correct"] is True

    question = _direct(client, "pr5")
    answer = _stored_answer(question)
    answer["p2_domain"] = r"\mathbb{R}\setminus\{2\}"
    assert _submit(client, question, answer)["correct"] is True

    question = _direct(client, "ex6")
    assert _submit(client, question, {"exists": "有", "inverse": "2-2x"})["correct"] is True
    question = _direct(client, "ex6")
    assert _submit(client, question, {"exists": "有", "inverse": "-2x+3"})["correct"] is False

    question = _direct(client, "ex9")
    assert _submit(client, question, {"right": "1", "left": "-1", "exists": "極限不存在"})["correct"] is True
    question = _direct(client, "ex9")
    assert _submit(client, question, {"right": "1", "left": "-1", "exists": "存在"})["correct"] is False

    question = _direct(client, "basic8")
    answer = _stored_answer(question)
    assert answer["p2"] == "不存在"
    assert _submit(client, question, answer)["correct"] is True

    question = _direct(client, "adv16")
    assert _submit(client, question, {"p1": "0", "p2": "3"})["correct"] is True
    question = _direct(client, "adv16")
    assert _submit(client, question, {"p1": "0", "p2": "-3"})["correct"] is False

    question = _direct(client, "adv13")
    assert _submit(client, question, {"choice": ["5", "3", "1"]})["correct"] is True
    question = _direct(client, "adv13")
    assert _submit(client, question, {"choice": ["1", "3"]})["correct"] is False

    question = _direct(client, "tf1")
    assert _submit(client, question, {"choice": "X"})["correct"] is True


def test_chapter_order_ungraded_proof_mastery_and_regeneration(student):
    app, client, uid = student
    expected = [slot["example"] for slot in COVERAGE["worksheet"]]
    before = {}
    for position in range(1, 21):
        response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position})
        assert response.status_code == 200
        question = _chapter_question(response)
        before[position] = question
        assert question["textbook_example_id"] == expected[position - 1]
        assert str(question["problem_type_id"]).startswith("elective_a1_u02_assessment_")
        assert PRIVATE.isdisjoint(_keys(question))
    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 5}))
    answer = _stored_answer(question)
    assert _submit(client, question, answer)["correct"] is True

    proof = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 16}))
    assert _anchor_key(proof) == "basic12"
    proof_result = _submit(client, proof, {})
    assert proof_result.get("graded") is False
    assert proof_result.get("correct") is None
    assert proof_result.get("reference_solution")
    assert _mastery(app, uid) == {}

    renewed = client.post(
        "/chapter-self-practice",
        query_string={**CHAPTER, "item": 11},
        data={"action": "regenerate"},
    )
    assert renewed.status_code in {200, 302, 303}
    after = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        for position in range(1, 21)
    }
    for position in range(1, 21):
        assert after[position]["textbook_example_id"] == before[position]["textbook_example_id"]
        if position != 11:
            assert after[position]["question_text"] == before[position]["question_text"], position
    assert after[11]["question_text"] != before[11]["question_text"]
    assert _mastery(app, uid) == {}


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

    for position in range(1, 21):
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
            if len(value) >= 2 and value not in {"不存在", "存在", "相等", "不相等"}:
                assert all(f"= {value}" not in reply and f"={value}" not in reply for reply in replies), (key, value, replies)

    skill = "gh_FunctionLimits"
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


def test_simulated_handwriting_recognition_grades_multipart_and_missing(student, monkeypatch):
    """Recognition text is simulated; this checks mapping and grading after recognition."""
    _app, client, _uid = student
    from core.routes import adaptive_api

    image = _ink_image()
    for key in ("ex1", "ex4", "ex6", "ex8", "ex9", "pr10", "ex14", "pr15", "basic1", "basic3", "adv14"):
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


@pytest.mark.parametrize("key,recognized", [
    ("ex1", r"定義域：x\ne 0" "\n" r"值域：\{1,-1\}"),
    ("ex9", "右極限：1\n左極限：-1\n是否存在：不存在"),
    ("ex14", "a=5\nb=-6"),
    ("pr10", "(1) 2\n(2) 1\n(3) 不存在"),
    ("basic1", "(1) 定義域：R\n值域：[-1,1]\n(2) 定義域：R\n值域：[3,∞)\n(3) 定義域：[-3,3]\n值域：[0,3]"),
    ("ex6", "反函數存在：有\n反函數：-2x+2"),
])
def test_handwriting_text_with_labels_maps_to_fields(student, key, recognized):
    _app, _client, _uid = student
    from core.handwriting_ai_check import normalize_multi_part_handwriting_answer

    from core.handwriting_ai_check import HandwritingCheckContext

    question = _stored(_direct(_client, key))
    context = HandwritingCheckContext(
        question_uid=str(question.get("question_uid") or ""),
        skill_id=str(question.get("skill_id") or ""),
        question_text=str(question.get("question_text") or ""),
        problem_type_id=str(question.get("problem_type_id") or ""),
        answer_contract=question.get("answer_contract"),
        checker=str(question.get("checker_key") or ""),
    )
    mapped = normalize_multi_part_handwriting_answer(recognized, context)
    expected = _answer(question)
    assert isinstance(mapped, dict), (key, mapped)
    for field, value in expected.items():
        assert field in mapped, (key, field, mapped)


def test_keyboard_first_page_contains_function_symbols():
    source = (ROOT / "static/js/mathlive_input.js").read_text(encoding="utf-8")
    start = source.index("elective_a1_u02_function: [")
    block = source[start:source.index("],", start)]
    for symbol in (r"\u221a", "| |", "∞", "ℝ", "ℤ", "∈", "≠", "≤", "≥", "∪", "∘", "分數", "'x'"):
        assert symbol in block, symbol
    assert "elective_a1_u02_function" in source


def test_twenty_seeds_distinctness_is_recorded_and_fixed_sources_keep_original():
    binding = ReviewedBinding()
    counts = {}
    for key in COVERAGE["sources"]:
        stems = {re.sub(r"\s+", "", binding.build_local(key, seed)["question_text"]) for seed in range(20)}
        counts[key] = len(stems)
        if key in FIXED:
            assert len(stems) == 1, key
            assert binding.build_local(key, 3)["fixed_original"] is True
    Path(tempfile.gettempdir(), "elective-a1-u02-distinct-stems.json").write_text(
        json.dumps(counts, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    assert all(count >= 1 for count in counts.values())


def test_production_database_has_released_unit_2():
    connection = sqlite3.connect(f"file:{PRODUCTION_DB.as_posix()}?mode=ro", uri=True)
    try:
        rows = connection.execute(
            "select id, notes from textbook_examples where source_curriculum='general' "
            "and source_volume=? and source_chapter=?",
            (CHAPTER["volume"], CHAPTER["chapter"]),
        ).fetchall()
        old = connection.execute("select count(*) from textbook_examples where id between 2877 and 2926").fetchone()[0]
        integrity = connection.execute("pragma integrity_check").fetchone()[0]
    finally:
        connection.close()
    assert integrity == "ok"
    assert len(rows) == 55
    assert old == 0
    formal = {(json.loads(notes or "{}").get("question_anchor") or {}).get("anchor_id"): row_id for row_id, notes in rows}
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert {row["anchor_id"]: row["id"] for row in snapshot["rows"]} == formal
    bundle = json.loads((ROOT / "reports/elective_a1_u01_u02_release/u02/promotion_bundle.json").read_text(encoding="utf-8"))
    assert bundle["review"]["status"] == "human_approved"
    assert bundle["review"]["approved_by"] == "admin"
    assert bundle["review"]["approved_revision"] == bundle["proposal_revision"]
    assert bundle["review"]["approved_candidate_bundle_sha256"] == (
        "8e1960561baa6f4fc4e6cbdd09679783afaa5bb24581f3a3b341e83a1f03cf22"
    )

def test_external_qa_self_study_proofs_not_required(student):
    app, client, uid = student
    with app.test_request_context("/"):
        from core.elective_a1_u02_candidate_runtime import staged, self_study_sources
        routes, _ = staged("gh_ContinuousFunctions")
        assert "elective_a1_u02_intermediate_value_proof" not in routes
        assert "elective_a1_u02_assessment_basic12" not in routes
        assert {key for _,key in self_study_sources("gh_ContinuousFunctions")} == {"ex17","pr18","basic12"}
    with app.test_request_context("/"):
        from core.practice_type_mastery import get_skill_type_progress
        progress = get_skill_type_progress(uid, "gh_ContinuousFunctions")
        assert progress["total_types"] == 3
        stages = {stage["id"]: stage for stage in progress["stages"]}
        assert stages["basic"]["total"] == 1
        assert stages["advanced"]["total"] == 0
        assert stages["assessment"]["total"] == 2
    html = _page(client,"gh_ContinuousFunctions")
    assert "src_2102216" in html and "src_2102218" in html
