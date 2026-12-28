"""Isolated student entries for elective mathematics A upper unit 1."""
from elective_reference_test_helpers import reference_material
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
import tempfile

import pytest

from agent_domains_candidate.elective_a1_u01_sequence_limits.binding import ReviewedBinding

ROOT = Path(__file__).resolve().parents[1]
PRODUCTION_DB = ROOT / "instance/kumon_math.db"
SNAPSHOT = ROOT / "core/domain/promoted/elective_a1_u01_sequence_limits/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_elective_a1_u01_candidate_coverage.json").read_text(encoding="utf-8"))
PRIVATE = {
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "chapter_reference_solution",
    "generation_details", "reference_image",
}
CHAPTER = {"volume": "選修數學甲(上)", "chapter": "單元1 數列的極限與無窮等比級數"}
NAV = {"nav_volume": CHAPTER["volume"], "nav_chapter": CHAPTER["chapter"]}
SKILLS = tuple(COVERAGE["skills"])
FIGURES = {
    2102145: "84de19e493a9082129616b2334c01170bf8dcf4504d2ae07da036f535cb9d551",
    2102152: "555c6b28adf688f32696854ea6eea091738bb8e1355d4eedde809b28730daad3",
    2102146: "c462ccd6465f1bf616d845deb282e12d523f5053f319f151b4fe82a9af0800ed",
    2102153: "4ca322c4c6bda1ab11937799f5b0533bb8cd0cc130871dbc7f32a6e1e22b948b",
    2102157: "b22f03c433bb76df7a54092e391ae78340059f9058f348c1316c734a814a6bcc",
}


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


def _trusted(key, seed=0, operation=None):
    return ReviewedBinding().build_local(key, seed, operation=operation)


def _answer(question):
    return {part["key"]: part["answer"] for part in question["answer_contract"]["parts"]}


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
    if not PRODUCTION_DB.exists():
        pytest.skip("production database unavailable for read-only isolated copy")
    from app import create_app
    from config import Config
    from models import User, db
    from werkzeug.security import generate_password_hash

    directory = Path(tempfile.gettempdir()) / f"elective-a1-u01-{tmp_path.name}"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "elective-a1-u01-candidate-runtime.sqlite"
    if path.exists():
        path.unlink()
    source = sqlite3.connect(f"file:{PRODUCTION_DB.as_posix()}?mode=ro", uri=True)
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
        ELECTIVE_A1_U01_ISOLATED_CANDIDATE=True,
        ELECTIVE_A1_U01_ISOLATED_DB=str(path),
        ELECTIVE_A1_U01_ISOLATED_SNAPSHOT=str(SNAPSHOT),
        ELECTIVE_A1_U01_ISOLATED_SNAPSHOT_SHA256=COVERAGE["stage1_snapshot"]["sha256"],
    )
    try:
        with app.app_context():
            assert Path(db.engine.url.database).resolve() == path.resolve()
            user = User(
                username=f"elective-a1-u01-student-{tmp_path.name}", role="student",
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
        operation = f"elective_a1_u01_assessment_{key}"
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


def test_isolated_candidate_catalog_and_disabled_default(student):
    app, _client, _uid = student
    from core.elective_a1_u01_candidate_runtime import catalog

    with app.app_context():
        profile = catalog()
        assert profile is not None
        assert len(profile["worksheet"]) == 15
    app.config["ELECTIVE_A1_U01_ISOLATED_CANDIDATE"] = False
    with app.app_context():
        assert catalog() is None
    assert COVERAGE["human_review"] == "not_approved"
    assert COVERAGE["runtime_enabled"] is False


def test_direct_sources_deliver_all_45_with_figures_keyboard_and_hidden_answers(student):
    _app, client, _uid = student
    delivered = set()
    for key, pin in COVERAGE["sources"].items():
        question = _direct(client, key)
        assert question["textbook_example_id"] == pin["id"], key
        assert question["source_kind"] == "gencode_isolated_candidate", key
        assert PRIVATE.isdisjoint(_keys(question)), (key, PRIVATE.intersection(_keys(question)))
        for part in question["answer_contract"]["parts"]:
            assert "answer" not in part, (key, part)
        assert len(question.get("tutor_hints") or []) == 3, key
        assert len(question.get("handwriting_hints") or []) == 3, key
        assert question.get("handwriting_allowed") is True
        sid = pin["id"]
        if sid in FIGURES:
            media = question.get("figure_media") or []
            assert len(media) == 1, key
            assert sha256(b64decode(media[0]["url"].split(",", 1)[1])).hexdigest() == FIGURES[sid]
            assert question["visual_spec"]["usage"] == "practice_scratchpad_background"
            assert question["visual_spec"]["handwriting_allowed"] is True
        delivered.add(sid)
    assert len(delivered) == 45
    fixed = _direct(client, "ex10")
    assert fixed.get("fixed_original") is True
    assert fixed.get("variation_available") is False
    for key in ("pr13", "ex11", "pr14", "basic7"):
        question = _direct(client, key, seed=1)
        assert question.get("fixed_original") is not True, key


def test_normal_skill_entry_starts_at_basic_stage(student):
    _app, client, _uid = student
    for skill in SKILLS:
        html = _page(client, skill)
        assert "elective_a1_u01_limit" in (ROOT / "static/js/mathlive_input.js").read_text(encoding="utf-8")
        assert skill in html or "practice" in html
        question = _normal(client, skill)
        assert str(question.get("problem_type_id", "")).startswith("elective_a1_u01_"), (skill, question.get("problem_type_id"))
        assert question.get("practice_stage") == "basic", (skill, question.get("practice_stage"))
        assert PRIVATE.isdisjoint(_keys(question))
        parts = question["answer_contract"]["parts"]
        if any(not part.get("choices") for part in parts):
            assert (question.get("keyboard_groups") or [None])[0] == "elective_a1_u01_limit"


def _stored_answer(question):
    return _answer(_stored(question))


def _wrong(answer):
    wrong = {}
    for key, value in answer.items():
        text = str(value)
        if text in {"收斂", "發散"}:
            wrong[key] = "發散" if text == "收斂" else "收斂"
        elif text in {"○", "×"}:
            wrong[key] = "×" if text == "○" else "○"
        elif text == "不存在":
            wrong[key] = "0"
        elif re.fullmatch(r"[1-4](,[1-4])*", text):
            wrong[key] = "4" if text != "4" else "1"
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


@pytest.mark.parametrize("skill", SKILLS)
def test_normal_path_progresses_through_basic_advanced_and_assessment(student, skill):
    app, client, uid = student
    stages = []
    assessment_types = set()
    trace = []
    for _step in range(80):
        question = _normal(client, skill)
        stage = question.get("practice_stage")
        problem_type = str(question.get("problem_type_id"))
        answer = _stored_answer(question)
        wrong = _submit(client, question, _wrong(answer))
        assert wrong["correct"] is False, (skill, problem_type, wrong)
        result = _submit(client, question, answer)
        assert result["correct"] is True, (skill, problem_type, result)
        stages.append(stage)
        if stage == "assessment":
            assessment_types.add(problem_type)
        trace.append({
            "stage": stage,
            "type": problem_type,
            "source": question.get("textbook_example_id"),
            "uid": question.get("question_uid"),
            "progress": _progress(result),
        })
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
        f"elective_a1_u01_assessment_{key}"
        for key, pin in COVERAGE["sources"].items()
        if pin["stage"] == "assessment" and pin["skill_id"] == skill
    }
    assert assessment_types == expected_assessment, (skill, assessment_types, expected_assessment, trace)
    mastered = _mastery(app, uid)
    for item in assessment_types:
        assert mastered.get((skill, item)) == "MASTERED", (skill, item, mastered)
    Path(tempfile.gettempdir(), f"elective-a1-u01-progress-{skill}.json").write_text(
        json.dumps(trace, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )


def test_all_sources_grade_correct_wrong_and_missing_fields(student):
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


def test_equivalent_answers_two_solutions_and_choices(student):
    _app, client, _uid = student
    question = _direct(client, "ex9")
    assert _submit(client, question, {"p1": "4/9", "p2": "239/990"})["correct"] is True

    question = _direct(client, "ex10")
    answer = _stored_answer(question)
    equivalent = dict(answer)
    equivalent["sum"] = r"2(\sqrt{6}+\sqrt{3})"
    assert _submit(client, question, equivalent)["correct"] is True

    question = _direct(client, "basic6")
    assert _submit(client, question, {"solution_1": "6", "solution_2": "3"})["correct"] is True
    question = _direct(client, "basic6")
    assert _submit(client, question, {"solution_1": "3", "solution_2": "3"})["correct"] is False
    question = _direct(client, "basic6")
    missing = _submit(client, question, {"solution_1": "3", "solution_2": ""})
    assert missing["correct"] is False
    assert "沒有填寫" in str(missing.get("result"))

    question = _direct(client, "pr2")
    assert _submit(client, question, {"choices": ["3", "1", "2"]})["correct"] is True
    question = _direct(client, "pr2")
    assert _submit(client, question, {"choices": ["1", "2"]})["correct"] is False
    question = _direct(client, "pr2")
    assert _submit(client, question, {"choices": ["1", "2", "3", "4"]})["correct"] is False

    question = _direct(client, "ex2")
    answer = _stored_answer(question)
    missing = dict(answer)
    missing["p2_status"] = ""
    result = _submit(client, question, missing)
    assert result["correct"] is False
    assert "沒有填寫" in str(result.get("result"))

    question = _direct(client, "ex8")
    answer = _stored_answer(question)
    assert answer["p2_limit"] == "不存在"
    assert _submit(client, question, answer)["correct"] is True


def test_chapter_order_mastery_and_regeneration(student):
    app, client, uid = student
    expected = [
        2102127, 2102128, 2102154, 2102129, 2102138, 2102139, 2102140, 2102155,
        2102156, 2102157, 2102158, 2102141, 2102159, 2102160, 2102166,
    ]
    before = {}
    for position in range(1, 16):
        response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position})
        assert response.status_code == 200
        question = _chapter_question(response)
        before[position] = question
        assert question["textbook_example_id"] == expected[position - 1]
        assert str(question["problem_type_id"]).startswith("elective_a1_u01_assessment_")
        assert PRIVATE.isdisjoint(_keys(question))
    question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": 4}))
    answer = _stored_answer(question)
    assert _submit(client, question, answer)["correct"] is True
    assert _mastery(app, uid) == {}

    renewed = client.post(
        "/chapter-self-practice",
        query_string={**CHAPTER, "item": 4},
        data={"action": "regenerate"},
    )
    assert renewed.status_code in {200, 302, 303}
    after = {
        position: _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        for position in range(1, 16)
    }
    for position in range(1, 16):
        assert after[position]["textbook_example_id"] == before[position]["textbook_example_id"]
        if position != 4:
            assert after[position]["question_text"] == before[position]["question_text"], position
    assert after[4]["question_text"] != before[4]["question_text"]
    assert _mastery(app, uid) == {}


def test_reference_solution_and_example_10_auxiliary_figure(student):
    _app, client, _uid = student
    for key in COVERAGE["sources"]:
        question = _direct(client, key)
        reference_material_result = reference_material(client, question, _ids, _stored)
        result = reference_material_result
        steps = result.get("reference_solution")
        assert isinstance(steps, list) and steps, key
        text = "\n".join(steps)
        assert "參考答案：" in text, key
        assert "先確認題目要求的是數列的極限" not in text, key
        assert "\t" not in text, key
        assert text.count("參考答案：") == 1, (key, text)
        expected_images = {
            "ex10": "88f0738edf2756a7fb360072a8d40fd29a1fc4da8f5abf6362b3c7310f396487",
            "ex1": "e993c93bac7af210f46104eecf7f9d8359bd8e6253f9a45a38f3db2418ca4614",
        }
        if key in expected_images:
            image = result.get("reference_image") or ""
            assert image.startswith("data:image/png;base64,")
            assert sha256(b64decode(image.split(",", 1)[1])).hexdigest() == expected_images[key]
        else:
            assert not result.get("reference_image"), key

    for key in COVERAGE["sources"]:
        for seed in range(1, 20):
            question = _direct(client, key, seed=seed)
            reference_material_result = reference_material(client, question, _ids, _stored)
            text = "\n".join(reference_material_result["reference_solution"])
            assert "參考答案：" in text and "\t" not in text, (key, seed)
            assert "解法提示：" not in text, (key, seed)
            if key == "ex1":
                assert not reference_material_result.get("reference_image"), (key, seed)

    for position in range(1, 16):
        question = _chapter_question(client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position}))
        reference_material_result = reference_material(client, question, _ids, _stored)
        text = "\n".join(reference_material_result["reference_solution"])
        assert text.count("參考答案：") == 1, (position, text)
        assert "解法提示：" not in text, position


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
        assert replies == ["下一步：" + hint for hint in question["tutor_hints"]], (key, replies)

    skill = "gh_SqueezeTheorem"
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
    from base64 import b64encode
    from io import BytesIO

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
    for key in ("ex1", "ex8", "pr8", "ex10", "pr14", "basic6", "basic7"):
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


def test_keyboard_first_page_contains_limit_symbols():
    source = (ROOT / "static/js/mathlive_input.js").read_text(encoding="utf-8")
    start = source.index("elective_a1_u01_limit: [")
    block = source[start:source.index("],", start)]
    for symbol in ("∞", "lim", "分數", "'n'", "'-'", "'^'", "'/'"):
        assert symbol in block, symbol
    assert "groups.includes('elective_a1_u01_limit')) return [all, []]" in source


def test_released_bundle_records_human_approval():
    bundle_path = ROOT / "reports/elective_a1_u01_u02_release/u01/promotion_bundle.json"
    assert bundle_path.is_file()
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    assert bundle["review"]["status"] == "human_approved"
    assert bundle["review"]["approved_by"] == "admin"
    assert bundle["review"]["approved_revision"] == bundle["proposal_revision"]
    assert bundle["review"]["approval_message_id"] == "Sentinel_be491b9aec208191a750027f119e8477"
    assert bundle["review"]["approved_candidate_bundle_sha256"] == (
        "9e52c976b8afa69ee9e5e157c048db246895ef05a8c5c7bb7695be00f261f4ec"
    )
    registry = json.loads((ROOT / "configs/gencode_promoted_capabilities.json").read_text(encoding="utf-8"))
    entry = registry["domains"]["general_high.elective_a1_sequence_limits"]
    assert entry["approved_by"] == "admin"
    assert entry["proposal_revision"] == bundle["proposal_revision"]
    package = bundle_path.parent / bundle["package_dir"]
    for relative, digest in bundle["files"].items():
        assert sha256((package / relative).read_bytes()).hexdigest() == digest, relative
        source = ROOT / "core/domain/promoted/elective_a1_u01_sequence_limits" / relative
        if "__pycache__" not in relative:
            assert source.read_bytes() == (package / relative).read_bytes(), relative


def test_twenty_seeds_are_distinct_except_fixed_example_10(student):
    binding = ReviewedBinding()
    for key in COVERAGE["sources"]:
        stems = {re.sub(r"\s+", "", binding.build_local(key, seed)["question_text"]) for seed in range(20)}
        if key == "ex10":
            assert len(stems) == 1
            assert binding.build_local(key, 3)["fixed_original"] is True
        else:
            assert len(stems) == 20, (key, len(stems))

def test_external_qa_tf3_variant_reference_not_stale(student):
    _, client, _ = student
    for seed in range(1,21):
        q = _direct(client,"tf3",seed)
        stored = _stored(q)
        solution = stored.get("reference_solution","")
        assert "公比為 -1 時" not in solution, (seed, solution)
        assert r"|r|<1" in solution, (seed, solution)
        assert "級數發散" in solution, (seed, solution)

def test_dashboard_scope_preserves_stages_before_visiting_practice(student):
    from urllib.parse import urlencode
    from core.practice_type_mastery import get_skill_type_progress
    from core.general_high_practice_policy import elective_a1_u01_request_scope
    app, client, uid = student
    skill = "gh_LimitOfInfiniteSequences"
    volume_query = urlencode({"volume": CHAPTER["volume"]})
    for path in ("/dashboard", "/api/dashboard/skill-card-mastery"):
        with app.test_request_context(path+"?"+volume_query):
            assert elective_a1_u01_request_scope() is True
            progress = get_skill_type_progress(uid, skill)
            assert [s["total"] for s in progress["stages"]] == [3,0,3]
    referrer = "http://localhost/dashboard?" + volume_query
    response = client.get("/api/dashboard/skill-card-mastery",
                          query_string={"skill_id": skill}, headers={"Referer":referrer})
    assert response.status_code == 200
    card = response.get_json()["mastery"][skill]
    assert card["pass_target"] == 6
    assert "0/3" in card["practice_stage_label"]
    with app.test_request_context("/get_next_question?"+volume_query):
        assert elective_a1_u01_request_scope() is False # no grading-scope relaxation
    with app.test_request_context("/dashboard?"+urlencode({**CHAPTER, "chapter":"other"})):
        assert elective_a1_u01_request_scope() is False

def test_area_series_rescan_uses_all_current_fields(student, monkeypatch):
    """Exercise the actual AI-check API with synthetic recognition, no model charge."""
    _app, client, _uid = student
    from core.routes import adaptive_api
    from core.domain.promoted.elective_a1_u01_sequence_limits.candidates.checkers import parse_expression
    question = _direct(client, "ex11", seed=5)
    answer = _stored_answer(question)
    area = int(parse_expression(answer["sum"])/2)
    expr = rf"\frac{{{area}}}{{2^{{n-1}}}}"
    image = _ink_image()
    def send(rec, steps):
        monkeypatch.setattr(adaptive_api,"_call_ai_handwriting_checker",lambda *_: {
            "mode":"final_answer_only", "confidence":0.98, "recognized_answer":rec,
            "recognized_steps":steps,"process_correct":True,
        })
        return client.post("/api/practice/ai-check-handwriting",json={
            "question_uid":question["question_uid"],"image_base64":image,"skill_id":question["skill_id"],
        }).get_json()
    # Model returns partial structured values, explicit a_n and S are in the current transcript.
    result=send({"a2":str(area/2),"a3":str(area/4)}, [rf"a_n={expr}",f"S={area}/(1-1/2)={area*2}"])
    assert result.get("final_answer_correct") is True, result
    # Conflicting OCR must not automatically penalize or reuse previous values.
    question = _direct(client, "ex11", seed=5)
    result=send({"a2":answer["a2"],"a3":answer["a3"],"an":expr,"sum":answer["sum"]},["S=999"])
    assert result.get("final_answer_correct") is None, result
    assert result.get("should_record_attempt") is False, result

def test_area_series_tutor_does_not_overrule_verified_final(student, monkeypatch):
    _app, client, _uid = student
    question = _direct(client, "ex11", seed=5)
    answer = _stored_answer(question)
    from core.routes import analysis
    monkeypatch.setattr(analysis,"_handwriting_structured_analysis",lambda *args,**kw: pytest.fail("verified final must not go through the probabilistic tutor"))
    with client.session_transaction() as state:
        state["chat_tutor_authoritative_result"]={"question_uid":question["question_uid"],"handwriting_submission_id":"series-area-test-current", "status":"correct"}
    reply=client.post("/analyze_handwriting",json={"question_uid":question["question_uid"],"handwriting_submission_id":"series-area-test-current",
        "image_base64":_ink_image(),"normalized_answer":answer,"recognized_steps":[],"skill_id":question["skill_id"]})
    assert reply.status_code==200,reply.get_json()
    result=reply.get_json()
    assert result["correct"] is True and result["handwriting_analysis"]["analysis_source"]=="verified_series_area_final_answers",result
