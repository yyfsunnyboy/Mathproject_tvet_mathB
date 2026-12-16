"""Hash-bound original drawings for the late Dragon Teng Math 2 preview."""
import base64
import hashlib
import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "reports/gh_math2_unit11_backfill/chapter_figures"


@lru_cache(maxsize=1)
def _source_manifest():
    return json.loads((ROOT / "manifest.json").read_text(encoding="utf8"))


def chapter_source_figure(row, position):
    """Return None for a different source or an unverified/missing crop."""
    from core.general_high_practice_policy import math2_late_catalog_enabled

    if (not math2_late_catalog_enabled()
            or getattr(row, "source_curriculum", None) != "general"
            or getattr(row, "source_volume", None) != "數學2"):
        return None
    item = _source_manifest().get(str(row.id))
    if (not item or (item["chapter"], item["slot"], item["source_label"]) !=
            (row.source_chapter, position, row.source_description)
            or hashlib.sha256(row.problem_text.encode("utf8")).hexdigest() != item["source_sha256"]):
        return None
    filename = item["asset"]
    if Path(filename).name != filename or not filename.endswith(".png"):
        return None
    try:
        content = (ROOT / filename).read_bytes()
    except OSError:
        return None
    if not content.startswith(b"\x89PNG\r\n\x1a\n") or hashlib.sha256(content).hexdigest() != item["sha256"]:
        return None
    return dict(
        aligned_prompt=item.get("aligned_prompt"),
        image_assets=[{"url": "data:image/png;base64," + base64.b64encode(content).decode("ascii")}],
    )
