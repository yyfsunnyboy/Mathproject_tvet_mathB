"""Exact V3 textbook-row identities for the existing late Math2 workbook positions."""
from __future__ import annotations

from base64 import b64encode
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_CONFIG = _ROOT / "configs/general_high_math2_late_chapter_v3.json"
_CHAPTERS = {
    "單元10 直角三角形的三角比",
    "單元11 廣義角三角比與極坐標",
    "單元12 三角比的性質",
}


@lru_cache(maxsize=1)
def _profiles():
    data = json.loads(_CONFIG.read_text(encoding="utf8"))
    if (data.get("schema") != 1 or len(data["units"]) != 3
            or {u["unit"] for u in data["units"]} != _CHAPTERS):
        raise ValueError("Invalid late Math 2 V3 workbook inventory")
    return {u["unit"]: u["worksheet"] for u in data["units"]}


def updated_chapter_profile(unit, rows):
    """Select a complete exact-id catalog; never mix old and new textbook rows."""
    if (unit.get("curriculum"), unit.get("volume")) != ("general", "數學2"):
        return None
    if unit.get("unit") not in _CHAPTERS:
        return None
    slots = _profiles()[unit["unit"]]
    rights = [(s["example"], s["skill"], s["reference_only"]) for s in slots]
    if len(slots) != len(unit["worksheet"]) or len({r[0] for r in rights}) != len(rights):
        raise ValueError("Late Math 2 chapter position count changed")
    source_ids = {source["example"] for slot in slots for source in (slot, *slot.get("aliases", []))}
    worksheet = [row for row in rows if "習題" in (row.source_description or "")]
    if not any(row.id in source_ids for row in worksheet):
        return None
    # The common validator compares every worksheet row to the reviewed list.
    return {
        **unit,
        "worksheet": [{**slot,"late_math2_v3_original":True} for slot in slots],
        "reference_only": [dict(example=i,skill=skill,reason=why) for i,skill,why in rights],
    }


def verified_figure_media(slot):
    allowed = (_ROOT / "uploads/question_assets/general/longteng/數學2").resolve()
    output = []
    for part in (slot, *slot.get("aliases", [])):
        for item in part.get("figures", []):
            target = (_ROOT / item["path"]).resolve()
            if not target.is_relative_to(allowed) or target.suffix.lower() != ".png":
                return []
            try:
                raw = target.read_bytes()
            except OSError:
                return []
            if not raw.startswith(b"\x89PNG\r\n\x1a\n") or sha256(raw).hexdigest() != item["sha256"]:
                return []
            output.append({"url":"data:image/png;base64," + b64encode(raw).decode("ascii")})
    return output


def grouped_text(stems):
    """Show the textbook's repeated shared instructions only once."""
    lines = [stem.splitlines() for stem in stems]
    if len(lines)>1 and all(len(x)>1 and x[0]==lines[0][0] for x in lines):
        return lines[0][0]+"\n"+"\n".join(f"({i}) "+"\n".join(x[1:]) for i,x in enumerate(lines,1))
    return "判斷下列敘述是否正確。\n"+"\n".join(f"({i}) {stem}" for i,stem in enumerate(stems,1))
