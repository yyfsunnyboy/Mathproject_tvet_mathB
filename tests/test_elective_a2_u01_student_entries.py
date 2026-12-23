"""Isolated student entries for elective mathematics A lower unit 1."""
from elective_reference_test_helpers import reference_material
from base64 import b64decode, b64encode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sqlite3
import tempfile

import pytest

from agent_domains_candidate.elective_a2_u01_discrete_random_variables.binding import ReviewedBinding

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DB = ROOT / "instance/kumon_math.db"
PRODUCTION_DB = Path("C:/Projects/Mathproject_tvet_mathB/instance/kumon_math.db")
SNAPSHOT = ROOT / "core/domain/promoted/elective_a2_u01_discrete_random_variables/verified-stage1.json"
COVERAGE = json.loads((ROOT / "configs/general_high_elective_a2_u01_candidate_coverage.json").read_text(encoding="utf-8"))
PRIVATE = {
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "chapter_reference_solution",
    "generation_details", "reference_image",
}
CHAPTER = {"volume": "選修數學甲(下)", "chapter": "單元1 離散型隨機變數"}
NAV = {"nav_volume": CHAPTER["volume"], "nav_chapter": CHAPTER["chapter"]}
SKILLS = tuple(COVERAGE["skills"])
FIGURES = {key: pin["figure_sha256"] for key, pin in COVERAGE["sources"].items() if pin["figure_sha256"]}
SOLUTION_FIGURES = {}
UNGRADED = set()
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
        pytest.skip("isolated lower U1 database unavailable")
    from app import create_app
    from config import Config
    from models import User, db
    from werkzeug.security import generate_password_hash

    directory = Path(tempfile.gettempdir()) / f"elective-a2-u01-{tmp_path.name}"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "elective-a2-u01-candidate-runtime.sqlite"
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
        ELECTIVE_A2_U01_ISOLATED_CANDIDATE=True,
        ELECTIVE_A2_U01_ISOLATED_DB=str(path),
        ELECTIVE_A2_U01_ISOLATED_SNAPSHOT=str(SNAPSHOT),
        ELECTIVE_A2_U01_ISOLATED_SNAPSHOT_SHA256=COVERAGE["stage1_snapshot"]["sha256"],
    )
    try:
        with app.app_context():
            assert Path(db.engine.url.database).resolve() == path.resolve()
            user = User(
                username=f"elective-a2-u01-student-{tmp_path.name}", role="student",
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
        operation = f"elective_a2_u01_assessment_{key}"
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
    from core.elective_a2_u01_candidate_runtime import catalog

    with app.app_context():
        profile = catalog()
        assert profile is not None
        assert len(profile["worksheet"]) == 14
    app.config["ELECTIVE_A2_U01_ISOLATED_CANDIDATE"] = False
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
            assert "accepted_forms" not in part and "aliases" not in part, (key, part)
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
            assert "elective_a2_u01_discrete_random_variables" in (question.get("keyboard_groups") or []), key
        delivered.add(question["source_anchor_id"])
    assert len(delivered) == 30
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
        assert "isVerifiedElectiveA2U01Payload" in html
        question = _normal(client, skill)
        assert str(question.get("problem_type_id", "")).startswith("elective_a2_u01_"), (skill, question.get("problem_type_id"))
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
        "elective_a2_u01_assessment_%s" % key
        for key, pin in COVERAGE["sources"].items()
        if pin["stage"] == "assessment" and pin["skill_id"] == skill
    }
    assert assessment_types == expected_assessment, (skill, assessment_types, expected_assessment, trace)
    mastered = _mastery(app, uid)
    for item in assessment_types:
        assert mastered.get((skill, item)) == "MASTERED", (skill, item, mastered)
    Path(tempfile.gettempdir(), "elective-a2-u01-progress-%s.json" % skill).write_text(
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
    for position in range(1, 15):
        response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position})
        assert response.status_code == 200
        question = _chapter_question(response)
        before[position] = question
        assert question["textbook_example_id"] == expected[position - 1]
        assert str(question["problem_type_id"]).startswith("elective_a2_u01_assessment_")
        assert PRIVATE.isdisjoint(_keys(question))
    for position in range(1, 15):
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
        for position in range(1, 15)
    }
    for position in range(1, 15):
        assert after[position]["textbook_example_id"] == before[position]["textbook_example_id"]
        if position != 11:
            assert after[position]["question_text"] == before[position]["question_text"], position



def test_u06_reference_and_hints(student):
    app,client,uid=student
    for key in ("ex1","ex4","pr1","tf1","basic6","adv11","ex7","pr8"):
        q=_direct(client,key)
        result=reference_material(client, q, _ids, _stored)
        assert result.get("reference_solution"),key
        assert _mastery(app,uid)=={}


def test_table_all_fields_and_retry_without_leak(student):
    app,client,uid=student
    for key in ("ex3","pr3","adv11"):
        q=_direct(client,key)
        answer=_stored_answer(q)
        model=q.get("table_data")
        assert model and model["type"]=="table_fill"
        order=model["answer_order"]
        assert set(order)==set(answer)
        assert {c["field_key"] for c in model["blank_cells"]}==set(answer)
        assert all(model["rows"][c["row"]][c["col"]]=="" or re.fullmatch(r"[a-z]", str(model["rows"][c["row"]][c["col"]])) for c in model["blank_cells"]), (key, model)
        wrong=list(answer[k] for k in order)
        wrong[1]="0"
        bad=_submit(client,q,wrong,table_answers=dict(zip(order,wrong)))
        assert bad["correct"] is False,(key,bad)
        good=[answer[k] for k in order]
        assert _submit(client,q,good,table_answers=dict(zip(order,good)))["correct"] is True,key

def test_native_event_text_and_equivalent_relation(student):
    app,client,uid=student
    q=_direct(client,"ex1")
    assert _submit(client,q,{"support":"{2,1,0}","event":"沒有取到紅球"})["correct"] is True
    q=_direct(client,"basic1")
    assert _submit(client,q,{"support":"0,1,2","event":"沒有奇數"})["correct"] is False
    assert _submit(client,q,{"support":"0,1,2","event":"兩數皆為奇數"})["correct"] is True
    q=_direct(client,"basic8")
    ans=_stored_answer(q);ans["rel"]="Y=5+3X"
    assert _submit(client,q,ans)["correct"] is True

def test_keyboard_and_text_field_contract():
    js=(ROOT/"static/js/mathlive_input.js").read_text(encoding="utf8")
    block=js.split("elective_a2_u01_discrete_random_variables: [",1)[1].split("        ],",1)[0]
    for token in ("'x'","'y'","'a'","'b'","'n'","'k'","分數","'^'","','","'='","'<'","'>'"):
        assert token in block,token
    html=(ROOT/"templates/index.html").read_text(encoding="utf8")
    assert "if (part.checker === 'event_text') input.classList.add('control-text');" in html


def test_recognized_moment_labels_and_probability_table_no_guessing():
    from types import SimpleNamespace
    from core.handwriting_ai_check import _elective_a2_u01_handwriting
    ctx=SimpleNamespace(problem_type_id="elective_a2_u01_affine_inverse")
    assert _elective_a2_u01_handwriting("E(X) = -22, Var(X) = 49, sigma(X) = 7",["e","v","s"],ctx)=={"e":"-22","v":"49","s":"7"}
    assert _elective_a2_u01_handwriting("E(X) = -22, Var(X) = 48",["e","v","s"],ctx)=={"e":"-22","v":"48","s":""}
    ctx.problem_type_id="elective_a2_u01_stop_without_replacement"
    keys=["x1","p1","x2","p2","x3","p3","prob"]
    raw="(1) x: 1, 2, 3, P: 3/5, 3/10, 1/10; (2) P(X <= 2) = 9/10"
    assert _elective_a2_u01_handwriting(raw,keys,ctx)=={"x1":"1","p1":"3/5","x2":"2","p2":"3/10","x3":"3","p3":"1/10","prob":"9/10"}
    partial=_elective_a2_u01_handwriting("(1) x: 1, 2, 3, P: 3/5, 3/10; (2) P(X<=2)=9/10",keys,ctx)
    assert partial["x1"]=="1" and partial["prob"]=="9/10" and partial["p3"]==""

def test_tutor_hints_and_assisted_mastery(student):
    app,client,uid=student
    for key in ("ex1","ex3","pr8","adv9","adv11"):
        q=_direct(client,key)
        for n,msg in enumerate(("請給我提示","再給我一個提示")):
            resp=client.post("/chat_ai",json={"question_uid":q["question_uid"],"skill_id":q["skill_id"],"message":msg,"question":msg})
            assert resp.status_code==200
            assert (resp.get_json() or {}).get("reply")=="下一步："+q["tutor_hints"][n]
    q=_normal(client,SKILLS[0])
    resp=client.post("/chat_ai",json={"question_uid":q["question_uid"],"skill_id":q["skill_id"],"message":"請給我提示","question":"請給我提示"})
    assert resp.status_code==200
    before=sum(v=="MASTERED" for v in _mastery(app,uid).values())
    result=_submit(client,q,_stored_answer(q))
    assert result["correct"] is True
    assert sum(v=="MASTERED" for v in _mastery(app,uid).values())==before
    assert result.get("assisted_mastery_notice")
    for _ in range(20):
        fresh=_normal(client,SKILLS[0])
        if fresh["question_uid"]!=q["question_uid"] and fresh["problem_type_id"]==q["problem_type_id"]:break
    else:raise AssertionError("same skill type did not offer fresh independent question")
    assert _submit(client,fresh,_stored_answer(fresh))["correct"] is True
    assert _mastery(app,uid)[(SKILLS[0],q["problem_type_id"])]=="MASTERED"
