"""Run with MATH2_QA_SOURCE_DB pointing to an isolated V3 textbook SQLite snapshot."""
import json
import math
import os
from pathlib import Path
import re
import sqlite3

import pytest


def test_late_chapters_number_independent_statements_in_textbook_order():
    from core.math2_late_chapter_v3 import _profiles

    catalog = _profiles()
    assert list(map(len, catalog.values())) == [14, 19, 22]
    all_ids = []
    for unit_no, slots in enumerate(catalog.values(), 10):
        count = {10: 4, 11: 5, 12: 5}[unit_no]
        labels = [slot["source_label"].split("[")[0].strip() for slot in slots]
        assert labels[:count] == [f"{unit_no}習題 觀念澄清{i}" for i in range(1, count + 1)]
        for n, label in enumerate(labels[count:], 1):
            assert label in (f"{unit_no}習題 基礎題{n}", f"{unit_no}習題 進階題{n}")
        assert all(slot["assessment"] and not slot.get("aliases") for slot in slots)
        all_ids.extend(slot["example"] for slot in slots)
    assert len(all_ids) == len(set(all_ids)) == 55


def test_late_chapter_slots(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from core import math2_late_chapter_v3 as late
    from core.general_high_practice_policy import _profiles, _catalog, _validated_routes, _late_stage_profiles
    from core.practice_question_store import _STORE
    from models import (db, MistakeLog, PracticeAttempt, SkillCurriculum, SkillInfo, StudentProblemTypeMastery,
                        TextbookExample, User)

    root = os.environ.get("MATH2_QA_SOURCE_ROOT")
    snapshot = os.environ.get("MATH2_QA_SOURCE_DB")
    if not root and not snapshot:
        pytest.skip("requires an isolated V3 textbook snapshot")
    source = Path(snapshot).resolve() if snapshot else Path(root).resolve() / "instance/kumon_math.db"
    catalog = late._profiles()
    originals = [entry for slots in catalog.values() for entry in slots]
    with sqlite3.connect(source.as_uri() + "?mode=ro", uri=True) as oracle:
        oracle.row_factory = sqlite3.Row
        rows = [dict(r) for ch in catalog for r in oracle.execute(
            "SELECT * FROM textbook_examples WHERE source_curriculum=? AND source_volume=? AND source_chapter=?",
            ("general", "數學2", ch))]
    assert {r["id"] for r in rows if "習題" in r["source_description"]} == {e["example"] for e in originals}
    path = tmp_path / "chapter.sqlite"
    uri = f"sqlite:///{path.as_posix()}"
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    for flag in ("PUBLIC_PREVIEW", "LATE_CATALOG", "LATE_STAGED", "MIDDLE_STAGED"):
        monkeypatch.setenv("MATHPROJECT_MATH2_" + flag, "1")
    monkeypatch.setenv("MATHPROJECT_MATH2_ISOLATED_PREVIEW", "0")
    monkeypatch.setenv("SEED_DB_ONLY", "1")
    monkeypatch.setenv("SECRET_KEY", "isolated-chapter-test-do-not-use-in-production")
    caches = (_profiles, _catalog, _validated_routes, _late_stage_profiles)
    for fn in caches:
        fn.cache_clear()
    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False, WTF_CSRF_ENABLED=False)
    try:
        with app.app_context():
            assert Path(db.engine.url.database).resolve() == path
            student = User(username="chapter_qa", password_hash="unused", role="student", curriculum_code="general")
            db.session.add(student)
            for skill in {r["skill_id"] for r in rows}:
                db.session.add(SkillInfo(skill_id=skill, skill_en_name=skill, skill_ch_name=skill,
                                         category="qa", description="qa", gemini_prompt="qa", is_active=True))
            cols = set(TextbookExample.__table__.columns.keys())
            db.session.add_all([TextbookExample(**{k: v for k, v in row.items() if k in cols}) for row in rows])
            for ch in catalog:
                skill = next(row["skill_id"] for row in rows if row["source_chapter"] == ch)
                db.session.add(SkillCurriculum(skill_id=skill, curriculum="general", grade=10,
                                               volume="數學2", chapter=ch, section="1"))
            db.session.commit()
            uid = student.id
        client = app.test_client()
        with client.session_transaction() as login:
            login.update(_user_id=str(uid), _fresh=True, current_curriculum="general")
            login["chapter_assessment_rounds"] = {f"gh:數學2:{ch}": "qa-v3" for ch in catalog}

        def get(ch, pos, renew=False):
            params = dict(volume="數學2", chapter=ch, item=pos)
            if renew:
                response = client.post("/chapter-self-practice", query_string=params, data={"action": "regenerate"})
                assert response.status_code == 303, (ch, pos, response.status_code)
                response = client.get(response.location)
            else:
                response = client.get("/chapter-self-practice", query_string=params)
            assert response.status_code == 200, (ch, pos)
            html = response.get_data(as_text=True)
            assert 'value="regenerate"' in html
            assert 'aria-label="學習路徑"' in html and 'aria-current="page"' in html
            assert f'>{ch}</a>' in html
            q = json.loads(re.search(r"const CHAPTER_QUESTION = (.*?);\s*\n", html)[1])
            chapter = json.loads(re.search(r"const CHAPTER_ASSESSMENT = (.*?);\s*\n", html)[1])
            assert chapter["total"] == len(catalog[ch]) and chapter["pos"] == pos
            assert bool(chapter["next_url"]) == (pos != len(catalog[ch]))
            assert not {"answer", "correct_answer", "reference_solution", "display_answer", "explanation_steps"} & q.keys()
            return q

        def submit(q, value, ref=False):
            response = client.post("/check_answer", json={
                "skill_id": q["skill_id"], "question_uid": q["question_uid"], "answer": value,
                "question_text_hash": q["question_text_hash"], "problem_type_id": q["problem_type_id"],
                "reference_only": ref,
            })
            assert response.status_code == 200
            return response.get_json()

        def check(q, slot):
            number = slot["example"]
            assert q["graded"] and q["skill_id"] == slot["skill"]
            assert q["textbook_example_id"] == number and q["component_id"] == f"src_{number}"
            assert q["question_text"] and q["answer_contract"] and not q.get("image_assets")
            raw = next(g[q["question_uid"]] for g in _STORE.values() if q["question_uid"] in g)
            steps = raw["chapter_reference_solution"]
            ref = submit(q, "", True)
            assert not ref["graded"] and steps and ref["reference_solution"][:len(steps)] == steps
            assert "part_" not in ref["reference_solution"][-1]
            for step in ref["reference_solution"]:
                assert "sqrt(" not in step and "*" not in step, (number, step)
            answer = raw["correct_answer"]
            wrong = "-987654321"
            if isinstance(answer, dict):
                parts = q["answer_contract"]["parts"]
                assert [p["key"] for p in parts] == list(answer)
                assert all("expected_answer" not in p for p in parts)
                assert ref["reference_solution"][-1] == "參考答案：" + raw["display_answer"]
                wrong = {**answer, next(iter(answer)): wrong}
            elif number == 2101225:
                assert q["presentation_mode"] == "multi_choice"
                extra = next(c["label"] for c in q["choices"] if c["label"] not in answer)
                assert not submit(q, ",".join(answer + [extra]))["correct"]
                wrong = ",".join(answer[1:])
                answer = ",".join(reversed(answer))
            elif isinstance(answer, list):
                answer = ",".join(answer)
            elif q["answer_type"] == "single_choice":
                wrong = "B" if answer == "A" else "A"
            if number in (2101225, 2101242, 2101243, 2101331, 2101332, 2101335, 2101339, 2101342):
                assert q["diagram_spec"]["version"] == 1
            if number == 2101342:
                assert "如圖" in q["question_text"] and "手寫區" not in q["question_text"]
                assert q["diagram_spec"]["kind"] == "clock_diagram_orientation"
            if number in (2101280, 2101281):
                assert q["visual_spec"]["kind"] == "coordinate_plane"
            assert submit(q, wrong)["correct"] is False, number
            assert submit(q, answer)["correct"] is True, (number, answer)
            return [q.get(k) for k in ("question_text", "choices", "diagram_spec", "visual_spec")]

        for ch, slots in catalog.items():
            for pos, slot in enumerate(slots, 1):
                neighbor = 1 if pos == len(slots) else pos + 1
                before = get(ch, neighbor)
                issued = get(ch, pos)
                if pos <= (4 if ch.startswith("單元10 ") else 5):
                    assert issued["answer_type"] == "single_choice"
                    assert [choice["label"] for choice in issued["choices"]] == ["A", "B"]
                    assert not issued["answer_contract"].get("parts")
                first = check(issued, slot)
                new = check(get(ch, pos, True), slot)
                assert first != new, slot["example"]
                assert get(ch, pos)["question_text"] == new[0]
                assert get(ch, neighbor)["question_text"] == before["question_text"]
                print("QA slot PASS", pos, slot["example"], flush=True)
        for field, value in (("problem_text", "changed"), ("source_description", "altered"), ("skill_id", "gh_GeneralizedAngle")):
            with app.app_context():
                row = db.session.get(TextbookExample, 2101275)
                old = getattr(row, field)
                setattr(row, field, value)
                db.session.commit()
                response = client.get("/chapter-self-practice", query_string=dict(
                    volume="數學2", chapter=list(catalog)[1], item=9))
                assert response.status_code == 503
                setattr(row, field, old)
                db.session.commit()
        monkeypatch.setenv("MATHPROJECT_MATH2_LATE_STAGED", "0")
        for chapter in catalog:
            response = client.get("/chapter-self-practice", query_string=dict(volume="數學2", chapter=chapter, item=1))
            assert response.status_code == 503
        with app.app_context():
            for model in (StudentProblemTypeMastery, PracticeAttempt, MistakeLog):
                assert db.session.query(model).count() == 0
    finally:
        for fn in caches:
            fn.cache_clear()


def test_clock_matches_chord_and_direction():
    from agent_skills_v3.gh_ApplicationOfTrigonometricRatios.components.src_2101342.generate import generate
    from core.math2_late_chapter_v3 import _clock_diagram

    hours = set()
    for seed in range(24):
        q = generate(seed=seed)
        diagram = _clock_diagram(q)
        x, y = diagram["points"]["B"]
        hour = int(q["correct_answer"])
        hours.add(hour)
        assert math.isclose(math.degrees(math.atan2(x, y)) % 360, hour * 30)
        radius, length, angle, direction = q["math_core"]["givens"]
        chord2 = radius**2 + length**2 - (1 if angle == 60 else -1) * radius * length
        assert math.isclose((radius**2 + length**2 - chord2) / (2 * radius * length), y / math.hypot(x, y))
        assert x * direction > 0
    assert hours == {2, 4, 8, 10}
