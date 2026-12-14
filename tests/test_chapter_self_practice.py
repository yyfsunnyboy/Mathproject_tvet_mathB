from types import SimpleNamespace

from core.chapter_self_practice import build_chapter_plan


def row(id, label, *, chapter="1 排列組合", kind="self_assessment", volume="數學B4", stem=None):
    return SimpleNamespace(id=id, source_description=label, source_chapter=chapter,
                           source_curriculum="vocational", source_volume=volume,
                           source_section="1-2", problem_type=kind, notes=None,
                           problem_text=stem or f"stem{id}")


def test_source_order_before_real_exams_without_generator_or_database_id_order():
    rows = [row(22, "113統測B", kind="exam_practice"), row(17, "CH1自我評量 題2"),
            row(81, "CH1自我評量 題1"), row(4, "CH1自我評量 題1"),
            row(45, "CH2自我評量 題1", chapter="2 機率"),
            row(2, "統測題", kind="exam_practice"), row(1, "隨堂練習1", kind="in_class_practice")]
    plan = build_chapter_plan(rows, volume="數學B4", chapter="第1章 排列組合",
                              active_b4_ids=frozenset({22,17,81,45,2,1}))
    assert [q.row.id for q in plan.questions] == [81,17,22]
    assert plan.total == 3 and not plan.missing_textbook_numbers


def test_catalog_never_uses_stale_rows_or_invents_a_missing_source_question():
    rows = [row(6, "CH1自我評量 題2"), row(7, "CH1自我評量 題2"),
            row(8, "CH1自我評量 題4"), row(9, "112統測 B", kind="exam_practice")]
    kwargs = dict(volume="數學B4", chapter="1", active_b4_ids=frozenset({6,7,8,9}))
    plan = build_chapter_plan(rows, **kwargs)
    assert plan.missing_textbook_numbers == (1,3)
    assert plan.ambiguous_textbook_numbers == (2,)
    assert [q.row.id for q in plan.questions] == [8,9]
    assert not build_chapter_plan(rows, volume="數學B4", chapter="1").total


def test_actual_textbook_length_not_hardcoded():
    rows = [row(i, f"CH1自我評量 題{i}", volume="數學B3") for i in range(1, 26)]
    kwargs = dict(volume="數學B3", chapter="1")
    assert build_chapter_plan(rows[::-1], **kwargs).total == 25
    assert build_chapter_plan(rows, textbook_limit=20, **kwargs).total == 20


from test_b4_reference_grade_integration import actual_snapshot_app
from test_b4_staged_practice import _session


def test_actual_student_entry_follows_source_order_and_has_no_scoring_records(actual_snapshot_app):
    from models import PracticeAttempt, StudentProblemTypeMastery
    app, uid, ids = actual_snapshot_app
    client = _session(app, uid)
    query = {"volume": "數學B4", "chapter": "1 排列組合"}
    dashboard = client.get("/dashboard", query_string={
        "view": "curriculum", "curriculum": "vocational", "volume": "數學B4",
    })
    assert dashboard.status_code == 200
    assert "本章自我評量" in dashboard.get_data(as_text=True)
    first = client.get("/chapter-self-practice", query_string=query)
    assert first.status_code == 200
    first_page = first.get_data(as_text=True)
    assert "第 1 / 31 題・課本第 1 題" in first_page
    assert "參考答案：" not in first_page
    row_id = ids["vocational_math_B4_1-1_self_assessment_001_001"]
    with app.app_context():
        before = (PracticeAttempt.query.count(), StudentProblemTypeMastery.query.count())
    for selected, verdict in [("A","還不對"), ("C","答對了")]:
        verdict_page = client.post("/chapter-self-practice", query_string=query,
            data={"row": row_id, "action":"check", "answer":selected})
        assert verdict in verdict_page.get_data(as_text=True)
    last_textbook = client.get("/chapter-self-practice",query_string={**query,"item":25})
    assert "第 25 / 31 題・課本第 25 題" in last_textbook.get_data(as_text=True)
    first_exam = client.get("/chapter-self-practice",query_string={**query,"item":26})
    assert "第 26 / 31 題・" in first_exam.get_data(as_text=True)
    assert "統測" in first_exam.get_data(as_text=True)
    exam_pages = [client.get("/chapter-self-practice",query_string={**query,"item":i}).get_data(as_text=True)
                  for i in range(26,32)]
    assert any("109 統測 B" in page for page in exam_pages)
    with app.app_context():
        assert before == (PracticeAttempt.query.count(), StudentProblemTypeMastery.query.count())


def test_legacy_b1_display_prefix_is_not_the_chapter_authority():
    rows = [row(5, "CH1自我評量 題2", chapter="2 直線方程式", volume="數學B1"),
            row(9, "CH1自我評量 題1", chapter="1 坐標系", volume="數學B1")]
    plan = build_chapter_plan(rows, volume="數學B1", chapter="2")
    assert [q.row.id for q in plan.questions] == [5]
    assert plan.missing_textbook_numbers == (1,)
