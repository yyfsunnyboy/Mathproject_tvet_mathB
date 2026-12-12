from __future__ import annotations
from typing import Any

def get_hint(step: int, question_payload: dict[str, Any] | None = None) -> str:
    meta = (question_payload or {}).get("metadata") or {}
    if step == 1:
        return "找出題目給的伸長量和對應外力。"
    if step == 2:
        return "先用已知的一組數值求比例常數，再代入新的伸長量。"
    if step == 3:
        der = meta.get("derivation") or []
        return " → ".join(str(x) for x in der) if der else "用外力除以伸長量求比例常數。"
    return ""
