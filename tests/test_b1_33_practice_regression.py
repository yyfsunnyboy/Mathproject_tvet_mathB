from __future__ import annotations

from importlib import import_module
from pathlib import Path
import sqlite3

import pytest

from core.gencode.services.generator_problem_type_inventory import inventory_skill_generator_problem_types
from core.handwriting_ai_check import HandwritingCheckContext, normalize_multi_part_handwriting_answer
from scripts.stage_b1_33_4690_rebind import NEW, OLD, rehearse

FACTOR = "vh_數學B1_PolynomialFactoring"
EMPTY = "vh_數學B1_SubSection332"


def test_b1_33_source_registry_is_selectable_and_scoped():
    for skill, count in [(FACTOR, 10), (NEW, 5), (OLD, 9)]:
        assert inventory_skill_generator_problem_types(skill)["usable_problem_type_count"] == count
    assert "src_4701" not in import_module(f"skills.{FACTOR}").GENERATOR_KEYS
    assert "src_4690" not in import_module(f"skills.{OLD}").GENERATOR_KEYS
    assert "src_4690" in import_module(f"skills.{NEW}").GENERATOR_KEYS
    moved = import_module(f"skills.{NEW}").generate(seed=0, component_id="src_4690")
    assert moved["skill_id"] == NEW
    assert moved["answer_contract"]["checker"] == "multi_part_answer_checker"
    assert moved["problem_type_id"] == "rational_expression_arithmetic_coefficient_identity"


def test_rational_equation_mastery_separates_written_work_and_choices():
    from core.practice_type_rotation import get_practice_type_pool

    expected = {
        "rational_equation_solve_two_roots_written": ("short_answer", {"src_4687", "src_4698"}),
        "rational_equation_solve_two_roots_choice": ("single_choice", {"src_4723"}),
        "rational_equation_solve_exclude_extraneous_root_written": (
            "short_answer", {"src_4689", "src_4700"},
        ),
        "rational_equation_solve_exclude_extraneous_root_choice": ("single_choice", {"src_4724"}),
    }
    pool = get_practice_type_pool(OLD)
    assert "rational_equation_solve_two_roots" not in pool
    assert "rational_equation_solve_exclude_extraneous_root" not in pool
    mod = import_module(f"skills.{OLD}")
    for type_id, (mode, sources) in expected.items():
        assert {row["component_id"] for row in pool[type_id]} == sources
        for seed in range(12):
            payload = mod.generate(seed=seed, problem_type_id=type_id)
            assert payload["component_id"] in sources
            assert payload["problem_type_id"] == type_id
            assert payload["presentation_mode"] == mode
            answer = payload["correct_answer"]
            assert bool(payload["choices"]) == (mode == "single_choice")
            assert mod.check(answer, answer, payload) is True


@pytest.mark.parametrize("transcription", ["(1) 1 (2) 2", "（1）1 （２）2", "①1 ②2", "(1)1(2)2"])
def test_numbered_ocr_fills_both_b1_33_parts(transcription):
    ctx = HandwritingCheckContext(
        skill_id=NEW, answer_type="multi_part", correct_answer={"part_1": "1", "part_2": "2"},
        answer_contract={"answer_type": "multi_part", "parts": [{"key": "part_1"}, {"key": "part_2"}]},
    )
    assert normalize_multi_part_handwriting_answer(transcription, ctx) == {"part_1": "1", "part_2": "2"}
    for ambiguous in ("（1）1", "（1）1 （1）2", "①1 ①2"):
        mapped = normalize_multi_part_handwriting_answer(ambiguous, ctx)
        assert not mapped["part_2"]


def test_equivalent_volume_is_allowed_but_unreduced_work_is_not():
    fact = import_module(f"skills.{FACTOR}")
    q = fact.generate(seed=0, component_id="src_4714")
    assert fact.check("2x^3-5x^2-9x+18", q["correct_answer"], q)
    cubic = fact.generate(seed=0, component_id="src_4673")
    canonical = dict(cubic["correct_answer"])
    assert fact.check(canonical, canonical, cubic)
    partial = dict(canonical)
    for k, v in partial.items():
        if "(x-3)(x+3)(x^2+9)" == str(v):
            partial[k] = "(x^2-9)(x^2+9)"
            break
    assert partial != canonical
    assert not fact.check(partial, canonical, cubic)
    arithmetic = import_module(f"skills.{NEW}")
    q = arithmetic.generate(seed=25, component_id="src_4677")
    canonical = dict(q["correct_answer"])
    assert canonical["part_1"] == "1"
    assert arithmetic.check(canonical, canonical, q)
    assert not arithmetic.check({**canonical, "part_1": "(x-1)/(x-1)"}, canonical, q)


def test_stage_rebind_never_updates_input_or_attempt_history(tmp_path: Path):
    input_db = tmp_path / "original.db"
    trial = tmp_path / "rehearsal.db"
    with sqlite3.connect(input_db) as conn:
        conn.executescript("""
            CREATE TABLE skills_info (skill_id TEXT PRIMARY KEY);
            CREATE TABLE textbook_examples (
                id INTEGER PRIMARY KEY, skill_id TEXT, source_curriculum TEXT,
                source_volume TEXT, source_chapter TEXT, source_section TEXT
            );
            CREATE TABLE gencode_component_tracker (
                textbook_example_id INTEGER, skill_id TEXT, component_id TEXT,
                gencode_status TEXT, gencode_error_log TEXT, updated_at TEXT
            );
            CREATE TABLE practice_attempts (skill_id TEXT, is_correct INTEGER);
        """)
        conn.executemany("INSERT INTO skills_info VALUES (?)", [(OLD,), (NEW,)])
        conn.execute("INSERT INTO textbook_examples VALUES (4690, ?, 'vocational', '數學B1', '3 式的運算', '3-3 因式分解與分式')", (OLD,))
        conn.execute("INSERT INTO gencode_component_tracker VALUES (4690, ?, 'src_4690', 'verified', NULL, NULL)", (OLD,))
        conn.execute("INSERT INTO practice_attempts VALUES (?, 1)", (OLD,))
    assert rehearse(input_db)["status"] == "preview_only"
    assert rehearse(input_db, trial)["status"] == "rehearsed_on_copy"
    with sqlite3.connect(input_db) as original, sqlite3.connect(trial) as staged:
        assert original.execute("SELECT skill_id FROM textbook_examples").fetchone() == (OLD,)
        assert staged.execute("SELECT skill_id FROM textbook_examples").fetchone() == (NEW,)
        assert staged.execute("SELECT skill_id, gencode_status FROM gencode_component_tracker").fetchone() == (
            NEW, "needs_human_review"
        )
        assert staged.execute("SELECT skill_id FROM practice_attempts").fetchone() == (OLD,)
    with pytest.raises(FileExistsError):
        rehearse(input_db, trial)


def test_student_dashboard_keeps_three_cards_but_rejects_explicit_4701(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, StudentProblemTypeMastery, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path / 'practice.db'}")
    app = create_app()
    app.config.update(TESTING=True)
    names = {FACTOR: "因式分解", NEW: "分式的四則運算", OLD: "分式方程式", EMPTY: "分式"}
    with app.app_context():
        student = User(username="b1_33_student", password_hash="x", role="student", curriculum_code="vocational")
        teacher = User(username="b1_33_teacher", password_hash="x", role="teacher", curriculum_code="vocational")
        admin = User(username="b1_33_admin", password_hash="x", role="admin", curriculum_code="vocational")
        db.session.add_all([student, teacher, admin])
        for i, (skill, name) in enumerate(names.items()):
            if db.session.get(SkillInfo, skill) is None:
                db.session.add(SkillInfo(
                    skill_id=skill, skill_en_name=skill, skill_ch_name=name, category="b133",
                    description=name, gemini_prompt="fixture", is_active=True,
                ))
                db.session.flush()
            db.session.add(SkillCurriculum(
                skill_id=skill, curriculum="vocational", grade=10, volume="數學B1",
                chapter="3 式的運算", section="3-3 因式分解與分式", display_order=i,
            ))
        db.session.flush()
        db.session.add(StudentProblemTypeMastery(
            user_id=student.id, skill_id=OLD, problem_type_id="rational_equation_solve_two_roots",
            status="MASTERED",
        ))
        db.session.commit()
        student_id, teacher_id, admin_id = student.id, teacher.id, admin.id

    url = "/dashboard?view=curriculum&curriculum=vocational&volume=數學B1&chapter=3 式的運算"
    client = app.test_client()
    # The teacher dashboard links directly to /dashboard for student mode.
    for user_id in (student_id, teacher_id, admin_id):
        with client.session_transaction() as sess:
            sess["_user_id"] = str(user_id)
            sess["_fresh"] = True
        response = client.get(url)
        assert response.status_code == 200
        html = response.get_data(as_text=True)
        assert all(name in html for name in ("因式分解", "分式的四則運算", "分式方程式"))
        assert EMPTY not in html
        # The old mixed mastery does not credit either new format.
        from core.b1_practice_stages import stage_progress_label
        from core.practice_type_mastery import get_skill_type_progress

        with app.app_context():
            progress = get_skill_type_progress(user_id, OLD)
            assert progress["total_types"] == 9 and progress["mastered_count"] == 0
            label = stage_progress_label(progress["stages"])
        assert label in html

    with client.session_transaction() as sess:
        sess["_user_id"] = str(student_id)
    response = client.get("/get_next_question", query_string={"skill": FACTOR, "component": "src_4701"})
    assert response.status_code == 422
    assert response.json["error_code"] == "B1_33_ITEM_UNAVAILABLE"
