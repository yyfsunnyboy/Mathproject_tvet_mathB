"""Exact verified Grade-10 Math2 Unit 9 source figures and answer contracts."""
from __future__ import annotations

from base64 import b64encode
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from PIL import Image

_PROVENANCE = "question_assets/general/longteng/數學2/ch_unknown_單元9_二維數據分析/sec_unknown_9二維數據分析"


def _choices(labels):
    return [dict(label=key, text=text) for key, text in zip("ABCDE", labels)]


def _single(answer, labels, reference, **extra):
    return {
        "answer": answer,
        "presentation_mode": "single_choice",
        "answer_contract": {
            "answer_type": "single_choice",
            "checker_key": "choice_label_checker",
            "presentation_mode": "single_choice",
            "answer_equivalence": "choice_label",
        },
        "choices": _choices(labels),
        "reference_solution": reference,
        **extra,
    }


def _fields(parts, reference, **extra):
    fields = []
    for pos, (label, answer, labels) in enumerate(parts, 1):
        field = {
            "key": f"part_{pos}", "label": label, "answer_order": pos - 1,
            "expected_answer": answer,
            "answer_type": "choice_label" if labels else "rational",
            "checker_key": "choice_label_checker" if labels else "rational_checker",
            "equivalence_type": "choice_label" if labels else "rational_equivalent",
        }
        if labels:
            field.update(input_type="select", choices=_choices(labels))
        fields.append(field)
    return {
        "answer": {f["key"]: f["expected_answer"] for f in fields},
        "presentation_mode": "multiple_inputs",
        "answer_contract": {
            "answer_type": "multi_part",
            "checker_key": "multi_part_answer_checker",
            "presentation_mode": "multiple_inputs",
            "answer_equivalence": "multi_part_answer",
            "parts": fields,
        },
        "reference_solution": reference,
        **extra,
    }


ORIGINALS = {
    12948: {
        "name": "in_class_practice_隨堂練習1_source_typein_class_practice_linked_example例題1_dedupebdb3912c8fe3f983_general__fig1.png",
        "sha256": "38246d6974bab718907520d540e9b0e93224b909d9274a74baa545b705793800",
        "crop": (824, 52, 1212, 403),
        "practice": _single("A", ("正相關", "負相關", "零相關"),
                            ["觀察散布圖，點群整體由左下往右上分布；體重增加時身高也大致增加，因此呈正相關。"],
                            label="隨堂練習1 讀散布圖判讀相關方向"),
    },
    12954: {
        "name": "in_class_practice_隨堂練習4_source_typein_class_practice_linked_example例題3_dedupe1751adcb74026c7c_general__fig1.png",
        "sha256": "ed9e6cc8a8eb170525975010af6a32cf3d7ea7e43053ac284c9d5fb3f94b06b2",
        # Crop only the four labelled scatter diagrams; exclude repeated stem.
        "crop": (64, 137, 1203, 395),
        "practice": _fields(
            [(label, answer, ("r₁", "r₂", "r₃", "r₄")) for label, answer in
             zip(("最大", "第二大", "第三大", "最小"), "DBAC")],
            ["r₄ 為正相關，r₂ 接近零；r₃ 的負相關比 r₁ 強，所以 r₄ > r₂ > r₁ > r₃。"],
            label="隨堂練習4 依散布圖排序相關係數",
        ),
    },
    12960: {
        "name": "basic_exercise_9習題_基礎題2_source_typebasic_exercise_dedupe5adf3c5428a36a96_general__fig1.png",
        "sha256": "1f0ea6470b2418e0b96c97a316bbc436d72df676a4923898814f49c47c1344b0",
        "practice": _single("C", ("−1.1", "−0.8", "−0.4", "0.2", "0.4"),
                            ["C 的點群略往右下，屬負相關，但沒有 A、B 集中在斜線附近，因此 −0.4 最合理。"],
                            label="基礎題2 依圖估計相關係數",
                            reviewed_practice_adaptation=True,
                            practice_prompt_override="兩組資料 A 與 B 的散布圖與相關係數如圖。哪一個選項最可能是資料 C 散布圖的相關係數？"),
    },
    12963: {
        "name": "textbook_example_例6_source_typetextbook_example_dedupe0e45140c36d8eef5_general__fig1.png",
        "sha256": "53bf01290a6a4d79155e0676e40fcb00b8ed46262563cc328deede973a8ef86e",
        "practice": _fields(
            [("散布圖", "A", ("①", "②", "③", "④")), ("估計身高（公分）", "168", ())],
            ["(1) 前臂越長，身高整體越高，且原表各點與圖①一致。", "(2) 3.8 × 26.8 + 66.4 = 168.24，四捨五入至整數為 168。"],
            label="例題6 選散布圖並用迴歸估計",
        ),
    },
}


def load_verified_scatter_media(uploads: Path, spec: dict) -> list[dict[str, str]]:
    """Only exact known lesson pixels may appear in the problem canvas."""
    try:
        raw = (uploads / _PROVENANCE / spec["name"]).read_bytes()
        if sha256(raw).hexdigest() != spec["sha256"]:
            return []
        if crop := spec.get("crop"):
            with Image.open(BytesIO(raw)) as image:
                bounded = 0 <= crop[0] < crop[2] <= image.width and 0 <= crop[1] < crop[3] <= image.height
                if not bounded:
                    return []
                result = BytesIO()
                image.crop(crop).save(result, format="PNG")
                raw = result.getvalue()
        return [{"url": "data:image/png;base64," + b64encode(raw).decode("ascii")}]
    except (OSError, ValueError):
        return []
