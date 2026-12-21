"""Local binding to the hash-pinned Unit 8 Stage 1 snapshot.

This module is not imported by the application or a production registry.
Figure bytes are read only from the snapshot directory and checked against
the reviewed SHA-256 values. No figure is copied into the repository.
"""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re
from types import MappingProxyType

from . import source_contracts as src

COVERAGE_PATH = Path(__file__).resolve().parents[2] / "configs" / "general_high_math3a_u08_candidate_coverage.json"
COVERAGE = json.loads(COVERAGE_PATH.read_text(encoding="utf8"))
AUDIT_PATH = Path("instance") / "u08_verified_source" / "independent-answer-audit.md"
MAX_SNAPSHOT_BYTES = 2 * 1024 * 1024
MAX_IMAGE_BYTES = 16 * 1024 * 1024
HIDDEN_FROM_STUDENT = frozenset({
    "answer", "reference_solution", "tutor_hints", "reference_action", "reference_drawing",
    "parameters", "correct_answer", "explanation_steps", "resulting_vector",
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


def _safe_png(directory: Path, name: str) -> Path:
    if not isinstance(name, str) or Path(name).name != name or "/" in name or "\\" in name:
        raise ValueError("U08 figure name must be a local file name")
    if not name.lower().endswith(".png"):
        raise ValueError("U08 reviewed figure must be PNG")
    path = (directory / name).resolve(strict=True)
    if not path.is_relative_to(directory):
        raise ValueError("U08 reviewed figure outside its snapshot directory")
    return path


class ReviewedBinding:
    def __init__(self, snapshot, *, expected_sha256=src.SOURCE_SHA256):
        snapshot = Path(snapshot).resolve(strict=True)
        if expected_sha256 != src.SOURCE_SHA256:
            raise ValueError("U08 snapshot hash must be the official Stage 1 hash")
        raw = _read_checked(snapshot, expected_sha256, MAX_SNAPSHOT_BYTES)
        obj = json.loads(raw)
        if any(obj.get(name) != COVERAGE[name] for name in ("curriculum", "volume", "chapter")):
            raise ValueError("U08 scope mismatch")
        if any((obj.get("source") or {}).get(name) != value for name, value in COVERAGE["source"].items()):
            raise ValueError("U08 original Word/PDF changed")
        rows = obj.get("rows")
        if not isinstance(rows, list) or len(rows) != len(src.ORDER):
            raise ValueError("U08 requires all 55 reviewed positions")

        by_label = {}
        seen_ids = set()
        seen_anchors = set()
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("U08 malformed source row")
            sid = row.get("id")
            anchor = row.get("anchor_id")
            label = row.get("source_label")
            if (
                type(sid) is not int or sid <= 0
                or not isinstance(anchor, str) or not anchor.strip()
                or not isinstance(label, str) or not label.strip()
                or sid in seen_ids or anchor in seen_anchors or label in by_label
            ):
                raise ValueError("U08 duplicate or invalid source identity")
            by_label[label] = row
            seen_ids.add(sid)
            seen_anchors.add(anchor)
        if set(by_label) != {src.LABELS[key] for key in src.ORDER}:
            raise ValueError("U08 label coverage changed")
        if [row.get("source_order") for row in rows] != list(range(1, len(src.ORDER) + 1)):
            raise ValueError("U08 source order changed")

        directory = snapshot.parent
        private_rows = {}
        private_images = {}
        checked_files = set()
        for key in src.ORDER:
            pin = COVERAGE["sources"][key]
            row = by_label[pin["label"]]
            if (
                row.get("id") != pin["source_id"]
                or row.get("id") != src.SOURCE_IDS[key]
                or row.get("problem_type") != pin["source_type"]
                or row.get("skill_id") != pin["skill_id"]
                or row.get("skill_id") != src.OWNERS[key]
                or row.get("linked_example") != pin["linked_example"]
                or row.get("source_order") != pin["source_order"]
                or row.get("problem_text") != src.ORIGINAL[key]
            ):
                raise ValueError(f"U08 source identity, wording, owner, order, or link changed: {key}")
            images = row.get("images")
            expected_source = src.SOURCE_FIGURES.get(key, [])
            if not isinstance(images, list) or len(images) != len(expected_source):
                raise ValueError(f"U08 figure count changed: {key}")
            for image, (filename, digest) in zip(images, expected_source, strict=True):
                if image.get("file") != filename or image.get("sha256") != digest:
                    raise ValueError(f"U08 source figure binding changed: {key}")
                path = _safe_png(directory, filename)
                png = _read_checked(path, digest, MAX_IMAGE_BYTES)
                if not png.startswith(b"\x89PNG\r\n\x1a\n"):
                    raise ValueError("U08 reviewed figure must be PNG")
                private_images[filename] = png
                checked_files.add(filename)
            bound = {
                name: row[name]
                for name in ("id", "source_label", "skill_id", "source_order", "anchor_id", "problem_text",
                             "source_description", "problem_type", "linked_example")
            }
            bound["local_key"] = key
            private_rows[key] = MappingProxyType(bound)

        for key, figures in src.FIGURES.items():
            for filename, digest in figures:
                if filename not in private_images:
                    path = _safe_png(directory, filename)
                    png = _read_checked(path, digest, MAX_IMAGE_BYTES)
                    if not png.startswith(b"\x89PNG\r\n\x1a\n"):
                        raise ValueError("U08 inherited figure must be PNG")
                    private_images[filename] = png
                elif _digest(private_images[filename]) != digest:
                    raise ValueError(f"U08 displayed figure hash changed: {key}")

        audit = directory / "independent-answer-audit.md"
        if not audit.is_file():
            raise ValueError("U08 independent answer audit is missing")
        self.audit_sha256 = _digest(audit.read_bytes())
        self._rows = MappingProxyType(private_rows)
        self._images = MappingProxyType(private_images)
        self.checked_source_figures = frozenset(checked_files)

    def label_keys_by_id(self):
        return {row["id"]: key for key, row in self._rows.items()}

    def denominator(self, skill):
        stages = COVERAGE["skills"][skill]
        return {stage: len(families) for stage, families in stages.items()}

    def _load_figure(self, filename, digest):
        raw = self._images.get(filename)
        if raw is None or _digest(raw) != digest:
            raise ValueError("U08 fixture image hash changed")
        return raw

    def build_local(self, key, seed):
        if key not in self._rows:
            raise ValueError("unknown U08 source")
        row = self._rows[key]
        question = src.build(
            key, seed, reviewed_source=row,
            figure_loader=self._load_figure if key in src.FIGURES else None,
        )
        question.update(
            textbook_example_id=row["id"],
            component_id=f"src_{row['id']}",
            problem_type_id=COVERAGE["sources"][key]["operation"],
            source_anchor_id=row["anchor_id"],
        )
        if "figures" in question:
            question["visual_spec"] = {
                "kind": "images" if len(question["figures"]) > 1 else "image",
                "placement": question["figure_placement"],
                "usage": question["figure_usage"],
                "count": len(question["figures"]),
            }
        if key in src.MANUAL:
            question["requires_handwriting"] = True
        return question

    def chapter(self, seeds):
        if len(seeds) != len(src.WORKSHEET):
            raise ValueError("U08 requires one seed per configured textbook position")
        return [self.build_local(key, seed) for key, seed in zip(src.WORKSHEET, seeds, strict=True)]

    def regenerate_chapter_item(self, previous, index, seed):
        if len(previous) != len(src.WORKSHEET) or type(index) is not int or not 0 <= index < len(src.WORKSHEET):
            raise ValueError("U08 invalid chapter position")
        if any(
            question.get("textbook_example_id") != self._rows[key]["id"]
            for question, key in zip(previous, src.WORKSHEET, strict=True)
        ):
            raise ValueError("U08 chapter source positions changed")
        result = list(previous)
        result[index] = self.build_local(src.WORKSHEET[index], seed)
        return result


def student_view(question):
    """View before submission or reference request; excludes answers and reference drawings."""
    public = {key: value for key, value in question.items() if key not in HIDDEN_FROM_STUDENT}
    contract = dict(public.get("answer_contract", {}))
    contract["parts"] = [
        {key: value for key, value in part.items()
         if key not in {"answer", "correct", "equivalent_values"}}
        for part in contract.get("parts", [])
    ]
    public["answer_contract"] = contract
    if "drawing_canvas" in question:
        canvas = dict(question["drawing_canvas"])
        canvas["show_solution"] = False
        canvas["show_solved_polygons"] = False
        canvas["shaded_answer"] = False
        public["drawing_canvas"] = canvas
    if question.get("grading_mode") in {"manual_reference", "mixed_partial"}:
        public["reference_available"] = True
    # The first hint is available to the tutor before submission and does not contain the answer.
    public["tutor_hints"] = list(question.get("tutor_hints", []))[:1]
    return public
