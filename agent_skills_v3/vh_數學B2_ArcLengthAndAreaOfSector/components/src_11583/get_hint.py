from __future__ import annotations

from typing import Any

from core.gencode.b2_12_component_payload import get_b2_12_hint


def get_hint(step: int, question_payload: dict[str, Any] | None = None) -> str:
    return get_b2_12_hint(question_payload, stage=step)

