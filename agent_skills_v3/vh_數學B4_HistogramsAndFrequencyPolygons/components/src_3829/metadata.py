from __future__ import annotations
from typing import Final

COMPONENT_ID: Final[str] = "src_3829"
SKILL_ID: Final[str] = "vh_數學B4_HistogramsAndFrequencyPolygons"
SOURCE_REF: Final[str] = "src_3829"
SOURCE_KIND: Final[str] = "example"
TEXTBOOK_EXAMPLE_ID: Final[int] = 3829
IS_REQUIRED_CORE: Final[bool] = False

ORDER_WEIGHT: Final[int] = 10
DIFFICULTY_LEVEL: Final[str] = "easy"
DOMAIN_OPERATION: Final[str] = "histogram_distribution_update"
ANSWER_SCHEMA_KEY: Final[str] = ""
LINE_TYPE: Final[str] = "histogram_distribution_update"

TARGET_TASK: Final[str] = "histogram_distribution_update"
TEMPLATE_SLOT: Final[str] = "histogram_distribution_update"
PROBLEM_TYPE_ID: Final[str] = "histogram_distribution_update"
PRESENTATION_MODE: Final[str] = "short_answer"
RESPONSE_MODE: Final[str] = "drawing"
INTERACTION_TYPE: Final[str] = "handwriting_drawing"
ANSWER_VALUE_TYPE: Final[str] = "drawing"
ANSWER_TYPE: Final[str] = "drawing"
LEGACY_ANSWER_TYPE: Final[str] = "drawing"

DOMAIN_LIBRARY: Final[tuple[str, ...]] = (
    "core.domain.statistics.frequency_distribution_domain.build_frequency_distribution_table_matrix",
)

ANSWER_VERIFICATION_TYPE: Final[dict[str, str]] = {
    "checker_key": "free_response_drawing_checker",
    "equivalence_type": "drawing_equivalence",
    "response_mode": "drawing",
    "interaction_type": "handwriting_drawing",
    "answer_value_type": "drawing",
    "answer_type": "drawing",
    "module": "core.checkers.free_response_drawing_checker",
}

GENERATOR_READINESS: Final[str] = "draft"

SEMANTIC_REQUIRED_CONCEPTS: Final[tuple[str, ...]] = (
    "組界", "次數", "直方圖",
)
MATH_OBJECTS: Final[tuple[str, ...]] = (
    "histogram", "frequency",
)
TAXONOMY_PATH: Final[str] = "statistics:histogram"
