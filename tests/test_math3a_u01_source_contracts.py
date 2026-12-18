"""Actual anchored source checks; SQLite path must be an authorized read-only source."""
import os
import sqlite3
from pathlib import Path

from agent_domains_candidate.math3a_u01_angles.source_contracts import SOURCES, build, grade


def check_all(db):
    with sqlite3.connect(Path(db).resolve().as_uri()+"?mode=ro", uri=True) as conn:
        conn.row_factory = sqlite3.Row
        for sid in sorted(SOURCES):
            row = dict(conn.execute("""SELECT id,skill_id,source_chapter,source_volume,source_curriculum,problem_text
                                       FROM textbook_examples WHERE id=?""", (sid,)).fetchone())
            for patch in ({"problem_text": row["problem_text"] + " "}, {"skill_id": "another_skill"}):
                try:
                    build({**row, **patch}, 0)
                except ValueError:
                    pass
                else:
                    raise AssertionError("Unpinned source accepted")
            seen = set()
            for seed in range(24):
                payload = build(row, seed)
                answer = payload["answer"]
                seen.add(str(answer))
                assert grade(payload, answer), (sid, seed, payload)
                assert payload["solution_steps"]
                if isinstance(answer, dict):
                    keys = tuple(answer)
                    assert keys == tuple(f"part_{i}" for i in range(1, len(keys)+1))
                    assert not grade(payload, {k: answer[k] for k in keys[1:]})
                    assert not grade(payload, {**answer, keys[0]: "999999"})
                    if sid == 2101351:
                        table = payload["table_spec"]
                        assert len(table["columns"]) == 11
                        assert [{i for i,c in enumerate(r,1) if "part_key" in c} for r in table["rows"]] == [
                            {3,6,9,10},{2,5,7,8,11}]
                    if sid in {2101360,2101365,2101370}:
                        assert len(keys) == 3
                        assert [row.split("\\")[2].split("left")[0].strip("\\")
                                for row in payload["question_text"].splitlines()[1:]] == ["sin", "cos", "tan"]
                elif isinstance(answer, tuple):
                    assert len(payload["choices"]) == 4
                    assert grade(payload, list(reversed(answer)))
                    assert not grade(payload, answer[:-1])
                    assert not grade(payload, answer+(answer[0],))
                    assert not grade(payload, answer+("Z",))
                else:
                    wrong = next(c["label"] for c in payload["choices"] if c["label"] != answer)
                    assert not grade(payload, wrong)
            assert len(seen) >= 2


if __name__ == "__main__":
    check_all(os.environ["MATHPROJECT_MATH3A_U01_SOURCE_DB"])
    print(f"PASS: {len(SOURCES)} anchored components x 24 seeds")
