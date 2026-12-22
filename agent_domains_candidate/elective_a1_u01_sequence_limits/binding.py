"""Bind the isolated candidate to the imported elective mathematics A upper unit 1 sources."""
from __future__ import annotations

from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
from types import MappingProxyType

from . import source_contracts as src

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "core/domain/promoted/elective_a1_u01_sequence_limits"
COVERAGE = json.loads((ROOT / "configs/general_high_elective_a1_u01_candidate_coverage.json").read_text(encoding="utf-8"))
SNAPSHOT = PACKAGE / "verified-stage1.json"
SNAPSHOT_SHA256 = "a6a623e19a0d318a777e1d5efed48a870a801f9e98eec66109abd86501c9658a"
HIDDEN = frozenset({
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "generation_details",
    "reference_image",
})
SOLUTION_FIGURES = {
    "ex10": ("2102145-solution.png", "88f0738edf2756a7fb360072a8d40fd29a1fc4da8f5abf6362b3c7310f396487"),
    # The number lines show the original example's terms, so variants do not reuse them.
    "ex1": ("2102122-solution.png", "e993c93bac7af210f46104eecf7f9d8359bd8e6253f9a45a38f3db2418ca4614"),
}
ORIGINAL_ONLY_SOLUTION_FIGURES = {"ex1"}
WORKSHEET = [
    "tf1", "tf2", "tf3", "basic1", "basic2", "basic3", "basic4", "basic5",
    "basic6", "basic7", "basic8", "adv9", "adv10", "adv11", "adv12",
]


def _read(path, expected, limit):
    with Path(path).open("rb") as handle:
        raw = handle.read(limit + 1)
    if len(raw) > limit or sha256(raw).hexdigest() != expected:
        raise ValueError("reviewed elective A upper unit 1 file changed")
    return raw


class ReviewedBinding:
    def __init__(self, snapshot=SNAPSHOT, *, expected_sha256=None):
        if COVERAGE["stage1_snapshot"]["sha256"] != SNAPSHOT_SHA256:
            raise ValueError("elective A upper unit 1 coverage hash is not the verified snapshot hash")
        if expected_sha256 is not None and expected_sha256 != SNAPSHOT_SHA256:
            raise ValueError("elective A upper unit 1 snapshot hash is not the verified snapshot hash")
        snapshot = Path(snapshot).resolve(strict=True)
        obj = json.loads(_read(snapshot, SNAPSHOT_SHA256, 2_000_000))
        if (obj.get("curriculum"), obj.get("volume"), obj.get("chapter"), obj.get("publisher")) != (
            "general", "選修數學甲(上)", "單元1 數列的極限與無窮等比級數", "longteng"
        ):
            raise ValueError("elective A upper unit 1 scope changed")
        if obj.get("source") != COVERAGE["source"]:
            raise ValueError("elective A upper unit 1 Word/PDF source changed")
        rows = obj.get("rows")
        if not isinstance(rows, list) or len(rows) != 45:
            raise ValueError("elective A upper unit 1 requires all 45 reviewed rows")
        by_id = {row["id"]: row for row in rows}
        loaded = {}
        images = {}
        for key, pin in COVERAGE["sources"].items():
            row = by_id.get(pin["id"])
            if row is None:
                raise ValueError(f"missing source {key}")
            if (
                row["source_order"] != pin["source_order"]
                or row["skill_id"] != pin["skill_id"]
                or row["problem_type"] != pin["problem_type"]
                or row["linked_example"] != pin["linked_example"]
                or row["anchor_id"] != pin["anchor_id"]
                or row["source_volume"] != "選修數學甲(上)"
                or row["source_chapter"] != "單元1 數列的極限與無窮等比級數"
                or row["publisher"] != "longteng"
                or sha256(row["problem_text"].encode("utf-8")).hexdigest() != pin["stem_sha256"]
                or [image["sha256"] for image in row["images"]] != pin["figure_sha256"]
                or src.KEYS[row["source_order"]] != key
            ):
                raise ValueError(f"elective A upper unit 1 source identity changed: {key}")
            figures = []
            for image in row["images"]:
                name = image["file"]
                if Path(name).name != name:
                    raise ValueError("invalid figure name")
                path = (PACKAGE / "figures" / name).resolve(strict=True)
                raw = _read(path, image["sha256"], 16_777_216)
                if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
                    raise ValueError("reviewed figure is not PNG")
                images[name] = raw
                figures.append({
                    "url": "data:image/png;base64," + b64encode(raw).decode("ascii"),
                    "alt": f"教材原圖：{row['source_label']}",
                    "origin": "reviewed_source",
                    "sha256": image["sha256"],
                    "source_path": image["source_path"],
                })
            loaded[key] = MappingProxyType(dict(row, local_key=key, figures=figures))
        if len(images) != 5:
            raise ValueError("elective A upper unit 1 requires 5 reviewed figure attachments")
        if sorted(row["source_order"] for row in rows) != list(range(1, 46)):
            raise ValueError("elective A upper unit 1 source order changed")
        self._rows = MappingProxyType(loaded)
        self._images = MappingProxyType(images)

    def row(self, key):
        return dict(self._rows[key])

    def label_keys_by_id(self):
        return {row["id"]: key for key, row in self._rows.items()}

    def build_local(self, key, seed, *, operation=None):
        row = self.row(key)
        pin = COVERAGE["sources"][key]
        question = src.build(row, 0 if seed is None else seed)
        chosen = operation or pin["operation"]
        assessment = chosen.startswith("elective_a1_u01_assessment_")
        if assessment and chosen != f"elective_a1_u01_assessment_{key}":
            raise ValueError("elective A upper unit 1 assessment operation mismatch")
        if not assessment and chosen != pin["operation"]:
            raise ValueError("elective A upper unit 1 learning operation mismatch")
        figures = list(row["figures"])
        question.update(
            textbook_example_id=row["id"],
            component_id=f"src_{row['id']}",
            problem_type_id=chosen,
            source_anchor_id=row["anchor_id"],
            source_order=pin["source_order"],
            source_label=row["source_label"],
            stage="assessment" if assessment else pin["stage"],
            source_kind="gencode_isolated_candidate",
            publication_status="candidate_unpublished",
            human_review="not_approved",
            correct_answer=question["answer"],
            figure_media=figures,
            reference_solution=question.get("detailed_solution") or "",
            candidate_source_key=key,
        )
        contract = question["answer_contract"]
        contract["source_checker"] = src.SOURCE_CHECKER
        contract["checker"] = contract["checker_key"] = src.SOURCE_CHECKER
        question["checker"] = question["checker_key"] = src.SOURCE_CHECKER
        if assessment:
            question["records_skill_mastery"] = False
            question["chapter_assessment"] = True
        else:
            question["records_skill_mastery"] = True
            question["chapter_assessment"] = False
        if figures:
            question["image_base64"] = figures[0]["url"]
        display = []
        for item in contract["parts"]:
            display.append(f"{item['label']}：{item['answer']}")
        question["display_answer"] = "；".join(display)
        question["keyboard_groups"] = ["elective_a1_u01_limit"]
        if key in SOLUTION_FIGURES and (key not in ORIGINAL_ONLY_SOLUTION_FIGURES or int(seed or 0) == 0):
            name, digest = SOLUTION_FIGURES[key]
            raw = _read(PACKAGE / "figures" / name, digest, 4_000_000)
            question["reference_image"] = "data:image/png;base64," + b64encode(raw).decode("ascii")
        return question

    def chapter(self, seeds):
        if len(seeds) != 15:
            raise ValueError("chapter requires 15 seeds")
        return [
            self.build_local(key, seed, operation=f"elective_a1_u01_assessment_{key}")
            for key, seed in zip(WORKSHEET, seeds, strict=True)
        ]
