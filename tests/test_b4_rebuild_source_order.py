from types import SimpleNamespace
import sqlite3

from core.gencode.services.v3_curriculum_ordering_service import get_sorted_component_ids_for_skill
from core.textbook_order_practice import sort_textbook_rows
from core.textbook_processor_v2 import phase2_mathb_chapter_self_assessment_slice


def test_b4_source_order_uses_printed_question_not_database_id():
    sid = "vh_數學B4_Test"
    data = [
        (12, "3 統計", "3-2 統計資料整理", "3-2習題 基礎題 4", None),
        (9, "3 統計", "3-2 統計資料整理", "3-2習題 基礎題 2", None),
        (999, "3 統計", "3-2 統計資料整理", "3-2習題 基礎題 3", None),
        (1, "3 統計", "3-1 統計的基本概念", "自我評量 1", None),
    ]
    keys = ("id", "source_chapter", "source_section", "source_description", "notes")
    rows = [SimpleNamespace(**dict(zip(keys, item))) for item in data]
    assert [x.id for x in sort_textbook_rows(rows, skill_id=sid)] == [9, 999, 12, 1]

    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE textbook_examples (id, source_chapter, source_section, source_description, notes, skill_id, source_curriculum, source_volume)")
    db.executemany("INSERT INTO textbook_examples VALUES (?,?,?,?,?,?,?,?)", [(*r, sid, "vocational", "數學B4") for r in data])
    db.execute("INSERT INTO textbook_examples VALUES (?,?,?,?,?,?,?,?)", (77, "3 統計", "3-1 統計", "例題 1", None, sid, "vocational", "數學B3"))
    source_ids = ["src_12", "src_9", "src_999", "src_1", "src_77"]
    assert get_sorted_component_ids_for_skill(db, sid, source_ids) == ["src_9", "src_999", "src_12", "src_1", "src_77"]


def test_compact_next_assessment_number_does_not_join_previous_question():
    rows = phase2_mathb_chapter_self_assessment_slice([
        "自我評量", "17. 題幹", "18歲以下是原題條件。", "18已知 A 組樣本的標準差為 1，求 B 組。",
        "19. 下一題",
    ], chapter_index=3, read_only=True)
    assert list(rows) == ["CH3自我評量 題17", "CH3自我評量 題18", "CH3自我評量 題19"]
    assert "18歲" in rows["CH3自我評量 題17"]["problem_text"]
    assert "已知 A 組" in rows["CH3自我評量 題18"]["problem_text"]


def test_chapter_assessment_preserves_options_after_word_soft_break():
    rows = phase2_mathb_chapter_self_assessment_slice([
        "自我評量", "6. 求有幾種排列？ (A) 24 (B) 48 (C) 96\n(D) 192。",
        "7. 試問路線有多少種？\n(A) 7 (B) 12 (C) 36 (D) 144。",
    ], chapter_index=1)
    assert rows["CH1自我評量 題6"]["problem_text"].endswith("(D) 192。")
    assert rows["CH1自我評量 題7"]["problem_text"].endswith("(D) 144。")


def test_compact_assessment_number_preserves_options_after_soft_break():
    rows = phase2_mathb_chapter_self_assessment_slice([
        "自我評量", "17. 前一題題幹", "18已知甲、乙是兩組資料，求標準差。\n(A) 1 (B) 2 (C) 3 (D) 4。",
    ], chapter_index=3)
    assert rows["CH3自我評量 題18"]["problem_text"].endswith("(D) 4。")
