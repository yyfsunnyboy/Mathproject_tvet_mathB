import json
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

from core import textbook_stage1_auto_review as review
from core.textbook_stage1_gate import evaluate_row

SOURCE = next(x for x in json.loads((Path(__file__).resolve().parents[1] /
    "configs/stage1_verified_visual_regions.json").read_text(encoding="utf8"))["sources"]
    if x["chapter"] == "單元8 平面向量")
LABEL = "隨堂練習6"
STEM = (r"在△ABC中，已知D是 \({\overline{ BC }}\) 的中點，且 "
        r"\(\overrightarrow{DA}=\left ( { 2,\ 3 } \right ),\ \overrightarrow{DB}=\left ( { -1,\ 2 } \right )\)，求下列各向量。"
        "\n" r"(1)\(\overrightarrow{AB}\)。"
        "\n" r"(2)\(\overrightarrow{DC}\)。"
        "\n" r"(3)\(\overrightarrow{AC}\)。")
NOTES = {"needs_review": True, "review_required_by_confidence": True, "pdf_visual_status": "VISUAL_ATTACHED",
         "image_assets": [{"path": "original.png", "visual_status": "accepted"}]}


def run_checks():
    args = dict(docx_hash=SOURCE["docx_sha256"],pdf_hash=SOURCE["pdf_sha256"],page_count=32)
    def row(label=LABEL,stem=STEM,notes=NOTES):
        return SimpleNamespace(source_description=label+" [linked_example=例題6]", problem_type="in_class_practice",
                               problem_text=stem, detailed_solution="", notes=json.dumps(notes))
    for changed, negative_args in ((row(stem=STEM+"修改"),args), (row(label="隨堂練習60"),args),
                                   (row(),{**args,"docx_hash":"bad"}),(row(),{**args,"pdf_hash":"bad"})):
        n = deepcopy(NOTES)
        assert review.apply_verified_text_review(changed,n,SOURCE,**negative_args) is None
        assert n == NOTES
    original=row()
    n=deepcopy(NOTES)
    assert review.apply_verified_text_review(original,n,SOURCE,**args)==11
    assert original.problem_text == STEM and n["image_assets"] == NOTES["image_assets"]
    assert "linked_example=例題4" in original.source_description
    original.notes=json.dumps(n)
    assert evaluate_row(original)=={"reviews":[],"blockers":[]}
    n={"needs_review":True,"review_required_by_confidence":True,"pdf_visual_status":"VISUAL_REQUIRED_MISSING"}
    missing=row(notes=n)
    assert review.apply_verified_text_review(missing,n,SOURCE,**args)==11
    missing.notes=json.dumps(n)
    assert "required_figure_missing" in evaluate_row(missing)["blockers"]


def test_review_only_accepts_exact_authoritative_s6_and_does_not_waive_missing_figure():
    run_checks()
