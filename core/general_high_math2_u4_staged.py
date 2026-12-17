"""Opt-in U4 exact original profile, retaining the reviewed chapter ownership exception."""
from functools import lru_cache
from pathlib import Path
import json

SKILLS = {"gh_LinearPermutation", "gh_PermutationWithIdenticalItems", "gh_RepeatedPermutation"}
PROJECTIONS = {}
HOLD = 12800
REFERENCE = 12801

@lru_cache(maxsize=1)
def unit():
    root = Path(__file__).resolve().parents[1] / "configs"
    data = json.loads((root / "general_high_math2_u4_staged.json").read_text(encoding="utf8"))
    old_profile = json.loads((root / "general_high_math2_middle_isolated_preview.json").read_text(encoding="utf8"))
    if (data["schema"], data["curriculum"], data["volume"], data["unit"], set(data["skills"])) != (
        1, "general", "數學2", "單元4 排列", SKILLS,
    ):
        raise ValueError("U4 exact-source scope mismatch")
    old = next(u for u in old_profile["units"] if u["unit"] == data["unit"])
    if ([{k:v for k,v in row.items() if k != "mastery_type"} for row in data["worksheet"]] != old["worksheet"]
            or set(data["stage_hold"]) != {str(HOLD)} or set(data["stage_origin"]) != {str(REFERENCE)}):
        raise ValueError("U4 exact chapter order or retained slots changed")
    seen = set()
    for sid, entry in data["skills"].items():
        own = set(map(int,entry["middle_sources"]))
        if seen & own or entry.get("profile_plugin") != "u4":
            raise ValueError("U4 duplicate/missing reviewed owner")
        seen |= own
        learned = [i for stage in ("basic","advanced") for group in entry[stage].values() for i in group["examples"]]
        original_worksheet = {r["example"] for r in data["worksheet"] if r.get("generator_skill",r["skill"]) == sid}
        if len(learned) != len(set(learned)) or own != set(learned) | original_worksheet or set(learned) & original_worksheet:
            raise ValueError("U4 learning/assessment source was merged or displaced")
    if seen != set(range(12774,12812)):
        raise ValueError("U4 exact source inventory changed")
    own = data["skills"]["gh_RepeatedPermutation"]
    distribution = {g["examples"][0]:kind for stage in ("basic","advanced") for kind,g in own[stage].items()
                    if g["operation"] == "distribute_distinct" and len(g["examples"]) == 1}
    if set(distribution) != {12804,12805,12806,12807} or len(set(distribution.values())) != 4:
        raise ValueError("U4 separate distribution practice actions lost")
    return data


def entries():
    return unit()["skills"]


def worksheet():
    # #12800 remains available at its original chapter position, via the explicit
    # hash-pinned ownership correction in the chapter policy. Do not let the
    # old facade award mastery to either card until a reviewed remap exists.
    return [row for row in unit()["worksheet"] if row["example"] != HOLD]


def source_valid(skill_id, entry):
    from core.fixed_textbook_practice import stem_sha256
    from models import TextbookExample
    scope = unit()
    ids = entry["middle_sources"]
    rows = TextbookExample.query.filter(TextbookExample.id.in_(list(map(int,ids)))).all()
    return len(rows) == len(ids) and all(
        row.skill_id == skill_id == ids[str(row.id)]["skill"]
        and row.source_curriculum == scope["curriculum"] and row.source_volume == scope["volume"]
        and row.source_chapter == scope["unit"] and row.source_description == ids[str(row.id)]["source_label"]
        and stem_sha256(row.problem_text) == ids[str(row.id)]["source_sha256"]
        for row in rows
    )
