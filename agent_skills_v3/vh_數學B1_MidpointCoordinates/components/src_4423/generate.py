from __future__ import annotations

from typing import Any

from core.gencode.midpoint_source_fidelity import generate_source_faithful_payload

PROBLEM_TYPE_ID = "centroid_coordinate"
TEXTBOOK_EXAMPLE_ID = 4423
DEFAULT_COMPONENT_ID = "src_4423"
PRESENTATION_MODE = "short_answer"
ANSWER_TYPE = "coordinate_pair"


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    payload = generate_source_faithful_payload(TEXTBOOK_EXAMPLE_ID, seed)
    payload["problem_type_id"] = 'centroid_coordinate_written'
    return payload
