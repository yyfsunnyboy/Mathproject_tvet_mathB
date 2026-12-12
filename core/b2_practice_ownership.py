"""Published B2 component ownership for known moves, independent of old DB labels."""
from __future__ import annotations

import re

_B2 = "vh_數學B2_"
_MOVES = {
    # Previously published moves: support old book/database bookmarks as well.
    11583: ("TrigonometricFunctionsOfAcuteAngles", "ArcLengthAndAreaOfSector"),
    11584: ("TrigonometricValuesOfSpecialAngles", "TrigonometricFunctionsOfAcuteAngles"),
    **{n: ("SubSection_1_4_3", "SubSection_1_4_4") for n in range(11655, 11663)},
    11671: ("SubSection_1_4_4", "SubSection_1_4_3"),
    11673: ("SubSection_1_4_4", "CalculatingFunctionValuesUsingCalculator"),
    11697: ("SubSection_2_2_5", "SubSection_2_2_3"),
}


def b2_moved_component(
    skill_id: str, component_id: str | None, textbook_example_id: int | None,
) -> tuple[str, str] | None:
    """Resolve explicitly requested known sources without accepting arbitrary skill/ID pairs."""
    if not str(skill_id or "").startswith(_B2):
        return None
    if component_id:
        m = re.fullmatch(r"src_(\d{1,8})", component_id)
        if not m:
            return None
        eid = int(m.group(1))
    else:
        eid = textbook_example_id
    if eid not in _MOVES:
        return None
    source, target = _MOVES[eid]
    if skill_id not in {_B2 + source, _B2 + target}:
        return None
    return _B2 + target, f"src_{eid}"
