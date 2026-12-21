"""Bind the candidate to the hash-pinned Math4A unit 9 Stage 1 snapshot."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
from types import MappingProxyType

from . import source_contracts as src

ROOT = Path(__file__).resolve().parents[2]
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u09_candidate_coverage.json").read_text(encoding="utf-8"))
SNAPSHOT = ROOT / "instance/u09_verified_source/verified-stage1.json"
SNAPSHOT_SHA256 = "7003d55cae2b539883c63908263c6278cb611d4e3f1036ac7633a91664bffc91"
HIDDEN = frozenset({
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "generation_details",
})


def _read(path, expected, limit):
    with Path(path).open("rb") as handle:
        raw = handle.read(limit + 1)
    if len(raw) > limit or sha256(raw).hexdigest() != expected:
        raise ValueError("reviewed Math4A unit 9 file changed")
    return raw


class ReviewedBinding:
    def __init__(self, snapshot=SNAPSHOT, *, expected_sha256=None):
        if COVERAGE["stage1_snapshot"]["sha256"] != SNAPSHOT_SHA256:
            raise ValueError("Math4A unit 9 coverage hash is not the verified Stage 1 hash")
        if expected_sha256 is not None and expected_sha256 != SNAPSHOT_SHA256:
            raise ValueError("Math4A unit 9 snapshot hash is not the verified Stage 1 hash")
        snapshot = Path(snapshot).resolve(strict=True)
        obj = json.loads(_read(snapshot, SNAPSHOT_SHA256, 2_000_000))
        if (obj.get("curriculum"), obj.get("volume"), obj.get("chapter"), obj.get("section")) != (
                "general", "數學4A", "單元9 矩陣的運算", "9.矩陣的運算"):
            raise ValueError("Math4A unit 9 scope changed")
        if obj.get("source") != COVERAGE["source"]:
            raise ValueError("Math4A unit 9 Word/PDF source changed")
        rows = obj.get("rows")
        if not isinstance(rows, list) or len(rows) != 54:
            raise ValueError("Math4A unit 9 requires all 54 reviewed rows")
        by_id = {row["id"]: row for row in rows}
        loaded = {}
        for key in src.ORDER:
            pin = COVERAGE["sources"][key]
            row = by_id.get(pin["source_id"])
            if row is None:
                raise ValueError(f"missing source {key}")
            if (
                row["source_label"] != pin["label"]
                or row["source_order"] != pin["source_order"]
                or row["skill_id"] != pin["skill_id"]
                or row["problem_type"] != pin["source_type"]
                or row["linked_example"] != pin["linked_example"]
                or row["anchor_id"] != pin["anchor_id"]
                or row["source_section"] != "9.矩陣的運算"
                or row["source_description"] != pin["source_description"]
                or sha256(row["problem_text"].encode("utf-8")).hexdigest() != pin["stem_sha256"]
                or sha256((row["detailed_solution"] or "").encode("utf-8")).hexdigest() != pin["solution_sha256"]
                or row["images"] != pin["figures"]
                or row.get("correct_answer") not in ("", None)
            ):
                raise ValueError(f"Math4A unit 9 source identity changed: {key}")
            if row["images"]:
                raise ValueError("Math4A unit 9 has no required question figure")
            loaded[key] = MappingProxyType(dict(row, local_key=key))
        if sorted(row["source_order"] for row in rows) != list(range(1, 55)):
            raise ValueError("Math4A unit 9 source order changed")
        self._rows = MappingProxyType(loaded)

    def row(self, key):
        return dict(self._rows[key])

    def label_keys_by_id(self):
        return {row["id"]: key for key, row in self._rows.items()}

    def build_local(self, key, seed):
        row = self.row(key)
        pin = COVERAGE["sources"][key]
        question = src.build(key, seed, reviewed_source=row)
        question.update(
            textbook_example_id=row["id"],
            component_id=f"src_{row['id']}",
            problem_type_id=pin["operation"],
            source_anchor_id=row["anchor_id"],
            source_order=pin["source_order"],
            stage=pin["stage"],
            source_kind="gencode_isolated_candidate",
            publication_status="candidate_unpublished",
            correct_answer=question["answer"],
        )
        if pin["stage"] == "assessment":
            question["records_skill_mastery"] = False
        return question

    def chapter(self, seeds):
        if len(seeds) != 18:
            raise ValueError("chapter requires 18 seeds")
        return [self.build_local(key, seed) for key, seed in zip(src.WORKSHEET, seeds, strict=True)]

    def regenerate_chapter_item(self, previous, index, seed):
        if len(previous) != 18 or type(index) is not int or not 0 <= index < 18:
            raise ValueError("invalid chapter position")
        result = list(previous)
        result[index] = self.build_local(src.WORKSHEET[index], seed)
        return result


def student_view(question):
    public = {key: value for key, value in question.items() if key not in HIDDEN}
    contract = dict(public.get("answer_contract") or {})
    contract.pop("display_answer", None)
    contract["parts"] = [
        {key: value for key, value in part.items() if key not in {
            "answer", "correct", "root_values", "identity_coefficient", "availability",
        }}
        for part in contract.get("parts", [])
    ]
    public["answer_contract"] = contract
    return public
