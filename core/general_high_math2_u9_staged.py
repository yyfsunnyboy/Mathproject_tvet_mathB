"""Separate, exact-source General High Math 2 Unit 9 staging plug-in."""
from functools import lru_cache
import json
from pathlib import Path

C="gh_CorrelationCoefficient"
R="gh_LeastSquaresMethodAndRegressionLine"
FIXED={"gh_ScatterPlot": {12947,12948}, C: {12954,12960}, R: {12963}}
LEARNING={C:{12950,12951,12952,12953,12967},R:{12961,12962,12964,12965,12966}}
PLOTTING={12950,12951,12952,12953}
PROJECTIONS={
    "u9_remove_marked_case": (C,"correlation_change_add_point","advanced",{12967},"_remove_marked_case"),
    "u9_convert_covariance_scale": (C,"correlation_from_table","advanced",{12950},"_convert_covariance_scale"),
}
BRIDGE_LINKS={"u9_remove_marked_case":12959,"u9_convert_covariance_scale":12972}


@lru_cache(maxsize=1)
def unit():
    root=Path(__file__).resolve().parents[1]/"configs"
    data=json.loads((root/"general_high_math2_u9_staged.json").read_text(encoding="utf8"))
    legacy=json.loads((root/"general_high_math2_middle_isolated_preview.json").read_text(encoding="utf8"))
    baseline=next(u for u in legacy["units"] if u["unit"]=="單元9 二維數據分析")
    if (data["schema"],data["curriculum"],data["volume"],data["unit"],set(data["skills"])) != (
        1,"general","數學2",baseline["unit"],{C,R}
    ):
        raise ValueError("U9 stage scope mismatch")
    if [{k:v for k,v in row.items() if k!="mastery_type"} for row in data["worksheet"]]!=baseline["worksheet"]:
        raise ValueError("U9 chapter order or identity changed")
    originals=data["originals"]
    if {(i["example"],i["skill"],i["mode"]) for i in originals} != {
        (i,sk,"reference_only" if i==12947 else "verified_figure_fixed")
        for sk,ids in FIXED.items() for i in ids
    } or len(originals)!=5:
        raise ValueError("U9 fixed scope mismatch")
    coverage=set(FIXED["gh_ScatterPlot"])
    for sid,entry in data["skills"].items():
        roles=[]
        for stage in ("basic","advanced"):
            for group in entry[stage].values():
                projection=group.get("projection")
                if projection:
                    if (sid != C or projection not in BRIDGE_LINKS
                            or group.get("linked_assessment") != BRIDGE_LINKS[projection]
                            or stage != "advanced"):
                        raise ValueError("Unverified U9 bridge link")
                    continue
                roles.extend(group["examples"])
        dynamic={r["example"] for r in data["worksheet"] if not r.get("reference_only") and r["skill"]==sid}
        if entry.get("profile_plugin")!="u9" or len(roles)!=len(set(roles)) or set(roles)!=LEARNING[sid]:
            raise ValueError("U9 lesson source mismatch")
        declared=LEARNING[sid]|dynamic|FIXED[sid]
        if LEARNING[sid]&dynamic or set(map(int,entry["middle_sources"]))!=declared or coverage&declared:
            raise ValueError("U9 duplicate, missing or mis-scoped source")
        if any(spec["skill"]!=sid for spec in entry["middle_sources"].values()):
            raise ValueError("U9 source owner mismatch")
        coverage.update(declared)
    if coverage!=set(range(12947,12973)):
        raise ValueError("U9 exact 26-source partition is incomplete")
    return data


def entries():
    return unit()["skills"]


def worksheet():
    return unit()["worksheet"]


def source_valid(skill_id,entry):
    from core.fixed_textbook_practice import stem_sha256
    from models import TextbookExample

    scope=unit()
    specs=entry["middle_sources"]
    rows=TextbookExample.query.filter(TextbookExample.id.in_(list(map(int,specs)))).all()
    return len(rows)==len(specs) and all(
        row.skill_id==skill_id and row.source_curriculum==scope["curriculum"]
        and row.source_volume==scope["volume"] and row.source_chapter==scope["unit"]
        and row.source_description==specs[str(row.id)]["source_label"]
        and stem_sha256(row.problem_text)==specs[str(row.id)]["source_sha256"]
        for row in rows)


def generate_scaffold(skill,component,seed=None):
    from core.general_high_practice_policy import general_high_stage_routes
    from core.general_high_math2_u9_bridges import generate

    if skill!=C or not any(component in routes for stage,routes in general_high_stage_routes(skill).values()
                           if stage=="advanced"):
        raise RuntimeError("math2_u9_bridge_not_enabled")
    return generate(component,seed)
