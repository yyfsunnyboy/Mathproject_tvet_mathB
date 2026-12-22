"""Isolated student entries for elective mathematics A upper unit 6."""
from base64 import b64decode, b64encode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sqlite3
import tempfile

import pytest

from agent_domains_candidate.elective_a1_u06_integral_applications.binding import ReviewedBinding

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DB = ROOT / "instance/kumon_math.db"
PRODUCTION_DB = Path("C:/Projects/Mathproject_tvet_mathB/instance/kumon_math.db")
SNAPSHOT = ROOT / "core/domain/promoted/elective_a1_u06_integral_applications/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_elective_a1_u06_candidate_coverage.json").read_text(encoding="utf-8"))
PRIVATE = {
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "chapter_reference_solution",
    "generation_details", "reference_image",
}
CHAPTER = {"volume": "選修數學甲(上)", "chapter": "單元6 積分的應用"}
NAV = {"nav_volume": CHAPTER["volume"], "nav_chapter": CHAPTER["chapter"]}
SKILLS = tuple(COVERAGE["skills"])
FIGURES = {key: pin["figure_sha256"] for key, pin in COVERAGE["sources"].items() if pin["figure_sha256"]}
SOLUTION_FIGURES = {}
UNGRADED = {"ex7","pr8"}
DRAWING = set()
FIXED = {key for key,pin in COVERAGE["sources"].items() if pin["fixed_original"]}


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
        pytest.skip("isolated U6 database unavailable")
    from app import create_app
    from config import Config
    from models import User, db
    from werkzeug.security import generate_password_hash

    directory = Path(tempfile.gettempdir()) / f"elective-a1-u06-{tmp_path.name}"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "elective-a1-u06-candidate-runtime.sqlite"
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
        ELECTIVE_A1_U06_ISOLATED_CANDIDATE=True,
        ELECTIVE_A1_U06_ISOLATED_DB=str(path),
        ELECTIVE_A1_U06_ISOLATED_SNAPSHOT=str(SNAPSHOT),
        ELECTIVE_A1_U06_ISOLATED_SNAPSHOT_SHA256=COVERAGE["stage1_snapshot"]["sha256"],
    )
    try:
        with app.app_context():
            assert Path(db.engine.url.database).resolve() == path.resolve()
            user = User(
                username=f"elective-a1-u06-student-{tmp_path.name}", role="student",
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
        operation = f"elective_a1_u06_assessment_{key}"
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
    return {key: "@@INVALID@@" for key in answer}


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
    from core.elective_a1_u06_candidate_runtime import catalog

    with app.app_context():
        profile = catalog()
        assert profile is not None
        assert len(profile["worksheet"]) == 17
    app.config["ELECTIVE_A1_U06_ISOLATED_CANDIDATE"] = False
    with app.app_context():
        assert catalog() is None
    assert COVERAGE["human_review"] == "not_approved"
    assert COVERAGE["runtime_enabled"] is False


def test_direct_sources_deliver_all_36_with_anchors_figures_and_hidden_answers(student):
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
        assert (question.get("graded") is False) == (key in UNGRADED), key
        if key in FIGURES:
            media = question.get("figure_media") or []
            assert len(media) == len(FIGURES[key]), key
            assert [sha256(b64decode(item["url"].split(",", 1)[1])).hexdigest() for item in media] == FIGURES[key]
        else:
            assert not question.get("figure_media"), key
        parts = question["answer_contract"]["parts"]
        if any(not part.get("choices") for part in parts):
            assert "elective_a1_u06_integral_applications" in (question.get("keyboard_groups") or []), key
        delivered.add(question["source_anchor_id"])
    assert len(delivered) == 36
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
        assert "isVerifiedElectiveA1U06Payload" in html
        question = _normal(client, skill)
        assert str(question.get("problem_type_id", "")).startswith("elective_a1_u06_"), (skill, question.get("problem_type_id"))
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
    expected_assessment_count = sum(pin["stage"] == "assessment" and pin["skill_id"] == skill for pin in COVERAGE["sources"].values())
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
        if not expected_assessment_count:
            expected_learning = set(COVERAGE["skills"][skill]["basic"]) | set(COVERAGE["skills"][skill]["advanced"])
            if all(_mastery(app, uid).get((skill, item)) == "MASTERED" for item in expected_learning):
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
    if expected_assessment_count:
        expected_order.append("assessment")
    assert order == expected_order, (skill, order, trace)
    expected_assessment = {
        "elective_a1_u06_assessment_%s" % key
        for key, pin in COVERAGE["sources"].items()
        if pin["stage"] == "assessment" and pin["skill_id"] == skill
    }
    assert assessment_types == expected_assessment, (skill, assessment_types, expected_assessment, trace)
    mastered = _mastery(app, uid)
    for item in assessment_types:
        assert mastered.get((skill, item)) == "MASTERED", (skill, item, mastered)
    Path(tempfile.gettempdir(), "elective-a1-u06-progress-%s.json" % skill).write_text(
        json.dumps(trace, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )


def test_all_sources_grade_correct_wrong_and_missing(student):
    _app, client, _uid = student
    for key in COVERAGE["sources"]:
        question = _direct(client, key)
        answer = _stored_answer(question)
        if key in UNGRADED:
            response=_submit(client,question,{},reference_only=True)
            assert response.get("graded") is False and response.get("reference_solution"), (key,response)
            continue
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


def test_chapter_order_denominator_and_regeneration(student):
    app, client, uid = student
    expected = [slot["example"] for slot in COVERAGE["worksheet"]]
    before = {}
    for position in range(1, 18):
        response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position})
        assert response.status_code == 200
        question = _chapter_question(response)
        before[position] = question
        assert question["textbook_example_id"] == expected[position - 1]
        assert str(question["problem_type_id"]).startswith("elective_a1_u06_assessment_")
        assert PRIVATE.isdisjoint(_keys(question))
    for position in range(1, 18):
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
        for position in range(1, 18)
    }
    for position in range(1, 18):
        assert after[position]["textbook_example_id"] == before[position]["textbook_example_id"]
        if position != 11:
            assert after[position]["question_text"] == before[position]["question_text"], position



def test_u06_reference_and_hints(student):
    app,client,uid=student
    for key in ("ex1","ex4","pr1","tf1","basic6","adv12","ex7","pr8"):
        q=_direct(client,key)
        result=_submit(client,q,{},reference_only=True)
        assert result.get("graded") is False
        assert result.get("reference_solution"),key
        assert _mastery(app,uid)=={}

def test_u06_keyboard_and_html_contract():
    js=(ROOT/"static/js/mathlive_input.js").read_text(encoding="utf-8")
    block=js.split("elective_a1_u06_integral_applications: [",1)[1].split("        ],",1)[0]
    for token in ("'t'","'a'","'b'","'x'","'k'","π","∛","分數","'^'","','","'='","'%'","' : '".replace(" ","")):
        assert token in block,token
    assert "groups.includes('elective_a1_u06_integral_applications')" in js
    assert r"namedKey('%', '\\%', '%')" in block and r"namedKey(':', '\\colon', ':')" in block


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

    skill = "gh_AreaBetweenCurves"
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
    for key in ("ex1", "ex2", "ex4", "pr4", "ex5", "pr5", "pr6", "ex6", "ex8", "basic4", "basic5", "adv8", "adv9", "adv10", "adv11", "adv12"):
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



@pytest.mark.parametrize("key", ["ex1","ex4","ex5","pr5","adv8","adv9","adv10","adv11","adv12"])
def test_handwriting_labels(student,key):
    from core.handwriting_ai_check import HandwritingCheckContext, normalize_multi_part_handwriting_answer
    from agent_domains_candidate.elective_a1_u06_integral_applications.checkers import grade_details
    _app,client,_uid=student
    question=_stored(_direct(client,key))
    recognized="\n".join(str(p["label"])+": "+str(p["answer"]) for p in question["answer_contract"]["parts"] if p.get("scored",True))
    ctx=HandwritingCheckContext(question_uid=str(question["question_uid"]),skill_id=question["skill_id"],question_text=question["question_text"],problem_type_id=question["problem_type_id"],answer_contract=question["answer_contract"],checker=question.get("checker_key",""))
    mapped=normalize_multi_part_handwriting_answer(recognized,ctx)
    assert grade_details(question,mapped)[0] is True,(key,recognized,mapped)

def test_reference_all_sources_original_and_variant(student):
    app,client,uid=student
    for key in COVERAGE["sources"]:
        for seed in (0,7):
            q=_direct(client,key,seed)
            response=_submit(client,q,{},reference_only=True)
            assert response.get("graded") is False,(key,seed,response)
            text="\n".join(response["reference_solution"])
            assert text.count("參考答案：")==1 and "\t" not in text and "MATH_PARSE_FAILED" not in text,(key,seed,text)
    assert _mastery(app,uid)=={}

def test_proof_sources_separate_no_mastery(student):
    app,client,uid=student
    from core.elective_a1_u06_candidate_runtime import staged
    with app.app_context():
        routes,_=staged("gh_VolumeOfSolids")
        assert "elective_a1_u06_sphere_cone_proof" not in routes
    html=_page(client,"gh_VolumeOfSolids")
    assert "球體體積證明" in html and "圓錐體積證明" in html
    before=_mastery(app,uid)
    for key in UNGRADED:
        q=_direct(client,key)
        assert q.get("graded") is False and q.get("check_mode")=="ungraded_self_study"
        result=_submit(client,q,{},reference_only=True)
        assert result.get("graded") is False and result.get("reference_solution")
    assert _mastery(app,uid)==before

def test_ratio_cube_root_percent_choice(student):
    app,client,uid=student
    q=_direct(client,"ex4")
    assert _submit(client,q,{"ratio":"10:6:8"})["correct"] is True
    q=_direct(client,"pr4")
    assert _submit(client,q,{"ratio":"1:2:2"})["correct"] is False
    q=_direct(client,"pr4")
    assert _submit(client,q,{"ratio":"2:4:2"})["correct"] is True
    q=_direct(client,"adv8")
    assert _submit(client,q,{"area":"4/3","c":r"2-\sqrt[3]{4}"})["correct"] is True
    q=_direct(client,"adv12")
    assert _submit(client,q,{"percent":"10.4%","k":"2","gini":"14/45"})["correct"] is True
    q=_direct(client,"ex9")
    parts=q["answer_contract"]["parts"]
    assert parts[0]["input_type"]=="select" and len(parts[0]["choices"])==4
    assert _submit(client,q,{"arc":"2","volume":"24*pi^2"})["correct"] is False
    q=_direct(client,"ex9")
    assert _submit(client,q,{"arc":"1","volume":"24*pi^2"})["correct"] is True

@pytest.mark.parametrize("recognized,expected",[
    (r"(1)\ 10.4\%,\ (2)\ k = 2,\ (3)\ \text{Gini} = \frac{14}{45}", True),
    (r"(1)\ 10.5% \\ (2)\ k = 2 \\ (3)\ \text{Gini} = \frac{14}{45}", False),
    (r"(1)\ 10.4\% \\ (3)\ \text{Gini} = \frac{14}{45}", False),
])
def test_real_ocr_numbered_gini_mapping(student,recognized,expected):
    from core.handwriting_ai_check import HandwritingCheckContext, normalize_multi_part_handwriting_answer
    from agent_domains_candidate.elective_a1_u06_integral_applications.checkers import grade_details
    _app,client,_uid=student
    question=_stored(_direct(client,"adv12"))
    ctx=HandwritingCheckContext(question_uid=str(question["question_uid"]),skill_id=question["skill_id"],question_text=question["question_text"],problem_type_id=question["problem_type_id"],answer_contract=question["answer_contract"],checker=question.get("checker_key",""))
    mapped=normalize_multi_part_handwriting_answer(recognized,ctx)
    assert grade_details(question,mapped)[0] is expected,(recognized,mapped)
    if "(2)" not in recognized: assert not mapped.get("k")
