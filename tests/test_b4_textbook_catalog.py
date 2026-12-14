from types import SimpleNamespace

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from core.b4_textbook_catalog import active_b4_textbook_ids, filter_active_b4_textbook_rows


def test_b4_active_membership_is_opt_in_scoped_and_fails_closed():
    engine = create_engine("sqlite://")
    rows = [
        SimpleNamespace(id=1, source_curriculum="vocational", source_volume="數學B4"),
        SimpleNamespace(id=2, source_curriculum="vocational", source_volume="數學B4"),
        SimpleNamespace(id=3, source_curriculum="vocational", source_volume="數學B1"),
    ]
    b4 = "vh_數學B4_test"
    with Session(engine) as s:
        assert active_b4_textbook_ids(s) is None
        assert filter_active_b4_textbook_rows(s, b4, rows) == rows[:2]
        s.execute(text("create table textbook_examples(id integer primary key, source_curriculum text, source_volume text)"))
        s.execute(text("insert into textbook_examples values (1,'vocational','數學B4'), (2,'vocational','數學B4'), (3,'vocational','數學B1')"))
        s.execute(text("create table b4_textbook_catalog_versions(version text, curriculum text, volume text, active integer, expected_rows integer)"))
        s.execute(text("create table b4_textbook_catalog_members(version text, textbook_example_id integer)"))
        s.execute(text("insert into b4_textbook_catalog_versions values ('new','vocational','數學B4',1,1)"))
        s.execute(text("insert into b4_textbook_catalog_members values ('new',2), ('unused',1)"))
        assert active_b4_textbook_ids(s) == {2}
        assert filter_active_b4_textbook_rows(s, b4, rows) == [rows[1]]
        assert filter_active_b4_textbook_rows(s, b4, rows, include_reviewed=False) == []

        assert filter_active_b4_textbook_rows(s, "vh_數學B1_test", rows) == rows
        s.execute(text("update b4_textbook_catalog_members set textbook_example_id=3 where version='new'"))
        assert active_b4_textbook_ids(s) == set()
        assert filter_active_b4_textbook_rows(s, b4, rows) == []
        s.execute(text("update b4_textbook_catalog_versions set active=0"))
        s.execute(text("update b4_textbook_catalog_members set textbook_example_id=2 where version='new'"))
        assert filter_active_b4_textbook_rows(s, b4, rows) == []


def test_generator_anchor_is_versioned_and_never_transfers_grading_or_skill(tmp_path):
    import hashlib
    import json
    import sqlite3

    from core.b4_textbook_catalog import active_b4_generator_source, stage_reviewed_catalog

    dbfile = tmp_path / "catalog.sqlite"
    original_skill = "vh_數學B4_original"
    generator_skill = "vh_數學B4_generator"
    sha = hashlib.sha256(b"reviewed stem").hexdigest()
    row = {
        "source_curriculum": "vocational", "source_volume": "數學B4",
        "skill_id": original_skill, "problem_text": "reviewed stem",
        "notes": json.dumps({"question_anchor": {"anchor_id": "example_1", "volume": "數學B4"},
                             "b4_reviewed_written": {"source_sha256": sha}}),
    }
    link = {"legacy_component": "src_3611", "old_skill": generator_skill, "new_skill": original_skill,
            "new_anchor": "example_1", "source_sha256": sha, "disposition": "same_task_new_skill"}
    conn = sqlite3.connect(dbfile)
    with conn:
        conn.execute("create table skills_info(skill_id text primary key)")
        conn.execute("insert into skills_info values (?)", (original_skill,))
        conn.execute("create table textbook_examples(id integer primary key, skill_id text, source_curriculum text, "
                     "source_volume text, source_chapter text, source_section text, source_description text, "
                     "source_paragraph text, problem_text text, problem_type text, difficulty_level integer, "
                     "difficulty_h integer, notes text)")
        conn.execute("insert into textbook_examples(id, problem_text) values (3611,'historical stem')")
        ids = stage_reviewed_catalog(conn, version="reviewed", rows=[row], component_links=[link])
        assert ids["example_1"] != 3611
    engine = create_engine("sqlite:///" + dbfile.as_posix())
    with Session(engine) as session:
        assert active_b4_generator_source(session, generator_skill, "src_3611") is None
        session.execute(text("update b4_textbook_catalog_versions set active=1"))
        provenance = active_b4_generator_source(session, generator_skill, "src_3611")
        assert provenance == {"version": "reviewed", "anchor_id": "example_1",
                              "disposition": "same_task_new_skill", "original_skill_id": original_skill}
        assert active_b4_generator_source(session, original_skill, "src_3611") is None
        assert active_b4_generator_source(session, generator_skill, "src_3829") is None
        assert session.execute(text("select problem_text from textbook_examples where id=3611")).scalar() == "historical stem"
        session.execute(text("update b4_textbook_catalog_versions set active=0"))
        assert active_b4_generator_source(session, generator_skill, "src_3611") is None
    engine.dispose()
    conn.close()


def test_b4_private_assets_match_only_the_new_dedicated_directory():
    from core.question_image_assets import is_reviewed_b4_private_asset

    base = 'question_assets/vocational/longteng/'
    assert is_reviewed_b4_private_asset(base + '數學B4/reviewed_v3/exercise.png')
    assert is_reviewed_b4_private_asset(base + 'MATH_B4/REVIEWED_V3/exercise.png')
    assert not is_reviewed_b4_private_asset(base + '數學B4/legacy.png')
    assert not is_reviewed_b4_private_asset(base + '數學B3/reviewed_v3/exercise.png')
