"""Bind the candidate to the hash-pinned Math4A unit 1 Stage 1 snapshot."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
from types import MappingProxyType

from . import source_contracts as src

ROOT = Path(__file__).resolve().parents[2]
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u01_candidate_coverage.json").read_text(encoding="utf-8"))
SNAPSHOT = ROOT / "instance/u01_verified_source/verified-stage1.json"
HIDDEN = frozenset({
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution",
})


def _read(path, expected, limit):
    with Path(path).open("rb") as handle:
        raw = handle.read(limit + 1)
    if len(raw) > limit or sha256(raw).hexdigest() != expected:
        raise ValueError("reviewed Math4A unit 1 file changed")
    return raw


class ReviewedBinding:
    def __init__(self, snapshot=SNAPSHOT, *, expected_sha256=None):
        expected = COVERAGE["stage1_snapshot"]["sha256"]
        if expected_sha256 is not None and expected_sha256 != expected:
            raise ValueError("Math4A unit 1 snapshot hash is not the verified Stage 1 hash")
        snapshot = Path(snapshot).resolve(strict=True)
        obj = json.loads(_read(snapshot, expected, 2_000_000))
        if (obj.get("curriculum"), obj.get("volume"), obj.get("chapter")) != ("general", "數學4A", "單元1 空間概念"):
            raise ValueError("Math4A unit 1 scope changed")
        if obj.get("source") != COVERAGE["source"]:
            raise ValueError("Math4A unit 1 Word/PDF source changed")
        rows = obj.get("rows")
        if not isinstance(rows, list) or len(rows) != 27:
            raise ValueError("Math4A unit 1 requires all 27 reviewed rows")
        by_label = {row["source_label"]: row for row in rows}
        loaded = {}
        images = {}
        count = 0
        for key in src.ORDER:
            pin = COVERAGE["sources"][key]
            row = by_label.get(pin["label"])
            if row is None:
                raise ValueError(f"missing source {key}")
            if (
                row["id"] != pin["source_id"]
                or row["source_order"] != pin["source_order"]
                or row["skill_id"] != pin["skill_id"]
                or row["problem_type"] != pin["source_type"]
                or row["linked_example"] != pin["linked_example"]
                or row["anchor_id"] != pin["anchor_id"]
                or sha256(row["problem_text"].encode("utf-8")).hexdigest() != pin["stem_sha256"]
                or sha256((row["detailed_solution"] or "").encode("utf-8")).hexdigest() != pin["solution_sha256"]
                or len(row["images"]) != pin["asset_count"]
            ):
                raise ValueError(f"Math4A unit 1 source identity changed: {key}")
            for image, expected_image in zip(row["images"], pin["figures"], strict=True):
                if image != expected_image:
                    raise ValueError(f"Math4A unit 1 figure binding changed: {key}")
                name = image["file"]
                if Path(name).name != name:
                    raise ValueError("figure name must be local")
                path = (snapshot.parent / name).resolve(strict=True)
                if not path.is_relative_to(snapshot.parent):
                    raise ValueError("figure outside snapshot directory")
                raw = _read(path, image["sha256"], 16_777_216)
                if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
                    raise ValueError("reviewed figure is not PNG")
                images[name] = raw
                count += 1
            loaded[key] = MappingProxyType(dict(row, local_key=key))
        if count != 23 or len(images) != 23:
            raise ValueError("Math4A unit 1 requires 23 reviewed figures")
        self._rows = MappingProxyType(loaded)
        self._images = MappingProxyType(images)

    def row(self, key):
        return dict(self._rows[key])

    def label_keys_by_id(self):
        return {row["id"]: key for key, row in self._rows.items()}

    def figure(self, name, digest):
        raw = self._images.get(name)
        if raw is None or sha256(raw).hexdigest() != digest:
            raise ValueError("figure hash changed")
        return raw

    def build_local(self, key, seed):
        row = self.row(key)
        pin = COVERAGE["sources"][key]
        question = src.build(key, seed, reviewed_source=row, figure_loader=self.figure)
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
        return question

    def chapter(self, seeds):
        if len(seeds) != len(src.WORKSHEET):
            raise ValueError("chapter requires 14 seeds")
        return [self.build_local(key, seed) for key, seed in zip(src.WORKSHEET, seeds, strict=True)]

    def regenerate_chapter_item(self, previous, index, seed):
        if len(previous) != 14 or type(index) is not int or not 0 <= index < 14:
            raise ValueError("invalid chapter position")
        result = list(previous)
        result[index] = self.build_local(src.WORKSHEET[index], seed)
        return result


def student_view(question):
    public = {key: value for key, value in question.items() if key not in HIDDEN}
    contract = dict(public.get("answer_contract") or {})
    contract.pop("display_answer", None)
    contract["parts"] = [
        {key: value for key, value in part.items() if key not in {"answer", "correct"}}
        for part in contract.get("parts", [])
    ]
    public["answer_contract"] = contract
    return public
