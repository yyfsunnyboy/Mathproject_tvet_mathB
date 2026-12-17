"""Explicit opt-in source profile for General High Math 2 Unit 6."""
from functools import lru_cache
from pathlib import Path
import json

SKILLS={"gh_SampleSpace","gh_Event","gh_DefinitionOfClassicalProbability","gh_PropertiesOfProbability"}
PROJECTIONS={
 "u6_count_heads": ("gh_SampleSpace","coin_outcome_space","basic",{12849,12851},"_count_heads"),
 "u6_toss_position": ("gh_SampleSpace","coin_outcome_space","advanced",{12849},"_toss_position"),
 "u6_inverse_urn": ("gh_DefinitionOfClassicalProbability","solve_urn_count","advanced",{12864},"_inverse_urn"),
 "u6_ordered_guesses": ("gh_DefinitionOfClassicalProbability","password_guess","advanced",{12860},"_ordered_guesses"),
}


@lru_cache(maxsize=1)
def unit():
    root=Path(__file__).resolve().parents[1]/"configs"
    data=json.loads((root/"general_high_math2_u6_staged.json").read_text(encoding="utf8"))
    legacy=json.loads((root/"general_high_math2_middle_isolated_preview.json").read_text(encoding="utf8"))
    old=next(u for u in legacy["units"] if u["curriculum"]==data["curriculum"] and u["volume"]==data["volume"] and u["unit"]==data["unit"])
    if (data["schema"]!=1 or set(data["skills"])!=SKILLS or not data["unit"].startswith("\u55ae\u51436 ")
        or data["curriculum"]!="general" or data["volume"]!="\u6578\u5b782"
        or [{k:v for k,v in r.items() if k!="mastery_type"} for r in data["worksheet"]]!=old["worksheet"]
        or len(data["worksheet"])!=16):
        raise ValueError("U6 review scope changed")
    known=set()
    for sid,e in data["skills"].items():
        if e.get("profile_plugin")!="u6":
            raise ValueError("U6 profile plugin missing")
        ids={int(i) for i in e["middle_sources"]}
        if known.intersection(ids):
            raise ValueError("U6 duplicate source")
        known.update(ids)
        used={i for stage in ("basic","advanced") for g in e[stage].values() for i in g["examples"]}
        slots={r["example"] for r in data["worksheet"] if r["skill"]==sid}
        if (used & slots) or ids!=used|slots:
            raise ValueError("U6 lesson/assessment/reference source mismatch")
    if known!=set(range(12849,12891)):
        raise ValueError("U6 exact source scope changed")
    return data


def entries():
    return unit()["skills"]


def worksheet():
    return unit()["worksheet"]


def source_valid(skill_id,entry):
    from core.fixed_textbook_practice import stem_sha256
    from models import TextbookExample

    u=unit()
    specs=entry["middle_sources"]
    rows=TextbookExample.query.filter(TextbookExample.id.in_([int(key) for key in specs])).all()
    return len(rows)==len(specs) and all(
        row.skill_id==skill_id and row.source_curriculum==u["curriculum"] and row.source_volume==u["volume"]
        and row.source_chapter==u["unit"] and row.source_description==specs[str(row.id)]["source_label"]
        and stem_sha256(row.problem_text)==specs[str(row.id)]["source_sha256"]
        for row in rows)


def generate_scaffold(skill,component,seed=None):
    """Approved operations remain the owner of each distinct, opt-in learning projection."""
    from .general_high_practice_policy import general_high_stage_routes
    from .general_high_math2_u6_scaffolds import generate

    if not any(component in routes for _,routes in general_high_stage_routes(skill).values()):
        raise RuntimeError("math2_u6_scaffold_not_enabled")
    return generate(skill,component,seed)
