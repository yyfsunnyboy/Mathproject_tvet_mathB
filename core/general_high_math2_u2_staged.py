"""Exact-source U2 staged candidate. No production switch or chapter changes."""
from functools import lru_cache
import json
from pathlib import Path

STAGE_SKILLS = {"gh_Series", "gh_CommonSeriesSummationFormulas"}
REFERENCE_ONLY = {12719, 12727, 12731, 12735}
PROJECTIONS = {
    "u2_reverse_geometric_series": ("gh_Series", "geometric_series_relation", "advanced", {12718}, "_reverse_ratio_length"),
    "u2_reverse_cube_sums": ("gh_CommonSeriesSummationFormulas", "power_sums", "advanced", {12736}, "_invert_cube_total"),
}
BRIDGE_LINKS = {"u2_reverse_geometric_series": 12726, "u2_reverse_cube_sums": 12742}

@lru_cache(maxsize=1)
def unit():
    root = Path(__file__).resolve().parents[1]
    data = json.loads((root / "configs/general_high_math2_u2_staged.json").read_text(encoding="utf8"))
    if (data["schema"], data["curriculum"], data["volume"], data["unit"], set(data["skills"])) != (
        1, "general", "數學2", "單元2 級數", STAGE_SKILLS,
    ):
        raise ValueError("U2 exact-source scope mismatch")
    original = json.loads((root / "configs/general_high_math2_middle_isolated_preview.json").read_text(encoding="utf8"))
    chapter = next(x for x in original["units"] if x["unit"] == data["unit"])
    if [{k:v for k,v in x.items() if k != "mastery_type"} for x in data["worksheet"]] != chapter["worksheet"]:
        raise ValueError("U2 exact original order or identities changed")
    claims = [int(i) for entry in data["skills"].values() for i in entry["middle_sources"]]
    if len(claims) != len(set(claims)) or set(claims) != set(range(12707, 12744)):
        raise ValueError("U2 exact source partition changed")
    worksheets = {x["example"] for x in data["worksheet"]}
    for sid, entry in data["skills"].items():
        learning = set()
        for stage in ("basic", "advanced"):
            for group in entry[stage].values():
                for i in group["examples"]:
                    if i in worksheets or i in REFERENCE_ONLY or entry["middle_sources"][str(i)]["skill"] != sid:
                        raise ValueError("U2 learning gained an unmatched source or original reference")
                    if "projection" not in group:
                        if i in learning:
                            raise ValueError("U2 ordinary learning source duplicated")
                        learning.add(i)
                if group.get("projection") and BRIDGE_LINKS[group["projection"]] != group.get("linked_assessment"):
                    raise ValueError("U2 supplemental bridge review link changed")
        own = set(map(int, entry["middle_sources"]))
        if learning != own - worksheets - REFERENCE_ONLY:
            raise ValueError("U2 learning source coverage changed")
    return data


def entries():
    return unit()["skills"]


def worksheet():
    return unit()["worksheet"]


def source_valid(skill_id, entry):
    from core.fixed_textbook_practice import stem_sha256
    from models import TextbookExample
    scope = unit()
    ids = entry["middle_sources"]
    rows = TextbookExample.query.filter(TextbookExample.id.in_(list(map(int, ids)))).all()
    return len(rows) == len(ids) and all(
        row.skill_id == skill_id == ids[str(row.id)]["skill"]
        and row.source_curriculum == scope["curriculum"] and row.source_volume == scope["volume"]
        and row.source_chapter == scope["unit"] and row.source_description == ids[str(row.id)]["source_label"]
        and stem_sha256(row.problem_text) == ids[str(row.id)]["source_sha256"]
        for row in rows
    )
