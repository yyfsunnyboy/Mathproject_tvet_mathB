"""Local binding to the hash-pinned Unit 7 Stage 1 snapshot.

This module is not imported by the application or a production registry.
Official identities are read from the reviewed snapshot and checked against
the candidate coverage; they are not invented here. Figure bytes are read
only from the snapshot directory and checked against the fixture SHA-256.
"""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re
from types import MappingProxyType

from . import source_contracts as src

COVERAGE_PATH = Path(__file__).resolve().parents[2] / "configs" / "general_high_math3a_u07_candidate_coverage.json"
COVERAGE = json.loads(COVERAGE_PATH.read_text(encoding="utf8"))
MAX_SNAPSHOT_BYTES = 2 * 1024 * 1024
MAX_IMAGE_BYTES = 16 * 1024 * 1024
HIDDEN_FROM_STUDENT = frozenset({
    "answer", "reference_solution", "tutor_hints", "reference_action", "solution_curve",
    "parameters", "correct_answer", "explanation_steps", "rejected_roots", "rejected_substitution",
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
            raise ValueError("U07 snapshot hash must be the official Stage 1 hash")
        raw = _read_checked(snapshot, expected_sha256, MAX_SNAPSHOT_BYTES)
        obj = json.loads(raw)
        if any(obj.get(name) != COVERAGE[name] for name in ("curriculum", "volume", "chapter")):
            raise ValueError("U07 scope mismatch")
        if any((obj.get("source") or {}).get(name) != value for name, value in COVERAGE["source"].items()):
            raise ValueError("U07 original Word/PDF changed")
        rows = obj.get("rows")
        if not isinstance(rows, list) or len(rows) != len(src.ORDER):
            raise ValueError("U07 requires all 33 reviewed positions")

        by_label = {}
        seen_ids = set()
        seen_anchors = set()
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("U07 malformed source row")
            sid = row.get("id")
            anchor = row.get("anchor_id")
            label = row.get("source_label")
            if (
                type(sid) is not int or sid <= 0
                or not isinstance(anchor, str) or not anchor.strip()
                or not isinstance(label, str) or not label.strip()
                or sid in seen_ids or anchor in seen_anchors or label in by_label
            ):
                raise ValueError("U07 duplicate or invalid source identity")
            by_label[label] = row
            seen_ids.add(sid)
            seen_anchors.add(anchor)
        if set(by_label) != {pin["label"] for pin in COVERAGE["sources"].values()}:
            raise ValueError("U07 label coverage changed")
        if [row.get("source_order") for row in rows] != list(range(1, len(src.ORDER) + 1)):
            raise ValueError("U07 source order changed")

        private_rows = {}
        private_images = {}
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
                raise ValueError(f"U07 source identity, wording, owner, order, or link changed: {key}")
            images = row.get("images")
            if not isinstance(images, list) or len(images) != pin["required_figure_count"]:
                raise ValueError(f"U07 figure count changed: {key}")
            bound = {
                name: row[name]
                for name in ("id", "source_label", "skill_id", "source_order", "anchor_id", "problem_text",
                             "source_description", "problem_type", "linked_example")
            }
            bound["local_key"] = key
            if images:
                image = images[0]
                name = image.get("file")
                digest = image.get("sha256")
                if (
                    not isinstance(name, str) or Path(name).name != name or "/" in name or "\\" in name
                    or not name.lower().endswith(".png")
                    or digest != src.FIGURE_HASHES[key]
                    or name != pin["figure_file"]
                    or name != src.FIGURE_FILES[key]
                    or name != f"{row['id']}-1.png"
                ):
                    raise ValueError(f"U07 invalid figure binding: {key}")
                image_path = (snapshot.parent / name).resolve(strict=True)
                if not image_path.is_relative_to(snapshot.parent):
                    raise ValueError("U07 reviewed figure outside its snapshot directory")
                png = _read_checked(image_path, digest, MAX_IMAGE_BYTES)
                if not png.startswith(b"\x89PNG\r\n\x1a\n"):
                    raise ValueError("U07 reviewed figure must be PNG")
                bound["figure_sha256"] = digest
                private_images[key] = png
            private_rows[key] = MappingProxyType(bound)
        if len(private_images) != 7:
            raise ValueError("U07 requires the seven reviewed figures")
        self._rows = MappingProxyType(private_rows)
        self._images = MappingProxyType(private_images)

    def label_keys_by_id(self):
        return {row["id"]: key for key, row in self._rows.items()}

    def denominator(self, skill):
        stages = COVERAGE["skills"][skill]
        return {stage: len(families) for stage, families in stages.items()}

    def _load_figure(self, key, digest):
        if self._rows[key].get("figure_sha256") != digest:
            raise ValueError("U07 fixture image hash changed")
        return self._images[key]

    def build_local(self, key, seed):
        row = self._rows[key]
        question = src.build(
            key, seed, reviewed_source=row,
            figure_loader=self._load_figure if key in src.FIGURED else None,
        )
        question.update(
            textbook_example_id=row["id"],
            component_id=f"src_{row['id']}",
            problem_type_id=COVERAGE["sources"][key]["operation"],
            source_anchor_id=row["anchor_id"],
        )
        return _native_fields(question, key)

    def chapter(self, seeds):
        if len(seeds) != len(src.WORKSHEET):
            raise ValueError("U07 requires one seed per configured textbook position")
        return [self.build_local(key, seed) for key, seed in zip(src.WORKSHEET, seeds, strict=True)]

    def regenerate_chapter_item(self, previous, index, seed):
        if len(previous) != len(src.WORKSHEET) or type(index) is not int or not 0 <= index < len(src.WORKSHEET):
            raise ValueError("U07 invalid chapter position")
        if any(
            question.get("textbook_example_id") != self._rows[key]["id"]
            for question, key in zip(previous, src.WORKSHEET, strict=True)
        ):
            raise ValueError("U07 chapter source positions changed")
        result = list(previous)
        result[index] = self.build_local(src.WORKSHEET[index], seed)
        return result


def _native_fields(question, key):
    parts = question["answer_contract"]["parts"]
    first = parts[0]
    if len(parts) == 1 and first["checker"] in {"multi_choice", "true_false"}:
        question["answer_contract"].update(
            answer_type="multi_choice" if first["checker"] == "multi_choice" else "single_choice",
            choices=first.get("choices", []),
        )
        question["choices"] = first.get("choices", [])
    if key == "b1":
        question["answer_contract"]["answer_type"] = "ordered_matching"
        question["answer_contract"]["order_matters"] = True
    if "image_base64" in question:
        question["visual_spec"] = {
            "kind": "image",
            "placement": question["figure_placement"],
            "usage": question["figure_usage"],
        }
    if (key not in src.DRAWINGS and key != "b1" and (len(parts) != 1
            or first["checker"] not in {"multi_choice", "true_false"})):
        question["answer_contract"]["answer_type"] = "multi_part"
    if key in src.DRAWINGS:
        question["answer_contract"]["answer_type"] = "manual_drawing"
        question["requires_handwriting"] = True
    return question


def student_view(question):
    """View before submission or reference request; excludes answers and solved curves."""
    public = {key: value for key, value in question.items() if key not in HIDDEN_FROM_STUDENT}
    contract = dict(public.get("answer_contract", {}))
    contract["parts"] = [
        {key: value for key, value in part.items()
         if key not in {"answer", "correct", "equivalent_values", "rejected_roots"}}
        for part in contract.get("parts", [])
    ]
    public["answer_contract"] = contract
    if question.get("grading_mode") == "manual_reference":
        canvas = dict(question.get("drawing_canvas", {}))
        canvas["show_curve"] = False
        canvas["show_solution_curve"] = False
        public["drawing_canvas"] = canvas
        public["reference_available"] = True
    return public
