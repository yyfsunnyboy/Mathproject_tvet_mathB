from __future__ import annotations

import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from scripts.audit_b3_stage_denominators import classify, from_database, inventory, summarize


class StageDenominatorAuditTest(unittest.TestCase):
    def test_each_skill_type_lands_once(self):
        source = inventory()
        lines = classify(source)
        self.assertEqual(len(lines), 173)
        self.assertEqual(len({(x["skill"], x["type"]) for x in lines}), 173)
        self.assertEqual({(x["skill"], x["type"]) for x in lines},
                         {(x["skill"], x["existing_type_id"]) for x in source})
        totals = summarize(lines)
        self.assertEqual(len(totals), 34)
        self.assertEqual(tuple(sum(x[k] for x in totals) for k in ("基礎", "進階", "評量")), (93, 13, 67))

    def test_choice_mode_does_not_decide_stage(self):
        rows = {x["type"]: x for x in classify(inventory())}
        self.assertEqual(rows["arithmetic_nth_from_a1_d"]["stage"], "基礎")
        self.assertEqual(rows["arithmetic_nth_from_a1_d__choice"]["stage"], "評量")
        self.assertEqual(rows["geometric_from_two_terms__choice"]["stage"], "進階")
        self.assertIn("11949(archive)", rows["geometric_from_two_terms__choice"]["evidence"])
        self.assertIn("11954(archive)", rows["geometric_from_two_terms__choice"]["evidence"])

    def test_read_only_snapshot_and_skill_binding(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "backup.db"
            correct_skill = "vh_數學B3_SubSection_4_2_2"
            with closing(sqlite3.connect(path)) as db:
                db.execute("""CREATE TABLE textbook_examples (
                    id INT, skill_id TEXT, source_description TEXT, problem_type TEXT, source_volume TEXT
                )""")
                db.executemany("INSERT INTO textbook_examples VALUES (?,?,?,?,?)", [
                    (12167, correct_skill, "4-2 習題 進階題 8", "exercise", "數學B3"),
                    (12167, "another_skill", "自我評量", "test", "數學B3"),
                    (11961, "vh_數學B3_SubSection_1_1_2", "進階題", "exercise", "數學B2"),
                ])
                db.commit()
            before = path.read_bytes()
            evidence = from_database(path)
            self.assertEqual(path.read_bytes(), before)
            self.assertNotIn((11961, "vh_數學B3_SubSection_1_1_2"), evidence)
            types = {x["type"]: x for x in classify(inventory(), evidence)}
            self.assertEqual(types["exp_equation_factor_common"]["stage"], "進階")
            self.assertEqual(types["exp_equation_factor_common"]["evidence"], "進階:12167(DB)")

    def test_unknown_label_is_flagged_as_tentative(self):
        rows = [x for x in classify(inventory()) if x["confidence"].startswith("暫")]
        self.assertEqual(len(rows), 11)
        self.assertIn("12167", [x["unresolved_sources"] for x in rows])


if __name__ == "__main__":
    unittest.main()
