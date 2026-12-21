"""Local binding to the hash-pinned Unit 6 Stage 1 snapshot.

This module is not imported by the application or a production registry.
Official identities are read from the reviewed snapshot and checked against
the candidate coverage; they are not invented here.
"""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re
from types import MappingProxyType

from . import source_contracts as src

COVERAGE_PATH = Path(__file__).resolve().parents[2] / "configs" / "general_high_math3a_u06_candidate_coverage.json"
COVERAGE = json.loads(COVERAGE_PATH.read_text(encoding="utf8"))
MAX_SNAPSHOT_BYTES = 2 * 1024 * 1024
HIDDEN_FROM_STUDENT = frozenset({
    "answer", "reference_solution", "tutor_hints", "reference_action", "parameters",
    "correct_answer", "explanation_steps", "rejected_substitution", "positive_substitution",
})


def _digest(raw: bytes) -> str:
    return sha256(raw).hexdigest()


def _read_checked(path: Path, expected: str, limit: int) -> bytes:
    if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ValueError("reviewed SHA-256 is mandatory")
    with path.open("rb") as handle:
        raw = handle.read(limit + 1)
    if len(raw) > limit or _digest(raw) != expected:
        raise ValueError("reviewed file contents changed")
    return raw


class ReviewedBinding:
    def __init__(self, snapshot, *, expected_sha256=src.SOURCE_SHA256):
        snapshot = Path(snapshot).resolve(strict=True)
        if expected_sha256 != src.SOURCE_SHA256:
            raise ValueError("U06 snapshot hash must be the official Stage 1 hash")
        raw = _read_checked(snapshot, expected_sha256, MAX_SNAPSHOT_BYTES)
        obj = json.loads(raw)
        if any(obj.get(name) != COVERAGE[name] for name in ("curriculum", "volume", "chapter")):
            raise ValueError("U06 scope mismatch")
        if any((obj.get("source") or {}).get(name) != value for name, value in COVERAGE["source"].items()):
            raise ValueError("U06 original Word/PDF changed")
        rows = obj.get("rows")
        if not isinstance(rows, list) or len(rows) != len(src.ORDER):
            raise ValueError("U06 requires all 38 reviewed positions")

        by_label = {}
        seen_ids = set()
        seen_anchors = set()
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("U06 malformed source row")
            sid = row.get("id")
            anchor = row.get("anchor_id")
            label = row.get("source_label")
            if (
                type(sid) is not int or sid <= 0
                or not isinstance(anchor, str) or not anchor.strip()
                or not isinstance(label, str) or not label.strip()
                or sid in seen_ids or anchor in seen_anchors or label in by_label
            ):
                raise ValueError("U06 duplicate or invalid source identity")
            by_label[label] = row
            seen_ids.add(sid)
            seen_anchors.add(anchor)
        if set(by_label) != {pin["label"] for pin in COVERAGE["sources"].values()}:
            raise ValueError("U06 label coverage changed")
        if [row.get("source_order") for row in rows] != list(range(1, len(src.ORDER) + 1)):
            raise ValueError("U06 source order changed")

        private_rows = {}
        for key in src.ORDER:
            pin = COVERAGE["sources"][key]
            row = by_label[pin["label"]]
            if (
                row.get("id") != pin["source_id"]
                or row.get("problem_type") != pin["source_type"]
                or row.get("skill_id") != pin["skill_id"]
                or row.get("linked_example") != pin["linked_example"]
                or row.get("source_order") != pin["source_order"]
                or row.get("problem_text") != src.ORIGINAL[key]
                or not isinstance(row.get("problem_text"), str)
            ):
                raise ValueError(f"U06 source identity, wording, owner, order, or link changed: {key}")
            images = row.get("images")
            if not isinstance(images, list) or len(images) != 0:
                raise ValueError(f"U06 unexpected figure: {key}")
            bound = {
                name: row[name]
                for name in ("id", "source_label", "skill_id", "source_order", "anchor_id", "problem_text",
                             "source_description", "problem_type", "linked_example")
            }
            bound["local_key"] = key
            private_rows[key] = MappingProxyType(bound)
        self._rows = MappingProxyType(private_rows)

    def label_keys_by_id(self):
        return {row["id"]: key for key, row in self._rows.items()}

    def denominator(self, skill):
        stages = COVERAGE["skills"][skill]
        return {stage: len(families) for stage, families in stages.items()}

    def build_local(self, key, seed):
        row = self._rows[key]
        question = src.build(key, seed, reviewed_source=row)
        question.update(
            textbook_example_id=row["id"],
            component_id=f"src_{row['id']}",
            problem_type_id=COVERAGE["sources"][key]["operation"],
            source_anchor_id=row["anchor_id"],
        )
        return question

    def chapter(self, seeds):
        if len(seeds) != len(src.WORKSHEET):
            raise ValueError("U06 requires one seed per configured textbook position")
        return [self.build_local(key, seed) for key, seed in zip(src.WORKSHEET, seeds, strict=True)]

    def regenerate_chapter_item(self, previous, index, seed):
        if len(previous) != len(src.WORKSHEET) or type(index) is not int or not 0 <= index < len(src.WORKSHEET):
            raise ValueError("U06 invalid chapter position")
        if any(
            question.get("textbook_example_id") != self._rows[key]["id"]
            for question, key in zip(previous, src.WORKSHEET, strict=True)
        ):
            raise ValueError("U06 chapter source positions changed")
        result = list(previous)
        result[index] = self.build_local(src.WORKSHEET[index], seed)
        return result


def student_view(question):
    """View before submission or reference request; excludes answers and reference solutions."""
    public = {key: value for key, value in question.items() if key not in HIDDEN_FROM_STUDENT}
    contract = dict(public.get("answer_contract", {}))
    contract["parts"] = [
        {key: value for key, value in part.items() if key not in {"answer", "correct", "equivalent_values"}}
        for part in contract.get("parts", [])
    ]
    public["answer_contract"] = contract
    return public
