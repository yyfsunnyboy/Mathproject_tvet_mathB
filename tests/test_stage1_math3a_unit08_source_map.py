from collections import Counter
import json
from types import SimpleNamespace
from unittest.mock import patch

from core import textbook_processor as tp

SCOPE={"curriculum":"general","publisher":"longteng","volume":"數學3A"}
CHAPTER="單元8 平面向量"
MAP=tp.find_general_high_source_skill_map("general",SCOPE["volume"],CHAPTER)
EXPECTED={"gh_VectorRepresentation":9,"gh_VectorAdditionAndSubtraction":6,
          "gh_ScalarMultiplicationOfVectors":11,"gh_LinearCombinationOfVectors":13,
          "gh_VectorSectionFormula":16}


def simulate(error=None):
    pins=MAP["exact_source"]
    provenance={"primary":{"sha256":pins["docx_sha256"]},
                "optional_enrich_pdf":{"sha256":pins["pdf_sha256"]}}
    labels=list(MAP["titles"])
    rows=[SimpleNamespace(source_description=label+" [source_type=unit_fixture]",
              skill_id="gh_ComprehensiveExercises",source_paragraph="",notes=json.dumps({"source_provenance":provenance}))
          for label in labels]
    if error=="row":
        rows[-1].source_description=rows[0].source_description
    if error=="pair":
        rows[-1].notes=json.dumps({"source_provenance":{"primary":{"sha256":"wrong"}}})
    current_labels=labels[:-1]+labels[:1] if error=="scan" else labels
    scan={"items":[{"canonical_title":label} for label in current_labels]}
    scopes={**SCOPE,"publisher":"other"} if error=="publisher" else SCOPE
    allowed=list(EXPECTED)
    if error=="skill":
        allowed.pop()
    skill_query=SimpleNamespace(filter=lambda *_:[(x,x) for x in allowed])
    row_query=SimpleNamespace(filter=lambda *_:SimpleNamespace(all=lambda:rows))
    flush=[]
    session=SimpleNamespace(query=lambda *_:skill_query,flush=lambda:flush.append(True))
    fake_row=SimpleNamespace(query=row_query,source_curriculum=None,source_volume=None,source_chapter=None)
    with patch.object(tp,"db",SimpleNamespace(session=session)), patch.object(tp,"TextbookExample",fake_row):
        result=tp.apply_general_high_source_skill_map(
            parsed_data={"chapters":[{"chapter_title":CHAPTER}]},scan=scan,
            curriculum_info=scopes,defer_commit=error!="transaction")
    return result, rows, flush


def test_u08_exact_source_map_replaces_every_catchall_and_keeps_all_distinct_labels():
    assert Counter(MAP["titles"].values())==EXPECTED
    assert len(MAP["titles"])==55
    result,rows,flush=simulate()
    assert result["applied"] and not result["missing"] and not result["unmapped"] and flush
    assert Counter(row.skill_id for row in rows)==EXPECTED
    assert all(json.loads(r.notes)["skill_binding"]["ai_skill_id"]=="gh_ComprehensiveExercises" for r in rows)


def test_u08_wrong_printing_inventory_publisher_or_skill_fails_before_applying():
    for fail, reason in {"publisher":"publisher_mismatch","scan":"scan_inventory_mismatch",
                         "row":"row_inventory_mismatch","pair":"source_pair_mismatch",
                         "skill":"skills_not_in_chapter","transaction":"requires_staged_transaction"}.items():
        result, rows, flush=simulate(fail)
        assert not result["applied"] and reason in result["error"],(fail,result)
        assert not flush and all(r.skill_id=="gh_ComprehensiveExercises" for r in rows)
