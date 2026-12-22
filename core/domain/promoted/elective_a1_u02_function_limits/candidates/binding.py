"""Bind the isolated candidate to the imported elective mathematics A upper unit 2 sources."""
from __future__ import annotations

from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
from types import MappingProxyType

from . import source_contracts as src

PACKAGE = Path(__file__).resolve().parents[1]
# The release package carries its pins, so the copy inside the package does not
# depend on files outside the package.
COVERAGE = {
    "stage1_snapshot": {
        "sha256": json.loads((PACKAGE / "verified_source_pins.json").read_text(encoding="utf-8"))["stage1_snapshot_sha256"]
    },
    "source": {
        "docx_sha256": json.loads((PACKAGE / "verified_source_pins.json").read_text(encoding="utf-8"))["docx_sha256"],
        "pdf_sha256": json.loads((PACKAGE / "verified_source_pins.json").read_text(encoding="utf-8"))["pdf_sha256"],
    },
    "sources": {
        pin["builder_key"]: {
            "id": pin["id"],
            "skill_id": pin["skill_id"],
            "source_order": pin["source_order"],
            "anchor_id": pin["anchor_id"],
            "anchor_key": pin["anchor_key"],
            "operation": pin["operation"],
            "problem_type": pin["problem_type"],
            "linked_example": pin["linked_example"],
            "stem_sha256": pin["stem_sha256"],
            "figure_sha256": pin["figure_sha256"],
            "stage": "assessment" if pin["stage"] == "chapter_exercise" else "learning",
        }
        for pin in json.loads((PACKAGE / "verified_source_pins.json").read_text(encoding="utf-8"))["sources"].values()
    },
}
SNAPSHOT = PACKAGE / "verified-stage1.json"
SNAPSHOT_SHA256 = "5a9c5e656eb4c37f44f09e02be2797f7ad11f6f5267ef41a74a2d98141a682b7"
HIDDEN = frozenset({
    "answer", "correct_answer", "display_answer", "parameters", "reference_solution",
    "reference_parts", "detailed_solution", "boundary_notes", "generation_details",
    "reference_image",
})
# Textbook solution figures belong to the original example. Variants use other
# parameters, so they do not reuse the original figure.
SOLUTION_FIGURES = {
    "ex1": ("solution-ex1.png", "15dbf4cb5ad115c3bd13d3a41130a2d73aa2d0751c14f0294e4e9374804925d2"),
    "ex2": ("solution-ex2.png", "00af1413f7715def8903d2950963d391cb7f50340fd581a66a34541af8204f59"),
    "ex6": ("solution-ex6.png", "582a43a7ef30d56e03b54266ee17a134bf8c0214872b20f9569d49e92eed0ccc"),
    "ex7": ("solution-ex7.png", "662c4015f42877142a608523b8633b21fcd0b4f5b4fc503f5933e644fe19110e"),
    "ex8": ("solution-ex8.png", "1130a8d1a89b741d964e9fe73149da199aaaa9fa3809a386174bcf0195c5485c"),
    "ex9": ("solution-ex9.png", "605c9ae8c378d27377833d783783b1aa5065aaf169d62bb0a65c36fe09dae94d"),
    "ex15": ("solution-ex15.png", "3ca4f3f2b8a0f03d796f77fc6912d12fdea1faea2124308ffe8de4688f9bff95"),
    "ex16": ("solution-ex16.png", "5adf2859311062acd0e83d066af755fb9b769e2e5a181a5eecd83018145e42aa"),
}
WORKSHEET = [
    "tf1", "tf2", "tf3", "tf4",
    "basic1", "basic2", "basic3", "basic4", "basic5", "basic6",
    "basic7", "basic8", "basic9", "basic10", "basic11", "basic12",
    "adv13", "adv14", "adv15", "adv16",
]


def _read(path, expected, limit):
    with Path(path).open("rb") as handle:
        raw = handle.read(limit + 1)
    if len(raw) > limit or sha256(raw).hexdigest() != expected:
        raise ValueError("reviewed elective A upper unit 2 file changed")
    return raw


def _reference_with_answer(question):
    solution = str(question.get("detailed_solution") or "").strip()
    if "參考答案：" in solution:
        return solution
    parts = [
        f"{item['label']}：\\({item['answer']}\\)"
        if item.get("checker") not in {"true_false", "choice", "single_choice", "multi_choice", "existence", "yes_no", "equality", "words"}
        else f"{item['label']}：{item['answer']}"
        for item in question["answer_contract"]["parts"]
        if item.get("scored", True)
    ]
    summary = "；".join(parts) if parts else "請依上述解法自行比對作圖或證明。"
    return solution + "\n\n參考答案：" + summary


class ReviewedBinding:
    def __init__(self, snapshot=SNAPSHOT, *, expected_sha256=None):
        if COVERAGE["stage1_snapshot"]["sha256"] != SNAPSHOT_SHA256:
            raise ValueError("elective A upper unit 2 coverage hash is not the verified snapshot hash")
        if expected_sha256 is not None and expected_sha256 != SNAPSHOT_SHA256:
            raise ValueError("elective A upper unit 2 snapshot hash is not the verified snapshot hash")
        snapshot = Path(snapshot).resolve(strict=True)
        obj = json.loads(_read(snapshot, SNAPSHOT_SHA256, 2_000_000))
        if (obj.get("curriculum"), obj.get("volume"), obj.get("chapter"), obj.get("publisher")) != (
            "general", "選修數學甲(上)", "單元2 函數與函數的極限", "longteng"
        ):
            raise ValueError("elective A upper unit 2 scope changed")
        if obj.get("source") != COVERAGE["source"]:
            raise ValueError("elective A upper unit 2 Word/PDF source changed")
        rows = obj.get("rows")
        if not isinstance(rows, list) or len(rows) != 55:
            raise ValueError("elective A upper unit 2 requires all 55 reviewed rows")
        by_anchor = {row["anchor_id"]: row for row in rows}
        if len(by_anchor) != 55:
            raise ValueError("elective A upper unit 2 source anchors are not unique")
        loaded = {}
        images = {}
        for key, pin in COVERAGE["sources"].items():
            row = by_anchor.get(pin["anchor_id"])
            if row is None:
                raise ValueError(f"missing source {key}")
            if (
                row["id"] != pin["id"]
                or row["source_order"] != pin["source_order"]
                or row["skill_id"] != pin["skill_id"]
                or row["problem_type"] != pin["problem_type"]
                or row["linked_example"] != pin["linked_example"]
                or row["anchor_key"] != pin["anchor_key"]
                or row["source_volume"] != "選修數學甲(上)"
                or row["source_chapter"] != "單元2 函數與函數的極限"
                or row["publisher"] != "longteng"
                or sha256(row["problem_text"].encode("utf-8")).hexdigest() != pin["stem_sha256"]
                or [image["sha256"] for image in row["images"]] != pin["figure_sha256"]
                or src.KEYS[row["source_order"]] != key
            ):
                raise ValueError(f"elective A upper unit 2 source identity changed: {key}")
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
        if len(images) != 2:
            raise ValueError("elective A upper unit 2 requires 2 reviewed figure attachments")
        if sorted(row["source_order"] for row in rows) != list(range(1, 56)):
            raise ValueError("elective A upper unit 2 source order changed")
        for name, digest in SOLUTION_FIGURES.values():
            _read(PACKAGE / "figures" / name, digest, 4_000_000)
        self._rows = MappingProxyType(loaded)
        self._images = MappingProxyType(images)

    def row(self, key):
        return dict(self._rows[key])

    def label_keys_by_id(self):
        return {row["id"]: key for key, row in self._rows.items()}

    def keys_by_anchor(self):
        return {row["anchor_id"]: key for key, row in self._rows.items()}

    def build_local(self, key, seed, *, operation=None, runtime_id=None):
        row = self.row(key)
        pin = COVERAGE["sources"][key]
        question = src.build(row, 0 if seed is None else seed)
        chosen = operation or pin["operation"]
        assessment = chosen.startswith("elective_a1_u02_assessment_")
        if assessment and chosen != f"elective_a1_u02_assessment_{key}":
            raise ValueError("elective A upper unit 2 assessment operation mismatch")
        if not assessment and chosen != pin["operation"]:
            raise ValueError("elective A upper unit 2 learning operation mismatch")
        sid = row["id"] if runtime_id is None else runtime_id
        figures = list(row["figures"])
        question.update(
            textbook_example_id=sid,
            component_id=f"src_{sid}",
            problem_type_id=chosen,
            source_anchor_id=row["anchor_id"],
            source_anchor_key=row["anchor_key"],
            source_order=pin["source_order"],
            source_label=row["source_label"],
            stage="assessment" if assessment else pin["stage"],
            source_kind="gencode_isolated_candidate",
            publication_status="candidate_unpublished",
            human_review="not_approved",
            correct_answer=question["answer"],
            figure_media=figures,
            reference_solution=_reference_with_answer(question),
            candidate_source_key=key,
        )
        contract = question["answer_contract"]
        contract["source_checker"] = src.SOURCE_CHECKER
        contract["checker"] = contract["checker_key"] = src.SOURCE_CHECKER
        question["checker"] = question["checker_key"] = src.SOURCE_CHECKER
        if assessment:
            question["records_skill_mastery"] = False
            question["chapter_assessment"] = True
        elif key in src.UNGRADED_KEYS:
            question["records_skill_mastery"] = False
            question["chapter_assessment"] = False
        else:
            question["records_skill_mastery"] = True
            question["chapter_assessment"] = False
        if figures:
            question["image_base64"] = figures[0]["url"]
        display = []
        for item in contract["parts"]:
            if item.get("scored", True):
                display.append(f"{item['label']}：{item['answer']}")
        question["display_answer"] = "；".join(display) if display else "本題不自動評分，請查看參考解法自行比對。"
        question["keyboard_groups"] = ["elective_a1_u02_function"]
        if key in SOLUTION_FIGURES and int(seed or 0) == 0:
            name, digest = SOLUTION_FIGURES[key]
            raw = _read(PACKAGE / "figures" / name, digest, 4_000_000)
            question["reference_image"] = "data:image/png;base64," + b64encode(raw).decode("ascii")
            question["reference_image_origin"] = "textbook_solution"
            question["reference_image_sha256"] = digest
        return question

    def chapter(self, seeds):
        if len(seeds) != 20:
            raise ValueError("chapter requires 20 seeds")
        return [
            self.build_local(key, seed, operation=f"elective_a1_u02_assessment_{key}")
            for key, seed in zip(WORKSHEET, seeds, strict=True)
        ]
