"""SHA-bound structured bridges for formerly reference-only B4 items."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def load_reference_grade_specs() -> dict:
    base = Path(__file__).resolve().parents[1] / "configs"
    items = {}
    for name in ("b4_reference_grade_numeric.json", "b4_reference_grade_sets.json"):
        path = base / name
        if not path.is_file():
            continue
        payload = json.loads(path.read_text(encoding="utf8"))
        if not isinstance(payload, dict) or set(items).intersection(payload):
            raise ValueError(f"Invalid or duplicate B4 grading specs: {name}")
        for anchor, spec in payload.items():
            if (
                not anchor.startswith("vocational_math_B4_")
                or not isinstance(spec, dict)
                or not str(spec.get("skill_id", "")).startswith("vh_數學B4_")
                or spec.get("stage") not in {"basic", "advanced"}
                or not spec.get("mastery_id")
                or not isinstance(spec.get("source_sha256"), str)
                or len(spec["source_sha256"]) != 64
                or not isinstance(spec.get("fields"), list)
            ):
                raise ValueError(f"Invalid B4 reference grading spec: {anchor}")
            items[anchor] = spec
    return items


def find_reference_grade_spec(anchor_id, review):
    """Only apply to the original already reviewed as a reference."""
    spec = load_reference_grade_specs().get(anchor_id)
    if not spec or review.get("mode") != "reference":
        return None
    if spec["source_sha256"] != review.get("source_sha256") or spec["skill_id"] != review.get("skill_id"):
        return None
    return spec


_REFLECTION_REFERENCE = {
    "vocational_math_B4_3-3_example_011_021":
        "解讀時說明調查對象、估計的是哪個比例，以及信心水準與抽樣誤差；不能把樣本的百分比當成全體的精確數字。",
    "vocational_math_B4_3-3_in_class_practice_011_022":
        "解讀時交代調查對象、估計的比例、信心水準與抽樣誤差。也可以想想以住宅電話簿抽樣會漏掉哪些人。",
    "vocational_math_B4_3-3_advanced_exercise_010_033":
        "看重班機時間穩定度時，可比較四分位距；看重旅程快慢時，還要比較典型飛行時間。能用資料支持自己的選擇即可。",
}


def reflection_reference(anchor_id):
    return _REFLECTION_REFERENCE.get(anchor_id, "")
